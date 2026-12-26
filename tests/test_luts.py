import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import generate_cinema_luts  # noqa: E402
import validate_cube_lut  # noqa: E402


class TestCubeLuts(unittest.TestCase):
    def test_twelve_luts_exist_and_validate(self):
        luts_dir = ROOT / "luts"
        cube_files = sorted(luts_dir.glob("*.cube"))
        self.assertEqual(len(cube_files), 12, f"Expected 12 .cube files, found {len(cube_files)}")
        for fp in cube_files:
            ok, msg = validate_cube_lut.validate_cube(fp)
            self.assertTrue(ok, f"{fp.name} failed validation: {msg}")

    def test_invalid_cube_rejected(self):
        bad = ROOT / "tests" / "_tmp_bad.cube"
        try:
            bad.write_text('TITLE "Broken"\nLUT_3D_SIZE 4\n0.0 0.0 0.0\n', encoding="utf-8")
            ok, _ = validate_cube_lut.validate_cube(bad)
            self.assertFalse(ok)
        finally:
            if bad.exists():
                bad.unlink()

    def test_lut_specs_count(self):
        self.assertEqual(len(generate_cinema_luts.LUT_SPECS), 12)


if __name__ == "__main__":
    unittest.main()
