from datetime import datetime
import unittest
from unittest.mock import patch
from lapis_tavern.activity import Activity
from lapis_tavern.animation import DEMO_LENGTH, Phase, beat, demo, idle_action
from lapis_tavern.pixels import Surface, png
from lapis_tavern.tavern import (
    Tavern, draw_whirl, lamp_pose, processing_arrivals, processing_crowd, runner_position,
    scramble_time, throw_props, typing_lift, walking_stride, whirl_strength,
)


class Timeline(unittest.TestCase):
    def test_demo_transitions_and_loops(self):
        samples = (0, 4, 6, 17, 20, DEMO_LENGTH)
        self.assertEqual([demo(t).phase for t in samples],
                         [Phase.IDLE, Phase.PROMPT, Phase.PROCESSING, Phase.SUCCESS,
                          Phase.IDLE, Phase.IDLE])

    def test_chaos_increases_decays_and_clamps(self):
        self.assertLess(demo(6).chaos, demo(11).chaos)
        self.assertEqual(demo(11.7).chaos, demo(13).chaos)
        self.assertGreater(demo(13).chaos, demo(15).chaos)
        self.assertEqual(demo(17).chaos, demo(20).chaos)
        self.assertEqual(beat(Phase.ERROR, 1, 150).chaos, 100)
        self.assertEqual(beat(Phase.ERROR, 1, -5).chaos, 0)

    def test_actor_choices_are_repeatable_and_change(self):
        actions = [idle_action(12, 0, t)[0] for t in range(30)]
        self.assertGreater(len(set(actions)), 1)
        self.assertEqual(actions, [idle_action(12, 0, t)[0] for t in range(30)])

    def test_crowd_steps_and_stays_off_set_outside_processing(self):
        self.assertEqual([processing_arrivals(beat(Phase.PROCESSING, 0, chaos))
                          for chaos in (47, 48, 61, 74, 87, 91, 95, 100)], [0, 1, 2, 3, 4, 5, 6, 6])
        for phase in (Phase.IDLE, Phase.PROMPT, Phase.SUCCESS, Phase.ERROR):
            self.assertEqual(processing_arrivals(beat(phase, 1, 100)), 0)


    def test_walk_alternates_which_foot_steps_forward(self):
        self.assertEqual(walking_stride(0), 0)
        self.assertGreater(walking_stride(.08), 0)
        self.assertLess(walking_stride(.24), 0)

    def test_lamp_swing_follows_the_three_arrivals_then_lands_in_the_crowd(self):
        self.assertEqual(processing_arrivals(demo(9.9)), 3)
        self.assertEqual(processing_arrivals(demo(10.6)), 4)
        start = lamp_pose(demo(10.4), False)
        center = lamp_pose(demo(11.1), False)
        self.assertTrue(start[2] and center[2])
        self.assertLess(start[0], center[0])

        release = demo(11.66)
        midair = demo(11.98)
        landed = demo(12.3)
        self.assertEqual(release.chaos, landed.chaos)
        self.assertEqual(processing_arrivals(landed), 6)
        initial_pose = lamp_pose(release, False)
        midair_pose = lamp_pose(midair, False)
        landing_pose = lamp_pose(landed, False)
        self.assertFalse(initial_pose[2] or midair_pose[2] or landing_pose[2])
        self.assertLess(initial_pose[1], midair_pose[1])
        self.assertLess(midair_pose[1], landing_pose[1])
        self.assertEqual(landing_pose[:2], (65, 66))
        self.assertEqual(processing_arrivals(demo(17)), 0)


    def test_scramble_starts_after_impact_and_the_visitors_leave(self):
        self.assertIsNone(scramble_time(demo(12.3)))
        early = scramble_time(demo(12.8))
        middle = scramble_time(demo(13.6))
        self.assertIsNotNone(early)
        self.assertIsNotNone(middle)
        for actor in range(10):
            before = runner_position(actor, early, False)
            after = runner_position(actor, middle, False)
            self.assertTrue(before[3])
            self.assertNotEqual(before[:2], after[:2])
        late = scramble_time(demo(15.5))
        self.assertEqual([runner_position(actor, late, False) for actor in range(4, 10)],
                         [None] * 6)
        self.assertEqual([runner_position(actor, late, False)[:2] for actor in range(4)],
                         [(104, 43), (66, 65), (137, 67), (19, 73)])

    def test_multiple_throwers_and_popcorn_after_impact(self):
        active = demo(13.5)
        elapsed = scramble_time(active)
        scene = Surface()
        with patch("lapis_tavern.tavern.draw_tossed_bottle") as bottle, \
                patch("lapis_tavern.tavern.draw_tossed_can") as can:
            throw_props(scene, active, elapsed, False)
        self.assertGreaterEqual(bottle.call_count, 2)
        self.assertGreaterEqual(can.call_count, 2)
        self.assertTrue(any(scene.rows))  # Popcorn still renders when bottles and cans are mocked.
        quiet = Surface()
        throw_props(quiet, active, elapsed, True)
        self.assertFalse(any(quiet.rows))


    def test_whirl_grows_at_peak_and_clears_as_the_room_settles(self):
        self.assertEqual(whirl_strength(demo(10), scramble_time(demo(10))), 0)
        peak = demo(13.5)
        elapsed = scramble_time(peak)
        strength = whirl_strength(peak, elapsed)
        self.assertGreater(strength, 0.8)
        self.assertEqual(whirl_strength(demo(16.2), scramble_time(demo(16.2))), 0)

        layers = []
        for foreground in (False, True):
            first = Surface()
            second = Surface()
            draw_whirl(first, elapsed, strength, foreground=foreground)
            draw_whirl(second, elapsed, strength, foreground=foreground)
            self.assertTrue(any(first.rows))
            self.assertEqual(first.rows, second.rows)
            self.assertFalse(any(first.rows[99:]))
            layers.append(first.rows)
        self.assertNotEqual(*layers)


