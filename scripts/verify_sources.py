"""Download every bundle listed in marketplace.json and verify its SHA256 and plugin.json.

Checks, per plugin:
  * the bundle URL is reachable over https and its SHA256 matches marketplace.json;
  * the zip carries plugin.json at its root, and that manifest's name and version match the entry.
"""

from __future__ import annotations

import io
import json
import sys
import zipfile

from market_lib import http_get_bytes, load_manifest, sha256_hex


def main() -> int:
    data = load_manifest()
    failures = 0
    for plugin in data.get("plugins", []):
        name = plugin["name"]
        src = plugin["source"]
        try:
            payload = http_get_bytes(src["url"])
        except Exception as exc:  # network errors are reported per plugin, not raised
            print(f"[FAIL] {name}: cannot download {src['url']}: {exc}")
            failures += 1
            continue
        actual = sha256_hex(payload)
        if actual != src["sha256"]:
            print(f"[FAIL] {name}: sha256 {actual[:12]} != declared {src['sha256'][:12]}")
            failures += 1
            continue
        with zipfile.ZipFile(io.BytesIO(payload)) as zf:
            if "plugin.json" not in zf.namelist():
                print(f"[FAIL] {name}: plugin.json is not at the zip root")
                failures += 1
                continue
            manifest = json.loads(zf.read("plugin.json").decode("utf-8"))
        if manifest.get("name") != name or manifest.get("version") != plugin["version"]:
            print(
                f"[FAIL] {name}: zip manifest is {manifest.get('name')}@{manifest.get('version')}, "
                f"catalog says {name}@{plugin['version']}"
            )
            failures += 1
            continue
        print(f"[OK] {name} {plugin['version']} sha256={actual[:12]} ({len(payload)} bytes)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
