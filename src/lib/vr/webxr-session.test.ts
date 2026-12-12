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
      // Board plane is 1.7m ahead; layers step toward the viewer so
      // depth testing does not hide felt, bar, and points behind the frame.
      expect(vertices[index + 2]).toBeGreaterThanOrEqual(-1.71);
      expect(vertices[index + 2]).toBeLessThanOrEqual(-1.67);
    }
    expect(maxX - minX).toBeCloseTo(1.7);
    expect(maxY - minY).toBeCloseTo(1.1);
    expect(minY).toBeGreaterThan(0.4);
  });

  it('layers felt in front of the frame and points in front of the felt', () => {
    const vertices = buildBoardVertices();
    const zAt = (vertex: number) => vertices[vertex * 6 + 2];
    // Vertex order: frame quad, felt quad, bar quad, then point triangles.
    expect(zAt(6)).toBeGreaterThan(zAt(0));
    expect(zAt(18)).toBeGreaterThan(zAt(6));
  });
});
