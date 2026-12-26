/**
 * Browser-side Zero-Upload CIE L*a*b* Statistical Color Transfer Engine
 *
 * Implements D65 sRGB <-> CIE L*a*b* conversion and Reinhard et al. (2001)
 * channel mean/standard-deviation color transfer on pixel buffers in memory.
 * Production companion: https://photo.tjnova.fun/tools/tone-transfer
 */

const EPSILON = 1e-6;

function clamp(v, min, max) {
  return Math.min(max, Math.max(min, v));
}

function pivotRgb(v) {
  return v > 0.04045 ? Math.pow((v + 0.055) / 1.055, 2.4) : v / 12.92;
}

function inversePivotRgb(v) {
  return v > 0.0031308 ? 1.055 * Math.pow(v, 1 / 2.4) - 0.055 : v * 12.92;
}

function pivotXyz(v) {
  return v > 0.008856 ? Math.cbrt(v) : 7.787 * v + 16 / 116;
}

function inversePivotXyz(v) {
  const c = v * v * v;
  return c > 0.008856 ? c : (v - 16 / 116) / 7.787;
}

export function rgbToLab(r, g, b) {
  const rr = pivotRgb(r / 255);
  const gg = pivotRgb(g / 255);
  const bb = pivotRgb(b / 255);
  const x = pivotXyz((rr * 0.4124564 + gg * 0.3575761 + bb * 0.1804375) / 0.95047);
  const y = pivotXyz(rr * 0.2126729 + gg * 0.7151522 + bb * 0.072175);
  const z = pivotXyz((rr * 0.0193339 + gg * 0.119192 + bb * 0.9503041) / 1.08883);
  return [116 * y - 16, 500 * (x - y), 200 * (y - z)];
}

export function labToRgb(l, a, b) {
  const y = (l + 16) / 116;
  const x = a / 500 + y;
  const z = y - b / 200;
  const xr = 0.95047 * inversePivotXyz(x);
  const yr = inversePivotXyz(y);
  const zr = 1.08883 * inversePivotXyz(z);
  const rr = xr * 3.2404542 - yr * 1.5371385 - zr * 0.4985314;
  const gg = -xr * 0.969266 + yr * 1.8760108 + zr * 0.041556;
  const bb = xr * 0.0556434 - yr * 0.2040259 + zr * 1.0572252;
  return [
    Math.round(clamp(inversePivotRgb(rr), 0, 1) * 255),
    Math.round(clamp(inversePivotRgb(gg), 0, 1) * 255),
    Math.round(clamp(inversePivotRgb(bb), 0, 1) * 255),
  ];
}

export function computeLabStats(rgba) {
  const count = rgba.length / 4;
  const lab = new Float32Array(count * 3);
  const sum = [0, 0, 0];
  const sumSq = [0, 0, 0];
  for (let i = 0, j = 0; i < rgba.length; i += 4, j += 3) {
    const [L, A, B] = rgbToLab(rgba[i], rgba[i + 1], rgba[i + 2]);
    lab[j] = L;
    lab[j + 1] = A;
    lab[j + 2] = B;
    sum[0] += L; sum[1] += A; sum[2] += B;
    sumSq[0] += L * L; sumSq[1] += A * A; sumSq[2] += B * B;
  }
  const mean = sum.map((v) => v / count);
  const std = sumSq.map((v, k) => Math.sqrt(Math.max(v / count - mean[k] * mean[k], 0.0001)));
  return { lab, mean, std, count };
}

export function transferLabColor(sourceRgba, referenceRgba, intensity = 0.65) {
  const src = computeLabStats(sourceRgba);
  const ref = computeLabStats(referenceRgba);
  const out = new Uint8ClampedArray(sourceRgba.length);
  const s = clamp(intensity, 0, 1);

  for (let i = 0, j = 0; i < sourceRgba.length; i += 4, j += 3) {
    const L_t = clamp((src.lab[j] - src.mean[0]) * (ref.std[0] / (src.std[0] + EPSILON)) + ref.mean[0], 0, 100);
    const A_t = clamp((src.lab[j + 1] - src.mean[1]) * (ref.std[1] / (src.std[1] + EPSILON)) + ref.mean[1], -128, 127);
    const B_t = clamp((src.lab[j + 2] - src.mean[2]) * (ref.std[2] / (src.std[2] + EPSILON)) + ref.mean[2], -128, 127);

    const [r, g, b] = labToRgb(
      src.lab[j] + (L_t - src.lab[j]) * s,
      src.lab[j + 1] + (A_t - src.lab[j + 1]) * s,
      src.lab[j + 2] + (B_t - src.lab[j + 2]) * s
    );
    out[i] = r;
    out[i + 1] = g;
    out[i + 2] = b;
    out[i + 3] = sourceRgba[i + 3];
  }
  return out;
}
