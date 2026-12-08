import json
import unittest
from datetime import date
from pathlib import Path

from clipper import campaigns, thecut


def camp():
    return campaigns.get("the_cut_finale")


def good_caption():
    c = {"caption_line": "Six hours, $400 and one swing to build."}
    return thecut.build_caption(c, camp())


class CaptionRules(unittest.TestCase):
    def test_built_caption_passes(self):
        self.assertEqual(thecut.check_caption(good_caption(), camp()), [])

    def test_home_depot_without_the_fails(self):
        bad = good_caption().replace("The Home Depot", "Home Depot")
        self.assertIn("says 'Home Depot' without 'The'", thecut.check_caption(bad, camp()))

    def test_competitor_and_spoiler_fail(self):
        errs = thecut.check_caption(good_caption() + " Better than Lowe's. Who wins?", camp())
        self.assertTrue(any("competitor" in e for e in errs))
        self.assertTrue(any("spoiler" in e for e in errs))

    def test_missing_tags_fail(self):
        errs = thecut.check_caption("just a swing", camp())
        self.assertTrue(any("#measuretwice" in e for e in errs))
        self.assertTrue(any("@measuretwicechannel" in e for e in errs))
        self.assertTrue(any("Finale Part 1" in e for e in errs))

    def test_near_identical_captions_flagged(self):
        a = good_caption()
        self.assertTrue(any("similar" in e for e in thecut.check_caption(a, camp(), [a])))


class Scoring(unittest.TestCase):
    def test_rubric_weights_sum_to_100(self):
        self.assertEqual(sum(thecut.RUBRIC.values()), 100)
        self.assertEqual(thecut.score({"marks": {k: 10 for k in thecut.RUBRIC}}), 100)

    def test_pick_skips_low_overlapping_and_noncompliant(self):
        mk = lambda i, s, seg, g="PASS": {"id": i, "score": s, "segments": seg, "compliance_gate": g}
        cands = [mk("a", 90, [[0, 30]]), mk("b", 88, [[10, 40]]), mk("c", 86, [[100, 130]], "FAIL"),
                 mk("d", 84, [[200, 230]]), mk("e", 70, [[300, 330]])]
        self.assertEqual([c["id"] for c in thecut.pick(cands)], ["a", "d"])  # fewer rather than filler

    def test_spoiler_zone(self):
        self.assertTrue(thecut.in_spoiler_zone([[2570, 2600]], [2580, 2776]))
        self.assertFalse(thecut.in_spoiler_zone([[100, 140]], [2580, 2776]))


class Words(unittest.TestCase):
    def test_low_confidence_words_dropped_and_retimed(self):
        words = [{"w": "build", "s": 10.0, "e": 10.4, "p": 0.9}, {"w": "mumble", "s": 10.5, "e": 10.8, "p": 0.1},
                 {"w": "swing", "s": 20.2, "e": 20.6, "p": 0.8}]
        out = thecut.clip_words(words, [[9.5, 11.0], [20.0, 21.0]])
        self.assertEqual([w["w"] for w in out], ["build", "swing"])
        self.assertAlmostEqual(out[1]["s"], 1.5 + 0.2, places=3)


    def test_confirmed_low_confidence_word_kept(self):
        words = [{"w": "four", "s": 34.2, "e": 34.5, "p": 0.19}, {"w": "hundred", "s": 34.6, "e": 35.0, "p": 0.9}]
        self.assertEqual([w["w"] for w in thecut.clip_words(words, [[34.0, 35.2]])], ["hundred"])
        self.assertEqual([w["w"] for w in thecut.clip_words(words, [[34.0, 35.2]], keep=[34.2])], ["four", "hundred"])

    def test_wheel_names_capitalised_only(self):
        ws = [{"w": "choose"}, {"w": "glad"}, {"w": "rad"}, {"w": "bad"}, {"w": "luck"}]
        self.assertEqual([w["w"] for w in thecut._rad_case(ws)], ["choose", "Glad", "Rad", "bad", "luck"])


class Queue(unittest.TestCase):
    def test_alternates_and_handles_dst(self):
        o = [{"id": f"o{i}", "kind": "original"} for i in range(3)]
        p = [{"id": f"p{i}", "kind": "provided"} for i in range(2)]
        q = thecut.build_queue(o, p, date(2027, 3, 13), per_day=3)
        self.assertEqual([r["kind"] for r in q["rows"]], ["original", "provided", "original", "provided", "original"])
        self.assertTrue(all(r["status"] == "awaiting_approval" for r in q["rows"]))
        # 12:30 New York is 17:30Z before US DST starts (Mar 14 2027) and 16:30Z after
        before = [s for s in thecut.slot_times(date(2027, 3, 13)) if s["anchor"].startswith("12:30 America")][0]
        after = [s for s in thecut.slot_times(date(2027, 3, 15)) if s["anchor"].startswith("12:30 America")][0]
        self.assertTrue(before["utc"].endswith("17:30Z"))
        self.assertTrue(after["utc"].endswith("16:30Z"))

    def test_earnings_formula(self):
        self.assertEqual(thecut.estimate_earnings(250_000), 500.0)
        self.assertIsNone(thecut.estimate_earnings(None))


