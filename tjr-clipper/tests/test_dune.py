import unittest

from clipper import campaigns, dune


class DuneCaptions(unittest.TestCase):
    def test_built_captions_pass_on_every_platform(self):
        for p in dune.PLATFORMS:
            text = dune.build_caption("Sandworm sign on the horizon.", p)
            self.assertEqual(dune.check_caption(text, p), [], p)
            self.assertIn("Now up to 50% off. Blood and Ice expansion free.", text)

    def test_platform_tags(self):
        self.assertIn("@Funcom", dune.build_caption("x", "youtube"))
        self.assertNotIn("@duneawakening", dune.build_caption("x", "youtube"))
        self.assertIn("@duneawakening", dune.build_caption("x", "instagram"))
        yt_on_ig = dune.build_caption("x", "youtube")
        self.assertTrue(any("@duneawakening" in e for e in dune.check_caption(yt_on_ig, "instagram")))

    def test_rejects_altered_line_missing_tags_and_movie(self):
        text = dune.build_caption("x", "instagram").replace("50% off.", "50% off!")
        self.assertTrue(any("exact line" in e for e in dune.check_caption(text, "instagram")))
        text = dune.build_caption("x", "instagram").replace("#BloodAndIce", "")
        self.assertIn("missing #BloodAndIce", dune.check_caption(text, "instagram"))
        text = dune.build_caption("Just like the movie.", "instagram")
        self.assertTrue(any("films" in e for e in dune.check_caption(text, "instagram")))

    def test_rejects_free_to_play_links_and_glitch_jokes(self):
        for bad in ("Now free to play!", "More at https://example.com", "Funniest glitch ever"):
            text = dune.build_caption(bad, "instagram")
            self.assertTrue(dune.check_caption(text, "instagram"), bad)

    def test_campaign_sources_are_the_three_listed_streams(self):
        c = campaigns.get("dune_awakening")
        self.assertEqual(sorted(c["approved_sources"]["twitch_logins"]), ["jill", "totallyaveragegamer", "zizaran"])
        self.assertEqual(c["audience"]["min_share"], 0.5)
        self.assertEqual(c["retention_days"], 30)


if __name__ == "__main__":
    unittest.main()
