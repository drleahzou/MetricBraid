#!/usr/bin/env python3
"""Oura API v2 OAuth2 helper — no third-party dependencies.

Oura deprecated Personal Access Tokens in Dec 2025; newly created PATs return
401. OAuth2 is the only path that works for a new setup.

    python3 scripts/oura_auth.py configure # hidden terminal prompts, saved outside repo
    python3 scripts/oura_auth.py login    # one-time browser authorization
    python3 scripts/oura_auth.py token    # print a valid access token (auto-refreshes)

The MCP launcher resolves tokens at launch and before each API request.
No shell-profile edits are needed. OURA_CLIENT_ID and OURA_CLIENT_SECRET
override saved client credentials. Obtain them from an application you
register at https://cloud.ouraring.com/applications with the redirect URI
set to exactly http://localhost:8080/callback
"""

from contextlib import contextmanager
import getpass
import http.server
import json
import math
import os
import secrets
import shlex
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path

AUTHORIZE_URL = "https://cloud.ouraring.com/oauth/authorize"
TOKEN_URL = "https://api.ouraring.com/oauth/token"
REDIRECT_URI = "http://localhost:8080/callback"
SCOPES = "email personal daily heartrate workout tag session spo2"

TOKEN_FILE = Path.home() / ".oura-mcp" / "tokens.json"
CREDENTIAL_FILE = TOKEN_FILE.with_name("credentials.json")
# Leave time for the API request after resolving a token.
EXPIRY_MARGIN_SECONDS = 120


class AuthError(Exception):
    """A credential error safe to show in a terminal or MCP tool result."""


def next_command(command):
    return shlex.join(["python3", str(Path(__file__).resolve()), command])


def die(msg):
    raise AuthError(msg)


def read_saved(path):
    try:
        value = json.loads(path.read_text())
        if not isinstance(value, dict):
            raise ValueError
        return value
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        command = "configure" if path == CREDENTIAL_FILE else "login"
        die(f"cannot read saved Oura authentication; run: {next_command(command)}")


