/* eslint-disable max-params -- renderer and crop helpers take explicit geometric coordinates */
import type { Player } from '../../src/lib/game/types';
import type { Corners, Point } from './geometry';
import type { BoardPosition, Scenario, Split } from './positions';
import { Buffer } from 'node:buffer';
import sharp from 'sharp';
import { inverse, project, random, squareToQuad } from './geometry';
import { fixturePosition, simulatePosition } from './positions';

type Theme = { name: string; field: string; frame: string; triangles: [string, string]; white: string; black: string };
const themes: Record<Split, Theme[]> = {
  train: [
    { name: 'walnut', field: '#BFA57F', frame: '#59321D', triangles: ['#733E32', '#E3D5AC'], white: '#FAEAD0', black: '#342A27' },
    { name: 'slate', field: '#638085', frame: '#263C43', triangles: ['#A0B2B0', '#334C56'], white: '#E2E6DB', black: '#171D2A' },
    { name: 'burgundy', field: '#AB8271', frame: '#4E2429', triangles: ['#6C3141', '#D6BBA2'], white: '#E6C985', black: '#211A2B' },
  ],
  validation: [
    { name: 'olive', field: '#97A08A', frame: '#393D2D', triangles: ['#596449', '#CFCCB4'], white: '#F7ECC8', black: '#403228' },
    { name: 'copper', field: '#CDA68B', frame: '#674035', triangles: ['#7D4A43', '#F1DDBF'], white: '#E2EEE9', black: '#2A3C4B' },
  ],
  test: [
    { name: 'navy-ivory', field: '#A7B5BC', frame: '#233147', triangles: ['#536D95', '#F1E7CA'], white: '#FFF3DA', black: '#322433' },
    { name: 'ochre', field: '#C8AD69', frame: '#574F33', triangles: ['#937C4D', '#E4D5AA'], white: '#F1E6C6', black: '#1C353C' },
  ],
};
export type CheckerLabel = {
  point: number | 'white-bar' | 'black-bar';
  player: Player;
  center: Point;
  radiusX: number;
  radiusY: number;
  visible: boolean;
  overlaps: boolean;
};
export type SampleMetadata = {
  version: 1;
  seed: number;
  split: Split;
  theme: string;
  scenario: Scenario;
  source: 'legal-simulation' | 'constructed-fixture';
  width: number;
  height: number;
  corners: Corners;
  barRatio: number;
  boardAspect: number;
  position: BoardPosition;
  checkers: CheckerLabel[];
  recoverable: boolean;
  warnings: string[];
  image: string;
};

function rgb(hex: string): number[] {
  return [1, 3, 5].map(start => Number.parseInt(hex.slice(start, start + 2), 16));
}
function shade(hex: string, factor: number): string {
  return `rgb(${rgb(hex).map(v => Math.round(Math.min(255, Math.max(0, v * factor)))).join(',')})`;
}

