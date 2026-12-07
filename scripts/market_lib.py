"""Shared helpers for syncing and verifying the yangdw2024 Antigravity plugin marketplace.

Standard library only, so it runs unchanged on GitHub Actions runners and on Windows.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "marketplace.json"
PACKAGES_PATH = Path(__file__).resolve().parent / "packages.json"

SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")
USER_AGENT = "yangdw2024-agy-marketplace-sync"


def load_manifest(path: Path = MANIFEST_PATH) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def dump_manifest(data: dict[str, Any], path: Path = MANIFEST_PATH) -> None:
    text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    path.write_text(text, encoding="utf-8", newline="\n")


def load_packages(path: Path = PACKAGES_PATH) -> dict[str, dict[str, str]]:
    return json.loads(path.read_text(encoding="utf-8"))


def repo_slug(plugin: dict[str, Any]) -> str:
    """Return 'owner/repo' from the plugin's repository URL."""
    url = str(plugin.get("repository") or plugin.get("homepage") or "")
    m = re.match(r"^https://github\.com/([^/]+/[^/#?]+)", url)
    if not m:
        raise ValueError(f"{plugin.get('name')}: repository must be a https://github.com/<owner>/<repo> URL")
    return m.group(1).removesuffix(".git")


def bundle_asset_name(plugin_name: str, version: str) -> str:
    return f"{plugin_name}-{version}.zip"


def _request(url: str, accept: str = "application/vnd.github+json") -> urllib.request.Request:
    headers = {"User-Agent": USER_AGENT, "Accept": accept}
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if token and url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {token}"
    return urllib.request.Request(url, headers=headers)


def http_get_json(url: str, timeout: float = 30.0) -> Any:
    with urllib.request.urlopen(_request(url), timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def http_get_bytes(url: str, timeout: float = 60.0) -> bytes:
    with urllib.request.urlopen(_request(url, accept="application/octet-stream"), timeout=timeout) as resp:
        return resp.read()


def sha256_hex(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def pick_bundle(plugin_name: str, release: dict[str, Any]) -> dict[str, Any] | None:
    """Select the plugin bundle zip (and its .sha256 sidecar) from a GitHub release payload.

    Returns a dict with version, url, sha256_url (may be None) or None when the release has no bundle.
    """
    tag = str(release.get("tag_name") or "")
    version = tag[1:] if tag.startswith("v") else tag
    if not SEMVER_RE.match(version):
        return None
    if release.get("draft") or release.get("prerelease"):
        return None
    wanted = bundle_asset_name(plugin_name, version)
    assets = {a.get("name"): a for a in release.get("assets", []) if isinstance(a, dict)}
    zip_asset = assets.get(wanted)
    if not zip_asset:
        return None
    sha_asset = assets.get(wanted + ".sha256")
    return {
        "version": version,
        "url": zip_asset.get("browser_download_url"),
        "sha256_url": sha_asset.get("browser_download_url") if sha_asset else None,
    }


def parse_sha256_file(text: str) -> str:
    token = (text.strip().split() or [""])[0].lower()
    if not re.fullmatch(r"[0-9a-f]{64}", token):
        raise ValueError(f"invalid sha256 sidecar content: {text[:80]!r}")
    return token


def apply_update(plugin: dict[str, Any], version: str, url: str, sha256: str) -> bool:
    """Update one marketplace entry in place. Returns True when anything changed."""
    new_source = {"url": url, "sha256": sha256}
    changed = plugin.get("version") != version or plugin.get("source") != new_source
    plugin["version"] = version
    plugin["source"] = new_source
    return changed


def fetch_latest_release(slug: str) -> dict[str, Any] | None:
    """Return the newest non-draft, non-prerelease semver (vX.Y.Z) release, ignoring archival tags like zenodo-*."""
    try:
        releases = http_get_json(f"https://api.github.com/repos/{slug}/releases?per_page=20")
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        raise
    if not isinstance(releases, list):
        return None
    for rel in releases:
        if not isinstance(rel, dict) or rel.get("draft") or rel.get("prerelease"):
            continue
        tag = str(rel.get("tag_name") or "")
        ver = tag[1:] if tag.startswith("v") else tag
        if SEMVER_RE.match(ver):
            return rel
    return None
