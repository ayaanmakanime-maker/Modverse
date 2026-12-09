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

    def test_stream_layout_keeps_whole_game_and_face_panel(self):
        import numpy as np
        frame = np.zeros((1080, 1920, 3), np.uint8)
        frame[:, :, 1] = 200                       # green game
        frame[200:400, 1500:1800] = (0, 0, 255)   # red "face"
        out = dune.stream_frame(frame, (1500, 200, 300, 200), 440, None)
        self.assertEqual(out.shape, (1920, 1080, 3))
        game = out[dune.GAME_TOP + 5:dune.GAME_TOP + dune.GAME_H - 5]
        self.assertTrue((game[:, :, 1] > 150).mean() > 0.7)        # game panel is the full frame, scaled
        cam = out[dune.CAM_TOP + 5:dune.CAM_TOP + 435]
        pw = 660                                                  # 300x200 box at 440 px tall keeps its shape
        x0 = (1080 - pw) // 2
        self.assertTrue((cam[:, x0 + 5:x0 + pw - 5, 2] > 200).mean() > 0.95)  # whole webcam box, uncropped
        self.assertTrue((cam[:, :x0 - 5, 2] > 200).mean() < 0.05)            # blurred background beside it
        soft = dune.stream_frame(frame, (1500, 200, 300, 200), 440, [1500, 200, 300, 200])
        g = soft[dune.GAME_TOP:dune.GAME_TOP + dune.GAME_H]
        self.assertFalse((g[:, :, 2] > 200).any())                # softened in-game webcam is unreadable

    def test_subtitles_mask_swearing_without_changing_other_words(self):
        self.assertEqual(dune._clean("shit."), "sh*t.")
        self.assertEqual(dune._clean("worm"), "worm")


if __name__ == "__main__":
    unittest.main()
