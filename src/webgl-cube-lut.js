/**
 * WebGL2 3D .cube LUT Parser, CPU Trilinear Evaluator & Fragment Shader Pipeline
 *
 * Parses Adobe .cube 3D LUT files into an RGBA8 3D texture and applies
 * hardware trilinear interpolation entirely in the browser (zero server upload).
 * Real-time WebGL adjustment companion: https://photo.tjnova.fun/tools/adjust
 */

export function parseCubeLut(cubeText) {
  let size = 0;
  let title = "Untitled";
  const values = [];

  for (const rawLine of cubeText.split(/\r?\n/)) {
    const line = rawLine.trim();
    if (!line || line.startsWith("#") || line.startsWith("DOMAIN_MIN") || line.startsWith("DOMAIN_MAX")) {
      continue;
    }
    if (line.startsWith("TITLE")) {
      title = line.replace(/^TITLE\s+["']?|["']?$/g, "");
      continue;
    }
    if (line.startsWith("LUT_3D_SIZE")) {
      size = parseInt(line.split(/\s+/)[1], 10);
      continue;
    }
    const parts = line.split(/\s+/);
    if (parts.length === 3) {
      values.push(parseFloat(parts[0]), parseFloat(parts[1]), parseFloat(parts[2]));
    }
  }

  if (!size || values.length !== size * size * size * 3) {
    throw new Error(`Invalid .cube LUT: expected ${size * size * size * 3} floats, got ${values.length}`);
  }

  const rgba = new Uint8Array(size * size * size * 4);
  for (let i = 0, j = 0; i < values.length; i += 3, j += 4) {
    rgba[j] = Math.round(Math.min(1, Math.max(0, values[i])) * 255);
    rgba[j + 1] = Math.round(Math.min(1, Math.max(0, values[i + 1])) * 255);
    rgba[j + 2] = Math.round(Math.min(1, Math.max(0, values[i + 2])) * 255);
    rgba[j + 3] = 255;
  }

  return { title, size, data: rgba };
}

export function applyCubeLutCpu(rgba, lut, intensity = 1.0) {
  const { size, data } = lut;
  const maxIdx = size - 1;
  const s = Math.min(1, Math.max(0, intensity));
  const out = new Uint8ClampedArray(rgba.length);

  const sample = (ri, gi, bi, ch) => data[((bi * size + gi) * size + ri) * 4 + ch];

  for (let i = 0; i < rgba.length; i += 4) {
    const r = (rgba[i] / 255) * maxIdx;
    const g = (rgba[i + 1] / 255) * maxIdx;
    const b = (rgba[i + 2] / 255) * maxIdx;

    const r0 = Math.floor(r), r1 = Math.min(maxIdx, r0 + 1), fr = r - r0;
    const g0 = Math.floor(g), g1 = Math.min(maxIdx, g0 + 1), fg = g - g0;
    const b0 = Math.floor(b), b1 = Math.min(maxIdx, b0 + 1), fb = b - b0;

    for (let ch = 0; ch < 3; ch++) {
      const c000 = sample(r0, g0, b0, ch);
      const c100 = sample(r1, g0, b0, ch);
      const c010 = sample(r0, g1, b0, ch);
      const c110 = sample(r1, g1, b0, ch);
      const c001 = sample(r0, g0, b1, ch);
      const c101 = sample(r1, g0, b1, ch);
      const c011 = sample(r0, g1, b1, ch);
      const c111 = sample(r1, g1, b1, ch);

      const c00 = c000 + (c100 - c000) * fr;
      const c10 = c010 + (c110 - c010) * fr;
      const c01 = c001 + (c101 - c001) * fr;
      const c11 = c011 + (c111 - c011) * fr;

      const c0 = c00 + (c10 - c00) * fg;
      const c1 = c01 + (c11 - c01) * fg;
      const graded = c0 + (c1 - c0) * fb;

      out[i + ch] = Math.round(rgba[i + ch] + (graded - rgba[i + ch]) * s);
    }
    out[i + 3] = rgba[i + 3];
  }
  return out;
}

export const LUT_FRAGMENT_SHADER_GLSL300 = `#version 300 es
precision highp float;
precision highp sampler3D;

uniform sampler2D u_image;
uniform sampler3D u_lut;
uniform float u_lutSize;
uniform float u_intensity;

in vec2 v_texCoord;
out vec4 outColor;

void main() {
  vec4 src = texture(u_image, v_texCoord);
  float scale = (u_lutSize - 1.0) / u_lutSize;
  float offset = 0.5 / u_lutSize;
  vec3 lutCoord = src.rgb * scale + offset;
  vec3 graded = texture(u_lut, lutCoord).rgb;
  outColor = vec4(mix(src.rgb, graded, clamp(u_intensity, 0.0, 1.0)), src.a);
}
`;
