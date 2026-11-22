import unittest
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import refresh

class TestRefreshValidator(unittest.TestCase):

    def test_validate_all(self):
        errors_pack, warnings_pack = refresh.validate_all("app/odin-handbook-pack/handbook")
        errors_assets, warnings_assets = refresh.validate_all("app/src/main/assets/handbook")

        self.assertEqual(len(errors_pack), 0, f"Pack validation errors: {errors_pack}")
        self.assertEqual(len(errors_assets), 0, f"Assets validation errors: {errors_assets}")

if __name__ == "__main__":
    unittest.main()
