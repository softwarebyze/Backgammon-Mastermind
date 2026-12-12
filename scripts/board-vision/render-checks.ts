import assert from 'node:assert/strict';
import { test } from 'node:test';
import sharp from 'sharp';
import { locateBoard } from '../../src/lib/board-vision/locate-board';
import { inverse, project, squareToQuad } from './geometry';
import { fixturePosition, positionSplit, simulatePosition } from './positions';
import { renderSample } from './render';
import { evaluateCase, stressCases } from './stress-cases';

test('perspective projection maps all corners and is invertible', () => {
  const corners = [{ x: 40, y: 30 }, { x: 700, y: 60 }, { x: 800, y: 590 }, { x: 10, y: 630 }] as const;
  const h = squareToQuad([...corners]);
  const inv = inverse(h);
  const unit = [{ x: 0, y: 0 }, { x: 1, y: 0 }, { x: 1, y: 1 }, { x: 0, y: 1 }];
  for (let i = 0; i < 4; i++) {
    const actual = project(h, unit[i]!);
    assert.ok(Math.hypot(actual.x - corners[i]!.x, actual.y - corners[i]!.y) < 1e-8);
    const restored = project(inv, actual);
    assert.ok(Math.hypot(restored.x - unit[i]!.x, restored.y - unit[i]!.y) < 1e-8);
  }
});

test('simulated positions retain 15 checkers per player and deterministic partitioning', () => {
  for (let seed = 0; seed < 30; seed++) {
    const p = simulatePosition(seed);
    assert.deepEqual(simulatePosition(seed), p);
    for (const player of ['white', 'black'] as const) {
      const total = p.points.reduce((n, point) => n + (point.player === player ? point.count : 0), p.bar[player] + p.borneOff[player]);
      assert.equal(total, 15);
    }
    assert.equal(positionSplit(p), positionSplit({ ...p, dice: [6, 6] }));
  }
});

test('rendering is seeded, raster sizes match labels, and all circles map inside board', async () => {
  const a = await renderSample(46, 'test', 'standard');
  const b = await renderSample(46, 'test', 'standard');
  assert.deepEqual(a.metadata, b.metadata);
  assert.deepEqual(a.png, b.png);
  const info = await sharp(a.png).metadata();
  assert.equal(info.width, a.metadata.width);
  assert.equal(info.height, a.metadata.height);
  assert.equal(a.metadata.checkers.length, 30);
  const inv = inverse(squareToQuad(a.metadata.corners));
  for (const checker of a.metadata.checkers) {
    const p = project(inv, checker.center);
    assert.ok(p.x > 0 && p.x < 1 && p.y > 0 && p.y < 1);
    if (typeof checker.point === 'number')
      assert.equal(p.y < 0.5, checker.point >= 13);
  }
});

test('occlusion and tall stacks are never mislabeled as fully recoverable', async () => {
  for (const scenario of ['occlusion', 'tall-stack'] as const) {
    const sample = await renderSample(46, 'test', scenario, fixturePosition(scenario));
    assert.equal(sample.metadata.recoverable, false);
    if (scenario === 'occlusion')
      assert.ok(sample.metadata.checkers.some(c => !c.visible));
    else
      assert.ok(sample.metadata.checkers.some(c => c.overlaps));
  }
});

test('bar and bearoff labels conserve checker counts without inventing off-tray detections', async () => {
  for (const scenario of ['bar', 'bearoff'] as const) {
    const sample = await renderSample(46, 'validation', scenario);
    for (const player of ['white', 'black'] as const)
      assert.equal(sample.metadata.checkers.filter(c => c.player === player).length + sample.metadata.position.borneOff[player], 15);
  }
});

test('stress matrix covers every finish, camera view, color combination and condition', () => {
  const samples = [...stressCases('flat'), ...stressCases('polished'), ...stressCases('ridged')];
  const keys = samples.map(s => [s.surface.name, s.finish, s.view, s.pair, s.condition].join('/'));
  assert.equal(new Set(keys).size, 7 * 3 * 4 * 8 * 6);
  assert.equal(new Set(samples.map(s => s.seed)).size, 672);
});

test('tilted boards retain every point and bar checker in dim light', async () => {
  for (const finish of ['polished', 'flat', 'ridged'] as const) {
    const sample = [...stressCases(finish)].find(s => s.condition === 'dim' && s.index === (finish === 'ridged' ? 3 : 7))!;
    assert.equal((await evaluateCase(sample)).report.result, 'exact');
  }
});

test('a half-board crop and a pale triangle cannot masquerade as correct totals', async () => {
  const samples = [...stressCases('ridged')].filter(s => s.condition === 'broadcast');
  const half = await evaluateCase(samples.find(s => s.seed === 82021)!);
  assert.ok(['declined', 'exact'].includes(half.report.result));
  const triangle = await evaluateCase(samples.find(s => s.seed === 82170)!);
  assert.equal(triangle.report.result, 'exact');
});

test('tilted physical boards recover the grid from rims and hinge without moving a checker', async () => {
  const sample = [...stressCases('polished')].find(s => s.seed === 80003 && s.condition === 'clean')!;
  const { report, jpeg } = await evaluateCase(sample);
  const { data, info } = await sharp(jpeg).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
  assert.equal(locateBoard({ ...info, data })?.rimGrid, true);
  assert.equal(report.result, 'exact');
});

test('a second pass on a dim physical board keeps the original red and blue player mapping', async () => {
  const sample = [...stressCases('ridged')].find(s => s.seed === 82031 && s.condition === 'dim')!;
  assert.equal((await evaluateCase(sample)).report.result, 'exact');
});

test('an arrow across an outer checker cannot be offset by a false extra checker on a different point', async () => {
  for (const finish of ['polished', 'ridged'] as const) {
    for (const sample of stressCases(finish)) {
      if (sample.condition === 'arrow' && [80095, 82079, 82187, 82211].includes(sample.seed))
        assert.notEqual((await evaluateCase(sample)).report.result, 'wrongFull');
    }
  }
});