/** Render SVG independently of app drawing code so shared renderer bugs cannot hide errors. */
function boardSvg(p: BoardPosition, theme: Theme, width: number, height: number, rng: () => number, scenario: Scenario, finish: Finish = 'polished') {
  const barRatio = 0.08;
  const bar = width * barRatio;
  const column = (width - bar) / 12;
  const radius = column * (0.42 + rng() * 0.045);
  const labels: Array<CheckerLabel & { sourceCenter: Point }> = [];
  const elements = [`<rect width="${width}" height="${height}" fill="${theme.field}"/>`];
  const defs: string[] = [];
  for (let col = 0; col < 12; col++) {
    const x = col * column + (col >= 6 ? bar : 0);
    const color = theme.triangles[col % 2]!;
    elements.push(`<path d="M${x},0 H${x + column} L${x + column / 2},${height * 0.43}Z" fill="${color}"/>`);
    elements.push(`<path d="M${x},${height} H${x + column} L${x + column / 2},${height * 0.57}Z" fill="${theme.triangles[1 - col % 2]}"/>`);
  }
  elements.push(`<rect x="${(width - bar) / 2}" width="${bar}" height="${height}" fill="${theme.frame}"/>`);
  // A low-amplitude grain pattern adds structured texture unlike pixel noise.
  for (let line = 0; line < 30; line++) {
    const y = rng() * height;
    elements.push(`<path d="M0,${y} Q${width / 2},${y + 8} ${width},${y - 4}" fill="none" stroke="#30251C" stroke-opacity="0.035" stroke-width="${0.4 + rng()}"/>`);
  }
  const checker = (point: CheckerLabel['point'], player: Player, x: number, y: number, overlaps: boolean) => {
    const id = `c${labels.length}`;
    const color = player === 'white' ? theme.white : theme.black;
    defs.push(`<radialGradient id="${id}" cx="35%" cy="28%" r="75%"><stop offset="0" stop-color="${shade(color, 1.15)}"/><stop offset="0.76" stop-color="${color}"/><stop offset="1" stop-color="${shade(color, 0.7)}"/></radialGradient>`);
    elements.push(`<ellipse cx="${x + 1.3}" cy="${y + 2}" rx="${radius + 1}" ry="${radius + 1}" fill="#000" opacity="0.19"/>`);
    elements.push(`<circle cx="${x}" cy="${y}" r="${radius}" fill="${finish === 'flat' ? color : `url(#${id})`}" stroke="${shade(color, 0.65)}" stroke-width="1.1"/>`);
    if (finish === 'ridged')
      elements.push(`<circle cx="${x}" cy="${y}" r="${radius * 0.61}" fill="${shade(color, 0.88)}" stroke="${shade(color, 1.35)}" stroke-width="2"/>`);
    if (rng() > 0.25 && finish !== 'flat')
      elements.push(`<circle cx="${x}" cy="${y}" r="${radius * 0.77}" fill="none" stroke="${shade(color, 1.2)}" stroke-opacity="0.32" stroke-width="1"/>`);
    labels.push({ point, player, center: { x, y }, sourceCenter: { x, y }, radiusX: radius, radiusY: radius, visible: true, overlaps });
  };
  for (let point = 1; point <= 24; point++) {
    const stack = p.points[point]!;
    if (!stack.player || !stack.count)
      continue;
    const col = point >= 13 ? point - 13 : 12 - point;
    const top = point >= 13;
    const x = (col + 0.5) * column + (col >= 6 ? bar : 0);
    const step = Math.min(radius * 2.05, (height * 0.45 - radius * 2) / Math.max(1, stack.count - 1));
    for (let i = 0; i < stack.count; i++) {
      const y = radius + 3 + i * step;
      checker(point, stack.player, x + (rng() - 0.5) * radius * 0.035, top ? y : height - y, step < radius * 1.8);
    }
  }
  for (const player of ['white', 'black'] as const) {
    for (let i = 0; i < p.bar[player]; i++) {
      const y = height * (player === 'white' ? 0.66 : 0.34) + (player === 'white' ? 1 : -1) * i * radius * 1.7;
      checker(`${player}-bar`, player, width / 2, y, p.bar[player] > 1);
    }
  }
  const dieSize = radius * 1.35;
  for (let die = 0; die < 2; die++) {
    const x = width * 0.72 + die * dieSize * 1.35;
    const y = height * 0.5 - dieSize / 2;
    elements.push(`<rect x="${x}" y="${y}" width="${dieSize}" height="${dieSize}" rx="${dieSize * 0.15}" fill="#F5F1DD" stroke="#A8A08B"/>`);
    const value = p.dice[die]!;
    const dots: [number, number][] = [];
    if (value % 2)
      dots.push([0.5, 0.5]);
    if (value >= 2)
      dots.push([0.25, 0.25], [0.75, 0.75]);
    if (value >= 4)
      dots.push([0.25, 0.75], [0.75, 0.25]);
    if (value === 6)
      dots.push([0.25, 0.5], [0.75, 0.5]);
    for (const [dx, dy] of dots)
      elements.push(`<circle cx="${x + dx * dieSize}" cy="${y + dy * dieSize}" r="${dieSize * 0.075}" fill="#27272B"/>`);
  }
  if (scenario === 'occlusion') {
    // Deliberately covers pieces: ground truth retains their counts but marks unobservable labels.
    const left = width * 0.55;
    const right = width * 0.94;
    const bottom = height * 0.26;
    elements.push(`<path d="M${left},0 H${right} V${bottom * 0.6} Q${right},${bottom} ${left + 20},${bottom} Z" fill="#C18D73" stroke="#9B6C59" stroke-width="3"/>`);
    for (const label of labels) {
      if (label.center.x + radius > left && label.center.x - radius < right && label.center.y - radius < bottom)
        label.visible = false;
    }
  }
  return { svg: `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}"><defs>${defs.join('')}</defs>${elements.join('')}</svg>`, labels, barRatio };
}

/** Bilinear perspective warp and seeded sensor noise; no external data/assets needed. */
function warp(source: Uint8Array, sw: number, sh: number, corners: Corners, width: number, height: number, rng: () => number, frame: string): Uint8Array {
  const target = new Uint8Array(width * height * 3);
  const transform = inverse(squareToQuad(corners));
  const frameRgb = rgb(frame);
  const noise = rng() * 2.8;
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const uv = project(transform, { x, y });
      const inBoard = uv.x >= 0 && uv.x <= 1 && uv.y >= 0 && uv.y <= 1;
      const inFrame = uv.x >= -0.035 && uv.x <= 1.035 && uv.y >= -0.04 && uv.y <= 1.04;
      const sx = Math.max(0, Math.min(sw - 1, uv.x * (sw - 1)));
      const sy = Math.max(0, Math.min(sh - 1, uv.y * (sh - 1)));
      const ix = Math.floor(sx);
      const iy = Math.floor(sy);
      const nx = Math.min(ix + 1, sw - 1);
      const ny = Math.min(iy + 1, sh - 1);
      const dx = sx - ix;
      const dy = sy - iy;
      const illumination = 0.91 + 0.13 * x / width - 0.06 * y / height;
      for (let c = 0; c < 3; c++) {
        const value = inBoard
          ? (source[(iy * sw + ix) * 3 + c]! * (1 - dx) + source[(iy * sw + nx) * 3 + c]! * dx) * (1 - dy)
          + (source[(ny * sw + ix) * 3 + c]! * (1 - dx) + source[(ny * sw + nx) * 3 + c]! * dx) * dy
          : inFrame ? frameRgb[c]! : 56 + c * 3;
        target[(y * width + x) * 3 + c] = Math.max(0, Math.min(255, Math.round(value * illumination + (rng() - 0.5) * noise)));
      }
    }
  }
  return target;
}

