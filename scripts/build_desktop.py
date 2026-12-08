#!/usr/bin/env python3
"""Build the local MCPB from explicit sources; never archive a working folder."""

import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "build" / "desktop" / "metricbraid.mcpb"


def bundle_files(root=ROOT):
    manifest = json.loads((root / "desktop/manifest.json").read_text())
    version = json.loads((root / "plugins/metricbraid/.claude-plugin/plugin.json").read_text())["version"]
    providers = json.loads((root / ".mcp.json").read_text())
    args = providers["mcpServers"]["garmin"]["args"]
    sdk_pin = args[args.index("--with") + 1]
    project = (root / "desktop/pyproject.toml").read_text()
    if manifest["version"] != version or f'version = "{version}"' not in project:
        raise ValueError("Desktop and plugin versions must match")
    if sdk_pin not in manifest["server"]["mcp_config"]["args"] or f'"{sdk_pin}"' not in project:
        raise ValueError("Reuse the existing MCP SDK pin from .mcp.json")

    files = {}

    def add(source, destination):
        path = root / source
        if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
            raise ValueError("Bundle inputs must be ordinary files inside the checkout")
        files[destination] = path.read_bytes()

    for name in ("gateway.py", "device_draft.py", "deduplication.py", "manifest.json", "pyproject.toml"):
        add(f"desktop/{name}", name)
    add("LICENSE", "LICENSE")
    add(".mcp.json", "providers.json")
    for name in ("oura_auth.py", "oura_mcp_launch.py", "oura_mcp_runtime.cjs"):
        add(f"scripts/{name}", f"scripts/{name}")

    # The registry is a template only. Refuse a configured checkout rather than
    # accidentally shipping someone's hardware or reporting preferences.
    registry = (root / "devices.yaml").read_text()
    for template in ("devices.yaml", "food-log.example.csv"):
        committed = subprocess.run(["git", "show", f"HEAD:{template}"], cwd=root,
                                   check=True, capture_output=True).stdout
        if (root / template).read_bytes() != committed:
            raise ValueError("Do not package modified device or food-log templates; keep personal configuration private")
    for field, empty in (("devices", r"\[\]"), ("owned", r"\[\]"), ("worn_for", r"\{\}"),
                         ("passive_247", "null"), ("recorded_workout", "null"), ("auto_detected", "null")):
        if not re.search(rf"^\s*{field}:\s*{empty}\s*(?:#.*)?$", registry, re.MULTILINE):
            raise ValueError("Build only with the empty canonical device registry; keep personal configuration private")
    add("devices.yaml", "framework/devices.example.yaml")
    for name in ("CLAUDE.md", "SETUP.md", "README.md", "food-log.example.csv",
                 "docs/2026-12-07-claude-desktop-quick-start.md",
                 "docs/2026-12-08-deterministic-deduplication.md"):
        add(name, f"framework/{name}")
    # Only tracked spec/evidence files, never data/, exports/, credentials,
    # caches, or untracked material. No dependency or runtime cache is shipped.
    tracked = subprocess.run(["git", "ls-files", "-z", "--", "spec", "evidence"],
                             cwd=root, check=True, capture_output=True).stdout.decode().split("\0")
    for name in sorted(filter(None, tracked)):
        if Path(name).suffix in (".md", ".json", ".yaml"):
            add(name, f"framework/{name}")
    index = {name.removeprefix("framework/"): hashlib.sha256(data).hexdigest()
             for name, data in files.items() if name.startswith("framework/")}
    files["references.json"] = json.dumps(index, indent=2, sort_keys=True).encode() + b"\n"
    return files


def archive_bytes(files):
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)
    return output.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check that the generated local MCPB is current")
    args = parser.parse_args()
    data = archive_bytes(bundle_files())
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_bytes() != data:
            parser.exit(1, "MCPB missing or stale; run python3 scripts/build_desktop.py\n")
        print("OK  local MCPB matches its canonical inputs")
        return
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=OUTPUT.parent, delete=False) as temporary:
        temporary.write(data)
        name = temporary.name
    try:
        os.replace(name, OUTPUT)
    finally:
        Path(name).unlink(missing_ok=True)
    print(f"Built {OUTPUT.relative_to(ROOT)} ({len(data):,} bytes)")


if __name__ == "__main__":
    main()
