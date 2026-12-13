// Standalone TypeScript port of candidate board vision inference,
// iteration 17 TS track. No repo imports, no external dependencies.
// Erasable type syntax only, so Node 22+ type stripping and any
// standard TS compiler or Metro/Babel pipeline can consume it.
//
// Candidate: v14 G36e1a10 point head plus bar head F2e2a275 frozen,
// bar DP single signed observation with pair gamma 2.0, bar margin
// tau 0.55, decline min-conf 0.6, temperature 1.12. Flag cuts are
// candidate-only and development-set derived (iter16 LOSO on
// expanded94): manual priority 0.53, needs-check 0.79; auto priority
// 0.50, needs-check 0.81. Bar escalation cuts manual 0.38, auto 0.35
// (unchanged since iter13). Re-derive all cuts for any model or
// corner-convention change; never reuse across model changes.
//
// Ported from, byte-semantics first:
// - iter14-train/sim-prototype-v14/inference_v14.py (strip geometry,
//   block-average features, per-board standardization, bar crop and
//   neighbor mask, CNN forward, temperature)
// - iter14-train/bar_dp.py CANDIDATE_CONFIG (totals DP)
// - iter3-eval/eval_real.py probs_to_label_space (sign handling)
// - iter16-flags/eval_flags_iter16.py (chosen_prob, bar margin,
//   decline rule, flag tiers, bar escalation)
//
// Input contract: rectified board RGB, 360x270, row-major, 3 bytes
// per pixel. The caller warps the field quad onto (24,20)-(312,250)
// of that canvas (canonical v5 symmetric geometry). Positive player
// in model space is the HIGHER luminance checker set. If the label
// positive player is the darker set, pass positiveIsLighter: false
// and signs flip exactly as the Python harness flips them.
//
// Output contract: counts for 28 strips (0..11 top points left to
// right, 12..23 bottom points left to right, 24 bar positive,
// 25 bar negative, 26 borne off positive, 27 borne off negative;
// signed, class index = count + 8), an internal confidence channel
// per strip (chosen-label probability at temperature 1.12; tray
// strips carry 1.0 by harness convention because borne off is DP
// slack, not a read), review flags for strips 0..25, and a decline
// routing state. Confidence values are internal ordering signals
// only. They are underconfident and must never be displayed as a
// chance of correctness, and sum(1 - p) must never be displayed as
// expected corrections. Mandatory Board/Photo review is retained:
// declined routes into review, never to silent acceptance, and
// unflagged never means verified. No em dashes.

export const BOARD_W = 360;
export const BOARD_H = 270;
export const STRIP_W = 48;
export const STRIP_H = 112;
export const FEAT_W = 12;
export const FEAT_H = 28;
export const FEAT_DIM = FEAT_W * FEAT_H * 3; // 1008
export const N_STRIPS = 28;
export const N_CLASSES = 17;
export const LABEL_OFFSET = 8;

export const TEMPERATURE = 1.12;
export const DECLINE_MIN_CONF = 0.6;
export const BAR_MARGIN_TAU = 0.55;
export const BAR_PAIR_GAMMA = 2.0;

export type CornerMode = 'manual' | 'auto';
export type FlagTier = 'priority-check' | 'needs-check';

export interface FlagCuts {
  priority: number;
  needsCheck: number;
  barEscalation: number;
}

// Candidate-only, development-set derived. Manual is the handheld
// product pair; auto covers broadcast or upright auto-corner reads.
export const FLAG_CUTS: Record<CornerMode, FlagCuts> = {
  manual: { priority: 0.53, needsCheck: 0.79, barEscalation: 0.38 },
  auto: { priority: 0.5, needsCheck: 0.81, barEscalation: 0.35 },
};

const POINT_CENTERS_X: number[] = [
  ...Array.from({ length: 6 }, (_, i) => 38 + 22 * i),
  ...Array.from({ length: 6 }, (_, i) => 188 + 22 * i),
];
const BAR_X = 168;
const TRAY_X = 326;

interface StripBox {
  cx: number;
  y0: number;
  y1: number;
  flip: boolean;
}

