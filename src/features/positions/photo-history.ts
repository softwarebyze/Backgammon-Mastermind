import type { BoardPhoto } from '@/lib/board-vision/load-photo';
import { decode } from 'jpeg-js';
import { z } from 'zod';
import { positionSchema } from '@/lib/positions/position';
import { getItem, setRawString, storage } from '@/lib/storage';

const prefix = 'BOARD_PHOTO_V1_';
const point = z.number().int().min(1).max(24);
const location = z.object({ x: z.number(), y: z.number() });
const count = z.number().int().min(0).max(60);
const side = z.enum(['white', 'black']);
const draft = z.object({
  points: z.array(z.object({ count, player: side.nullable() })).length(25),
  bar: z.object({ white: count, black: count }),
  conflicts: z.array(point).optional(),
});
const review = z.object({
  draft,
  swapped: z.boolean(),
  mapping: z.array(z.number().int().min(0).max(24)).length(25),
  player: side.nullable(),
  options: positionSchema,
});
const entry = z.object({
  id: z.number().int().positive(),
  width: z.number().int().positive().max(1000),
  height: z.number().int().positive().max(1000),
  jpeg: z.string().startsWith('data:image/jpeg;base64,'),
  crop: z.object({
    corners: z.tuple([location, location, location, location]),
    barRatio: z.number().min(0).max(0.2),
    screenGrid: z.boolean().optional(),
    rimGrid: z.boolean().optional(),
    hingeGrid: z.boolean().optional(),
    broadcast: z.boolean().optional(),
  }),
  needsBox: z.boolean(),
  observation: draft.extend({
    reviewRequired: z.literal(true),
    checkers: z.array(z.object({
      point: z.union([point, z.literal('white-bar'), z.literal('black-bar')]),
      center: location,
      radiusX: z.number(),
      radiusY: z.number(),
      support: z.number(),
      player: side,
    })),
  }).nullable(),
  review: review.optional(),
});

export type SavedReview = z.infer<typeof review>;
export type PhotoEntry = z.infer<typeof entry>;

export function historyKeys() {
  return storage.getAllKeys().filter(k => k.startsWith(prefix)).sort().reverse();
}

export function historyEntries() {
  return historyKeys().flatMap((key) => {
    const parsed = entry.safeParse(getItem(key));
    return parsed.success && key === prefix + parsed.data.id ? [parsed.data] : [];
  });
}

export function deletePhoto(id: number) {
  storage.remove(prefix + id);
}

// Each write replaces one complete snapshot. Never store full-resolution
// originals, picker URLs, pixel buffers, EXIF or a previous confirmation.
export function savePhoto(snapshot: PhotoEntry) {
  const payload = JSON.stringify(entry.parse(snapshot));
  const key = prefix + snapshot.id;
  const keys = historyKeys().filter(k => k !== key);
  // Reserve room for saved games in the browser's shared local storage.
  const expired: string[] = [];
  let size = payload.length;
  if (size > 2200000)
    throw new Error('Photo exceeds history budget');
  for (const [index, other] of keys.entries()) {
    size += storage.getString(other)?.length ?? 0;
    if (index >= 9 || size > 2200000)
      expired.push(other);
  }
  setRawString(key, payload);
  expired.forEach(k => storage.remove(k));
}

export function restorePhoto(saved: PhotoEntry): BoardPhoto {
  const bytes = Uint8Array.from(globalThis.atob(saved.jpeg.split(',')[1]!), c => c.charCodeAt(0));
  const image = decode(bytes, { useTArray: true, maxResolutionInMP: 2, maxMemoryUsageInMB: 64 });
  return { image, uri: saved.jpeg, jpeg: saved.jpeg };
}
