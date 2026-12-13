import { ImageManipulator } from 'expo-image-manipulator';
import * as ImagePicker from 'expo-image-picker';
import { decode } from 'jpeg-js';
import { pickBoardPhoto } from './load-photo';

jest.mock('expo-asset', () => ({ Asset: {} }));
jest.mock('expo-image-manipulator', () => ({ ImageManipulator: { manipulate: jest.fn() }, SaveFormat: { JPEG: 'jpeg' } }));
jest.mock('expo-image-picker', () => ({ requestCameraPermissionsAsync: jest.fn(), launchCameraAsync: jest.fn(), launchImageLibraryAsync: jest.fn() }));
jest.mock('jpeg-js', () => ({ decode: jest.fn() }));

beforeEach(() => jest.resetAllMocks());

it('does not decode a cancelled library selection', async () => {
  jest.mocked(ImagePicker.launchImageLibraryAsync).mockResolvedValue({ canceled: true, assets: null });
  const onSelected = jest.fn();
  expect(await pickBoardPhoto('library', onSelected)).toBeNull();
  expect(onSelected).not.toHaveBeenCalled();
  expect(ImageManipulator.manipulate).not.toHaveBeenCalled();
});

it('requires camera permission before opening the camera', async () => {
  jest.mocked(ImagePicker.requestCameraPermissionsAsync).mockResolvedValue({ granted: false } as never);
  await expect(pickBoardPhoto('camera')).rejects.toThrow('Camera permission');
  expect(ImagePicker.launchCameraAsync).not.toHaveBeenCalled();
});

it.each([false, true])('caps local image dimensions and releases native buffers (decode failure: %s)', async (failure) => {
  const original = { width: 4000, height: 3000, release: jest.fn() };
  const rendered = { saveAsync: jest.fn().mockResolvedValue({ uri: 'file:///normalized.jpg', base64: 'AQID' }), release: jest.fn() };
  const source = { renderAsync: jest.fn().mockResolvedValue(original), release: jest.fn() };
  const resized = { resize: jest.fn(), renderAsync: jest.fn().mockResolvedValue(rendered), release: jest.fn() };
  jest.mocked(ImageManipulator.manipulate).mockReturnValueOnce(source as never).mockReturnValueOnce(resized as never);
  jest.mocked(ImagePicker.launchImageLibraryAsync).mockResolvedValue({ canceled: false, assets: [{ uri: 'file:///picked.jpg' }] } as never);
  const pixels = { width: 1000, height: 750, data: new Uint8Array(4) };
  if (failure)
    jest.mocked(decode).mockImplementation(() => { throw new Error('Invalid JPEG'); });
  else jest.mocked(decode).mockReturnValue(pixels as never);
  if (failure)
    await expect(pickBoardPhoto('library')).rejects.toThrow('Invalid JPEG');
  else expect(await pickBoardPhoto('library')).toEqual({ uri: 'file:///normalized.jpg', capturedAt: expect.any(Number), jpeg: 'data:image/jpeg;base64,AQID', image: pixels });
  expect(resized.resize).toHaveBeenCalledWith({ width: 1000, height: 750 });
  expect(decode).toHaveBeenCalledWith(new Uint8Array([1, 2, 3]), { useTArray: true, maxResolutionInMP: 2, maxMemoryUsageInMB: 64 });
  for (const resource of [source, original, resized, rendered]) expect(resource.release).toHaveBeenCalledTimes(1);
});