function stripBoxes(): StripBox[] {
  const boxes: StripBox[] = [];
  for (const cx of POINT_CENTERS_X) boxes.push({ cx, y0: 20, y1: 132, flip: false });
  for (const cx of POINT_CENTERS_X) boxes.push({ cx, y0: 138, y1: 250, flip: true });
  // Dedicated bar crop: vertically centered (79..191), both halves.
  // The negative half is flipped vertically, as in Python.
  boxes.push({ cx: BAR_X, y0: 79, y1: 191, flip: false });
  boxes.push({ cx: BAR_X, y0: 79, y1: 191, flip: true });
  boxes.push({ cx: TRAY_X, y0: 20, y1: 132, flip: false });
  boxes.push({ cx: TRAY_X, y0: 138, y1: 250, flip: true });
  return boxes;
}

const BOXES: StripBox[] = stripBoxes();

export interface ExtractOptions {
  dx?: number;
  dy?: number;
  // Per-strip integer offsets, length 28, added on top of dx/dy.
  stripOffsets?: ReadonlyArray<readonly [number, number]>;
}

function clampInt(v: number, lo: number, hi: number): number {
  return v < lo ? lo : v > hi ? hi : v;
}

// Rectified strip crops, 4x4 block-averaged to 12x28 RGB, then
// per-board per-channel standardization stored back as uint8, then
// bar neighbor columns masked to neutral 128. Mirrors
// inference_v14.extract_features, including its two truncations to
// uint8 (after block averaging and after standardization) and its
// edge padding (implemented here as coordinate clamping).
export function extractFeatures(
  rgb: Uint8Array | Uint8ClampedArray,
  options?: ExtractOptions,
): Uint8Array {
  if (rgb.length !== BOARD_W * BOARD_H * 3) {
    throw new Error(
      `expected rectified board RGB length ${BOARD_W * BOARD_H * 3}, got ${rgb.length}`,
    );
  }
  const dx = options?.dx ?? 0;
  const dy = options?.dy ?? 0;
  const feats = new Uint8Array(N_STRIPS * FEAT_DIM);
  for (let s = 0; s < N_STRIPS; s++) {
    const box = BOXES[s];
    let ox = dx;
    let oy = dy;
    const off = options?.stripOffsets?.[s];
    if (off) {
      ox += off[0];
      oy += off[1];
    }
    ox = clampInt(Math.trunc(ox), -31, 31);
    oy = clampInt(Math.trunc(oy), -31, 31);
    const x0 = box.cx - STRIP_W / 2 + ox;
    for (let fy = 0; fy < FEAT_H; fy++) {
      for (let fx = 0; fx < FEAT_W; fx++) {
        let r = 0;
        let g = 0;
        let b = 0;
        for (let py = 0; py < 4; py++) {
          const rowInCrop = fy * 4 + py;
          const srcRow = box.flip ? STRIP_H - 1 - rowInCrop : rowInCrop;
          const y = clampInt(box.y0 + oy + srcRow, 0, BOARD_H - 1);
          const rowBase = y * BOARD_W * 3;
          for (let px = 0; px < 4; px++) {
            const x = clampInt(x0 + fx * 4 + px, 0, BOARD_W - 1);
            const idx = rowBase + x * 3;
            r += rgb[idx];
            g += rgb[idx + 1];
            b += rgb[idx + 2];
          }
        }
        const o = (s * FEAT_H * FEAT_W + fy * FEAT_W + fx) * 3;
        // Python: mean over the 4x4 block, stored as uint8 (truncate).
        feats[o] = Math.trunc(r / 16);
        feats[o + 1] = Math.trunc(g / 16);
        feats[o + 2] = Math.trunc(b / 16);
      }
    }
  }
  // Per-board channel standardization. Population std, floored at 8,
  // rescaled to std 45 around 128, clipped, truncated to uint8.
  // Arithmetic emulates the Python float32 pipeline with Math.fround
  // and sequential accumulation in row-major order per channel.
  // That is not pedantry: in float64 the standardized value for a
  // repeated feature byte can land exactly on an integer boundary
  // that float32 rounding puts just below, flipping every occurrence
  // of that byte by 1 LSB (observed on 7 of 53 parity boards, up to
  // 123 bytes on one board, enough to move logits by 0.028). The
  // float32 emulation makes feature bytes byte-identical.
  const f32 = Math.fround;
  const n = N_STRIPS * FEAT_H * FEAT_W;
  const mean = [0, 0, 0];
  const scale = [0, 0, 0];
  for (let c = 0; c < 3; c++) {
    let sum = 0; // integer sum, exact in float64 and in float32
    for (let i = 0; i < n; i++) sum += feats[i * 3 + c];
    mean[c] = f32(sum / n);
    let varSum = 0;
    for (let i = 0; i < n; i++) {
      const dev = f32(feats[i * 3 + c] - mean[c]);
      varSum = f32(varSum + f32(dev * dev));
    }
    const std = Math.max(f32(Math.sqrt(f32(varSum / n))), 8.0);
    scale[c] = f32(45.0 / std);
  }
  for (let i = 0; i < n; i++) {
    for (let c = 0; c < 3; c++) {
      const v = f32(128.0 + f32(f32(feats[i * 3 + c] - mean[c]) * scale[c]));
      feats[i * 3 + c] = Math.trunc(v < 0 ? 0 : v > 255 ? 255 : v);
    }
  }
  // Masked neighbor zones for bar strips only: adjacent point centers
  // are 20 px from the bar center, inside this 48 px crop.
  for (const s of [24, 25]) {
    for (let fy = 0; fy < FEAT_H; fy++) {
      for (const fx of [0, 1, 2, 9, 10, 11]) {
        const o = (s * FEAT_H * FEAT_W + fy * FEAT_W + fx) * 3;
        feats[o] = 128;
        feats[o + 1] = 128;
        feats[o + 2] = 128;
      }
    }
  }
  return feats;
}

