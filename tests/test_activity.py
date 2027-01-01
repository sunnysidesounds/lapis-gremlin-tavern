import unittest

from lapis_tavern.activity import Activity, led_busy
from lapis_tavern.animation import Phase
from lapis_tavern.tavern import processing_arrivals


class NativeActivity(unittest.TestCase):
    def test_only_observed_indicator_patterns_are_recognized(self):
        self.assertIs(led_busy({"CurrentPreset": "L3", "PlaybackState": "holding"}), False)
        self.assertIs(led_busy({"CurrentPreset": "L3", "PlaybackState": "playing"}), False)
        self.assertIs(led_busy({"CurrentPreset": "L8", "PlaybackState": "playing",
                               "RailState": "disabled"}), True)
        self.assertIsNone(led_busy({"CurrentPreset": "L8", "PlaybackState": "paused"}))
        self.assertIsNone(led_busy({"CurrentPreset": "L5", "PlaybackState": "playing"}))
        self.assertIsNone(led_busy({}))

    def test_idle_chat_growth_and_cooldown(self):
        live = Activity()
        live.observe(0, False)
        self.assertEqual(live.frame(0).phase, Phase.IDLE)
        live.observe(1, True)
        self.assertEqual(live.frame(1.3).phase, Phase.PROMPT)
        for now in (2, 3, 4):
            live.observe(now, True)
        mid = live.frame(4)
        self.assertEqual(mid.phase, Phase.PROCESSING)
        self.assertGreater(processing_arrivals(mid), 0)
        for now in (5, 6, 7, 8):
            live.observe(now, True)
        peak = live.frame(8)
        self.assertEqual(processing_arrivals(peak), 6)
        live.observe(8.5, False)
        self.assertEqual(processing_arrivals(live.frame(9)), 6)
        live.observe(10.5, False)
        self.assertLess(live.frame(10.6).chaos, peak.chaos)
        for now in (11, 12, 13):
            live.observe(now, False)
        self.assertEqual(live.frame(13).phase, Phase.IDLE)

    def test_short_chat_and_missing_samples_return_to_idle(self):
        live = Activity()
        live.observe(10, True)
        live.observe(10.4, False)
        self.assertEqual(live.frame(10.4).phase, Phase.IDLE)
        live.observe(11, True)
        live.observe(11.5, None)
        self.assertEqual(live.frame(13.1).phase, Phase.IDLE)
        live.observe(14, True)
        self.assertEqual(live.frame(14).phase, Phase.PROMPT)

    def test_new_chat_interrupts_cooldown(self):
        live = Activity()
        for now in range(8):
            live.observe(now, True)
        live.observe(8, False)
        self.assertIsNotNone(live.frame(8.2).cooldown)
        live.observe(8.5, True)
        active = live.frame(8.5)
        self.assertEqual(active.phase, Phase.PROMPT)
        self.assertIsNone(active.cooldown)
