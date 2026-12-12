import type { PixelImage } from '../types';

type VlmRuntimeStatus = {
  available: boolean;
  /** Short id for logs and UI, e.g. smolvlm-256m or gemma-3n-e2b. */
  modelId: string;
  detail?: string;
};

/**
 * Pluggable on-device vision-language runtime.
 * Implementations may use llama.rn, LiteRT-LM, ONNX, or a local eval bridge.
 * Nothing is uploaded; callers must keep pixels on-device.
 */
export type BoardVlmRuntime = {
  status: () => VlmRuntimeStatus;
  /** Return free-form text; `parseVlmBoardText` enforces the schema. */
  complete: (image: PixelImage, prompt: string) => Promise<string>;
};

let runtime: BoardVlmRuntime | null = null;

/** Register a runtime from native/web code or tests. Cleared with `null`. */
export function setBoardVlmRuntime(next: BoardVlmRuntime | null) {
  runtime = next;
}

export function getBoardVlmRuntime(): BoardVlmRuntime | null {
  return runtime;
}
