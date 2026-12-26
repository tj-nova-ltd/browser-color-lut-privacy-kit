#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate 12 MIT-licensed 17x17x17 Adobe .cube 3D LUT files using pure analytic
film print curves and save them into ../luts/ relative to this script.
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Callable


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def smooth_s_curve(x: float, strength: float) -> float:
    s = x * x * (3.0 - 2.0 * x)
    return clamp(x * (1.0 - strength) + s * strength)


def luma(r: float, g: float, b: float) -> float:
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def sat_adjust(r: float, g: float, b: float, factor: float) -> tuple[float, float, float]:
    y = luma(r, g, b)
    return (
        clamp(y + (r - y) * factor),
        clamp(y + (g - y) * factor),
        clamp(y + (b - y) * factor),
    )


def lut_warm_kodak_2383(r: float, g: float, b: float):
    r1, g1, b1 = smooth_s_curve(r, 0.24), smooth_s_curve(g, 0.22), smooth_s_curve(b, 0.20)
    y = luma(r1, g1, b1)
    hi, sh = clamp((y - 0.45) / 0.55), clamp((0.35 - y) / 0.35)
    return (
        clamp(0.012 + r1 * 1.01 + hi * 0.028 - sh * 0.015),
        clamp(0.010 + g1 * 0.99 + hi * 0.010 + sh * 0.004),
        clamp(0.016 + b1 * 0.94 - hi * 0.032 + sh * 0.020),
    )


def lut_soft_fuji_eterna(r: float, g: float, b: float):
    r1, g1, b1 = clamp(0.025 + r * 0.93), clamp(0.026 + g * 0.93), clamp(0.024 + b * 0.92)
    y = luma(r1, g1, b1)
    ro, go, bo = sat_adjust(r1, g1, b1, 0.88)
    return (
        clamp(ro + 0.008 * (1.0 - abs(y - 0.5) * 2.0)),
        clamp(go + 0.004 * clamp(0.5 - y)),
        clamp(bo - 0.006 * clamp(y - 0.5)),
    )


def lut_teal_orange_night(r: float, g: float, b: float):
    r1, g1, b1 = smooth_s_curve(r, 0.28), smooth_s_curve(g, 0.25), smooth_s_curve(b, 0.25)
    y = luma(r1, g1, b1)
    sh, hi = clamp((0.45 - y) / 0.45), clamp((y - 0.45) / 0.55)
    return (
        clamp(r1 - sh * 0.045 + hi * 0.042),
        clamp(g1 + sh * 0.012 + hi * 0.010),
        clamp(b1 + sh * 0.055 - hi * 0.050),
    )


def lut_portra_400_daylight(r: float, g: float, b: float):
    r1 = clamp(0.018 + smooth_s_curve(r, 0.14) * 0.97)
    g1 = clamp(0.015 + smooth_s_curve(g, 0.14) * 0.96)
    b1 = clamp(0.012 + smooth_s_curve(b, 0.12) * 0.94)
    ro, go, bo = sat_adjust(r1, g1, b1, 0.94)
    y = luma(ro, go, bo)
    mid = 1.0 - abs(y - 0.55) * 1.8
    return (
        clamp(ro + max(0.0, mid) * 0.024),
        clamp(go + max(0.0, mid) * 0.012),
        clamp(bo - max(0.0, mid) * 0.010 + clamp(0.3 - y) * 0.018),
    )


def lut_cinestill_800t(r: float, g: float, b: float):
    r1, g1, b1 = smooth_s_curve(r, 0.22), smooth_s_curve(g, 0.22), smooth_s_curve(b, 0.26)
    y = luma(r1, g1, b1)
    sh, hi = clamp((0.50 - y) / 0.50), clamp((y - 0.65) / 0.35)
    return (
        clamp(r1 - sh * 0.030 + hi * 0.065),
        clamp(g1 + sh * 0.008 - hi * 0.012),
        clamp(b1 + sh * 0.072 - hi * 0.025),
    )


def lut_ilford_hp5_mono(r: float, g: float, b: float):
    # Classic panchromatic red-weighted monochrome curve with rich toe
    y = clamp(0.32 * r + 0.56 * g + 0.12 * b)
    c = clamp(0.022 + smooth_s_curve(y, 0.34) * 0.955)
    return c, c, c


def lut_bleach_bypass(r: float, g: float, b: float):
    r1, g1, b1 = smooth_s_curve(r, 0.42), smooth_s_curve(g, 0.42), smooth_s_curve(b, 0.42)
    ro, go, bo = sat_adjust(r1, g1, b1, 0.52)
    y = luma(ro, go, bo)
    return (
        clamp(ro - 0.008),
        clamp(go + 0.004 * clamp(0.5 - y)),
        clamp(bo + 0.014 * clamp(0.6 - y)),
    )


