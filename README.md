<p align="center"><img src="./assets/banner.png" alt="browser-color-lut-privacy-kit banner" width="100%" /></p>

# Browser Color Grading & Zero-Upload CIE L\*a\*b\* + 3D `.cube` LUT Kit

> Client-side browser color grading engine, WebGL2 3D `.cube` LUT shader pipeline, **12 MIT-licensed cinema film `.cube` LUTs**, and an **offline interactive browser lab** — **0 bytes uploaded to any server**.

[![Live Zero-Upload Lab](https://img.shields.io/badge/Live_Demo-Try_in_Browser-e09132)](https://tj-nova-ltd.github.io/browser-color-lut-privacy-kit/)
[![CI](https://github.com/tj-nova-ltd/browser-color-lut-privacy-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/tj-nova-ltd/browser-color-lut-privacy-kit/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-0f766e.svg)](./LICENSE)
[![Photo Studio](https://img.shields.io/badge/Full_App-photo.tjnova.fun-2563eb)](https://photo.tjnova.fun/)

---

## Try It Instantly (Zero Upload)

Open the live browser lab at **[tj-nova-ltd.github.io/browser-color-lut-privacy-kit](https://tj-nova-ltd.github.io/browser-color-lut-privacy-kit/)** (or open `docs/index.html` offline):
- Drop any local photo and drag the **Before / After** split line.
- Switch between all **12 cinema `.cube` LUTs** or load your own `.cube` file.
- Drop any reference film still to run **D65 CIE L\*a\*b\* statistical color transfer** in memory.
- Export the graded PNG or download any `.cube` file for DaVinci Resolve, Premiere Pro, or Lightroom.

---

## Included MIT Cinema `.cube` LUT Pack (12 × 17³)

All 12 LUTs live in [`luts/`](./luts/) and pass Adobe `.cube` v1.0 specification validation:

| Preset File | Look Profile |
|---|---|
| `warm-kodak-2383-print.cube` | Theatrical print contrast with golden highlights & subtle teal shadows |
| `soft-fujifilm-eterna-cinema.cube` | Low-contrast cinema flat curve with clean skin tones |
| `teal-orange-urban-night.cube` | Cool cyan shadows balanced with amber street highlights |
| `portra-400-daylight.cube` | Natural daylight skin warmth with lifted shadow roll-off |
| `cinestill-800t-tungsten.cube` | Cool tungsten night base with warm halation-inspired highlights |
| `ilford-hp5-monochrome.cube` | Red-weighted panchromatic classic black-and-white curve |
| `bleach-bypass-drama.cube` | High-contrast, desaturated silver-retention cinema drama |
| `kodak-gold-200-warm.cube` | Nostalgic sunny warmth with slightly punchy saturation |
| `nordic-slate-minimal.cube` | Clean architectural cool slate with restrained chroma |
| `golden-hour-amber.cube` | Midtone sunset amber glow with gentle highlight roll-off |
| `provia-100f-vivid.cube` | Crisp slide-film contrast and vivid botanical/sky separation |
| `matte-editorial-film.cube` | Lifted organic matte blacks and creamy editorial highlights |

---

## Quick Start (ESM JavaScript)

```js
import fs from "node:fs";
import { transferLabColor } from "./src/lab-tone-transfer.js";
import { parseCubeLut, applyCubeLutCpu, LUT_FRAGMENT_SHADER_GLSL300 } from "./src/webgl-cube-lut.js";

// 1. Parse any Adobe .cube 3D LUT for WebGL2 TEXTURE_3D or CPU trilinear grading
const lut = parseCubeLut(fs.readFileSync("./luts/warm-kodak-2383-print.cube", "utf-8"));
const gradedRgba = applyCubeLutCpu(sourceImageData.data, lut, 0.85);

// 2. Or transfer the exact color mood of any reference frame via CIE L*a*b*
const matchedRgba = transferLabColor(sourceImageData.data, referenceImageData.data, 0.65);
```

### Regenerate or Validate `.cube` LUTs (Zero-Dependency Python)

```bash
python tools/generate_cinema_luts.py
python tools/validate_cube_lut.py luts/*.cube
```

### Run All Tests

```bash
python -m unittest discover -s tests -v
npm test
```

---

## Production Companion

Built and maintained by **TJ NOVA LTD** — powers client-side color grading on **[All-in-One Photo Studio (`photo.tjnova.fun`)](https://photo.tjnova.fun/)**.

## License

MIT License — see [`LICENSE`](./LICENSE).
