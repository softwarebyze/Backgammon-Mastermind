// expo-bgsage/src/web-engine.ts — Web implementation of the Bgsage module API.
//
// There is no native module on web, so this loads the WebAssembly build of
// the engine (public/bgsage/bgsage.{js,wasm,data} in the host app) and
// exposes the same analyzeCheckers/analyzeCube signatures as the iOS/Android
// native modules. Everything is lazy: the ~13MB of weights only downloads
// the first time the user actually asks Sage for analysis.
//
// NOTE: keep every DOM access inside functions — this file is bundled into
// the native apps too (via src/index.ts), where it must never execute.

// Minimal ambient DOM so the module still compiles without DOM lib types.
declare const window: any;
declare const document: any;

type SageWasm = {
  // eslint-disable-next-line max-params -- Mirrors the shared native analysis boundary.
  _sage_analyze: (engine: number, board: number, operation: number, d1: number, d2: number, ply: number, context: number) => number;
  _sage_create: () => number;
  // eslint-disable-next-line max-params -- C entry point: engine, board pointer, two dice, ply
  _sage_checkers: (engine: number, boardPtr: number, d1: number, d2: number, ply: number) => number;
  // eslint-disable-next-line max-params -- C entry point: engine, board pointer, cube value, owner, ply
  _sage_cube: (engine: number, boardPtr: number, cubeVal: number, cubeOwner: number, ply: number) => number;
  _sage_last_error: () => number;
  UTF8ToString: (ptr: number) => string;
  _malloc: (size: number) => number;
  _free: (ptr: number) => void;
  HEAP32: { set: (data: ArrayLike<number>, offset: number) => void };
};

/** Served from the host app's public/ dir (Expo serves public/ at root). */
const ASSET_BASE = '/bgsage/';
const ASSET_VERSION = 'context-v1';

let modulePromise: Promise<SageWasm> | null = null;
let engineHandle: number | null = null;

function loadScript(src: string): Promise<void> {
  return new Promise((resolve, reject) => {
    if (typeof window !== 'undefined' && typeof window.SageModule === 'function' && window.__bgsageVersion === ASSET_VERSION) {
      resolve();
      return;
    }
    const s = document.createElement('script');
    s.src = src;
    s.async = true;
    s.onload = () => {
      window.__bgsageVersion = ASSET_VERSION;
      resolve();
    };
    s.onerror = () => reject(new Error(`failed to load ${src}`));
    document.head.appendChild(s);
  });
}

async function getWasm(): Promise<SageWasm> {
  if (!modulePromise) {
    modulePromise = (async (): Promise<SageWasm> => {
      await loadScript(`${ASSET_BASE}bgsage.js?v=${ASSET_VERSION}`);
      const factory = window.SageModule;
      if (typeof factory !== 'function') {
        throw new TypeError('bgsage.js did not expose a SageModule factory');
      }
      // locateFile keeps the .wasm/.data fetches under /bgsage/ too.
      const mod = await factory({
        locateFile: (path: string) => `${ASSET_BASE}${path}?v=${ASSET_VERSION}`,
      });
      return mod as SageWasm;
    })().catch((err: unknown) => {
      // A rejected load must not stick. The next hint can try again.
      modulePromise = null;
      throw err;
    });
  }
  return modulePromise;
}

async function getEngine(): Promise<{ mod: SageWasm; engine: number }> {
  const mod = await getWasm();
  if (engineHandle === null) {
    const handle = mod._sage_create();
    if (!handle) {
      const errPtr = mod._sage_last_error();
      throw new Error(
        `sage_create failed: ${errPtr ? mod.UTF8ToString(errPtr) : 'unknown error'}`,
      );
    }
    engineHandle = handle;
  }
  return { mod, engine: engineHandle };
}

function callJson(call: {
  mod: SageWasm;
  engine: number;
  fn: (engine: number, boardPtr: number, ...args: number[]) => number;
  board: number[];
  args: number[];
}): string {
  const { mod, engine, fn, board, args } = call;
  if (board.length !== 26) {
    throw new Error(`sage web: board must be 26 ints, got ${board.length}`);
  }
  const ptr = mod._malloc(26 * 4);
  try {
    mod.HEAP32.set(board, ptr >> 2);
    const outPtr = fn(engine, ptr, ...args);
    if (!outPtr)
      throw new Error(`sage web: ${mod.UTF8ToString(mod._sage_last_error())}`);
    try {
      return mod.UTF8ToString(outPtr);
    }
    finally {
      // The tracked shim uses the same owned-output contract as native.
      mod._free(outPtr);
    }
  }
  finally {
    mod._free(ptr);
  }
}

/** Same contract as the native Bgsage.analyzeCheckers: JSON string out. */
// eslint-disable-next-line max-params
export async function analyzeCheckers(
  board: number[],
  die1: number,
  die2: number,
  ply: number,
): Promise<string> {
  const { mod, engine } = await getEngine();
  return callJson({
    mod,
    engine,
    fn: mod._sage_checkers.bind(mod),
    board,
    args: [die1, die2, ply],
  });
}

/** Same contract as the native Bgsage.analyzeCube: JSON string out. */
// eslint-disable-next-line max-params
export async function analyzeCube(
  board: number[],
  cubeValue: number,
  cubeOwner: number,
  ply: number,
): Promise<string> {
  const { mod, engine } = await getEngine();
  return callJson({
    mod,
    engine,
    fn: mod._sage_cube.bind(mod),
    board,
    args: [cubeValue, cubeOwner, ply],
  });
}

/** Same complete context contract as native. No native flags are silently dropped. */
// eslint-disable-next-line max-params
export async function analyzePosition(board: number[], dice: number[], ply: number, context: number[], operation: number): Promise<string> {
  if (dice.length !== 2 || context.length !== 9)
    throw new Error('sage web: invalid request shape');
  const { mod, engine } = await getEngine();
  const contextPtr = mod._malloc(9 * 4);
  try {
    mod.HEAP32.set(context, contextPtr >> 2);
    return callJson({ mod, engine, board, fn: mod._sage_analyze.bind(mod), args: [operation, dice[0], dice[1], ply, contextPtr] });
  }
  finally {
    mod._free(contextPtr);
  }
}

/** Keep engine assets in memory when the position workspace goes offline. */
export async function prepareWebAnalysis() {
  await getWasm();
}
