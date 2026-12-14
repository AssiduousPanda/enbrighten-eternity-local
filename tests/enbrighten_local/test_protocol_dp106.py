"""Unit tests for dp106 hex codec, static patterns, bitmasks, and calibration frames."""

from __future__ import annotations

import unittest

from tests.enbrighten_local._loader import load_submodule

const = load_submodule("const")
dp106 = load_submodule("protocol_dp106")


class TestProtocolDp106(unittest.TestCase):
    """Verify dp106 encoding/decoding, static patterns, bitmasks, and Kelvin presets."""

    def test_encode_decode_roundtrip_all_21_effects(self) -> None:
        self.assertEqual(len(const.HARDWARE_EFFECTS), 21)
        colors = [(0, 34, 68), (105, 190, 40), (165, 172, 175)]
        for name, effect_id in const.HARDWARE_EFFECTS.items():
            state = dp106.Dp106State(
                power=True,
                mode=dp106.MODE_HARDWARE_EFFECT,
                effect_id=effect_id,
                brightness=85,
                speed=42,
                direction=1,
                kelvin=None,
                colors=colors,
            )
            encoded = dp106.encode_dp106(state)
            decoded = dp106.decode_dp106(encoded)
            self.assertTrue(decoded.power)
            self.assertEqual(decoded.effect_id, effect_id)
            self.assertEqual(decoded.effect_name, name)
            self.assertEqual(decoded.brightness, 85)
            self.assertEqual(decoded.speed, 42)
            self.assertEqual(decoded.direction, 1)
            self.assertEqual(decoded.colors, colors)

    def test_kelvin_range_roundtrip(self) -> None:
        for k in const.KELVIN_PRESETS:
            state = dp106.Dp106State(
                power=True,
                mode=dp106.MODE_KELVIN,
                effect_id=const.HARDWARE_EFFECTS["Solid"],
                brightness=70,
                speed=0,
                kelvin=k,
                colors=[dp106.kelvin_to_rgb(k)],
            )
            decoded = dp106.decode_dp106(dp106.encode_dp106(state))
            self.assertEqual(decoded.kelvin, k)
            self.assertEqual(decoded.speed, 0)

    def test_legacy_compact_dp106_decode(self) -> None:
        decoded = dp106.decode_dp106("120501f403e81#00ff0000#000000ff")
        self.assertTrue(decoded.power)
        self.assertEqual(decoded.effect_id, 5)
        self.assertEqual(decoded.speed, 50)
        self.assertEqual(decoded.brightness, 100)
        self.assertEqual(decoded.colors, [(255, 0, 0), (0, 0, 255)])

    def test_static_alternating_and_color_blocks(self) -> None:
        colors = [(255, 0, 0), (255, 255, 255)]
        alt = dp106.generate_static_block_frame(colors, block_size=1, strand_length=6, brightness=80)
        self.assertEqual([(f.r, f.g, f.b) for f in alt], [
            (255, 0, 0), (255, 255, 255),
            (255, 0, 0), (255, 255, 255),
            (255, 0, 0), (255, 255, 255),
        ])
        self.assertTrue(all(f.brightness == 80 for f in alt))

        blocks = dp106.generate_static_block_frame(colors, block_size=3, strand_length=7, brightness=90)
        self.assertEqual([(f.r, f.g, f.b) for f in blocks], [
            (255, 0, 0), (255, 0, 0), (255, 0, 0),
            (255, 255, 255), (255, 255, 255), (255, 255, 255),
            (255, 0, 0),
        ])

    def test_bulb_bitmask_packing_and_unpacking(self) -> None:
        indices = [1, 2, 8, 9, 17, 100, 150, 200]
        packed = dp106.encode_bulb_mask(indices, strand_length=200)
        self.assertEqual(len(packed), 50)  # 25 bytes = 50 hex chars
        unpacked = dp106.decode_bulb_mask(packed, strand_length=200)
        self.assertEqual(unpacked, indices)

    def test_dp106_with_mask_and_per_bulb_frames_roundtrip(self) -> None:
        frames = dp106.generate_static_block_frame([(0, 255, 0), (0, 0, 255)], block_size=2, strand_length=4)
        state = dp106.Dp106State(
            power=True,
            mode=dp106.MODE_PER_BULB,
            bulb_mask=[1, 3],
            per_bulb_frames=frames,
        )
        decoded = dp106.decode_dp106(dp106.encode_dp106(state))
        self.assertEqual(decoded.bulb_mask[:2], [1, 3])
        self.assertIsNotNone(decoded.per_bulb_frames)
        self.assertEqual(len(decoded.per_bulb_frames), 4)
        self.assertEqual((decoded.per_bulb_frames[0].r, decoded.per_bulb_frames[0].g, decoded.per_bulb_frames[0].b), (0, 255, 0))

    def test_calibration_frame_generation(self) -> None:
        frames = dp106.generate_calibration_frame(cursor=5, strand_length=150)
        self.assertEqual(len(frames), 150)
        # Bulbs 1..4 are dim warm white at 15%
        for i in range(4):
            self.assertEqual(frames[i].brightness, 15)
            self.assertGreater(frames[i].r, 200)
        # Bulb 5 is bright green at 100%
        self.assertEqual((frames[4].r, frames[4].g, frames[4].b, frames[4].brightness), (0, 255, 0, 100))
        # Bulbs 6..150 are off
        self.assertEqual(frames[5].brightness, 0)
        self.assertEqual(frames[149].brightness, 0)


if __name__ == "__main__":
    unittest.main()
