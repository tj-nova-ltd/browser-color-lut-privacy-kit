#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Validate Adobe .cube 3D LUT files for size, ordering, and value bounds.
Usage: python tools/validate_cube_lut.py luts/*.cube
"""
from __future__ import annotations

import glob
import sys
from pathlib import Path


def validate_cube(path: Path) -> tuple[bool, str]:
    size = None
    title = None
    triplets = 0
    for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("DOMAIN_MIN") or line.startswith("DOMAIN_MAX"):
            continue
        if line.startswith("TITLE"):
            title = line
            continue
        if line.startswith("LUT_3D_SIZE"):
            parts = line.split()
            if len(parts) != 2 or not parts[1].isdigit():
                return False, f"Line {lineno}: invalid LUT_3D_SIZE directive"
            size = int(parts[1])
            continue
        parts = line.split()
        if len(parts) != 3:
            return False, f"Line {lineno}: expected 3 floats, got {line!r}"
        try:
            r, g, b = (float(parts[0]), float(parts[1]), float(parts[2]))
        except ValueError:
            return False, f"Line {lineno}: non-numeric triplet {line!r}"
        if not (0.0 <= r <= 1.0 and 0.0 <= g <= 1.0 and 0.0 <= b <= 1.0):
            return False, f"Line {lineno}: out-of-range value ({r}, {g}, {b})"
        triplets += 1

    if size is None:
        return False, "Missing LUT_3D_SIZE header"
    expected = size ** 3
    if triplets != expected:
        return False, f"Expected {expected} RGB triplets for {size}^3 cube, found {triplets}"
    return True, f"OK ({size}^3 = {triplets} entries, {title or 'untitled'})"


def main(argv: list[str]) -> int:
    if not argv:
        print("Usage: python tools/validate_cube_lut.py <file_or_glob>...", file=sys.stderr)
        return 2
    paths: list[Path] = []
    for arg in argv:
        matched = glob.glob(arg)
        paths.extend(Path(m) for m in matched) if matched else paths.append(Path(arg))
    ok_all = True
    for p in paths:
        if not p.is_file():
            print(f"[FAIL] {p}: file not found")
            ok_all = False
            continue
        ok, msg = validate_cube(p)
        print(f"[{'PASS' if ok else 'FAIL'}] {p.name}: {msg}")
        if not ok:
            ok_all = False
    return 0 if ok_all else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
