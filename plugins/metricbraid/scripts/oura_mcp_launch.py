#!/usr/bin/env python3
"""Launch the existing Oura MCP server with startup and per-request renewal."""

import json
import os
from pathlib import Path
import shutil
import sys

import oura_auth


def launch():
    scripts = Path(__file__).resolve().parent
    env = os.environ.copy()
    # Explicit legacy token overrides stay supported, but cannot be renewed
    # without an OAuth token cache. Managed OAuth is the default for new setups.
    override = env.get("OURA_ACCESS_TOKEN") or env.get("OURA_PERSONAL_ACCESS_TOKEN")
    if override and not oura_auth.header_safe_access_token(override):
        raise oura_auth.AuthError(
            "Oura token override contains invalid header characters; unset token overrides, "
            f"start a new client session, and run: {oura_auth.next_command('login')}"
        )
    env["OURA_ACCESS_TOKEN"] = override or oura_auth.valid_access_token()
    env["OURA_MCP_AUTH_MODE"] = "environment" if override else "managed"
    env["OURA_MCP_PYTHON"] = sys.executable
    env["OURA_MCP_AUTH_HELPER"] = str(scripts / "oura_auth.py")
    hook = scripts / "oura_mcp_runtime.cjs"
    # NODE_OPTIONS supports double-quoted paths, including plugin paths with spaces.
    env["NODE_OPTIONS"] = (
        env.get("NODE_OPTIONS", "") + " --require " + json.dumps(str(hook), ensure_ascii=False)
    ).strip()
    command = shutil.which("npx")
    if not command:
        raise oura_auth.AuthError("Oura needs Node.js 18+ and npx; install Node.js, then reconnect Oura")
    os.execvpe(command, [command, "-y", "oura-ring-mcp@0.1.4"], env)


if __name__ == "__main__":
    try:
        launch()
    except oura_auth.AuthError as e:
        print(f"error: {e}", file=sys.stderr)
        sys.exit(1)
    except (OSError, ValueError):
        print(
            f"error: could not launch Oura; check Node.js and run: {oura_auth.next_command('login')}",
            file=sys.stderr,
        )
        sys.exit(1)
