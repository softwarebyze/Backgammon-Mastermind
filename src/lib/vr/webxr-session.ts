/**
 * Experimental WebXR immersive scene for the web build.
 *
 * This is deliberately a proof of presence, not playable 3D backgammon: it
 * opens a real `immersive-vr` session and renders a static board in front of
 * the viewer with raw WebGL, so the "Enter VR" offer does something honest
 * today. A playable 3D board is tracked as a follow-up in docs/vr.md.
 *
 * Loaded via dynamic import from the offer button, so none of this code is
 * evaluated on native or on web pages without a headset.
 */

type Rgb = [number, number, number];

const BOARD_Z = -1.7;
const BOARD_Y = 1.15;
const BOARD_HALF_WIDTH = 0.85;
const BOARD_HALF_HEIGHT = 0.55;

const FELT: Rgb = [0.08, 0.28, 0.2];
const FRAME: Rgb = [0.32, 0.2, 0.11];
const POINT_LIGHT: Rgb = [0.92, 0.86, 0.72];
const POINT_DARK: Rgb = [0.45, 0.16, 0.12];
const BAR: Rgb = [0.22, 0.13, 0.08];

/**
 * Interleaved position (xyz) and color (rgb) vertices for the board: frame,
 * felt, bar, and the 24 points as alternating triangles along both edges.
 */
export function buildBoardVertices(): Float32Array {
  const vertices: number[] = [];
  // Layers sit a centimetre apart toward the viewer. Coplanar quads with
  // depth testing on would hide every layer behind the first one drawn.
  let layerZOffset = 0;
  const push = (x: number, y: number, color: Rgb) => {
    vertices.push(x, y, BOARD_Z + layerZOffset, color[0], color[1], color[2]);
  };
  const quad = (rect: {
    x0: number;
    y0: number;
    x1: number;
    y1: number;
    color: Rgb;
    zOffset?: number;
  }) => {
    const { x0, y0, x1, y1, color, zOffset } = rect;
    layerZOffset = zOffset ?? 0;
    push(x0, y0, color);
    push(x1, y0, color);
    push(x1, y1, color);
    push(x0, y0, color);
    push(x1, y1, color);
    push(x0, y1, color);
  };

  const left = -BOARD_HALF_WIDTH;
  const right = BOARD_HALF_WIDTH;
  const bottom = BOARD_Y - BOARD_HALF_HEIGHT;
  const top = BOARD_Y + BOARD_HALF_HEIGHT;
  const inset = 0.05;

  quad({ x0: left, y0: bottom, x1: right, y1: top, color: FRAME });
  quad({
    x0: left + inset,
    y0: bottom + inset,
    x1: right - inset,
    y1: top - inset,
    color: FELT,
    zOffset: 0.01,
  });
  quad({ x0: -0.035, y0: bottom + inset, x1: 0.035, y1: top - inset, color: BAR, zOffset: 0.02 });

  const innerLeft = left + inset;
  const innerRight = right - inset;
  const innerWidth = innerRight - innerLeft;
  const pointWidth = innerWidth / 12;
  const pointHeight = (BOARD_HALF_HEIGHT - inset) * 0.82;

  layerZOffset = 0.02;
  for (let index = 0; index < 12; index++) {
    const x0 = innerLeft + index * pointWidth;
    const x1 = x0 + pointWidth;
    const mid = (x0 + x1) / 2;
    const color = index % 2 === 0 ? POINT_LIGHT : POINT_DARK;
    // Points from the bottom edge, tips toward the centre.
    push(x0, bottom + inset, color);
    push(x1, bottom + inset, color);
    push(mid, bottom + inset + pointHeight, color);
    // Points from the top edge, tips toward the centre.
    push(x1, top - inset, color);
    push(x0, top - inset, color);
    push(mid, top - inset - pointHeight, color);
  }

  return new Float32Array(vertices);
}

type XrViewLike = {
  projectionMatrix: Float32Array;
  transform: { inverse: { matrix: Float32Array } };
};

type XrPoseLike = {
  views: XrViewLike[];
};

type XrLayerLike = {
  framebuffer: WebGLFramebuffer | null;
  getViewport: (view: XrViewLike) => { x: number; y: number; width: number; height: number };
};

type XrSessionLike = {
  updateRenderState: (state: { baseLayer: XrLayerLike }) => void;
  requestReferenceSpace: (type: string) => Promise<unknown>;
  requestAnimationFrame: (
    callback: (time: number, frame: XrFrameLike) => void,
  ) => number;
  addEventListener: (type: string, listener: () => void) => void;
  end: () => Promise<void>;
};

type XrFrameLike = {
  getViewerPose: (referenceSpace: unknown) => XrPoseLike | null;
};

type XrSystemWithSession = {
  requestSession: (
    mode: string,
    options?: { optionalFeatures?: string[] },
  ) => Promise<XrSessionLike>;
};

