import unittest
from arabic_transcript_qa import tokens, assess, selftest

class TranscriptTests(unittest.TestCase):
    def test_source(self): self.assertEqual(selftest()["checks"],5)
    def test_identical(self):
        r=assess("one two","one two")
        self.assertEqual(r["word_error_rate"],0)
        self.assertFalse(r["approved"])
    def test_substitution(self): self.assertEqual(assess("one two","one three")["word_error_rate"],.5)
    def test_insertions(self): self.assertEqual(assess("one","one two three")["word_error_rate"],2)
    def test_deletion(self): self.assertEqual(assess("one two three","one three")["word_error_rate"],.3333)
    def test_numbers(self): self.assertTrue(assess("take 10","take 20")["critical_differences"])
    def test_negation(self): self.assertTrue(assess("\u0644\u0627 \u062a\u0630\u0647\u0628","\u062a\u0630\u0647\u0628")["critical_differences"])
    def test_diacritics(self): self.assertEqual(tokens("\u0643\u064e\u062a\u064e\u0628\u064e"),tokens("\u0643\u062a\u0628"))
    def test_letters(self): self.assertNotEqual(tokens("\u0647\u0644"),tokens("\u062e\u0644"))
    def test_empty(self):
        for a,b in [("","x"),("x",""),("!!!","x"),(None,"x")]:
            with self.subTest(a=a,b=b), self.assertRaises(ValueError): assess(a,b)
    def test_input_limits(self):
        for a in ("x"*50001,"x "*1001):
            with self.assertRaises(ValueError): assess(a,"x")
    def test_never_approves(self):
        for a,b in [("one","one"),("one","two"),("1","2")]:
            self.assertFalse(assess(a,b)["approved"])
if __name__=="__main__": unittest.main()