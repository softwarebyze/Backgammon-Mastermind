import { requestPersistentStorage, shouldRegisterPwa, warmEngineCache, whenControlled } from './pwa';

describe('service worker registration gating', () => {
  it('registers only on the web, in production, on a browser that supports workers', () => {
    expect(
      shouldRegisterPwa({ platform: 'web', production: true, hasServiceWorker: true }),
    ).toBe(true);
  });

  it.each([
    ['native app', { platform: 'ios', production: true, hasServiceWorker: true }],
    ['development server', { platform: 'web', production: false, hasServiceWorker: true }],
    ['browser without service workers', { platform: 'web', production: true, hasServiceWorker: false }],
  ])('stays out of the way in %s', (_label, env) => {
    expect(shouldRegisterPwa(env)).toBe(false);
  });
});

describe('persistent storage request', () => {
  const persist = jest.fn(() => Promise.resolve(true));
  const originalStorage = Object.getOwnPropertyDescriptor(navigator, 'storage');
  const originalMatchMedia = window.matchMedia;

  function displayMode(standalone: boolean) {
    window.matchMedia = jest.fn(() => ({ matches: standalone })) as unknown as typeof window.matchMedia;
  }

  beforeEach(() => {
    persist.mockClear();
    Object.defineProperty(navigator, 'storage', { value: { persist }, configurable: true });
  });

  afterAll(() => {
    window.matchMedia = originalMatchMedia;
    if (originalStorage) {
      Object.defineProperty(navigator, 'storage', originalStorage);
    }
    else {
      delete (navigator as { storage?: unknown }).storage;
    }
  });

  it('asks the installed app to keep its offline cache', () => {
    displayMode(true);
    requestPersistentStorage();
    expect(persist).toHaveBeenCalledTimes(1);
  });

  it('never prompts a visitor in a browser tab', () => {
    displayMode(false);
    requestPersistentStorage();
    expect(persist).not.toHaveBeenCalled();
  });
});

describe('engine cache warm', () => {
  const originalFetch = globalThis.fetch;
  const originalServiceWorker = Object.getOwnPropertyDescriptor(navigator, 'serviceWorker');
  const originalCaches = (globalThis as { caches?: unknown }).caches;

  function setController(controller: object | null) {
    Object.defineProperty(navigator, 'serviceWorker', {
      value: {
        controller,
        addEventListener: jest.fn(),
        removeEventListener: jest.fn(),
      },
      configurable: true,
    });
  }

  afterEach(() => {
    globalThis.fetch = originalFetch;
    if (originalCaches === undefined) {
      delete (globalThis as { caches?: unknown }).caches;
    }
    else {
      (globalThis as { caches?: unknown }).caches = originalCaches;
    }
    if (originalServiceWorker) {
      Object.defineProperty(navigator, 'serviceWorker', originalServiceWorker);
    }
    else {
      delete (navigator as { serviceWorker?: unknown }).serviceWorker;
    }
  });

  it('waits until the worker controls the page', async () => {
    setController(null);
    const fetchMock = jest.fn();
    globalThis.fetch = fetchMock as unknown as typeof fetch;
    (globalThis as { caches?: unknown }).caches = { match: jest.fn() };

    await warmEngineCache(async () => ['/bgsage/bgsage.data?v=context-v1']);

    expect(fetchMock).not.toHaveBeenCalled();
  });

  it('fetches and drains only the engine files that are not cached yet', async () => {
    setController({});
    const urls = ['/bgsage/bgsage.js?v=context-v1', '/bgsage/bgsage.data?v=context-v1'];
    const match = jest.fn((url: string) => (url === urls[1] ? Promise.resolve({}) : Promise.resolve(undefined)));
    const arrayBuffer = jest.fn(() => Promise.resolve(new ArrayBuffer(1)));
    const response = { ok: true, arrayBuffer };
    const fetchMock = jest.fn(async () => response);
    (globalThis as { caches?: unknown }).caches = { match };
    globalThis.fetch = fetchMock as unknown as typeof fetch;

    await warmEngineCache(async () => urls);

    expect(fetchMock).toHaveBeenCalledTimes(1);
    expect(fetchMock).toHaveBeenCalledWith(urls[0]);
    expect(arrayBuffer).toHaveBeenCalledTimes(1);
  });
});

describe('when controlled', () => {
  it('waits for a slow first claim instead of giving up', async () => {
    let controller: ServiceWorker | null = null;
    let resolveReady!: (registration: ServiceWorkerRegistration) => void;
    const ready = new Promise<ServiceWorkerRegistration>((resolve) => {
      resolveReady = resolve;
    });
    let onControllerChange: (() => void) | undefined;
    const container = {
      get controller() {
        return controller;
      },
      ready,
      addEventListener: jest.fn((type: string, listener: () => void) => {
        if (type === 'controllerchange') {
          onControllerChange = listener;
        }
      }),
    };

    let settled = false;
    const waiting = whenControlled(container).then(() => {
      settled = true;
    });

    resolveReady({} as ServiceWorkerRegistration);
    await Promise.resolve();
    await Promise.resolve();
    expect(settled).toBe(false);

    controller = {} as ServiceWorker;
    onControllerChange?.();
    await waiting;
    expect(settled).toBe(true);
  });
});
