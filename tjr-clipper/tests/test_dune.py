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

    def test_campaign_valid_but_blocked_until_footage_and_country(self):
        c = campaigns.get("dune_awakening")
        e = campaigns.eligibility(c)
        self.assertFalse(e["process"])
        self.assertTrue(any("no enabled sources" in r for r in e["reasons"]))
        self.assertTrue(any("creator-country" in r for r in e["reasons"]))
        self.assertEqual(c["audience"]["min_share"], 0.5)


if __name__ == "__main__":
    unittest.main()
