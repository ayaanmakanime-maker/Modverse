"""Editing details found while checking real renders."""
import json
import unittest
from pathlib import Path

from clipper import director, hooks
from clipper.subtitles import wrap_headline
from clipper.transcribe import normalize_words
from clipper.vault import metadata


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


class Captions(unittest.TestCase):
    cfg = json.loads((Path(__file__).resolve().parent.parent / "config.json").read_text())
    clip = {"id": "abc", "category": "funny", "headline": "“There's no way that we don't make new lows”",
            "hooks": [{"text": "“There's no way that we don't make new lows”", "source": "quote"}],
            "text": "Bro, Bitcoin's at $64,000. We're gonna make new lows on Bitcoin, bro. There's no way that we "
                    "don't make new lows.", "source_title": "Trading", "source_date": "2026-11-17"}

    def test_opener_is_not_the_headline_again(self):
        m = metadata.build({**self.clip, "opener": "“We're gonna make new lows on Bitcoin, bro.”"}, self.cfg, [])
        first, rest = m["ig_caption"].split("\n", 1)
        self.assertEqual(first, "“We're gonna make new lows on Bitcoin, bro.”")
        m = metadata.build(self.clip, self.cfg, [])  # only quote available is the headline itself
        self.assertEqual(m["ig_caption"].lower().count("there's no way that we don't make new lows"), 1)

    def test_rejected_clips_do_not_block_wording(self):
        old = metadata.build({**self.clip, "id": "old", "opener": "“We're gonna make new lows on Bitcoin, bro.”"},
                             self.cfg, [])
        prev = {"id": "old", "status": "rejected", "yt_title": old["yt_title"], "ig_caption": old["ig_caption"]}
        m = metadata.build({**self.clip, "opener": "“We're gonna make new lows on Bitcoin, bro.”"}, self.cfg, [prev])
        self.assertTrue(m["ig_caption"].startswith("“We're gonna make new lows"))
        self.assertEqual(m["yt_title"], old["yt_title"])


if __name__ == "__main__":
    unittest.main()


class Gambling(unittest.TestCase):
    def words(self, text, t0=0.0):
        return [{"w": w, "s": t0 + k * 0.4, "e": t0 + k * 0.4 + 0.3} for k, w in enumerate(text.split())]

    def test_slot_win_in_a_trading_stream_is_caught_by_context(self):
        from clipper import daily
        before = self.words("so we spin into the bonus and make zero dollars spin that again bro", 0)
        moment = self.words("Thank you God we are up $40,000 that saved the day", 60)
        self.assertTrue(daily.gambling_nearby(before + moment, 60, 65))

    def test_trading_moment_with_one_stray_word_is_kept(self):
        from clipper import daily
        ws = self.words("my bonus target today is the London high, we are long Nasdaq and it's working", 0)
        self.assertFalse(daily.gambling_nearby(ws, 2, 6))

    def test_ethnic_sexual_slang_is_excluded(self):
        from clipper import safety
        self.assertTrue(safety.screen("he wanted to clap some Chinese cheeks bro", 20).get("exclude"))


class HypotheticalMoney(unittest.TestCase):
    def test_could_have_is_not_money_he_made(self):
        from clipper import categories
        f = categories.money_facts("I could have made like $300,000 from the shorts.")[0]
        self.assertFalse(f["realised"]); self.assertFalse(f["first_person"]); self.assertTrue(f["hypothetical"])
        f = categories.money_facts("If take profit gets hit then I'll be up like $70,000 on the day")[0]
        self.assertFalse(f["first_person"])
        f = categories.money_facts("So I just lost $70,000 on that trade.")[0]
        self.assertTrue(f["realised"]); self.assertTrue(f["first_person"])

    def test_no_green_for_a_hypothetical_gain(self):
        from clipper import subtitles
        ws = [W(x, i, i + .5) for i, x in enumerate("I could have made like $300,000 from the shorts".split())]
        self.assertIsNone(subtitles.money_kind(ws, 5))
        ws = [W(x, i, i + .5) for i, x in enumerate("So I just lost $70,000.".split())]
        self.assertEqual(subtitles.money_kind(ws, 4), "loss")
