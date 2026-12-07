import json
import re
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "marketplace.json"


class TestMarketplaceManifest(unittest.TestCase):
    def setUp(self) -> None:
        self.data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_top_level_fields(self) -> None:
        self.assertTrue(self.data.get("name"))
        self.assertIsInstance(self.data.get("owner"), dict)
        self.assertTrue(self.data["owner"].get("name"))
        self.assertIsInstance(self.data.get("plugins"), list)
        self.assertGreaterEqual(len(self.data["plugins"]), 4)

    def test_plugins_have_valid_sources(self) -> None:
        seen = set()
        for plugin in self.data["plugins"]:
            name = plugin.get("name", "")
            self.assertTrue(name, "plugin name must be non-empty")
            self.assertNotIn(name, seen, f"duplicate plugin name: {name}")
            seen.add(name)

            source = plugin.get("source")
            self.assertIsInstance(source, dict, f"{name}: source must be an object")
            url = source.get("url", "")
            sha256 = source.get("sha256", "")
            self.assertTrue(
                url.startswith("https://") and url.endswith(".zip"),
                f"{name}: source.url must be an https .zip URL",
            )
            self.assertRegex(
                sha256,
                r"^[0-9a-f]{64}$",
                f"{name}: source.sha256 must be a 64-char lowercase hex digest",
            )


if __name__ == "__main__":
    unittest.main()
