"""Offline credential and runtime regressions; no real accounts or dependencies.

Run: python3 -m unittest discover -s scripts -p 'test_oura_mcp.py' -v
All credential values are generated in memory and stored only in a disposable
home outside the repository. Assertions never include their values in output.
"""

import contextlib
import http.server
import io
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
import urllib.parse

import oura_auth as auth
import oura_mcp_launch as launcher
import sync_plugin

SCRIPTS = Path(__file__).resolve().parent


class OuraTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="metricbraid-oura-")
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)
        env = {k: v for k, v in os.environ.items() if not k.startswith("OURA_") and k != "NODE_OPTIONS"}
        env.update(HOME=str(self.home), USERPROFILE=str(self.home))
        self.env = env
        self.addCleanup(patch.stopall)
        patch.dict(os.environ, env, clear=True).start()
        patch.object(auth, "TOKEN_FILE", self.home / ".oura-mcp" / "tokens.json").start()
        patch.object(auth, "CREDENTIAL_FILE", self.home / ".oura-mcp" / "credentials.json").start()
        self.cid, self.secret, self.access, self.refresh = [secrets.token_urlsafe(24) for _ in range(4)]
        self.refreshes = 0
        self.reject_refresh = False
        self.api_lock = threading.Lock()
        case = self

        class Endpoint(http.server.BaseHTTPRequestHandler):
            def do_POST(self):
                payload = urllib.parse.parse_qs(self.rfile.read(int(self.headers["Content-Length"])).decode())
                with case.api_lock:
                    valid = (
                        payload.get("client_id") == [case.cid]
                        and payload.get("client_secret") == [case.secret]
                        and payload.get("refresh_token") == [case.refresh]
                        and not case.reject_refresh
                    )
                    if valid:
                        case.refreshes += 1
                        case.access, case.refresh = [secrets.token_urlsafe(24) for _ in range(2)]
                        value = {"access_token": case.access, "refresh_token": case.refresh, "expires_in": 3600}
                    else:
                        # Deliberately hostile error body: it must never reach logs.
                        value = {"error": case.secret, "submitted": payload}
                    self.send_response(200 if valid else 401)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(json.dumps(value).encode())

            def log_message(self, *args):
                pass

        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Endpoint)
        thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.url = f"http://127.0.0.1:{self.server.server_port}/token"
        patch.object(auth, "TOKEN_URL", self.url).start()
        auth.write_private(auth.CREDENTIAL_FILE, {"client_id": self.cid, "client_secret": self.secret})
        self.store(expired=False)

    def store(self, expired):
        auth.write_private(auth.TOKEN_FILE, {
            "access_token": self.access,
            "refresh_token": self.refresh,
            "expires_at": time.time() + (-1 if expired else 3600),
        })

    def helper(self):
        # A test-only adapter points OAuth requests at the local fake endpoint.
        # Production has no endpoint override or test flag.
        path = self.home / "helper.py"
        path.write_text(
            "import sys\n"
            f"sys.path.insert(0, {str(SCRIPTS)!r})\n"
            "import oura_auth as auth\n"
            f"auth.TOKEN_URL = {self.url!r}\n"
            "sys.exit(auth.main())\n"
        )
        return path

    def assert_no_secrets(self, text):
        for value in (self.cid, self.secret, self.access, self.refresh):
            self.assertTrue(value not in text, "credential appeared in diagnostics")

    def test_configure_uses_hidden_prompts_and_private_storage(self):
        with patch.object(sys.stdin, "isatty", return_value=True), patch.object(
            auth.getpass, "getpass", side_effect=[self.cid, self.secret]
        ) as prompt, contextlib.redirect_stderr(io.StringIO()) as output:
            auth.configure()
        self.assertEqual(prompt.call_count, 2)
        self.assertTrue(auth.credentials() == (self.cid, self.secret))
        self.assert_no_secrets(output.getvalue())
        if os.name != "nt":
            self.assertEqual(auth.CREDENTIAL_FILE.stat().st_mode & 0o777, 0o600)
            self.assertEqual(auth.TOKEN_FILE.stat().st_mode & 0o777, 0o600)

    def test_unexpired_cache_needs_no_client_credentials_or_network(self):
        auth.CREDENTIAL_FILE.unlink()
        self.assertTrue(auth.valid_access_token() == self.access)
        self.assertEqual(self.refreshes, 0)

    def test_client_environment_overrides_saved_values(self):
        cid, secret = secrets.token_urlsafe(), secrets.token_urlsafe()
        with patch.dict(os.environ, {"OURA_CLIENT_ID": cid, "OURA_CLIENT_SECRET": secret}):
            self.assertTrue(auth.credentials() == (cid, secret))
        with patch.dict(os.environ, {"OURA_CLIENT_ID": cid}):
            self.assertTrue(auth.credentials() == (cid, self.secret))

    def test_refresh_rotates_and_persists_private_cache(self):
        previous = self.access
        self.store(expired=True)
        resolved = auth.valid_access_token()
        self.assertTrue(resolved == self.access and resolved != previous)
        self.assertTrue(auth.read_saved(auth.TOKEN_FILE)["refresh_token"] == self.refresh)
        self.assertEqual(self.refreshes, 1)
        if os.name != "nt":
            self.assertEqual(auth.TOKEN_FILE.stat().st_mode & 0o777, 0o600)

    def test_invalid_cached_access_value_refreshes_before_reaching_node(self):
        for character in ("\n", "\t", "\x7f", "é"):
            with self.subTest(character=repr(character)):
                self.access = secrets.token_urlsafe() + character + secrets.token_urlsafe()
                self.store(expired=False)
                resolved = auth.valid_access_token()
                self.assertTrue(resolved == self.access)
                self.assertTrue(auth.header_safe_access_token(resolved))
        self.assertEqual(self.refreshes, 4)

    def test_invalid_oauth_access_value_is_never_saved_or_disclosed(self):
        original = auth.TOKEN_FILE.read_bytes()
        bad = secrets.token_urlsafe() + "\n" + secrets.token_urlsafe()
        with self.assertRaises(auth.AuthError) as error:
            auth.save({"access_token": bad, "refresh_token": self.refresh, "expires_in": 3600})
        self.assertTrue(bad not in str(error.exception), "credential appeared in diagnostic")
        self.assertIn(auth.next_command("login"), str(error.exception))
        self.assertTrue(auth.TOKEN_FILE.read_bytes() == original)

    def test_malformed_client_credential_fields_name_configure(self):
        auth.write_private(auth.CREDENTIAL_FILE, {"client_id": [self.cid], "client_secret": self.secret})
        with self.assertRaises(auth.AuthError) as error:
            auth.credentials()
        self.assertIn(auth.next_command("configure"), str(error.exception))
        self.assert_no_secrets(str(error.exception))

    def test_concurrent_processes_redeem_single_use_refresh_only_once(self):
        self.store(expired=True)
        helper = self.helper()
        processes = [subprocess.Popen(
            [sys.executable, str(helper), "token"], env=self.env,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        ) for _ in range(6)]
        for proc in processes:
            stdout, stderr = proc.communicate(timeout=15)
            self.assertEqual(proc.returncode, 0, "credential worker failed")
            self.assertTrue(stdout.strip() == self.access)
            self.assertEqual(stderr, "")
        self.assertEqual(self.refreshes, 1)

    def test_missing_or_corrupt_cache_is_actionable_and_quiet(self):
        for contents in (None, "{", "[]"):
            with self.subTest(contents=contents):
                if contents is None:
                    auth.TOKEN_FILE.unlink()
                else:
                    auth.TOKEN_FILE.write_text(contents)
                with patch.object(sys, "argv", [str(SCRIPTS / "oura_auth.py"), "token"]), \
                        contextlib.redirect_stdout(io.StringIO()) as out, \
                        contextlib.redirect_stderr(io.StringIO()) as err:
                    self.assertEqual(auth.main(), 1)
                self.assertEqual(out.getvalue(), "")
                self.assertIn(auth.next_command("login"), err.getvalue())
                self.assert_no_secrets(err.getvalue())

    def test_missing_credentials_and_failed_refresh_name_recovery(self):
        self.store(expired=True)
        auth.CREDENTIAL_FILE.unlink()
        with self.assertRaises(auth.AuthError) as error:
            auth.valid_access_token()
        self.assertIn(auth.next_command("configure"), str(error.exception))
        auth.write_private(auth.CREDENTIAL_FILE, {"client_id": self.cid, "client_secret": self.secret})
        self.reject_refresh = True
        with self.assertRaises(auth.AuthError) as error:
            auth.valid_access_token()
        self.assertIn("HTTP 401", str(error.exception))
        self.assertIn(auth.next_command("login"), str(error.exception))
        self.assert_no_secrets(str(error.exception))

    def test_atomic_write_failure_keeps_previous_cache(self):
        original = auth.TOKEN_FILE.read_bytes()
        with patch.object(auth.os, "replace", side_effect=OSError):
            with self.assertRaises(OSError):
                auth.save({"access_token": secrets.token_urlsafe(),
                           "refresh_token": secrets.token_urlsafe(), "expires_in": 3600})
        self.assertTrue(auth.TOKEN_FILE.read_bytes() == original)
        self.assertEqual({p.name for p in auth.TOKEN_FILE.parent.iterdir()},
                         {"tokens.json", "credentials.json"})

    def test_malformed_refresh_response_never_reuses_redeemed_refresh(self):
        self.store(expired=True)
        with patch.object(auth, "post_token", return_value={"access_token": secrets.token_urlsafe()}):
            with self.assertRaises(auth.AuthError) as error:
                auth.valid_access_token()
        self.assertIn(auth.next_command("login"), str(error.exception))

    def test_launcher_prepares_runtime_and_execs_without_stdout(self):
        with patch.object(launcher.shutil, "which", return_value="/test/npx"), \
                patch.object(launcher.os, "execvpe") as execute, \
                contextlib.redirect_stdout(io.StringIO()) as output:
            launcher.launch()
        command, args, env = execute.call_args.args
        self.assertEqual(command, "/test/npx")
        self.assertEqual(args, ["/test/npx", "-y", "oura-ring-mcp@0.1.4"])
        self.assertTrue(env["OURA_ACCESS_TOKEN"] == self.access)
        self.assertEqual(env["OURA_MCP_AUTH_MODE"], "managed")
        self.assertIn(str(SCRIPTS / "oura_mcp_runtime.cjs"), env["NODE_OPTIONS"])
        self.assertEqual(output.getvalue(), "")

    def test_launcher_refuses_to_exec_without_token(self):
        auth.TOKEN_FILE.unlink()
        with patch.object(launcher.os, "execvpe") as execute:
            with self.assertRaises(auth.AuthError) as error:
                launcher.launch()
        execute.assert_not_called()
        self.assertIn(auth.next_command("login"), str(error.exception))

    def test_explicit_legacy_token_override_remains_static(self):
        value = secrets.token_urlsafe()
        auth.TOKEN_FILE.unlink()
        with patch.dict(os.environ, {"OURA_ACCESS_TOKEN": value}), \
                patch.object(launcher.shutil, "which", return_value="/test/npx"), \
                patch.object(launcher.os, "execvpe") as execute:
            launcher.launch()
        env = execute.call_args.args[2]
        self.assertTrue(env["OURA_ACCESS_TOKEN"] == value)
        self.assertEqual(env["OURA_MCP_AUTH_MODE"], "environment")

    def test_invalid_override_cannot_reach_upstream_header_errors(self):
        value = secrets.token_urlsafe() + "\n" + secrets.token_urlsafe()
        with patch.dict(os.environ, {"OURA_ACCESS_TOKEN": value}), \
                patch.object(launcher.os, "execvpe") as execute:
            with self.assertRaises(auth.AuthError) as error:
                launcher.launch()
        execute.assert_not_called()
        self.assertTrue(value not in str(error.exception), "credential appeared in diagnostic")
        self.assertIn(auth.next_command("login"), str(error.exception))

    @unittest.skipUnless(shutil.which("node"), "Node.js is required for the preload check")
    def test_installed_plugin_helpers_load_from_unicode_path_with_spaces(self):
        scripts = self.home / "installed plugin café with spaces" / "scripts"
        scripts.mkdir(parents=True)
        for name in ("oura_auth.py", "oura_mcp_launch.py", "oura_mcp_runtime.cjs"):
            shutil.copyfile(sync_plugin.PLUGIN_SCRIPTS / name, scripts / name)
        driver = self.home / "launch.py"
        driver.write_text(
            "import subprocess, sys\n"
            f"sys.path.insert(0, {str(scripts)!r})\n"
            "import oura_mcp_launch as launch\n"
            "def execute(command, args, env):\n"
            "    subprocess.run(['node', '-e', 'process.stdout.write(\"loaded\")'], env=env, check=True)\n"
            "launch.os.execvpe = execute\n"
            "launch.launch()\n"
        )
        result = subprocess.run([sys.executable, str(driver)], env=self.env,
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, "plugin helper/preload failed")
        self.assertEqual(result.stdout, "loaded")
        self.assertEqual(result.stderr, "")

    def test_mcp_comparison_allows_only_install_root_difference(self):
        self.assertEqual(sync_plugin.check_mcp(), [])
        plugin = json.loads((sync_plugin.PLUGIN / ".mcp.json").read_text())
        plugin["mcpServers"]["oura"]["args"] = ["wrong.py"]
        original = Path.read_text

        def read(path, *args, **kwargs):
            if path == sync_plugin.PLUGIN / ".mcp.json":
                return json.dumps(plugin)
            return original(path, *args, **kwargs)

        with patch.object(Path, "read_text", read):
            self.assertTrue(bool(sync_plugin.check_mcp()))

    @unittest.skipUnless(shutil.which("node"), "Node.js is required for the runtime check")
    def test_same_running_client_renews_and_recovers_without_restart(self):
        # Same fetch call shape as the published upstream OuraClient. A stub
        # transport verifies headers and destinations without sending API data.
        script = self.home / "client.cjs"
        script.write_text(r'''
const readline = require("node:readline");
let last;
globalThis.fetch = async (input, init) => {
  last = { input: input instanceof Request ? input.url : String(input), init };
  return { ok: true };
};
require(process.env.TEST_RUNTIME_HOOK);
class Client {
  constructor() { this.retained = process.env.OURA_ACCESS_TOKEN; }
  async request() {
    return fetch("https://api.ouraring.com/v2/usercollection/daily_sleep", {
      headers: { Authorization: `Bearer ${this.retained}`, "X-Test": "preserved" },
    });
  }
}
const client = new Client();
const fs = require("node:fs");
const expected = () => "Bearer " + JSON.parse(fs.readFileSync(process.env.TEST_CACHE)).access_token;
async function run(command) {
  try {
    if (command === "foreign") {
      for (const url of ["https://example.invalid/v2/usercollection/daily_sleep",
                         "http://api.ouraring.com/v2/usercollection/daily_sleep",
                         "https://api.ouraring.com/another/path"]) {
        await fetch(url, { headers: { "X-Test": "only" } });
        if (last.init.headers.Authorization) throw new Error("foreign header changed");
      }
    } else if (command === "request-object") {
      await fetch(new Request("https://api.ouraring.com/v2/usercollection/daily_sleep", {
        headers: { "X-Test": "preserved" },
      }));
      if (last.init.headers.get("Authorization") !== expected()) throw new Error("stale request header");
      if (last.init.headers.get("X-Test") !== "preserved") throw new Error("lost request header");
    } else {
      await Promise.all(Array.from({ length: command === "concurrent" ? 5 : 1 }, () => client.request()));
      if (last.init.headers.get("Authorization") !== expected()) throw new Error("stale token");
      if (last.init.headers.get("X-Test") !== "preserved") throw new Error("lost header");
      if (last.init.redirect !== "error") throw new Error("redirect allowed");
    }
    process.stdout.write(JSON.stringify({ ok: true, pid: process.pid }) + "\n");
  } catch (e) {
    process.stdout.write(JSON.stringify({ ok: false, error: e.message, pid: process.pid }) + "\n");
  }
}
let pending = Promise.resolve();
readline.createInterface({ input: process.stdin }).on("line", command => {
  pending = pending.then(() => run(command));
});
''')
        env = dict(self.env, OURA_MCP_AUTH_MODE="managed", OURA_MCP_PYTHON=sys.executable,
                   OURA_MCP_AUTH_HELPER=str(self.helper()), OURA_ACCESS_TOKEN=self.access,
                   TEST_RUNTIME_HOOK=str(SCRIPTS / "oura_mcp_runtime.cjs"), TEST_CACHE=str(auth.TOKEN_FILE))
        proc = subprocess.Popen(["node", str(script)], env=env, stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

        def request(command):
            proc.stdin.write(command + "\n")
            proc.stdin.flush()
            result = json.loads(proc.stdout.readline())
            self.assertEqual(result["pid"], proc.pid)
            self.assert_no_secrets(json.dumps(result))
            return result

        try:
            self.assertTrue(request("first")["ok"])
            self.store(expired=True)
            self.assertTrue(request("concurrent")["ok"])
            self.assertEqual(self.refreshes, 1)
            self.store(expired=True)
            self.reject_refresh = True
            result = request("failure")
            self.assertFalse(result["ok"])
            self.assertIn("login", result["error"])
            # Model the cache replacement performed by a successful new login.
            self.reject_refresh = False
            self.access, self.refresh = [secrets.token_urlsafe() for _ in range(2)]
            self.store(expired=False)
            self.assertTrue(request("recovered")["ok"])
            self.assertTrue(request("request-object")["ok"])
            self.assertTrue(request("foreign")["ok"])
            self.access = secrets.token_urlsafe() + "\n" + secrets.token_urlsafe()
            self.store(expired=False)
            self.assertTrue(request("malformed-cache")["ok"])
            self.assertEqual(self.refreshes, 2)
        finally:
            proc.stdin.close()
            proc.wait(timeout=15)
            self.assertEqual(proc.returncode, 0)
            self.assert_no_secrets(proc.stderr.read())
            proc.stdout.close()
            proc.stderr.close()


if __name__ == "__main__":
    unittest.main()
