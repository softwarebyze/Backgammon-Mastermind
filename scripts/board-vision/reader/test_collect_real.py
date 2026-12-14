import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from collect_real import build_rows


class CollectRealTest(unittest.TestCase):
    def test_samples_and_excludes_existing_timestamps(self):
        rows = [
            {"source_id": "A", "duration_s": 1800, "timestamp_s": 300},
            {"source_id": "A", "duration_s": 1800, "timestamp_s": 900},
            {"source_id": "B", "duration_s": 1200, "timestamp_s": 300},
        ]
        result = build_rows(rows, "/tmp/distill", interval=600, start=300)
        self.assertEqual(
            [(r["source_id"], r["timestamp_in_video_s"]) for r in result],
            [("A", 1500), ("B", 900)],
        )

    def test_source_filter_and_include_existing(self):
        rows = [
            {"source_id": "A", "duration_s": 1200, "timestamp_s": 300},
            {"source_id": "B", "duration_s": 1200, "timestamp_s": 300},
        ]
        result = build_rows(rows, "/tmp/distill", interval=600, start=300,
                            sources=["B"], exclude_existing=False)
        self.assertEqual(
            [(r["source_id"], r["timestamp_in_video_s"]) for r in result],
            [("B", 300), ("B", 900)],
        )


if __name__ == "__main__":
    unittest.main()
