"""Editing details found while checking real renders."""
import unittest

from clipper import director, hooks
from clipper.subtitles import wrap_headline
from clipper.transcribe import normalize_words


def W(w, s, e, p=1.0):
    return {"w": w, "s": s, "e": e, "p": p}


class Numbers(unittest.TestCase):
    def test_split_thousands_rejoined(self):
        out = normalize_words([W("at", 0, .3), W("$64", .3, .6, .88), W(",000.", .6, .9, .97)])
        self.assertEqual([w["w"] for w in out], ["at", "$64,000."])
        self.assertEqual((out[1]["s"], out[1]["e"], out[1]["p"]), (.3, .9, .88))

    def test_trailing_comma_form(self):
        out = normalize_words([W("$10,", 0, .2), W("000", .2, .4)])
        self.assertEqual([w["w"] for w in out], ["$10,000"])

    def test_separate_numbers_kept_apart(self):
        out = normalize_words([W("2.", 0, .2), W("5", 1.0, 1.2), W("it", 1.3, 1.4), W(",000", 1.4, 1.5)])
        self.assertEqual([w["w"] for w in out], ["2.", "5", "it", ",000"])


class Headlines(unittest.TestCase):
    def test_balanced_lines(self):
        self.assertEqual(wrap_headline("TJR's reaction says it all"), "TJR's reaction\\Nsays it all")
        for h in ["Why TJR says it's not about the $30K", "“It got banned for literally zero reason whatsoever”"]:
            lines = wrap_headline(h).split("\\N")
            self.assertTrue(all(len(x) <= 24 for x in lines))
            self.assertGreater(min(len(x) for x in lines), 3, lines)  # no lone word

    def test_generic_line_is_only_a_fallback(self):
        text = "There's no way that we don't make new lows. No way bro."
        gen = hooks.score({"text": "TJR's reaction says it all", "source": "frame", "accuracy": .75,
                           "generic": True}, text)
        quote = hooks.score({"text": "“There's no way that we don't make new lows”", "source": "quote",
                             "accuracy": .95}, text)
        self.assertGreater(quote["score"], gen["score"])


class Reactions(unittest.TestCase):
    def test_two_word_reaction_triggers_push_in(self):
        words = [W(x, 2 + i, 2.5 + i) for i, x in enumerate("bro there's no way that happened".split())]
        self.assertEqual(director.reactions(words, director.style("funny", {})), [4])

    def test_education_has_no_push_ins(self):
        words = [W("no", 3, 3.2), W("way!", 3.2, 3.5)]
        self.assertEqual(director.reactions(words, director.style("education", {})), [])


if __name__ == "__main__":
    unittest.main()