def lut_kodak_gold_200(r: float, g: float, b: float):
    r1, g1, b1 = smooth_s_curve(r, 0.20), smooth_s_curve(g, 0.18), smooth_s_curve(b, 0.18)
    ro, go, bo = sat_adjust(r1, g1, b1, 1.12)
    y = luma(ro, go, bo)
    return (
        clamp(ro + 0.028 * clamp(y + 0.2)),
        clamp(go + 0.014 * clamp(y + 0.1)),
        clamp(bo - 0.032 * clamp(y)),
    )


def lut_nordic_slate(r: float, g: float, b: float):
    r1, g1, b1 = clamp(0.020 + r * 0.94), clamp(0.022 + g * 0.95), clamp(0.028 + b * 0.96)
    ro, go, bo = sat_adjust(r1, g1, b1, 0.74)
    y = luma(ro, go, bo)
    return (
        clamp(smooth_s_curve(ro, 0.18) - 0.014),
        clamp(smooth_s_curve(go, 0.18) + 0.002),
        clamp(smooth_s_curve(bo, 0.18) + 0.022 * clamp(1.0 - y * 0.5)),
    )


def lut_golden_hour_amber(r: float, g: float, b: float):
    r1, g1, b1 = smooth_s_curve(r, 0.18), smooth_s_curve(g, 0.16), smooth_s_curve(b, 0.15)
    y = luma(r1, g1, b1)
    glow = math.sin(y * math.pi)
    return (
        clamp(r1 + 0.055 * glow + 0.012),
        clamp(g1 + 0.024 * glow),
        clamp(b1 - 0.042 * glow),
    )


def lut_provia_100f_vivid(r: float, g: float, b: float):
    r1, g1, b1 = smooth_s_curve(r, 0.30), smooth_s_curve(g, 0.30), smooth_s_curve(b, 0.30)
    ro, go, bo = sat_adjust(r1, g1, b1, 1.18)
    return clamp(ro), clamp(go + 0.006), clamp(bo + 0.010)


def lut_matte_editorial(r: float, g: float, b: float):
    # Lifted organic matte blacks + creamy rolled highlights
    def roll(v: float) -> float:
        return clamp(0.045 + smooth_s_curve(v, 0.16) * 0.89)

    r1, g1, b1 = roll(r), roll(g), roll(b)
    ro, go, bo = sat_adjust(r1, g1, b1, 0.86)
    return clamp(ro + 0.010), clamp(go + 0.005), clamp(bo - 0.006)


LUT_SPECS: list[tuple[str, str, Callable[[float, float, float], tuple[float, float, float]]]] = [
    ("warm-kodak-2383-print.cube", "TJ NOVA - Warm 2383 Print Emulation", lut_warm_kodak_2383),
    ("soft-fujifilm-eterna-cinema.cube", "TJ NOVA - Soft Eterna Cinema Flat", lut_soft_fuji_eterna),
    ("teal-orange-urban-night.cube", "TJ NOVA - Urban Night Teal & Orange", lut_teal_orange_night),
    ("portra-400-daylight.cube", "TJ NOVA - Portra 400 Daylight Portrait", lut_portra_400_daylight),
    ("cinestill-800t-tungsten.cube", "TJ NOVA - CineStill 800T Tungsten Night", lut_cinestill_800t),
    ("ilford-hp5-monochrome.cube", "TJ NOVA - Ilford HP5 Classic B&W", lut_ilford_hp5_mono),
    ("bleach-bypass-drama.cube", "TJ NOVA - Silver Bleach Bypass", lut_bleach_bypass),
    ("kodak-gold-200-warm.cube", "TJ NOVA - Gold 200 Warm Nostalgia", lut_kodak_gold_200),
    ("nordic-slate-minimal.cube", "TJ NOVA - Nordic Slate Editorial", lut_nordic_slate),
    ("golden-hour-amber.cube", "TJ NOVA - Golden Hour Amber Glow", lut_golden_hour_amber),
    ("provia-100f-vivid.cube", "TJ NOVA - Provia 100F Slide Vivid", lut_provia_100f_vivid),
    ("matte-editorial-film.cube", "TJ NOVA - Matte Editorial Print", lut_matte_editorial),
]


def write_cube(path: Path, title: str, size: int, fn) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f'TITLE "{title}"',
        f"LUT_3D_SIZE {size}",
        "DOMAIN_MIN 0.0 0.0 0.0",
        "DOMAIN_MAX 1.0 1.0 1.0",
        "",
    ]
    denom = float(size - 1)
    for bi in range(size):
        b = bi / denom
        for gi in range(size):
            g = gi / denom
            for ri in range(size):
                r = ri / denom
                ro, go, bo = fn(r, g, b)
                lines.append(f"{ro:.6f} {go:.6f} {bo:.6f}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def main() -> int:
    out_dir = Path(__file__).resolve().parent.parent / "luts"
    for filename, title, fn in LUT_SPECS:
        target = out_dir / filename
        write_cube(target, title, 17, fn)
        print(f"WROTE: {target.name} ({target.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
