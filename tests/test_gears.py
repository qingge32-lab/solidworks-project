import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/solidworks-project/scripts/check_gears.py"
HEADER = "driver_deg,driven_deg\n"


class GearTests(unittest.TestCase):
    def verify(self, data, code=0, mesh="external", tol="0.001", teeth="80"):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "角度.csv"
            path.write_text(data, encoding="utf-8-sig")
            proc = subprocess.run([sys.executable, str(SCRIPT), str(path), teeth, "20",
                                   "--mesh", mesh, "--tol-deg", tol, "--json"],
                                  capture_output=True, text=True)
            self.assertEqual(proc.returncode, code, proc.stderr)
            result = json.loads(proc.stdout)
            self.assertEqual(result["status"], ["pass", "fail", "invalid"][code])
            return result

    def test_wrap_and_return(self):
        data = (ROOT / "examples/angles.csv").read_text(encoding="utf8")
        self.assertEqual(self.verify(data)["max_error_deg"], 0)

    def test_internal_offset(self):
        self.verify(HEADER + "2,170\n12,-150", mesh="internal")

    def test_reversed(self):
        r = self.verify(HEADER + "0,0\n10,40\n20,80", 1)
        self.assertEqual((r["first_failure_row"], r["row"], r["max_error_deg"]), (3, 4, 160))

    def test_reciprocal(self):
        self.verify(HEADER + "0,0\n10,-2.5", 1)

    def test_tolerance(self):
        self.verify(HEADER + "0,0\n10,-39.5", tol="0.5")

    def test_invalid(self):
        for data in ["", "0,0", "0,0\n0,0", "0,0\n45,180", "0,0\n1,180",
                     "0,0\nnan,2", "0,0\n1", "0,0\n1,2,3", "0,0\na,b"]:
            with self.subTest(data=data):
                self.verify(HEADER + data, 2)
        self.verify("a,b\n0,0\n1,-4", 2)
        self.verify(HEADER + "0,0\n1,-4", 2, teeth="0")
        self.verify(HEADER + "0,0\n1,-4", 2, tol="nan")
