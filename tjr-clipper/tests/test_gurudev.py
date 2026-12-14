import unittest

import numpy as np

from clipper import campaigns, gurudev


class GurudevCaptionTests(unittest.TestCase):
    def test_built_caption_passes_on_every_platform(self):
        for plat in gurudev.PLATFORMS:
            name = "Sri Sri" if plat == "x" else "Gurudev"
            text = gurudev.build_caption(f"{name} on stress. {{tag}}", plat, "gervais")
            self.assertEqual(gurudev.check_caption(text, plat, "gervais"), [], plat)
            self.assertIn("Gurudev Sri Sri Gurudev Sri Sri Ravi Shankar", text)
            self.assertIn("#michaelgervais", text)

    def test_x_needs_sri_sri_and_capital_tag(self):
        text = gurudev.build_caption("Gurudev on stress. {tag}", "x", "dave")
        self.assertIn("@Gurudev", text)
        # the required line contains "Sri Sri", so the name rule is met by it
        self.assertEqual(gurudev.check_caption(text, "x", "dave"), [])

    def test_health_claims_links_and_wrong_host_fail(self):
        good = gurudev.build_caption("Gurudev on breathing. {tag}", "instagram", "mayim")
        self.assertTrue(gurudev.check_caption(good.replace("on breathing", "this breath cures anxiety"),
                                              "instagram", "mayim"))
        self.assertTrue(gurudev.check_caption(good + " https://example.com", "instagram", "mayim"))
        self.assertTrue(gurudev.check_caption(good + " #daveasprey", "instagram", "mayim"))
        self.assertTrue(gurudev.check_caption(good.replace("@gurudev", ""), "instagram", "mayim"))

    def test_campaign_loads_in_registry(self):
        camp = campaigns.get("gurudev_artofliving")
        self.assertEqual(camp["caption"]["required_text"], "Gurudev Sri Sri Gurudev Sri Sri Ravi Shankar")


class ShotClassifierTests(unittest.TestCase):
    def frame(self, lower_bgr):
        f = np.full((1080, 1920, 3), 200, np.uint8)
        f[648:, 576:1344] = lower_bgr  # the region classify_shot samples
        return f

    def test_white_robe_dark_shirt_and_mixed(self):
        self.assertEqual(gurudev.classify_shot(self.frame((240, 240, 240))), "guest")
        self.assertEqual(gurudev.classify_shot(self.frame((40, 30, 25))), "host")
        f = self.frame((40, 30, 25))
        f[648:, 576:830] = 240  # part robe, part dark: a two-shot
        f[648:, 830:1100] = (60, 120, 160)
        self.assertEqual(gurudev.classify_shot(f), "wide")


if __name__ == "__main__":
    unittest.main()
