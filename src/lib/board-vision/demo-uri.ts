import { Asset } from 'expo-asset';

export async function demoUri() {
  const asset = Asset.fromModule(require('../../../assets/board-vision/demo.jpg'));
  await asset.downloadAsync();
  return asset.localUri ?? asset.uri;
}
