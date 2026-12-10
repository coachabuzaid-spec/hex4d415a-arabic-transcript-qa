import unittest
from arabic_transcript_qa import assess_segments
class Tests(unittest.TestCase):
    def test_custom(self):
        r=assess_segments([{"expected":"alpha beta alpha","recognized":"alpha beta"}],["alpha"])
        self.assertEqual(r["segments"][0]["custom_term_changes"][0]["expected_count"],2)
        self.assertEqual(r["flagged_segments"],[0]);self.assertFalse(r["approved"])
    def test_phrase(self):
        r=assess_segments([{"expected":"red blue","recognized":"blue red"}],["red blue"])
        self.assertEqual(r["segments"][0]["custom_term_changes"][0]["recognized_count"],0)
    def test_exact(self):self.assertEqual(assess_segments([{"expected":"same","recognized":"same"}])["flagged_segments"],[])
    def test_invalid(self):
        for v in ([],[{}],[{"expected":"","recognized":"a"}]):
            with self.assertRaises(ValueError):assess_segments(v)