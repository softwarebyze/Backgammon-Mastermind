import { Platform } from 'react-native';
import { showMessage } from 'react-native-flash-message';

import { translate } from '@/lib/i18n';

type PwaEnvironment = {
  platform: string;
  production: boolean;
  hasServiceWorker: boolean;
};

/**
 * The PWA is an enhancement, never a requirement: registering a worker and
 * offering the reload prompt must never break the game.
 */
export function shouldRegisterPwa(env: PwaEnvironment): boolean {
  return env.platform === 'web' && env.production && env.hasServiceWorker;
}

function reload(): void {
  if (typeof window !== 'undefined') {
    window.location.reload();
  }
}

function promptReload(): void {
  showMessage({
    message: translate('pwa.update_available'),
    type: 'info',
    // Stay on screen until the player taps it: a disappearing toast could
    // leave a long-lived tab running old code with no way to update.
    autoHide: false,
    onPress: reload,
  });
}

/**
 * Ask the browser not to evict the offline cache under storage pressure.
 *
 * Only for the installed app: some browsers (Firefox) answer `persist()` with
 * a permission prompt, which a first-time visitor should never see. Installed
 * players are the ones who rely on offline play, and Chrome/Safari grant it
 * to them without asking. A refusal leaves the default best-effort storage.
 */
export function requestPersistentStorage(): void {
  if (typeof navigator === 'undefined' || typeof window === 'undefined') {
    return;
  }
  const installed = window.matchMedia?.('(display-mode: standalone)').matches
    || (navigator as Navigator & { standalone?: boolean }).standalone === true;
  const storage = navigator.storage;
  if (!installed || typeof storage?.persist !== 'function') {
    return;
  }
  void storage.persist().catch(() => {});
}

type IdleWindow = Window & {
  requestIdleCallback?: (callback: () => void, options?: { timeout?: number }) => number;
};

async function engineAssetUrls(): Promise<readonly string[]> {
  const bgsage = await import('expo-bgsage');
  return bgsage.SAGE_WEB_ASSET_URLS;
}

/**
 * Put the engine in the offline cache after the app is interactive.
 *
 * The install precache deliberately skips the ~13MB engine so it fits inside
 * Chrome's 5-minute event limit on slow links. This runs from the page, where
 * no such deadline applies. The worker's CacheFirst route already stored any
 * file the app loaded itself, so that file is never downloaded twice.
 *
 * `loadUrls` is injectable so unit tests can run without the engine package.
 */
export async function warmEngineCache(
  loadUrls: () => Promise<readonly string[]> = engineAssetUrls,
): Promise<void> {
  if (typeof caches === 'undefined' || !navigator.serviceWorker?.controller) {
    return;
  }
  let urls: readonly string[];
  try {
    urls = await loadUrls();
  }
  catch {
    return;
  }
  for (const url of urls) {
    try {
      if (await caches.match(url)) {
        continue;
      }
      const response = await fetch(url);
      if (!response.ok) {
        continue;
      }
      // The worker tees the body into its runtime cache and stores it under
      // waitUntil. Read the body to completion so that store finishes;
      // cancelling it aborts the download (and the cache write).
      await response.arrayBuffer();
    }
    catch {
      // Best effort. A flaky connection can finish the warm on a later visit.
      return;
    }
  }
}

/**
 * Resolve once this page is controlled, so its fetches pass through the worker.
 * Exported for the slow-first-claim regression test.
 */
export async function whenControlled(
  container: Pick<ServiceWorkerContainer, 'controller' | 'ready'> & {
    addEventListener: (type: 'controllerchange', listener: () => void) => void;
  } = navigator.serviceWorker,
): Promise<void> {
  if (container.controller) {
    return;
  }
  // `ready` waits for the worker to activate. On a slow link that is the whole
  // shell precache, so a short cap here would skip the warm entirely.
  await container.ready;
  if (container.controller) {
    return;
  }
  await new Promise<void>((resolve) => {
    container.addEventListener('controllerchange', () => resolve());
  });
}

function scheduleEngineWarm(): void {
  const idleWindow = window as IdleWindow;
  const run = () => {
    void warmEngineCache();
  };
  if (typeof idleWindow.requestIdleCallback === 'function') {
    idleWindow.requestIdleCallback(run, { timeout: 10_000 });
  }
  else {
    window.setTimeout(run, 3_000);
  }
}

/**
 * Register the offline worker on the web and prompt for a reload when a new
 * version takes over. Returns a cleanup function; safe to call on native.
 */
export function registerServiceWorker(): (() => void) | undefined {
  if (typeof navigator === 'undefined') {
    return undefined;
  }
  const hasServiceWorker = 'serviceWorker' in navigator;
  if (!shouldRegisterPwa({
    platform: Platform.OS,
    production: process.env.NODE_ENV === 'production',
    hasServiceWorker,
  })) {
    return undefined;
  }

  // A controller on the way in means this tab already ran the app; a new
  // worker taking over is then an update worth offering to load.
  let hadController = navigator.serviceWorker.controller !== null;
  let prompted = false;
  const onControllerChange = () => {
    if (hadController && !prompted) {
      prompted = true;
      promptReload();
    }
    // The first claim is setup, not an update: later takeovers are updates.
    hadController = true;
  };
  navigator.serviceWorker.addEventListener('controllerchange', onControllerChange);

  let registration: ServiceWorkerRegistration | undefined;
  let disposed = false;
  const checkForUpdate = () => {
    if (document.visibilityState === 'visible') {
      void registration?.update().catch(() => {});
    }
  };

  void navigator.serviceWorker
    .register('/sw.js', { scope: '/' })
    .then((registered) => {
      if (disposed) {
        return;
      }
      registration = registered;
      document.addEventListener('visibilitychange', checkForUpdate);
      requestPersistentStorage();
      // Off the critical path: only after the shell is interactive and the
      // worker controls this page can a fetch fill the engine cache.
      void whenControlled().then(scheduleEngineWarm);
    })
    // Offline support is optional: a blocked worker (private mode, old
    // browser) simply leaves the app in its current online-only state.
    .catch(() => {});

  return () => {
    disposed = true;
    navigator.serviceWorker.removeEventListener('controllerchange', onControllerChange);
    document.removeEventListener('visibilitychange', checkForUpdate);
  };
}
