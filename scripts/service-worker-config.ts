import type { GenerateSWOptions, GetManifestOptions, ManifestEntry } from 'workbox-build';

import { existsSync } from 'node:fs';
import { join } from 'node:path';

/**
 * Offline contract for the web build.
 *
 * Two tiers, because one 26MB install is too slow for slow links:
 *
 * 1. Install precaches the app shell — the JS bundle and its lazy chunks,
 *    fonts, sounds, images and legal pages — so a first visit works offline
 *    as soon as the worker takes over.
 * 2. The bgsage engine (~13MB) is deliberately left out of the install. Its
 *    CacheFirst runtime route stores it when the app loads it, and
 *    `warmEngineCache` in pwa.ts fetches it once the app is interactive. That
 *    keeps the install inside Chrome's 5-minute event limit on 3G, and means
 *    the engine is downloaded once instead of once by the page and again by
 *    the precache.
 *
 * Workbox stamps each precached entry with a content hash: a deploy
 * re-downloads only the files that changed, and nothing has to be versioned
 * by hand.
 */

/** Workbox's default cap is 2MB; keep room for a wide WebAssembly build. */
const MAX_FILE_BYTES = 25 * 1024 * 1024;

/** Server-rendered pages that must never be answered with the app shell. */
const LEGAL_PAGES = ['privacy', 'terms'] as const;

/** Engine files: cached on first use, never part of the install precache. */
export const ENGINE_CACHE_NAME = 'bgsage-engine';
export const ENGINE_ASSETS = ['bgsage.js', 'bgsage.wasm', 'bgsage.data'] as const;

/** What gets precached at install — shared by the build and the unit tests. */
export function precacheOptions(distDir: string): GetManifestOptions {
  return {
    globDirectory: distDir,
    globPatterns: ['**/*'],
    // sw.js is the worker itself; metadata.json is Expo export bookkeeping.
    // bgsage/** is warmed by the runtime cache instead (see above).
    globIgnores: ['sw.js', 'metadata.json', '**/*.map', 'bgsage/**'],
    maximumFileSizeToCacheInBytes: MAX_FILE_BYTES,
    // `/privacy` (no slash) is a Vercel rewrite of privacy/index.html; cache
    // it under the URL players actually open. `/privacy/` resolves to the
    // globbed privacy/index.html via Workbox's directoryIndex.
    templatedURLs: Object.fromEntries(
      LEGAL_PAGES.map(page => [`/${page}`, [`${page}/index.html`]]),
    ),
  };
}

export function serviceWorkerOptions(distDir: string): GenerateSWOptions {
  return {
    ...precacheOptions(distDir),
    swDest: `${distDir}/sw.js`,
    cacheId: 'bam',
    mode: 'production',
    sourcemap: false,
    // One self-contained file: no runtime fetched from a CDN, no extra chunk.
    inlineWorkboxRuntime: true,
    // Every app route is the same SPA shell.
    navigateFallback: '/index.html',
    navigateFallbackDenylist: LEGAL_PAGES.map(page => new RegExp(`^/${page}(/|$)`)),
    // Shell precache matching ignores campaign params and `v`; the engine's
    // runtime-cache URLs are matched exactly, including `?v=`.
    ignoreURLParametersMatching: [/^utm_/, /^fbclid$/, /^v$/],
    // The engine is not precached. This route stores it the first time the
    // page loads it, so a later visit is offline-ready without a second copy.
    runtimeCaching: [
      {
        urlPattern: /\/bgsage\/bgsage\.(?:js|wasm|data)(?:\?|$)/,
        handler: 'CacheFirst',
        options: {
          cacheName: ENGINE_CACHE_NAME,
          expiration: { maxEntries: ENGINE_ASSETS.length },
          cacheableResponse: { statuses: [0, 200] },
        },
      },
    ],
    // Take over straight away; pwa.ts offers a reload toast on updates.
    skipWaiting: true,
    clientsClaim: true,
    cleanupOutdatedCaches: true,
  };
}

/**
 * Files the app cannot start without. A build that would precache less than
 * this fails loudly instead of shipping a worker that only works online. The
 * engine is checked separately: it is warmed at runtime, not precached.
 */
const REQUIRED: { label: string; test: (url: string) => boolean }[] = [
  { label: 'index.html', test: url => url === 'index.html' },
  { label: 'JS entry bundle', test: url => /^_expo\/static\/js\/web\/entry-[\w-]+\.js$/.test(url) },
  { label: '/privacy', test: url => url === '/privacy' },
  { label: '/terms', test: url => url === '/terms' },
];

export function missingPrecacheFiles(entries: Pick<ManifestEntry, 'url'>[]): string[] {
  const urls = entries.map(entry => entry.url);
  return REQUIRED.filter(({ test }) => !urls.some(test)).map(({ label }) => label);
}

/**
 * The build must still ship the engine files: the runtime cache and
 * `warmEngineCache` can only fetch what `expo export` copied to dist/.
 */
export function missingEngineFiles(distDir: string): string[] {
  return ENGINE_ASSETS
    .map(asset => `bgsage/${asset}`)
    .filter(path => !existsSync(join(distDir, path)));
}