const VERTEX_SHADER = `
attribute vec3 position;
attribute vec3 color;
uniform mat4 projection;
uniform mat4 view;
varying vec3 vColor;
void main() {
  vColor = color;
  gl_Position = projection * view * vec4(position, 1.0);
}
`;

const FRAGMENT_SHADER = `
precision mediump float;
varying vec3 vColor;
void main() {
  gl_FragColor = vec4(vColor, 1.0);
}
`;

function compileShader(gl: WebGLRenderingContext, type: number, source: string) {
  const shader = gl.createShader(type);
  if (!shader)
    throw new Error('Could not create WebGL shader');
  gl.shaderSource(shader, source);
  gl.compileShader(shader);
  if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS))
    throw new Error(gl.getShaderInfoLog(shader) ?? 'WebGL shader failed to compile');
  return shader;
}

/**
 * Start an immersive-vr session and render the experimental board until the
 * viewer exits (system gesture or controller select). Must be called from a
 * user gesture. Rejects if WebXR or WebGL is unavailable.
 */
export async function startExperimentalWebXrSession(): Promise<void> {
  const xr = (navigator as { xr?: XrSystemWithSession }).xr;
  if (!xr)
    throw new Error('WebXR is not available in this browser');

  const session = await xr.requestSession('immersive-vr', {
    optionalFeatures: ['local-floor', 'bounded-floor'],
  });

  try {
    const canvas = document.createElement('canvas');
    const gl = canvas.getContext('webgl', { xrCompatible: true });
    if (!gl)
      throw new Error('WebGL is not available in this browser');
    const makeCompatible = (gl as { makeXRCompatible?: () => Promise<void> })
      .makeXRCompatible;
    if (makeCompatible)
      await makeCompatible.call(gl);

    const XRWebGLLayerConstructor = (
      globalThis as {
        XRWebGLLayer?: new (
          session: XrSessionLike,
          gl: WebGLRenderingContext,
        ) => XrLayerLike;
      }
    ).XRWebGLLayer;
    if (!XRWebGLLayerConstructor)
      throw new Error('XRWebGLLayer is not available in this browser');
    const baseLayer = new XRWebGLLayerConstructor(session, gl);
    session.updateRenderState({ baseLayer });

    const program = gl.createProgram();
    if (!program)
      throw new Error('Could not create WebGL program');
    gl.attachShader(program, compileShader(gl, gl.VERTEX_SHADER, VERTEX_SHADER));
    gl.attachShader(
      program,
      compileShader(gl, gl.FRAGMENT_SHADER, FRAGMENT_SHADER),
    );
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS))
      throw new Error(gl.getProgramInfoLog(program) ?? 'WebGL program failed to link');
    gl.useProgram(program);

    const buffer = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
    gl.bufferData(gl.ARRAY_BUFFER, buildBoardVertices(), gl.STATIC_DRAW);
    const stride = 6 * Float32Array.BYTES_PER_ELEMENT;
    const positionLocation = gl.getAttribLocation(program, 'position');
    const colorLocation = gl.getAttribLocation(program, 'color');
    gl.enableVertexAttribArray(positionLocation);
    gl.vertexAttribPointer(positionLocation, 3, gl.FLOAT, false, stride, 0);
    gl.enableVertexAttribArray(colorLocation);
    gl.vertexAttribPointer(
      colorLocation,
      3,
      gl.FLOAT,
      false,
      stride,
      3 * Float32Array.BYTES_PER_ELEMENT,
    );
    const projectionLocation = gl.getUniformLocation(program, 'projection');
    const viewLocation = gl.getUniformLocation(program, 'view');
    const vertexCount = buildBoardVertices().length / 6;

    let referenceSpace: unknown;
    try {
      referenceSpace = await session.requestReferenceSpace('local-floor');
    }
    catch {
      referenceSpace = await session.requestReferenceSpace('local');
    }

    let ended = false;
    session.addEventListener('end', () => {
      ended = true;
    });
    // Controller select is the obvious "leave" affordance in a static scene.
    session.addEventListener('select', () => {
      void session.end();
    });

    const onFrame = (_time: number, frame: XrFrameLike) => {
      if (ended)
        return;
      session.requestAnimationFrame(onFrame);
      const pose = frame.getViewerPose(referenceSpace);
      if (!pose)
        return;
      gl.bindFramebuffer(gl.FRAMEBUFFER, baseLayer.framebuffer);
      gl.clearColor(0.04, 0.05, 0.07, 1);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      gl.enable(gl.DEPTH_TEST);
      for (const view of pose.views) {
        const viewport = baseLayer.getViewport(view);
        gl.viewport(viewport.x, viewport.y, viewport.width, viewport.height);
        gl.uniformMatrix4fv(projectionLocation, false, view.projectionMatrix);
        gl.uniformMatrix4fv(viewLocation, false, view.transform.inverse.matrix);
        gl.drawArrays(gl.TRIANGLES, 0, vertexCount);
      }
    };
    session.requestAnimationFrame(onFrame);
  }
  catch (error) {
    await session.end().catch(() => undefined);
    throw error;
  }
}
