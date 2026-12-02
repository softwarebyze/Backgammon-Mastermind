import type * as ManipulatorModule from 'expo-image-manipulator';
import type * as PickerModule from 'expo-image-picker';
import type { BoardCalibration, PixelImage } from './types';
import { Asset } from 'expo-asset';
import { decode } from 'jpeg-js';

export type BoardPhoto = { uri: string; image: PixelImage; calibration?: BoardCalibration };

/** Normalize orientation and cap decoded memory before the pure-JS recognizer runs. */
async function decodePhoto(uri: string): Promise<BoardPhoto> {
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
    resized.resize({ width: Math.round(original.width * scale), height: Math.round(original.height * scale) });
    const rendered = await resized.renderAsync();
    resources.push(rendered);
    const result = await rendered.saveAsync({ format: SaveFormat.JPEG, compress: 0.95, base64: true });
    if (!result.base64)
      throw new Error('Could not decode photo');
    const raw = globalThis.atob(result.base64);
    const bytes = Uint8Array.from(raw, char => char.charCodeAt(0));
    const image = decode(bytes, { useTArray: true, maxResolutionInMP: 2, maxMemoryUsageInMB: 64 });
    return { uri: result.uri, image };
  }
  finally {
    // Native full-resolution buffers should not linger between repeated imports.
    for (const resource of resources.reverse()) resource.release();
  }
}

export async function pickBoardPhoto(source: 'library' | 'camera'): Promise<BoardPhoto | null> {
  // Existing builds can receive a JS preview before rebuilding with the photo module.
  // Let the import flow handle missing native support without preventing app startup.
  const ImagePicker = require('expo-image-picker') as typeof PickerModule;
  if (source === 'camera') {
    const permission = await ImagePicker.requestCameraPermissionsAsync();
    if (!permission.granted)
      throw new Error('Camera permission is required');
  }
  const options: PickerModule.ImagePickerOptions = { mediaTypes: ['images'], allowsEditing: false, quality: 1, exif: false };
  const selected = source === 'camera'
    ? await ImagePicker.launchCameraAsync(options)
    : await ImagePicker.launchImageLibraryAsync(options);
  if (selected.canceled || !selected.assets[0])
    return null;
  return decodePhoto(selected.assets[0].uri);
}

export async function loadDemoPhoto(): Promise<BoardPhoto> {
  const asset = Asset.fromModule(require('../../../assets/board-vision/demo.jpg'));
  await asset.downloadAsync();
  const photo = await decodePhoto(asset.localUri ?? asset.uri);
  // The bundled example's geometry is known; user photos always require calibration.
  const metadata = require('../../../assets/board-vision/demo.json') as { width: number; height: number; corners: BoardCalibration['corners']; barRatio: number };
  photo.calibration = { barRatio: metadata.barRatio, corners: metadata.corners.map(p => ({ x: p.x * photo.image.width / metadata.width, y: p.y * photo.image.height / metadata.height })) as BoardCalibration['corners'] };
  return photo;
}