class Subtitles(unittest.TestCase):
    def test_working_captions_rotate_without_repeating_before_all_twenty(self):
        scene = Tavern(seed=19)
        working = beat(Phase.PROCESSING, 0)
        lines = [scene.subtitle(index * 2.4 + 0.1, working) for index in range(20)]
        self.assertEqual(len(set(lines)), 20)
        self.assertTrue(all(len(line) <= 38 and "\n" not in line for line in lines))
        self.assertEqual(scene.subtitle(48.1, working), lines[0])
        self.assertIsNone(scene.subtitle(0, beat(Phase.IDLE, 0)))

    def test_live_goodbye_waits_until_the_visitors_exit(self):
        live = Activity()
        scene = Tavern()
        for now in range(14):
            live.observe(now, True)
        self.assertIsNotNone(scene.subtitle(13, live.frame(13)))
        live.observe(14, False)
        self.assertIsNone(scene.subtitle(14, live.frame(14)))
        live.observe(15, False)
        live.observe(16, False)
        self.assertIsNone(scene.subtitle(16, live.frame(16)))
        live.observe(17, False)
        self.assertTrue(scene.subtitle(17, live.frame(17)).startswith("Goodbye"))
        live.observe(18, False)
        self.assertIsNone(scene.subtitle(18, live.frame(18)))

    def test_demo_footer_keeps_native_toolbar_clear(self):
        scene = Tavern()
        idle = scene.render(0, demo(0))
        working = scene.render(8, demo(8))
        goodbye = scene.render(17, demo(17))
        def subtitle_pixels(frame):
            return b"".join(frame[y*50+9:(y+1)*50] for y in range(202, 214))

        for frame in (working, goodbye):
            self.assertTrue(any(subtitle_pixels(frame)))
            self.assertEqual(frame[214*50:], bytes(26*50))
        self.assertFalse(any(subtitle_pixels(idle)))


class Frames(unittest.TestCase):
    def test_peak_typing_stays_visible_at_default_fps(self):
        slow = [typing_lift(frame / 8, 10, False) for frame in range(32)]
        fast = [typing_lift(frame / 8, 96, False) for frame in range(32)]
        self.assertEqual(set(fast), {0, 1, 2})
        self.assertGreater(sum(a != b for a, b in zip(fast, fast[1:])),
                           sum(a != b for a, b in zip(slow, slow[1:])))

    def test_distinct_frames_and_reserved_system_area(self):
        scene = Tavern()
        frames = [scene.render(t, demo(t)) for t in (0, 4, 7, 12, 17)]
        frames.append(scene.render(1, beat(Phase.ERROR, 1)))
        self.assertEqual(len(set(frames)), len(frames))
        for frame in frames:
            self.assertEqual(len(frame), 12000)
            self.assertEqual(frame[214*50:], bytes(26*50))
            self.assertTrue(png(frame).startswith(b"\x89PNG\r\n\x1a\n"))

    def test_landed_swinger_uses_the_full_size_pose_at_crowd_height(self):
        with patch("lapis_tavern.tavern.critter") as draw:
            processing_crowd(Surface(), demo(12.35), False)
        poses = [call.args[2:4] for call in draw.call_args_list]
        self.assertEqual(poses, [(60, 2), (66, 1), (66, 0), (61, 1), (57, 4), (66, 3)])
        self.assertEqual(draw.call_args.kwargs["legs"], 0)

    def test_four_regulars_and_ten_gremlins_during_the_scramble(self):
        scene = Tavern()
        for time, count in ((0, 4), (13.2, 10), (16, 4), (20, 4)):
            with self.subTest(time=time):
                with patch("lapis_tavern.tavern.critter") as draw:
                    scene.render(time, demo(time))
                self.assertEqual(draw.call_count, count)
                if count == 4 and time == 0:
                    self.assertEqual(draw.call_args.args[1:4], (19, 73, 4))

    def test_reduced_motion_quantizes_animation(self):
        scene = Tavern(42, reduced=True)
        active = beat(Phase.IDLE, 0)
        now = datetime(2000, 1, 1, 8, 19)
        self.assertEqual(scene.render(.1, active, now), scene.render(.2, active, now))

    def test_clock_changes_only_wall_pixels_at_the_minute_boundary(self):
        scene = Tavern()
        active = demo(0)
        before = scene.render(0, active, datetime(2000, 1, 1, 23, 59, 59))
        after = scene.render(0, active, datetime(2000, 1, 2, 0, 0))
        self.assertNotEqual(before, after)
        self.assertEqual(before[:30*50], after[:30*50])
        self.assertEqual(before[48*50:], after[48*50:])
