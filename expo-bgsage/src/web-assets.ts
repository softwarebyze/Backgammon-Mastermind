// expo-bgsage/src/web-assets.ts — Where the web engine files live.
//
// Kept apart from web-engine.ts so the host app can warm the offline cache
// without importing (and bundling) the engine loader itself.

/** Served from the host app's public/ dir (Expo serves public/ at root). */
export const SAGE_ASSET_BASE = '/bgsage/';

/** Busts the HTTP cache only; the service worker revision tracks content. */
export const SAGE_ASSET_VERSION = 'context-v1';

export type SageWebAsset = 'bgsage.js' | 'bgsage.wasm' | 'bgsage.data';

export function sageWebAssetUrl(asset: SageWebAsset): string {
  return `${SAGE_ASSET_BASE}${asset}?v=${SAGE_ASSET_VERSION}`;
}

/** The engine files the app warms into the offline cache after first paint. */
export const SAGE_WEB_ASSET_URLS: readonly string[] = (
  ['bgsage.js', 'bgsage.wasm', 'bgsage.data'] as const
).map(sageWebAssetUrl);
