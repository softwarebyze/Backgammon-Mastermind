import type { PhotoEntry } from './photo-history';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { newPosition } from '@/lib/positions/position';
import { storage } from '@/lib/storage';
import { deletePhoto, historyEntries, restorePhoto, savePhoto } from './photo-history';

const sample: PhotoEntry = {
  id: 100,
  width: 640,
  height: 480,
  jpeg: 'data:image/jpeg;base64,AAAA',
  crop: { corners: [{ x: 1, y: 1 }, { x: 639, y: 1 }, { x: 639, y: 479 }, { x: 1, y: 479 }], barRatio: 0.08 },
  observation: null,
  needsBox: true,
};

afterEach(() => storage.clearAll());

it('retains the latest ten local photos and replaces corrections in place', () => {
  for (let i = 0; i < 12; i++)
    savePhoto({ ...sample, id: 100 + i });
  const position = newPosition();
  position.dice = [1, 6];
  const draft = { bar: position.bar, points: position.points };
  draft.points[13]!.count = 4;
  const review = { options: position, player: 'white' as const, draft, swapped: true, mapping: draft.points.map((_, i) => i) };
  savePhoto({ ...sample, id: 111, review });
  const list = historyEntries();
  expect(list).toHaveLength(10);
  expect(list[0]?.review).toEqual(review);
  expect(list[9]?.id).toBe(102);
  deletePhoto(111);
  expect(historyEntries()[0]?.id).toBe(110);
});

it('restores real JPEG pixels without the original file and skips invalid records', () => {
  storage.set('BOARD_PHOTO_V1_119', '{}');
  const bytes = readFileSync(path.resolve(__dirname, '../../../assets/board-vision/demo.jpg'));
  savePhoto({ ...sample, jpeg: `data:image/jpeg;base64,${bytes.toString('base64')}` });
  const entries = historyEntries();
  expect(entries).toHaveLength(1);
  const { image } = restorePhoto(entries[0]!);
  expect(image.data).toHaveLength(image.width * image.height * 4);
  expect(image.width).toBeGreaterThan(0);
});
