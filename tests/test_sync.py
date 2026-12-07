import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from market_lib import (  # noqa: E402
    apply_update,
    bundle_asset_name,
    load_manifest,
    load_packages,
    parse_sha256_file,
    pick_bundle,
    repo_slug,
)

SHA = "a" * 64


def _release(tag="v1.2.3", names=("agy-demo-1.2.3.zip", "agy-demo-1.2.3.zip.sha256"), **extra):
    rel = {
        "tag_name": tag,
        "draft": False,
        "prerelease": False,
        "assets": [{"name": n, "browser_download_url": f"https://example.invalid/{n}"} for n in names],
    }
    rel.update(extra)
    return rel


class TestPickBundle(unittest.TestCase):
    def test_picks_zip_and_sidecar(self):
        b = pick_bundle("agy-demo", _release())
        self.assertEqual(b["version"], "1.2.3")
        self.assertTrue(b["url"].endswith("agy-demo-1.2.3.zip"))
        self.assertTrue(b["sha256_url"].endswith(".sha256"))

    def test_missing_bundle_returns_none(self):
        self.assertIsNone(pick_bundle("agy-demo", _release(names=("other.zip",))))

    def test_version_must_match_tag(self):
        self.assertIsNone(pick_bundle("agy-demo", _release(names=("agy-demo-1.2.2.zip",))))

    def test_skips_prerelease_draft_and_non_semver(self):
        self.assertIsNone(pick_bundle("agy-demo", _release(prerelease=True)))
        self.assertIsNone(pick_bundle("agy-demo", _release(draft=True)))
        self.assertIsNone(pick_bundle("agy-demo", _release(tag="nightly")))

    def test_sidecar_optional(self):
        b = pick_bundle("agy-demo", _release(names=("agy-demo-1.2.3.zip",)))
        self.assertIsNone(b["sha256_url"])


class TestHelpers(unittest.TestCase):
    def test_parse_sha256_file(self):
        self.assertEqual(parse_sha256_file(f"{SHA.upper()}  x.zip\n"), SHA)
        with self.assertRaises(ValueError):
            parse_sha256_file("not-a-hash")

    def test_apply_update_reports_change(self):
        entry = {"name": "agy-demo", "version": "1.0.0", "source": {"url": "u", "sha256": SHA}}
        self.assertFalse(apply_update(entry, "1.0.0", "u", SHA))
        self.assertTrue(apply_update(entry, "1.0.1", "u2", "b" * 64))
        self.assertEqual(entry["source"], {"url": "u2", "sha256": "b" * 64})

    def test_repo_slug(self):
        self.assertEqual(repo_slug({"repository": "https://github.com/o/r"}), "o/r")
        self.assertEqual(repo_slug({"repository": "https://github.com/o/r.git"}), "o/r")
        with self.assertRaises(ValueError):
            repo_slug({"name": "x", "repository": "https://gitlab.com/o/r"})

    def test_bundle_asset_name(self):
        self.assertEqual(bundle_asset_name("agy-demo", "0.1.0"), "agy-demo-0.1.0.zip")


class TestCatalogConsistency(unittest.TestCase):
    def test_every_plugin_has_package_metadata(self):
        data = load_manifest()
        packages = load_packages()
        for plugin in data["plugins"]:
            self.assertIn(plugin["name"], packages, f"{plugin['name']} missing from scripts/packages.json")
            self.assertTrue(packages[plugin["name"]].get("path"))
            repo_slug(plugin)  # raises on malformed repository URLs


if __name__ == "__main__":
    unittest.main()