export const surfaces = Object.values(themes).flat();
type Finish = 'flat' | 'ridged' | 'polished';
type Variant = { surface: Theme; white: string; black: string; view: 'square' | 'tilt' | 'natural' | 'roll'; finish: Finish };

export async function renderSample(seed: number, split: Split = 'test', scenario: Scenario = 'midgame', suppliedPosition?: BoardPosition, variant?: Variant): Promise<{ png: Buffer; metadata: SampleMetadata }> {
  const rng = random(seed ^ 0x418A673);
  const theme = { ...themes[split][Math.floor(rng() * themes[split].length)]! };
  if (variant)
    Object.assign(theme, variant.surface, { white: variant.white, black: variant.black });
  const position = suppliedPosition ?? (scenario === 'midgame' || scenario === 'low-contrast' || scenario === 'occlusion' ? simulatePosition(seed) : fixturePosition(scenario));
  if (scenario === 'low-contrast') {
    theme.white = '#D0BA93';
    theme.black = '#9F956F';
    theme.field = '#BAAC88';
    theme.triangles = ['#A49D7C', '#CDC29C'];
  }
  const sourceWidth = 780;
  const sourceHeight = Math.round(500 + rng() * 140);
  const width = 900;
  const height = 760;
  const inset = 60;
  const skew = rng() * 65;
  const boardHeight = sourceHeight * (0.9 + rng() * 0.08);
  const corners: Corners = [
    { x: inset + skew, y: inset + rng() * 28 },
    { x: width - inset - rng() * 22, y: inset + rng() * 28 },
    { x: width - inset - rng() * 30, y: inset + boardHeight + rng() * 25 },
    { x: inset + rng() * 25, y: inset + boardHeight - rng() * 15 },
  ];
  if (variant?.view === 'square' || variant?.view === 'tilt') {
    const dx = variant.view === 'tilt' ? 105 : 0;
    corners[0] = { x: inset + dx, y: inset };
    corners[1] = { x: width - inset - dx, y: inset };
    corners[2] = { x: width - inset, y: inset + boardHeight - dx };
    corners[3] = { x: inset, y: inset + boardHeight - dx };
  }
  if (variant?.view === 'roll') {
    for (const p of corners) {
      const x = p.x - 450;
      const y = p.y - 350;
      p.x = 450 + x * 0.9 - y * 0.15;
      p.y = 365 + x * 0.15 + y * 0.9;
    }
  }
  const board = boardSvg(position, theme, sourceWidth, sourceHeight, rng, scenario, variant?.finish);
  const source = await sharp(Buffer.from(board.svg)).removeAlpha().raw().toBuffer();
  const pixels = warp(source, sourceWidth, sourceHeight, corners, width, height, rng, theme.frame);
  const blur = rng() * 0.65;
  let pipeline = sharp(pixels, { raw: { width, height, channels: 3 } });
  if (blur >= 0.3)
    pipeline = pipeline.blur(blur);
  const png = await pipeline.png().toBuffer();
  const h = squareToQuad(corners);
  const checkers = board.labels.map(({ sourceCenter, ...label }) => {
    const center = project(h, { x: sourceCenter.x / sourceWidth, y: sourceCenter.y / sourceHeight });
    const right = project(h, { x: (sourceCenter.x + label.radiusX) / sourceWidth, y: sourceCenter.y / sourceHeight });
    const below = project(h, { x: sourceCenter.x / sourceWidth, y: (sourceCenter.y + label.radiusY) / sourceHeight });
    return { ...label, center, radiusX: Math.hypot(right.x - center.x, right.y - center.y), radiusY: Math.hypot(below.x - center.x, below.y - center.y) };
  });
  const warnings = ['Dice, turn owner, cube and borne-off counts require user confirmation.'];
  if (checkers.some(c => c.overlaps))
    warnings.push('Overlapping checkers: do not assume every count is visually recoverable.');
  if (checkers.some(c => !c.visible))
    warnings.push('Occluded checkers: full position cannot be recovered from this frame alone.');
  return { png, metadata: {
    version: 1,
    seed,
    split,
    theme: theme.name,
    scenario,
    source: suppliedPosition || scenario === 'midgame' || scenario === 'low-contrast' || scenario === 'occlusion' ? 'legal-simulation' : 'constructed-fixture',
    width,
    height,
    corners,
    barRatio: board.barRatio,
    boardAspect: sourceWidth / sourceHeight,
    position,
    checkers,
    recoverable: checkers.every(c => c.visible && !c.overlaps),
    warnings,
    image: '',
  } };
}
