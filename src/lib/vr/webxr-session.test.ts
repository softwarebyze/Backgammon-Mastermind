import { buildBoardVertices } from './webxr-session';

describe('buildBoardVertices', () => {
  it('builds frame, felt, bar and 24 point triangles', () => {
    const vertices = buildBoardVertices();
    // 3 quads (6 vertices each) plus 24 triangles (3 vertices each),
    // interleaved xyz + rgb.
    expect(vertices.length).toBe((3 * 6 + 24 * 3) * 6);
  });

  it('keeps the board in front of the viewer at a readable size', () => {
    const vertices = buildBoardVertices();
    let minX = Infinity;
    let maxX = -Infinity;
    let minY = Infinity;
    let maxY = -Infinity;
    for (let index = 0; index < vertices.length; index += 6) {
      minX = Math.min(minX, vertices[index]);
      maxX = Math.max(maxX, vertices[index]);
      minY = Math.min(minY, vertices[index + 1]);
      maxY = Math.max(maxY, vertices[index + 1]);
      // Every vertex sits on the board plane, 1.7m ahead.
      expect(vertices[index + 2]).toBeCloseTo(-1.7);
    }
    expect(maxX - minX).toBeCloseTo(1.7);
    expect(maxY - minY).toBeCloseTo(1.1);
    expect(minY).toBeGreaterThan(0.4);
  });
});