// ------------------------------------------------------------------
// Weights. JSON shape produced by export_weights.py: nested arrays,
// row-major [in][out] for matrices. prepareWeights flattens and
// validates once; the reader then runs allocation-light.

export interface HeadWeightsJson {
  cw1: number[][];
  cb1: number[];
  cw2: number[][];
  cb2: number[];
  cw3: number[][];
  cb3: number[];
  w4: number[][];
  b4: number[];
  w5: number[][];
  b5: number[];
}

export interface WeightsJson {
  meta?: unknown;
  point: HeadWeightsJson;
  bar: HeadWeightsJson;
}

export interface PreparedHead {
  cw1: Float32Array;
  cb1: Float32Array;
  cw2: Float32Array;
  cb2: Float32Array;
  cw3: Float32Array;
  cb3: Float32Array;
  w4: Float32Array;
  b4: Float32Array;
  w5: Float32Array;
  b5: Float32Array;
}

export interface PreparedWeights {
  point: PreparedHead;
  bar: PreparedHead;
}

const EXPECTED_SHAPES: Record<string, [number, number]> = {
  cw1: [27, 20],
  cb1: [20, 1],
  cw2: [240, 28],
  cb2: [28, 1],
  cw3: [84, 28],
  cb3: [28, 1],
  w4: [784, 112],
  b4: [112, 1],
  w5: [112, 17],
  b5: [17, 1],
};

function flattenChecked(
  headName: string,
  key: string,
  value: number[] | number[][],
): Float32Array {
  const [rows, cols] = EXPECTED_SHAPES[key];
  const flat: number[] = [];
  if (cols === 1) {
    const arr = value as number[];
    if (!Array.isArray(arr) || arr.length !== rows) {
      throw new Error(`${headName}.${key}: expected length ${rows}`);
    }
    for (const v of arr) flat.push(v);
  } else {
    const arr = value as number[][];
    if (!Array.isArray(arr) || arr.length !== rows) {
      throw new Error(`${headName}.${key}: expected ${rows} rows`);
    }
    for (const row of arr) {
      if (!Array.isArray(row) || row.length !== cols) {
        throw new Error(`${headName}.${key}: expected ${cols} cols per row`);
      }
      for (const v of row) flat.push(v);
    }
  }
  for (const v of flat) {
    if (!Number.isFinite(v)) throw new Error(`${headName}.${key}: non-finite weight`);
  }
  return Float32Array.from(flat);
}

