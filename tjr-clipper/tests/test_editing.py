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
        self.assertEqual(subtitles.money_kind(ws, 5, hypo=True), "hypo")

    def test_hypothetical_amount_gets_no_highlight(self):
        import tempfile
        from clipper import subtitles
        ws = [W(x, i * .5, i * .5 + .4) for i, x in enumerate("I could have made like $300,000".split())]
        cfg = {"text_color": "#FFFFFF", "highlight_color": "#FFD54A", "outline_color": "#000000", "font": "Montserrat",
               "size": 70, "outline": 6, "max_words": 4, "max_chars": 22}
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "s.ass"
            subtitles.build_ass(ws, path, cfg, lambda t: 1200, 4.0)
            line = [x for x in path.read_text().splitlines() if "300,000" in x][0]
        self.assertNotIn("\\c", line.split("300,000")[0].rsplit(" ", 1)[-1] + "300,000")
        ws = [W(x, i, i + .5) for i, x in enumerate("So I just lost $70,000.".split())]
        self.assertEqual(subtitles.money_kind(ws, 4), "loss")


class WholeSentences(unittest.TestCase):
    """Titles, teasers and caption quotes never use half of one of his sentences."""
    cfg = json.loads((Path(__file__).resolve().parent.parent / "config.json").read_text())

    def words(self, text, t0=0.0, step=0.4):
        return [W(w, t0 + k * step, t0 + k * step + 0.3) for k, w in enumerate(text.split())]

    def test_tail_after_a_trail_off_is_not_whole(self):
        from clipper import highlights, story
        ws = self.words("If this goes all the way down here, that... I could have made like $300,000 from the shorts.")
        sents = highlights.sentences(ws)
        tail = next(k for k, s in enumerate(sents) if s["text"].startswith("I could"))
        self.assertFalse(story.is_whole(sents, tail, sents[tail]))
        ok = highlights.sentences(self.words("Almost every trade got stopped out. Jeez bro I hate this."))
        self.assertTrue(story.is_whole(ok, 1, ok[1]))

    def test_no_teaser_from_half_a_sentence_or_a_hypothetical(self):
        from clipper import highlights, story
        text = ("We would have gotten stopped out here. You would have gotten stopped out there. "
                "Almost every single position today got stopped. If this goes all the way down here, that... "
                "I could have made like $300,000 from the shorts.")
        sents = highlights.sentences(self.words(text))
        t = story.cold_open(sents, 0, len(sents) - 1, 0.0, {"story": {"teaser_min_hook": 0, "teaser_margin": 0}})
        self.assertTrue(t is None or "300,000" not in t["text"], t)

    def test_caption_opens_with_the_title_and_quotes_whole_sentences(self):
        from clipper import captions
        clip = {"topic": "trading talk", "headline": "Almost Every Trade Got Stopped Out… Except His",
                "text": "But almost every trade that you could have taken today, besides the one that we took, would "
                        "have gotten stopped out. If this goes all the way down here, that... I could have made like "
                        "$300,000 from the shorts."}
        cap = captions.build(clip, 0, self.cfg, source_title="Trading live")["caption"]
        self.assertTrue(cap.startswith("Almost Every Trade Got Stopped Out… Except His\n"))
        self.assertNotIn("“I could have made", cap)
        self.assertNotIn("...”", cap)

    def test_vault_caption_leads_with_a_written_title(self):
        clip = {"id": "x", "category": "funny", "headline": "TJR Begs the Nasdaq to Drop… Live",
                "text": "There's no way that you're going to do this to me, Nasdaq. Dump this shit, please.",
                "source_title": "Trading", "source_date": "2026-12-04"}
        m = metadata.build(clip, self.cfg, [])
        self.assertEqual(m["ig_caption"].split("\n", 1)[0], "TJR Begs the Nasdaq to Drop… Live")
        self.assertTrue(m["yt_title"].startswith("TJR Begs the Nasdaq to Drop"))

    def test_exact_plan_row_cuts_at_the_planned_word(self):
        import tempfile
        from clipper import cli
        ws = self.words("Do people even know what a rug pull is? They don't even know what it means", 0, 0.4)
        ws += self.words("Okay, let's see what happens.", ws[-1]["e"] + 0.8, 0.4)
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump([{"start": 0, "end": ws[-6]["e"], "exact": True}], f)
        c = cli.plan_candidates(f.name, {"words": ws}, self.cfg)[0]
        self.assertTrue(c["text"].endswith("what it means"), c["text"])
        self.assertAlmostEqual(c["e"], ws[-6]["e"])
