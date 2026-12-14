"""Unit tests for host-driven CustomAnimator and strand calibration helpers."""

from __future__ import annotations

import asyncio
import unittest

from tests.enbrighten_local._loader import load_submodule

animator_mod = load_submodule("animator")
dp106 = load_submodule("protocol_dp106")


class TestAnimator(unittest.IsolatedAsyncioTestCase):
    """Verify host-driven animation loop FPS, freeze, and frame rendering."""

    def test_compute_fps_bounds(self) -> None:
        self.assertEqual(animator_mod.compute_fps(0), 0.0)
        self.assertEqual(animator_mod.compute_fps(100), 15.0)
        self.assertGreaterEqual(animator_mod.compute_fps(1), 1.0)
        self.assertLessEqual(animator_mod.compute_fps(100), 15.0)

    def test_render_modes(self) -> None:
        grad = animator_mod.render_animation_frame(
            mode="gradient_flow",
            step=2,
            strand_length=10,
            colors=[(255, 0, 0), (0, 0, 255)],
            brightness=80,
        )
        self.assertEqual(len(grad), 10)
        self.assertTrue(all(f.brightness == 80 for f in grad))

        circ = animator_mod.render_animation_frame(
            mode="circadian_kelvin",
            step=0,
            strand_length=5,
            colors=[],
            brightness=70,
        )
        self.assertEqual(len(circ), 5)

        zone = animator_mod.render_animation_frame(
            mode="zone_chase",
            step=0,
            strand_length=4,
            colors=[(0, 255, 0)],
            brightness=100,
            zones={"peaks": [2, 3]},
        )
        self.assertEqual(zone[1].brightness, 100)
        self.assertLess(zone[0].brightness, 100)

    async def test_speed_zero_freezes_without_loop(self) -> None:
        sent_frames = []

        async def _send(frames):
            sent_frames.append(frames)

        anim = animator_mod.CustomAnimator(_send)
        await anim.start("gradient_flow", [(255, 0, 0)], speed=0, brightness=90, strand_length=5)
        self.assertFalse(anim.is_running)
        self.assertEqual(len(sent_frames), 1)

    async def test_speed_positive_streams_and_stops(self) -> None:
        sent_frames = []

        async def _send(frames):
            sent_frames.append(frames)

        anim = animator_mod.CustomAnimator(_send)
        await anim.start("gradient_flow", [(255, 0, 0), (0, 255, 0)], speed=100, brightness=90, strand_length=5)
        self.assertTrue(anim.is_running)
        await asyncio.sleep(0.18)
        await anim.stop()
        self.assertFalse(anim.is_running)
        self.assertGreaterEqual(len(sent_frames), 2)


if __name__ == "__main__":
    unittest.main()