function prepareHead(name: string, head: HeadWeightsJson): PreparedHead {
  return {
    cw1: flattenChecked(name, 'cw1', head.cw1),
    cb1: flattenChecked(name, 'cb1', head.cb1),
    cw2: flattenChecked(name, 'cw2', head.cw2),
    cb2: flattenChecked(name, 'cb2', head.cb2),
    cw3: flattenChecked(name, 'cw3', head.cw3),
    cb3: flattenChecked(name, 'cb3', head.cb3),
    w4: flattenChecked(name, 'w4', head.w4),
    b4: flattenChecked(name, 'b4', head.b4),
    w5: flattenChecked(name, 'w5', head.w5),
    b5: flattenChecked(name, 'b5', head.b5),
  };
}

export function prepareWeights(weights: WeightsJson): PreparedWeights {
  return {
    point: prepareHead('point', weights.point),
    bar: prepareHead('bar', weights.bar),
  };
}

// ------------------------------------------------------------------
// CNN forward, one strip at a time. Architecture (20/28/28/112):
// conv 3x3 stride (1,2) over 28x12x3, zero padded. Window cx
// covers feature columns 2cx..2cx+2 (the last window reaches the
// zero pad at column 12). The Python docstring says centers at
// 0,2,4,6,8,10, but _im2col2d slices the padded array from column
// 1, so the trained semantics are the offset windows ported here;
// parity tests pin this. zoned width pooling over conv
// columns (left max, center max, center mean, right max) giving
// 80 channels; 1D conv k=3 along height to 28, again to 28; flatten
// 784, hidden 112 ReLU, 17 logits. Kernel row order matches the
// Python im2col layout: cw1 rows are (dy, dx, channel), cw2/cw3 rows
// are (height offset, channel), w4 rows are (height, channel).
// Arithmetic is float64 over float32 weights; Python runs float32.
// Parity tolerance is stated in RESULTS-ts-iter17.md.

const C1 = 20;
const C2 = 28;
const C3 = 28;
const HIDDEN = 112;
const CONV_W = 6;

