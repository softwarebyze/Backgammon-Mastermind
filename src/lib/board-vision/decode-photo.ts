import type * as ManipulatorModule from 'expo-image-manipulator';
import type { BoardPhoto } from './load-photo';
import { decode } from 'jpeg-js';

/** Normalize orientation and cap decoded memory before the pure-JS recognizer runs. */
export async function decodePhoto(uri: string): Promise<BoardPhoto> {
  const { ImageManipulator, SaveFormat } = require('expo-image-manipulator') as typeof ManipulatorModule;
  const resources: { release: () => void }[] = [];
  try {
    const context = ImageManipulator.manipulate(uri);
    resources.push(context);
    const original = await context.renderAsync();
    resources.push(original);
    const scale = Math.min(1, 1000 / Math.max(original.width, original.height));
    const resized = ImageManipulator.manipulate(original);
    resources.push(resized);
    resized.resize({ width: Math.max(1, Math.round(original.width * scale)), height: Math.max(1, Math.round(original.height * scale)) });
    const rendered = await resized.renderAsync();
    resources.push(rendered);
    const result = await rendered.saveAsync({ format: SaveFormat.JPEG, compress: 0.95, base64: true });
    if (!result.base64)
      throw new Error('Could not decode photo');
    const raw = globalThis.atob(result.base64);
    const bytes = Uint8Array.from(raw, char => char.charCodeAt(0));
    const image = decode(bytes, { useTArray: true, maxResolutionInMP: 2, maxMemoryUsageInMB: 64 });
    return { uri: result.uri, capturedAt: Date.now(), jpeg: `data:image/jpeg;base64,${result.base64}`, image };
  }
  finally {
    // Native full-resolution buffers should not linger between repeated imports.
    for (const resource of resources.reverse()) resource.release();
  }
}
