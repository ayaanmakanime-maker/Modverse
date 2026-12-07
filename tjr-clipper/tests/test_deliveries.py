"""One Reel at a time: order, no repeats, stale batches skipped, lost files rebuilt."""
import json
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from clipper import deliveries


class Deliveries(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.state = self.tmp / "state"; self.state.mkdir()
        self.root = self.tmp / "TJR_Clips"
        self._orig = deliveries.STATE, deliveries._rerender
        deliveries.STATE = self.state
        today, old = date.today().isoformat(), (date.today() - timedelta(days=5)).isoformat()
        used = [{"vod_id": "v", "start": 1, "end": 30, "delivered": old, "reel": f"{old}_reel1_x.mp4"},
                {"vod_id": "v", "start": 9, "end": 40, "delivered": "2026-01-01", "file": "legacy.mp4"},
                *({"vod_id": "v", "start": 100 * k, "end": 100 * k + 30, "delivered": today,
                   "reel": f"{today}_reel{k}_x.mp4", "headline": f"H{k}"} for k in (2, 1, 3))]
        (self.state / "used.json").write_text(json.dumps(used))
        self.day = self.root / "daily" / today
        self.day.mkdir(parents=True)
        for k in (1, 2, 3):
            (self.day / f"{today}_reel{k}_x.mp4").write_bytes(b"x")
            (self.day / f"{today}_reel{k}_x_caption.txt").write_text(f"caption {k} #TJR\n")
        self.today = today

    def tearDown(self):
        deliveries.STATE, deliveries._rerender = self._orig

    def test_one_at_a_time_in_order_never_twice(self):
        got = []
        for _ in range(4):
            r = deliveries.next_reel(self.root)
            if not r:
                break
            got.append(r["reel"]); deliveries.mark(r["reel"])
        self.assertEqual(got, [f"{self.today}_reel{k}_x.mp4" for k in (1, 2, 3)])
        self.assertIsNone(deliveries.next_reel(self.root), "stale and legacy entries are never sent")

    def test_caption_and_count(self):
        r = deliveries.next_reel(self.root)
        self.assertEqual(r["caption"], "caption 1 #TJR")
        self.assertEqual(r["left_after_this"], 2)

    def test_lost_file_is_rebuilt_before_sending(self):
        (self.day / f"{self.today}_reel1_x.mp4").unlink()
        calls = []
        def fake(u, root):
            calls.append(u["reel"]); (root / "daily" / u["delivered"] / u["reel"]).write_bytes(b"y")
        deliveries._rerender = fake
        r = deliveries.next_reel(self.root)
        self.assertEqual(calls, [f"{self.today}_reel1_x.mp4"])
        self.assertTrue(Path(r["file"]).exists())

    def test_unrebuildable_reel_is_skipped_not_blocking(self):
        (self.day / f"{self.today}_reel1_x.mp4").unlink()
        def boom(u, root):
            raise RuntimeError("Kick refused")
        deliveries._rerender = boom
        self.assertEqual(deliveries.next_reel(self.root)["reel"], f"{self.today}_reel2_x.mp4")


if __name__ == "__main__":
    unittest.main()