export function forwardStripLogits(
  head: PreparedHead,
  feats: Uint8Array,
  strip: number,
  outLogits: Float64Array,
): void {
  const base = strip * FEAT_DIM;
  const acc = new Float64Array(112);
  // h1: 28 x 6 x 20, ReLU.
  const h1 = new Float64Array(FEAT_H * CONV_W * C1);
  for (let y = 0; y < FEAT_H; y++) {
    for (let cx = 0; cx < CONV_W; cx++) {
      for (let o = 0; o < C1; o++) acc[o] = head.cb1[o];
      for (let dy = -1; dy <= 1; dy++) {
        const yy = y + dy;
        if (yy < 0 || yy >= FEAT_H) continue;
        for (let dx = -1; dx <= 1; dx++) {
          const xx = cx * 2 + dx + 1;
          if (xx < 0 || xx >= FEAT_W) continue;
          const pix = base + (yy * FEAT_W + xx) * 3;
          const kRow = ((dy + 1) * 3 + (dx + 1)) * 3;
          for (let ch = 0; ch < 3; ch++) {
            const v = feats[pix + ch] / 127.5 - 1.0;
            const wBase = (kRow + ch) * C1;
            for (let o = 0; o < C1; o++) acc[o] += v * head.cw1[wBase + o];
          }
        }
      }
      const dst = (y * CONV_W + cx) * C1;
      for (let o = 0; o < C1; o++) h1[dst + o] = acc[o] > 0 ? acc[o] : 0;
    }
  }
  // Zoned pooling: pooled 28 x 80 = [maxLeft, maxCenter, meanCenter,
  // maxRight], each 20 channels.
  const pooled = new Float64Array(FEAT_H * 4 * C1);
  for (let y = 0; y < FEAT_H; y++) {
    for (let zone = 0; zone < 3; zone++) {
      const c0 = zone * 2;
      for (let o = 0; o < C1; o++) {
        const a = h1[(y * CONV_W + c0) * C1 + o];
        const b = h1[(y * CONV_W + c0 + 1) * C1 + o];
        const mx = a > b ? a : b;
        if (zone === 0) pooled[y * 80 + o] = mx;
        else if (zone === 2) pooled[y * 80 + 60 + o] = mx;
        else {
          pooled[y * 80 + 20 + o] = mx;
          pooled[y * 80 + 40 + o] = (a + b) / 2;
        }
      }
    }
  }
  // h2: 28 x 28, 1D conv k=3 over pooled 80 channels, ReLU.
  const h2 = new Float64Array(FEAT_H * C2);
  for (let y = 0; y < FEAT_H; y++) {
    for (let o = 0; o < C2; o++) acc[o] = head.cb2[o];
    for (let k = 0; k < 3; k++) {
      const yy = y + k - 1;
      if (yy < 0 || yy >= FEAT_H) continue;
      for (let ch = 0; ch < 80; ch++) {
        const v = pooled[yy * 80 + ch];
        if (v === 0) continue;
        const wBase = (k * 80 + ch) * C2;
        for (let o = 0; o < C2; o++) acc[o] += v * head.cw2[wBase + o];
      }
    }
    for (let o = 0; o < C2; o++) h2[y * C2 + o] = acc[o] > 0 ? acc[o] : 0;
  }
  // h3: 28 x 28, 1D conv k=3 over h2, ReLU.
  const h3 = new Float64Array(FEAT_H * C3);
  for (let y = 0; y < FEAT_H; y++) {
    for (let o = 0; o < C3; o++) acc[o] = head.cb3[o];
    for (let k = 0; k < 3; k++) {
      const yy = y + k - 1;
      if (yy < 0 || yy >= FEAT_H) continue;
      for (let ch = 0; ch < C2; ch++) {
        const v = h2[yy * C2 + ch];
        if (v === 0) continue;
        const wBase = (k * C2 + ch) * C3;
        for (let o = 0; o < C3; o++) acc[o] += v * head.cw3[wBase + o];
      }
    }
    for (let o = 0; o < C3; o++) h3[y * C3 + o] = acc[o] > 0 ? acc[o] : 0;
  }
  // Hidden 112 ReLU, then 17 logits.
  const h4 = new Float64Array(HIDDEN);
  for (let o = 0; o < HIDDEN; o++) h4[o] = head.b4[o];
  for (let i = 0; i < FEAT_H * C3; i++) {
    const v = h3[i];
    if (v === 0) continue;
    const wBase = i * HIDDEN;
    for (let o = 0; o < HIDDEN; o++) h4[o] += v * head.w4[wBase + o];
  }
  for (let o = 0; o < HIDDEN; o++) if (h4[o] < 0) h4[o] = 0;
  for (let o = 0; o < N_CLASSES; o++) outLogits[o] = head.b5[o];
  for (let i = 0; i < HIDDEN; i++) {
    const v = h4[i];
    if (v === 0) continue;
    const wBase = i * N_CLASSES;
    for (let o = 0; o < N_CLASSES; o++) outLogits[o] += v * head.w5[wBase + o];
  }
}

function softmaxRow(logits: Float64Array, out: Float64Array, outOffset: number): void {
  let mx = -Infinity;
  for (let i = 0; i < N_CLASSES; i++) if (logits[i] > mx) mx = logits[i];
  let sum = 0;
  for (let i = 0; i < N_CLASSES; i++) {
    const e = Math.exp(logits[i] - mx);
    out[outOffset + i] = e;
    sum += e;
  }
  for (let i = 0; i < N_CLASSES; i++) out[outOffset + i] /= sum;
}

// Raw (untempered) probabilities, 28x17 row-major, model space.
// Point head reads all 28 strips; bar head reads strips 24 and 25
// and their averaged signed distribution replaces both, exactly as
// predict_probs_raw. Tray strips keep the point head read.
export function predictProbsRaw(
  weights: PreparedWeights,
  feats: Uint8Array,
): Float64Array {
  const probs = new Float64Array(N_STRIPS * N_CLASSES);
  const logits = new Float64Array(N_CLASSES);
  for (let s = 0; s < N_STRIPS; s++) {
    forwardStripLogits(weights.point, feats, s, logits);
    softmaxRow(logits, probs, s * N_CLASSES);
  }
  const barA = new Float64Array(N_CLASSES);
  const barB = new Float64Array(N_CLASSES);
  forwardStripLogits(weights.bar, feats, 24, logits);
  softmaxRow(logits, barA, 0);
  forwardStripLogits(weights.bar, feats, 25, logits);
  softmaxRow(logits, barB, 0);
  for (let i = 0; i < N_CLASSES; i++) {
    const avg = (barA[i] + barB[i]) / 2;
    probs[24 * N_CLASSES + i] = avg;
    probs[25 * N_CLASSES + i] = avg;
  }
  return probs;
}

