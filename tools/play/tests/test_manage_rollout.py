import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from manage_rollout import RolloutError, update_track_release


class UpdateTrackReleaseTests(unittest.TestCase):
    def setUp(self):
        self.track = {
            "track": "production",
            "releases": [
                {
                    "name": "Odin 1.0.2",
                    "versionCodes": ["3"],
                    "status": "inProgress",
                    "userFraction": 0.05,
                    "releaseNotes": [{"language": "en-US", "text": "Updates"}],
                },
                {
                    "name": "Odin 1.0.1",
                    "versionCodes": ["2"],
                    "status": "completed",
                },
            ],
        }

    def test_advance_changes_only_selected_release(self):
        updated = update_track_release(self.track, 3, "advance", 25)
        self.assertEqual(updated["releases"][0]["status"], "inProgress")
        self.assertEqual(updated["releases"][0]["userFraction"], 0.25)
        self.assertEqual(
            updated["releases"][0]["releaseNotes"],
            self.track["releases"][0]["releaseNotes"],
        )
        self.assertEqual(updated["releases"][1], self.track["releases"][1])
        self.assertEqual(self.track["releases"][0]["userFraction"], 0.05)

    def test_rollout_cannot_move_backwards(self):
        with self.assertRaises(RolloutError):
            update_track_release(self.track, 3, "advance", 4)

    def test_halt_keeps_fraction_for_safe_resume(self):
        updated = update_track_release(self.track, "3", "halt")
        self.assertEqual(updated["releases"][0]["status"], "halted")
        self.assertEqual(updated["releases"][0]["userFraction"], 0.05)

    def test_resume_requires_halted_release(self):
        halted = copy.deepcopy(self.track)
        halted["releases"][0]["status"] = "halted"
        updated = update_track_release(halted, 3, "resume", 50)
        self.assertEqual(updated["releases"][0]["status"], "inProgress")
        self.assertEqual(updated["releases"][0]["userFraction"], 0.5)

    def test_resume_cannot_reduce_fraction(self):
        halted = copy.deepcopy(self.track)
        halted["releases"][0]["status"] = "halted"
        with self.assertRaises(RolloutError):
            update_track_release(halted, 3, "resume", 4)

    def test_complete_requires_in_progress_release(self):
        updated = update_track_release(self.track, 3, "complete")
        self.assertEqual(updated["releases"][0]["status"], "completed")
        self.assertNotIn("userFraction", updated["releases"][0])

    def test_halted_release_cannot_be_completed_directly(self):
        halted = copy.deepcopy(self.track)
        halted["releases"][0]["status"] = "halted"
        with self.assertRaises(RolloutError):
            update_track_release(halted, 3, "complete")

    def test_unknown_version_is_rejected(self):
        with self.assertRaises(RolloutError):
            update_track_release(self.track, 999, "complete")

    def test_ambiguous_version_is_rejected(self):
        ambiguous = copy.deepcopy(self.track)
        ambiguous["releases"][1]["versionCodes"] = ["3"]
        with self.assertRaises(RolloutError):
            update_track_release(ambiguous, 3, "complete")

    def test_non_production_track_is_rejected(self):
        staging = copy.deepcopy(self.track)
        staging["track"] = "internal"
        with self.assertRaises(RolloutError):
            update_track_release(staging, 3, "halt")

    def test_invalid_percentage_is_rejected(self):
        with self.assertRaises(RolloutError):
            update_track_release(self.track, 3, "advance", 100)


if __name__ == "__main__":
    unittest.main()