class Duplicates(unittest.TestCase):
    def test_overlap_and_transcript_flags(self):
        idx = thecut.DupIndex(Path("/nonexistent/idx.json"))
        idx.add({"id": "a", "segments": [[0, 30]], "transcript": "we have six hours to build a swing"})
        self.assertEqual(idx.check({"id": "b", "segments": [[5, 35]]})["duplicate_of"], "a")
        self.assertEqual(idx.check({"id": "c", "segments": [[500, 530]],
                                    "transcript": "we have six hours to build a swing"})["duplicate_of"], "a")
        self.assertIsNone(idx.check({"id": "d", "segments": [[900, 930]], "transcript": "totally different"})["duplicate_of"])


class Config(unittest.TestCase):
    def test_campaign_is_instagram_only_and_hub_skips_it(self):
        c = camp()
        self.assertEqual(c["publish_platforms"], ["instagram"])
        self.assertEqual(c["payout"]["rate_per_1k_usd"], 2.0)
        self.assertTrue(all(s.get("pipeline") == "campaign_runner" for s in c["sources"]))
        self.assertNotIn("tjr", json.dumps([a for a in json.loads((campaigns.DIR / "accounts.json").read_text())["accounts"]
                                            if "the_cut_finale" in a["campaigns"]]))


class FirstTimeViewer(unittest.TestCase):
    def test_out_time_maps_source_onto_edit(self):
        segs = [[100.0, 104.0], [10.0, 20.0]]
        self.assertAlmostEqual(thecut.out_time(segs, 101.0), 1.0)
        self.assertAlmostEqual(thecut.out_time(segs, 12.0), 6.0)
        self.assertIsNone(thecut.out_time(segs, 50.0))

    def test_subtitles_never_cross_a_cut(self):
        from clipper.subtitles import chunk
        words = [{"w": "w1", "s": 0.0, "e": 0.2, "p": 1}, {"w": "w2", "s": 0.3, "e": 0.5, "p": 1},
                 {"w": "w3", "s": 10.0, "e": 10.2, "p": 1}]
        ws = thecut.clip_words(words, [[0.0, 0.6], [10.0, 10.3]])
        self.assertEqual([[w["w"] for w in c] for c in chunk(ws, 4, 22)], [["w1", "w2"], ["w3"]])

    def test_daily_bank_only_90_plus_and_unsent(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            r = Path(d)
            (r / "candidates").mkdir(); (r / "reports").mkdir(); (r / "output" / "original").mkdir(parents=True)
            cands = [{"id": "a", "slug": "a", "score": 93, "hook": "A"}, {"id": "b", "slug": "b", "score": 89, "hook": "B"},
                     {"id": "c", "slug": "c", "score": 91, "hook": "C"}]
            (r / "candidates" / "candidates.json").write_text(json.dumps({"candidates": cands}))
            self.assertEqual([x["id"] for x in thecut.daily_next(3, r)], ["a", "c"])
            thecut.daily_mark(["a"], r)
            self.assertEqual([x["id"] for x in thecut.daily_next(3, r)], ["c"])

    def test_split_words_rejoined(self):
        words = [{"w": "A", "s": 1.0, "e": 1.1, "p": 1}, {"w": "-frame", "s": 1.1, "e": 1.4, "p": 1}]
        self.assertEqual([w["w"] for w in thecut.clip_words(words, [[0.0, 2.0]])], ["A-frame"])

    def test_context_chip_and_cards_in_ass(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            ass = Path(d) / "x.ass"
            thecut.write_ass([{"w": "Hi.", "s": 0.1, "e": 0.4}], ass, 10.0, "A Hook", lambda t: 1300,
                             context="$400 · 6 HOURS", cards=[(5.0, 2.0, "MID-BUILD")])
            t = ass.read_text()
        self.assertIn(",Chip,", t)
        self.assertIn("$400 · 6 HOURS", t)
        self.assertIn("0:00:05.00,0:00:07.00,Card", t)

    def test_superseded_cut_is_not_a_duplicate(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            idx = thecut.DupIndex(Path(d) / "i.json")
            idx.add({"id": "old", "segments": [[0, 30]], "transcript": "a b c"})
            idx.supersede("old", "new")
            self.assertIsNone(idx.check({"id": "new", "segments": [[0, 30]], "transcript": "a b c"})["duplicate_of"])


if __name__ == "__main__":
    unittest.main()