// Temperature scaling p^(1/T) renormalized, per row. Python floors
// probabilities at 1e-12 in float64 before the power; same here.
export function applyTemperature(
  probs: Float64Array,
  temperature: number = TEMPERATURE,
): Float64Array {
  const out = new Float64Array(probs.length);
  const rows = probs.length / N_CLASSES;
  for (let r = 0; r < rows; r++) {
    let sum = 0;
    for (let i = 0; i < N_CLASSES; i++) {
      const q = Math.pow(Math.max(probs[r * N_CLASSES + i], 1e-12), 1.0 / temperature);
      out[r * N_CLASSES + i] = q;
      sum += q;
    }
    for (let i = 0; i < N_CLASSES; i++) out[r * N_CLASSES + i] /= sum;
  }
  return out;
}

export function predictProbs(
  weights: PreparedWeights,
  feats: Uint8Array,
): Float64Array {
  return applyTemperature(predictProbsRaw(weights, feats));
}

// Model space to label-positive space. Sign +1 (label positive is
// the lighter set) is identity. Sign -1 reverses every class axis
// and swaps the bar pair and tray pair, exactly as the harness.
// Note the inherited quirk this preserves: both bar strips hold the
// same averaged distribution in model space, so after the swap and
// reverse, the chosen probability read off strip 25 for a negative
// bar count b is q(+b) in model space, not q(-b). Flag cuts and the
// decline rule were derived against this exact chosen_prob
// definition, so the port keeps it and flags it here rather than
// silently fixing it. Re-derive cuts if this is ever corrected.
export function probsToLabelSpace(
  probs: Float64Array,
  positiveIsLighter: boolean,
): Float64Array {
  if (positiveIsLighter) return Float64Array.from(probs);
  const out = new Float64Array(probs.length);
  for (let s = 0; s < N_STRIPS; s++) {
    for (let i = 0; i < N_CLASSES; i++) {
      out[s * N_CLASSES + i] = probs[s * N_CLASSES + (N_CLASSES - 1 - i)];
    }
  }
  for (const [dst, src] of [[24, 25], [25, 24], [26, 27], [27, 26]] as const) {
    for (let i = 0; i < N_CLASSES; i++) {
      out[dst * N_CLASSES + i] = probs[src * N_CLASSES + (N_CLASSES - 1 - i)];
    }
  }
  return out;
}

// ------------------------------------------------------------------
// Bar-aware totals DP, candidate config only: single signed bar
// observation log q(a - b) with matched-pair penalty gamma 2.0.
// Point strips maximize summed log prob subject to each side
// totaling at most 15; borne off is the slack remainder. Tie
// breaking matches numpy argmax (first maximum) and the Python loop
// order (a ascending, then b ascending, then pos-major flat index,
// strictly-greater replacement), so exact ties decode identically.

export interface DecodeResult {
  counts: number[]; // 28 signed counts, tray filled with slack
  chosenProb: number[]; // 28, tray 1.0 by harness convention
}

