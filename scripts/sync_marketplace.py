"""Point every marketplace entry at the plugin bundle attached to its repository's latest GitHub Release.

Usage:
    python scripts/sync_marketplace.py            # rewrite marketplace.json in place
    python scripts/sync_marketplace.py --check    # exit 1 if marketplace.json is out of date

Each plugin repository publishes `<plugin-name>-<version>.zip` plus `<zip>.sha256` on its own
release (see templates/agy-plugin-bundle.yml). Entries whose latest release carries no bundle
are left untouched and reported, never guessed.
"""

from __future__ import annotations

import argparse
import sys

from market_lib import (
    ROOT,
    apply_update,
    dump_manifest,
    fetch_latest_release,
    http_get_bytes,
    load_manifest,
    parse_sha256_file,
    pick_bundle,
    repo_slug,
    sha256_hex,
)


def sync_clis_catalog(manifest: dict) -> bool:
    """Keep clis.json entry versions synchronized with marketplace.json plugin versions."""
    clis_path = ROOT / "clis.json"
    if not clis_path.is_file():
        return False
    import json
    clis_data = json.loads(clis_path.read_text(encoding="utf-8"))
    ver_by_plugin = {p.get("name"): p.get("version") for p in manifest.get("plugins", [])}
    mkt_ver = (manifest.get("metadata") or {}).get("version")
    changed = False
    if mkt_ver and clis_data.get("version") != mkt_ver:
        clis_data["version"] = mkt_ver
        changed = True
    for entry in clis_data.get("clis", []):
        pname = entry.get("plugin")
        if pname in ver_by_plugin and entry.get("version") != ver_by_plugin[pname]:
            entry["version"] = ver_by_plugin[pname]
            changed = True
    if changed:
        dump_manifest(clis_data, clis_path)
    return changed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="report drift without writing; exit 1 if out of date")
    args = parser.parse_args(argv)

    data = load_manifest()
    changed_any = False
    problems = 0

    for plugin in data.get("plugins", []):
        name = plugin.get("name", "?")
        slug = repo_slug(plugin)
        release = fetch_latest_release(slug)
        if release is None:
            print(f"[SKIP] {name}: {slug} has no published release")
            continue
        bundle = pick_bundle(name, release)
        if bundle is None:
            print(f"[WARN] {name}: latest release {release.get('tag_name')} of {slug} has no {name}-<version>.zip bundle")
            problems += 1
            continue

        payload = http_get_bytes(bundle["url"])
        actual = sha256_hex(payload)
        if bundle["sha256_url"]:
            declared = parse_sha256_file(http_get_bytes(bundle["sha256_url"]).decode("utf-8", "replace"))
            if declared != actual:
                print(f"[FAIL] {name}: sidecar sha256 {declared[:12]} != downloaded {actual[:12]}")
                problems += 1
                continue

        before = (plugin.get("version"), dict(plugin.get("source") or {}))
        if apply_update(plugin, bundle["version"], bundle["url"], actual):
            changed_any = True
            print(f"[UPDATE] {name}: {before[0]} -> {bundle['version']} ({actual[:12]})")
        else:
            print(f"[OK] {name} {bundle['version']} is current")

    if args.check:
        if changed_any:
            print("marketplace.json is out of date; run scripts/sync_marketplace.py")
            return 1
        return 1 if problems else 0

    if changed_any:
        dump_manifest(data)
        print("marketplace.json updated")
    if sync_clis_catalog(data):
        print("clis.json updated")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
