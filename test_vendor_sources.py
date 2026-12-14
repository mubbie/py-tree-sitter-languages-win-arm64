import subprocess
import tempfile
import unittest
from pathlib import Path

from vendor_sources import prepare_sources


class VendorSourcesTest(unittest.TestCase):
    def test_retry_and_reuse(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            origin = root / "grammar"
            vendor = root / "vendor"
            manifest = root / "repos.txt"
            subprocess.check_call(["git", "init", "--quiet", str(origin)])
            subprocess.check_call([
                "git", "-c", "user.name=Test", "-c", "user.email=test@example.com",
                "-c", "commit.gpgsign=false", "commit", "--quiet", "--allow-empty", "-m", "fixture",
            ], cwd=origin)
            sha = subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=origin, text=True
            ).strip()
            url = origin.as_uri()
            manifest.write_text(f"{url} {'0' * 40}\n")
            with self.assertRaises(subprocess.CalledProcessError):
                prepare_sources(manifest, vendor)
            self.assertEqual(list(vendor.iterdir()), [])

            manifest.write_text(f"{url} {sha}\n")
            prepare_sources(manifest, vendor)
            origin.rename(root / "offline")
            prepare_sources(manifest, vendor)
            manifest.write_text(f"{url} {'1' * 40}\n")
            with self.assertRaisesRegex(RuntimeError, "does not match"):
                prepare_sources(manifest, vendor)