export function decodeBarDp(probsLabel: Float64Array): DecodeResult {
  if (probsLabel.length !== N_STRIPS * N_CLASSES) {
    throw new Error(`expected probs length ${N_STRIPS * N_CLASSES}`);
  }
  const logp = new Float64Array(probsLabel.length);
  for (let i = 0; i < probsLabel.length; i++) {
    logp[i] = Math.log(Math.max(probsLabel[i], 1e-12));
  }
  const NEG = -1e18;
  // dp[pos][neg], choices[strip][pos][neg] as signed count.
  let dp = new Float64Array(16 * 16).fill(NEG);
  dp[0] = 0;
  const choices = new Int8Array(24 * 16 * 16);
  for (let s = 0; s < 24; s++) {
    const next = new Float64Array(16 * 16).fill(NEG);
    for (let pos = 0; pos < 16; pos++) {
      for (let neg = 0; neg < 16; neg++) {
        let bestVal = NEG;
        let bestCount = -8;
        for (let c = -8; c <= 8; c++) {
          const dpos = c > 0 ? c : 0;
          const dneg = c < 0 ? -c : 0;
          if (pos < dpos || neg < dneg) continue;
          const prev = dp[(pos - dpos) * 16 + (neg - dneg)];
          if (prev === NEG) continue;
          const val = prev + logp[s * N_CLASSES + c + LABEL_OFFSET];
          if (val > bestVal) {
            bestVal = val;
            bestCount = c;
          }
        }
        next[pos * 16 + neg] = bestVal;
        choices[(s * 16 + pos) * 16 + neg] = bestCount;
      }
    }
    dp = next;
  }
  let bestScore = NEG;
  let bestA = 0;
  let bestB = 0;
  let bestPos = 0;
  let bestNeg = 0;
  for (let a = 0; a <= 8; a++) {
    for (let b = 0; b <= 8; b++) {
      const barScore =
        logp[24 * N_CLASSES + LABEL_OFFSET + a - b] -
        BAR_PAIR_GAMMA * Math.min(a, b);
      // Flat argmax over pos in 0..15-a, neg in 0..15-b, pos-major.
      let flatBest = NEG;
      let flatPos = 0;
      let flatNeg = 0;
      for (let pos = 0; pos <= 15 - a; pos++) {
        for (let neg = 0; neg <= 15 - b; neg++) {
          const val = dp[pos * 16 + neg] + barScore;
          if (val > flatBest) {
            flatBest = val;
            flatPos = pos;
            flatNeg = neg;
          }
        }
      }
      if (flatBest > bestScore) {
        bestScore = flatBest;
        bestA = a;
        bestB = b;
        bestPos = flatPos;
        bestNeg = flatNeg;
      }
    }
  }
  const counts = new Array<number>(N_STRIPS).fill(0);
  let p = bestPos;
  let q = bestNeg;
  for (let s = 23; s >= 0; s--) {
    const c = choices[(s * 16 + p) * 16 + q];
    counts[s] = c;
    if (c > 0) p -= c;
    else if (c < 0) q += c;
  }
  counts[24] = bestA;
  counts[25] = bestB === 0 ? 0 : -bestB;
  counts[26] = 15 - bestPos - bestA;
  const negSlack = 15 - bestNeg - bestB;
  counts[27] = negSlack === 0 ? 0 : -negSlack;
  const chosenProb = new Array<number>(N_STRIPS).fill(1.0);
  for (let s = 0; s < 26; s++) {
    chosenProb[s] = probsLabel[s * N_CLASSES + counts[s] + LABEL_OFFSET];
  }
  return { counts, chosenProb };
}

// ------------------------------------------------------------------
// Flags, decline, and the assembled reader result.

export interface StripFlag {
  strip: number; // 0..25
  tier: FlagTier;
  queueRank: number; // 0-based correction order
}

export interface StripRead {
  strip: number;
  count: number;
  // Internal confidence channel: chosen-label probability at
  // temperature 1.12. Ordering signal only, never display.
  confidence: number;
  flagTier: FlagTier | null;
}

export interface ReaderResult {
  readerId: 'strip-v14-bardp';
  counts: number[]; // 28 signed counts in label space
  // Confidence channel per strip, 28 entries, tray 1.0 (slack).
  confidence: number[];
  strips: StripRead[]; // strips 0..25 with flag tiers
  flags: StripFlag[]; // priority first, least confident first
  // Decline is a routing state into mandatory review, never an
  // acceptance and never an error. Current decline rate on real
  // frames is 100 percent; that is expected, not a failure.
  declined: boolean;
  declineReasons: Array<'min-conf' | 'bar-margin'>;
  minChosenProb: number; // strips 0..25, internal only
  barMargin: number; // top-two gap of signed bar observation
  barDecodedNetProb: number; // q(a - b), internal only
  barEscalated: boolean;
  // Both bar halves always need explicit confirmation at any score.
  barReviewRequired: true;
  reviewRequired: true;
  cornerMode: CornerMode;
}