def write_private(path, value):
    """Create with private permissions, then replace atomically (including tokens)."""
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as f:
            temporary = Path(f.name)
            # NamedTemporaryFile creates mode 0600, before any secret is written.
            json.dump(value, f, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


@contextmanager
def token_lock():
    """Serialise single-use refreshes across launchers, requests and the CLI."""
    TOKEN_FILE.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd = os.open(TOKEN_FILE.with_name("refresh.lock"), os.O_CREAT | os.O_RDWR, 0o600)
    with os.fdopen(fd, "r+b") as lock:
        if os.name == "nt":
            import msvcrt

            if not lock.read(1):
                lock.write(b"\0")
                lock.flush()
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl

            fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            yield
        finally:
            if os.name == "nt":
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(lock, fcntl.LOCK_UN)


def configure():
    if not sys.stdin.isatty():
        die(f"client credentials need a terminal; run: {next_command('configure')}")
    cid = getpass.getpass("Oura Client ID (hidden): ").strip()
    secret = getpass.getpass("Oura Client Secret (hidden): ").strip()
    if not cid or not secret:
        die("both client credentials are required; nothing was saved")
    write_private(CREDENTIAL_FILE, {"client_id": cid, "client_secret": secret})
    print(f"Saved client credentials to {CREDENTIAL_FILE}", file=sys.stderr)


def credentials(interactive=False):
    cid = os.environ.get("OURA_CLIENT_ID")
    secret = os.environ.get("OURA_CLIENT_SECRET")
    if cid and secret:
        return cid, secret
    saved = read_saved(CREDENTIAL_FILE)
    cid = cid or saved.get("client_id")
    secret = secret or saved.get("client_secret")
    if (not cid or not secret) and interactive and sys.stdin.isatty():
        configure()
        return credentials()
    if not all(isinstance(value, str) and value for value in (cid, secret)):
        die(f"no client credentials; run: {next_command('configure')}")
    return cid, secret


def post_token(payload):
    data = urllib.parse.urlencode(payload).encode()
    req = urllib.request.Request(TOKEN_URL, data=data, method="POST")
    req.add_header("Content-Type", "application/x-www-form-urlencoded")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            value = json.load(resp)
    except urllib.error.HTTPError as e:
        # OAuth error bodies can contain submitted credentials. Never echo them.
        e.close()
        die(f"Oura token endpoint returned HTTP {e.code}; run: {next_command('login')}")
    except (OSError, ValueError):
        die(f"Oura token request failed; check your connection and run: {next_command('login')}")
    if not isinstance(value, dict):
        die(f"invalid Oura token response; run: {next_command('login')}")
    return value


def header_safe_access_token(value):
    # Headers.set can include an invalid header value in its exception message.
    # Reject whitespace, controls and non-ASCII before a token reaches Node.
    return isinstance(value, str) and bool(value) and all(33 <= ord(c) <= 126 for c in value)


def save(tok):
    tok = dict(tok)
    try:
        lifetime = float(tok.get("expires_in", 86400))
        if not math.isfinite(lifetime) or lifetime <= 0:
            raise ValueError
        if not all(isinstance(tok.get(k), str) and tok[k] for k in ("access_token", "refresh_token")):
            raise ValueError
        if not header_safe_access_token(tok["access_token"]):
            raise ValueError
    except (TypeError, ValueError):
        die(f"incomplete Oura token response; run: {next_command('login')}")
    # Store an absolute expiry so `token` can decide without a network call.
    tok["expires_at"] = time.time() + lifetime
    write_private(TOKEN_FILE, tok)


def login():
    cid, secret = credentials(interactive=True)
    state = secrets.token_urlsafe(16)
    result = {}
    done = threading.Event()

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            result.update({k: v[0] for k, v in q.items()})
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            ok = "code" in result and result.get("state") == state
            self.wfile.write(
                b"<h2>Authorized. You can close this tab.</h2>"
                if ok
                else b"<h2>Authorization failed. Check the terminal.</h2>"
            )
            done.set()

        def log_message(self, *a):  # keep the console quiet
            pass

    server = http.server.HTTPServer(("localhost", 8080), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    url = f"{AUTHORIZE_URL}?" + urllib.parse.urlencode(
        {
            "response_type": "code",
            "client_id": cid,
            "redirect_uri": REDIRECT_URI,
            "scope": SCOPES,
            "state": state,
        }
    )
    print("Opening your browser to authorize...\nIf it doesn't open:\n  " + url)
    webbrowser.open(url)

    completed = done.wait(timeout=300)
    server.shutdown()
    server.server_close()
    if not completed:
        die("timed out waiting for the browser redirect")

    if result.get("state") != state:
        die("state mismatch — possible CSRF, aborting")
    if "code" not in result:
        die(f"no authorization code returned; run: {next_command('login')}")

    with token_lock():
        tok = post_token({
            "grant_type": "authorization_code",
            "code": result["code"],
            "redirect_uri": REDIRECT_URI,
            "client_id": cid,
            "client_secret": secret,
        })
        save(tok)
    print(f"\nSaved to {TOKEN_FILE}")
    print("Oura credentials are ready. Reconnect Oura in your MCP client if it was disconnected.")


def valid_access_token():
    with token_lock():
        # Read AFTER locking: another process may just have redeemed the refresh token.
        tok = read_saved(TOKEN_FILE)
        if not tok:
            die(f"no saved Oura token; run: {next_command('login')}")
        access = tok.get("access_token")
        try:
            expiry = float(tok.get("expires_at", 0))
        except (TypeError, ValueError):
            expiry = 0
        if header_safe_access_token(access) and math.isfinite(expiry):
            if time.time() < expiry - EXPIRY_MARGIN_SECONDS:
                return access

        cid, secret = credentials()
        refresh = tok.get("refresh_token")
        if not isinstance(refresh, str) or not refresh:
            die(f"saved token has no refresh token; run: {next_command('login')}")
        new = post_token({
            "grant_type": "refresh_token",
            "refresh_token": refresh,
            "client_id": cid,
            "client_secret": secret,
        })
        # Oura refresh tokens are SINGLE USE. Persist the replacement before
        # releasing the lock; never fall back to the redeemed refresh token.
        save(new)
        return new["access_token"]


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        if cmd == "configure":
            configure()
        elif cmd == "login":
            login()
        elif cmd == "token":
            # Explicit CLI only; the runtime hook captures this private pipe.
            print(valid_access_token())
        else:
            print(__doc__, file=sys.stderr)
            return 1
    except AuthError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    except (OSError, ValueError):
        print(f"error: cannot access Oura authentication; run: {next_command('login')}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
