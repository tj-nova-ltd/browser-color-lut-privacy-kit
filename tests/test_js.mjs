import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { rgbToLab, labToRgb, transferLabColor } from "../src/lab-tone-transfer.js";
import { parseCubeLut, applyCubeLutCpu, LUT_FRAGMENT_SHADER_GLSL300 } from "../src/webgl-cube-lut.js";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const LUTS_DIR = path.resolve(__dirname, "..", "luts");

test("sRGB <-> CIE L*a*b* roundtrip stays within +/-1 channel unit", () => {
  const samples = [
    [0, 0, 0],
    [255, 255, 255],
    [224, 145, 50],
    [32, 118, 128],
    [186, 82, 64],
    [128, 128, 128],
  ];
  for (const [r, g, b] of samples) {
    const [L, A, B] = rgbToLab(r, g, b);
    const [r2, g2, b2] = labToRgb(L, A, B);
    assert.ok(Math.abs(r - r2) <= 1, `R mismatch ${r} vs ${r2}`);
    assert.ok(Math.abs(g - g2) <= 1, `G mismatch ${g} vs ${g2}`);
    assert.ok(Math.abs(b - b2) <= 1, `B mismatch ${b} vs ${b2}`);
  }
});

test("transferLabColor shifts target pixels toward warmer reference while preserving alpha", () => {
  const coolSrc = new Uint8ClampedArray([
    60, 110, 160, 255,
    80, 130, 180, 200,
    40, 90, 140, 128,
  ]);
  const warmRef = new Uint8ClampedArray([
    210, 140, 70, 255,
    230, 160, 90, 255,
    190, 120, 60, 255,
  ]);
  const out = transferLabColor(coolSrc, warmRef, 0.85);
  assert.equal(out.length, coolSrc.length);
  assert.ok(out[0] > coolSrc[0], "Expected red channel to warm up");
  assert.equal(out[7], 200, "Alpha channel must be preserved");
  assert.equal(out[11], 128, "Alpha channel must be preserved");
});

test("all 12 .cube files parse and run CPU trilinear LUT grading", () => {
  const files = fs.readdirSync(LUTS_DIR).filter((f) => f.endsWith(".cube")).sort();
  assert.equal(files.length, 12);
  const px = new Uint8ClampedArray([120, 140, 160, 255, 220, 180, 130, 255]);
  for (const f of files) {
    const txt = fs.readFileSync(path.join(LUTS_DIR, f), "utf-8");
    const lut = parseCubeLut(txt);
    assert.equal(lut.size, 17);
    assert.equal(lut.data.length, 17 * 17 * 17 * 4);
    const graded = applyCubeLutCpu(px, lut, 0.8);
    assert.equal(graded.length, px.length);
    assert.equal(graded[3], 255);
  }
  assert.match(LUT_FRAGMENT_SHADER_GLSL300, /sampler3D u_lut/);
});