// Flag assignment: priority when chosen prob below the priority cut,
// needs-check below the needs-check cut. Both bar halves are always
// flagged at needs-check or above (standing always-confirm rule);
// when the decoded-net bar score falls below the escalation cut both
// bar halves escalate to priority. Escalation only orders attention.
export function assignFlags(
  chosenProb: number[],
  barDecodedNetProb: number,
  cornerMode: CornerMode,
): { flags: StripFlag[]; tiers: Array<FlagTier | null>; barEscalated: boolean } {
  const cuts = FLAG_CUTS[cornerMode];
  const barEscalated = barDecodedNetProb < cuts.barEscalation;
  const tiers: Array<FlagTier | null> = new Array(26).fill(null);
  for (let s = 0; s < 26; s++) {
    const conf = chosenProb[s];
    if (conf < cuts.priority) tiers[s] = 'priority-check';
    else if (conf < cuts.needsCheck) tiers[s] = 'needs-check';
  }
  for (const s of [24, 25]) {
    if (barEscalated) tiers[s] = 'priority-check';
    else if (tiers[s] === null) tiers[s] = 'needs-check';
  }
  const flagged = [];
  for (let s = 0; s < 26; s++) {
    const tier = tiers[s];
    if (tier !== null) flagged.push({ strip: s, tier, conf: chosenProb[s] });
  }
  flagged.sort((x, y) => {
    if (x.tier !== y.tier) return x.tier === 'priority-check' ? -1 : 1;
    if (x.conf !== y.conf) return x.conf - y.conf;
    return x.strip - y.strip;
  });
  const flags = flagged.map((f, i) => ({
    strip: f.strip,
    tier: f.tier,
    queueRank: i,
  }));
  return { flags, tiers, barEscalated };
}

export interface AnalyzeOptions {
  cornerMode?: CornerMode;
  // True when the label positive player is the lighter checker set.
  positiveIsLighter?: boolean;
  extract?: ExtractOptions;
}

// Full candidate read of one rectified board. The result is a
// prefill for mandatory Board/Photo review, never an import.
export function analyzeBoard(
  weights: PreparedWeights,
  rgb: Uint8Array | Uint8ClampedArray,
  options?: AnalyzeOptions,
): ReaderResult {
  const cornerMode = options?.cornerMode ?? 'manual';
  const positiveIsLighter = options?.positiveIsLighter ?? true;
  const feats = extractFeatures(rgb, options?.extract);
  const probsModel = predictProbs(weights, feats);
  const probsLabel = probsToLabelSpace(probsModel, positiveIsLighter);
  const { counts, chosenProb } = decodeBarDp(probsLabel);
  // Bar margin: top-two gap of the single signed bar observation
  // (label-space strip 24 distribution).
  let top1 = -1;
  let top2 = -1;
  for (let i = 0; i < N_CLASSES; i++) {
    const v = probsLabel[24 * N_CLASSES + i];
    if (v > top1) {
      top2 = top1;
      top1 = v;
    } else if (v > top2) {
      top2 = v;
    }
  }
  const barMargin = top1 - top2;
  const barDecodedNetProb =
    probsLabel[24 * N_CLASSES + LABEL_OFFSET + counts[24] + counts[25]];
  let minChosenProb = Infinity;
  for (let s = 0; s < 26; s++) {
    if (chosenProb[s] < minChosenProb) minChosenProb = chosenProb[s];
  }
  const declineReasons: Array<'min-conf' | 'bar-margin'> = [];
  if (minChosenProb < DECLINE_MIN_CONF) declineReasons.push('min-conf');
  if (barMargin < BAR_MARGIN_TAU) declineReasons.push('bar-margin');
  const { flags, tiers, barEscalated } = assignFlags(
    chosenProb,
    barDecodedNetProb,
    cornerMode,
  );
  const strips: StripRead[] = [];
  for (let s = 0; s < 26; s++) {
    strips.push({
      strip: s,
      count: counts[s],
      confidence: chosenProb[s],
      flagTier: tiers[s],
    });
  }
  return {
    readerId: 'strip-v14-bardp',
    counts,
    confidence: chosenProb,
    strips,
    flags,
    declined: declineReasons.length > 0,
    declineReasons,
    minChosenProb,
    barMargin,
    barDecodedNetProb,
    barEscalated,
    barReviewRequired: true,
    reviewRequired: true,
    cornerMode,
  };
}
