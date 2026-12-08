import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import agy_market  # noqa: E402
from sync_marketplace import sync_clis_catalog  # noqa: E402


class TestCliHubAndMetaSkill(unittest.TestCase):
    def test_clis_json_matches_marketplace_plugins(self) -> None:
        mkt = json.loads((ROOT / "marketplace.json").read_text(encoding="utf-8"))
        clis = json.loads((ROOT / "clis.json").read_text(encoding="utf-8"))
        self.assertEqual(clis["schema_version"], "1.0")
        self.assertEqual(clis["version"], mkt["metadata"]["version"])

        plugins_by_name = {p["name"]: p for p in mkt["plugins"]}
        clis_by_plugin = {c["plugin"]: c for c in clis["clis"]}
        self.assertEqual(set(plugins_by_name.keys()), set(clis_by_plugin.keys()))

        for pname, p in plugins_by_name.items():
            c = clis_by_plugin[pname]
            self.assertEqual(c["version"], p["version"])
            self.assertIn("cli", p)
            self.assertEqual(p["cli"]["entry"], c["name"])
            self.assertTrue(p["cli"]["json"])

    def test_agy_market_search_info_doctor_and_dry_run_install(self) -> None:
        all_res = agy_market.cmd_search("")
        self.assertTrue(all_res["ok"])
        self.assertEqual(all_res["data"]["plugins_count"], 4)
        self.assertEqual(all_res["data"]["clis_count"], 4)

        gp_res = agy_market.cmd_search("quantchem", kind="cli")
        self.assertEqual(gp_res["data"]["clis_count"], 1)
        self.assertEqual(gp_res["data"]["clis"][0]["name"], "gp-cli")

        code, info_res = agy_market.cmd_info("omni-desktop")
        self.assertEqual(code, 0)
        self.assertEqual(info_res["data"]["plugin"]["name"], "agy-omni-desktop")
        self.assertEqual(info_res["data"]["cli"]["name"], "omni-desktop")

        code_miss, miss_res = agy_market.cmd_info("nonexistent-tool")
        self.assertEqual(code_miss, 1)
        self.assertFalse(miss_res["ok"])
        self.assertEqual(miss_res["error"]["code"], "not_found")

        doc = agy_market.cmd_doctor()
        self.assertTrue(doc["ok"])
        self.assertEqual(len(doc["data"]["clis"]), 4)
        self.assertIn("python", doc["data"]["tooling"])

        code_inst, inst_dry = agy_market.cmd_install("agy-omni-desktop", mode="all", dry_run=True)
        self.assertEqual(code_inst, 0)
        self.assertTrue(inst_dry["data"]["dry_run"])
        self.assertEqual(len(inst_dry["data"]["commands"]), 2)

    def test_agy_market_cli_subprocess_and_meta_skill(self) -> None:
        skill_md = (ROOT / "skills" / "agy-market" / "SKILL.md").read_text(encoding="utf-8")
        self.assertRegex(skill_md, r"(?m)^name:\s*agy-market\s*$")
        self.assertRegex(skill_md, r"(?m)^version:\s*1\.2\.0\s*$")

        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "agy_market.py"), "search", "browser", "--json"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        parsed = json.loads(proc.stdout)
        self.assertTrue(parsed["ok"])
        self.assertEqual(parsed["data"]["plugins"][0]["name"], "agy-local-browser")
        self.assertFalse(sync_clis_catalog(json.loads((ROOT / "marketplace.json").read_text(encoding="utf-8"))))


if __name__ == "__main__":
    unittest.main()
