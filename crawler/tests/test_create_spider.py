import os
import sys
import subprocess
import unittest
from pathlib import Path


class TestCreateSpider(unittest.TestCase):
    def setUp(self):
        self.project_root = Path(os.getcwd())
        self.spiders_dir = self.project_root / "crawler" / "spiders"
        self.target = self.spiders_dir / "city_xx_spider.py"
        if self.target.exists():
            self.target.unlink()

    def tearDown(self):
        if self.target.exists():
            self.target.unlink()

    def run_cmd(self, args):
        return subprocess.run(
            [sys.executable, "crawler/scripts/create_spider.py"] + args,
            capture_output=True,
            text=True,
        )

    def test_normal_generation(self):
        r = self.run_cmd(["--site_id", "city_xx", "--domain", "xx.gov.cn"])
        self.assertEqual(r.returncode, 0)
        self.assertIn("Spider created:", r.stdout)
        self.assertTrue(self.target.exists())
        content = self.target.read_text(encoding="utf-8")
        self.assertIn("class CityXxSpider(BaseSpider):", content)
        self.assertIn('name = "city_xx"', content)
        self.assertIn('site_id: city_xx', content)
        self.assertIn('domain: xx.gov.cn', content)

    def test_file_exists_not_overwritten(self):
        self.spiders_dir.mkdir(parents=True, exist_ok=True)
        self.target.write_text("# existing", encoding="utf-8")
        r = self.run_cmd(["--site_id", "city_xx", "--domain", "xx.gov.cn"])
        self.assertEqual(r.returncode, 0)
        self.assertIn("already exists", r.stdout)
        self.assertEqual(self.target.read_text(encoding="utf-8"), "# existing")

    def test_missing_params_print_error(self):
        r1 = self.run_cmd(["--domain", "xx.gov.cn"])
        self.assertNotEqual(r1.returncode, 0)
        self.assertTrue("usage:" in r1.stderr.lower() or "error:" in r1.stdout.lower())
        r2 = self.run_cmd(["--site_id", "CityXx", "--domain", "xx.gov.cn"])
        self.assertNotEqual(r2.returncode, 0)
        self.assertIn("snake_case", r2.stdout)


if __name__ == "__main__":
    unittest.main()

