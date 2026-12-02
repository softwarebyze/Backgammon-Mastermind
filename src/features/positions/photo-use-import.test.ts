import type { BoardPhoto } from '@/lib/board-vision/load-photo';
import { act, renderHook } from '@testing-library/react-native';
import { loadDemoPhoto, pickBoardPhoto } from '@/lib/board-vision/load-photo';
import { recognizeBoard } from '@/lib/board-vision/recognize';
import { newPosition } from '@/lib/positions/position';
import { usePhotoImport } from './photo-use-import';

jest.mock('@/lib/board-vision/load-photo', () => ({ loadDemoPhoto: jest.fn(), pickBoardPhoto: jest.fn() }));
jest.mock('@/lib/board-vision/recognize', () => ({ recognizeBoard: jest.fn() }));
jest.mock('@/lib/i18n', () => ({ translate: (key: string) => key }));
const photo: BoardPhoto = { uri: 'file:///photo.jpg', image: { width: 100, height: 100, data: new Uint8Array(40000) }, calibration: { corners: [{ x: 0, y: 0 }, { x: 99, y: 0 }, { x: 99, y: 99 }, { x: 0, y: 99 }], barRatio: 0.08 } };

beforeEach(() => {
  jest.clearAllMocks();
  jest.mocked(loadDemoPhoto).mockResolvedValue(photo);
});

it('preserves the existing photo when library selection is cancelled', async () => {
  jest.mocked(pickBoardPhoto).mockResolvedValue(null);
  const { result } = renderHook(usePhotoImport);
  await act(() => result.current.load('demo'));
  await act(() => result.current.load('library'));
  expect(result.current.photo).toBe(photo);
  expect(result.current.corners).toEqual(photo.calibration!.corners);
  expect(result.current.busy).toBe(false);
});

it('surfaces load failures and clears the busy state', async () => {
  jest.mocked(pickBoardPhoto).mockRejectedValue(new Error('Permission denied'));
  const { result } = renderHook(usePhotoImport);
  await act(() => result.current.load('camera'));
  expect(result.current.error).toBe('positions.photo.load_error');
  expect(result.current.photo).toBeNull();
  expect(result.current.busy).toBe(false);
});

it('runs recognition on loaded pixels and calibration, then allows recalibration', async () => {
  const p = newPosition();
  const observation = { points: p.points, bar: p.bar, checkers: [{ center: { x: 5, y: 5 }, radiusX: 3, radiusY: 3, player: 'white' as const, point: 6, support: 0.8 }], reviewRequired: true as const };
  jest.mocked(recognizeBoard).mockReturnValue(observation);
  const { result } = renderHook(usePhotoImport);
  await act(() => result.current.load('demo'));
  await act(() => result.current.recognize());
  expect(recognizeBoard).toHaveBeenCalledWith(photo.image, photo.calibration);
  expect(result.current.observation).toBe(observation);
  act(() => result.current.recalibrate());
  expect(result.current.observation).toBeNull();
  expect(result.current.corners).toEqual([]);
});

it('reports a blank reading instead of importing an empty board', async () => {
  const p = newPosition(true);
  jest.mocked(recognizeBoard).mockReturnValue({ points: p.points, bar: p.bar, checkers: [], reviewRequired: true });
  const { result } = renderHook(usePhotoImport);
  await act(() => result.current.load('demo'));
  await act(() => result.current.recognize());
  expect(result.current.observation).toBeNull();
  expect(result.current.error).toBe('positions.photo.no_checkers');
});
