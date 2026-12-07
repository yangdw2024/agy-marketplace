"""Version-sync gate: one X.Y.Z per plugin across every place it is published.

For each plugin it compares
  1. marketplace.json `version`
  2. the latest GitHub Release tag of the plugin repository
  3. plugin.json on the repository's default branch
  4. the npm registry `latest` version (when the plugin ships an npm package)
  5. the PyPI version (when the plugin ships a PyPI package)
and exits 1 on any mismatch. Runtime version constants are checked inside each plugin repo's own CI.
"""

from __future__ import annotations

import sys
import urllib.parse

from market_lib import fetch_latest_release, http_get_json, load_manifest, load_packages, repo_slug


def _strip_v(tag: str | None) -> str | None:
    if not tag:
        return None
    return tag[1:] if tag.startswith("v") else tag


def _safe(fn, *args):
    try:
        return fn(*args)
    except Exception as exc:  # report, never crash the whole table
        return f"error:{type(exc).__name__}"


def _default_branch_plugin_version(slug: str, path: str) -> str | None:
    repo = http_get_json(f"https://api.github.com/repos/{slug}")
    branch = repo.get("default_branch", "main")
    manifest = http_get_json(f"https://raw.githubusercontent.com/{slug}/{branch}/{path}/plugin.json")
    return manifest.get("version")


def _npm_version(pkg: str) -> str | None:
    quoted = urllib.parse.quote(pkg, safe="@")
    return http_get_json(f"https://registry.npmjs.org/{quoted}/latest").get("version")


def _pypi_version(pkg: str) -> str | None:
    return http_get_json(f"https://pypi.org/pypi/{pkg}/json")["info"]["version"]


def main() -> int:
    data = load_manifest()
    packages = load_packages()
    mismatches = 0
    for plugin in data.get("plugins", []):
        name = plugin["name"]
        slug = repo_slug(plugin)
        meta = packages.get(name, {})
        release = _safe(fetch_latest_release, slug)
        release_tag = release.get("tag_name") if isinstance(release, dict) else release
        row = {
            "marketplace": plugin.get("version"),
            "release": _strip_v(release_tag),
        }
        if meta.get("path"):
            row["plugin.json"] = _safe(_default_branch_plugin_version, slug, meta["path"])
        if meta.get("npm"):
            row["npm"] = _safe(_npm_version, meta["npm"])
        if meta.get("pypi"):
            row["pypi"] = _safe(_pypi_version, meta["pypi"])
        values = {v for v in row.values() if v}
        ok = len(values) == 1
        mismatches += 0 if ok else 1
        cells = "  ".join(f"{k}={v}" for k, v in row.items())
        print(f"[{'OK' if ok else 'MISMATCH'}] {name}: {cells}")
    return 1 if mismatches else 0


if __name__ == "__main__":
    sys.exit(main())
