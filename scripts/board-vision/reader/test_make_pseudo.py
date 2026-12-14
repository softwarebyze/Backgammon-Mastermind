import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from make_pseudo import quality_reason


class MakePseudoTest(unittest.TestCase):
    def row(self, points, positive=0, negative=0, confidence=0.5,
            min_confidence=0.1, off_positive=0, off_negative=0):
        return {
            "points": points,
            "bar": {"positive": positive, "negative": negative},
            "borne_off": {"positive": off_positive, "negative": off_negative},
            "confidence": confidence,
            "min_confidence": min_confidence,
        }

    def test_rejects_non_conserved_teacher_output(self):
        row = self.row([0] * 24, confidence=0.8)
        self.assertEqual(quality_reason(row), "conservation")

    def test_rejects_low_confidence(self):
        points = [0] * 24
        points[0] = 15
        points[1] = -15
        row = self.row(points, confidence=0.2)
        self.assertEqual(quality_reason(row), "confidence")

    def test_rejects_borne_off_output(self):
        points = [0] * 24
        points[0] = 15
        points[1] = -15
        row = self.row(points, confidence=0.8, off_positive=1)
        self.assertEqual(quality_reason(row), "borne_off")

    def test_accepts_conserved_high_confidence_output(self):
        points = [0] * 24
        points[0] = 15
        points[1] = -15
        row = self.row(points, confidence=0.8, min_confidence=0.1)
        self.assertIsNone(quality_reason(row))


if __name__ == "__main__":
    unittest.main()
