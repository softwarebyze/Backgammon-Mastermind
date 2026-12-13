import type * as PickerModule from 'expo-image-picker';
import type { PixelImage } from './types';
import { Asset } from 'expo-asset';
import { decodePhoto } from './decode-photo';

export type BoardPhoto = { uri: string; jpeg?: string; capturedAt?: number; image: PixelImage };

export async function pickBoardPhoto(source: 'library' | 'camera', onSelected?: () => void): Promise<BoardPhoto | null> {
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
  onSelected?.();
  return decodePhoto(selected.assets[0].uri);
}

export async function loadDemoPhoto(): Promise<BoardPhoto> {
  const asset = Asset.fromModule(require('../../../assets/board-vision/demo.jpg'));
  await asset.downloadAsync();
  return decodePhoto(asset.localUri ?? asset.uri);
}
