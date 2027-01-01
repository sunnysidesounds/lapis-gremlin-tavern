import unittest
from unittest.mock import patch

from lapis_tavern.activity import Activity, led_busy
from lapis_tavern.animation import Phase
from lapis_tavern.pixels import Surface
from lapis_tavern.tavern import (
    lamp_pose, looping_scramble, processing_arrivals, runner_position,
    scramble_time, throw_props,
)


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

    def test_the_first_visitor_appears_during_a_short_response(self):
        live = Activity()
        live.observe(0, True)
        live.observe(0.75, True)
        self.assertEqual(processing_arrivals(live.frame(0.75)), 1)
        live.observe(1, False)
        self.assertEqual(processing_arrivals(live.frame(1.2)), 0)

    def test_long_chat_reaches_chaos_and_keeps_the_crowd_until_it_ends(self):
        live = Activity()
        for now in range(6):
            live.observe(now, True)
        self.assertTrue(lamp_pose(live.frame(6), False)[2])
        self.assertIsNone(scramble_time(live.frame(6)))

        for now in range(6, 61):
            live.observe(now, True)
        peak = live.frame(60)
        elapsed = scramble_time(peak)
        self.assertFalse(lamp_pose(peak, False)[2])
        self.assertIsNone(peak.cooldown)
        self.assertEqual(processing_arrivals(peak), 6)
        self.assertGreater(elapsed, 50)
        for actor in range(10):
            start = runner_position(actor, elapsed, False, repeat=True)
            later = runner_position(actor, elapsed + 0.31, False, repeat=True)
            self.assertTrue(start[3])
            self.assertNotEqual(start[:2], later[:2])

        live.observe(60, False)
        exit_scene = live.frame(60)
        self.assertTrue(looping_scramble(exit_scene))
        self.assertEqual(scramble_time(exit_scene), elapsed)
        self.assertEqual(runner_position(9, elapsed, False, repeat=True, ending=elapsed),
                         runner_position(9, elapsed, False, repeat=True))
        live.observe(63, False)
        self.assertIsNone(runner_position(9, elapsed+3, False, repeat=True, ending=elapsed))
        live.observe(64, False)
        self.assertEqual(live.frame(64).phase, Phase.IDLE)

    def test_live_throw_schedule_keeps_running_then_finishes_in_flight_props(self):
        live = Activity()
        for now in range(17):
            live.observe(now, True)
        active = live.frame(16)
        scene = Surface()
        with patch("lapis_tavern.tavern.draw_tossed_bottle") as bottle:
            throw_props(scene, active, 8.4, False, repeat=True)
            self.assertGreaterEqual(bottle.call_count, 2)
            bottle.reset_mock()
            throw_props(scene, active, 8.4, False, repeat=True, ending=8.35)
            self.assertGreater(bottle.call_count, 0)
            bottle.reset_mock()
            throw_props(scene, active, 9.8, False, repeat=True, ending=8.35)
            bottle.assert_not_called()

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
