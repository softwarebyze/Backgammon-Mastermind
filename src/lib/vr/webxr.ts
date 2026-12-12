/**
 * WebXR capability detection for the web build.
 *
 * The offer is gated on real capability, not user-agent sniffing: a secure
 * context plus `navigator.xr.isSessionSupported('immersive-vr')`. Quest
 * Browser satisfies both; desktop and phone browsers do not, so they never
 * see a dead "Enter VR" control.
 */

export const WEBXR_OFFER_DISMISSED_KEY = 'WEBXR_OFFER_DISMISSED';

type XrSystemLike = {
  isSessionSupported: (mode: string) => Promise<boolean>;
};

export type XrNavigatorLike = {
  xr?: XrSystemLike;
};

/** Resolve whether an immersive-vr session can start, swallowing probe errors. */
export async function isImmersiveVrSupported(
  nav: XrNavigatorLike | undefined,
  isSecureContext: boolean,
): Promise<boolean> {
  if (!isSecureContext || !nav?.xr)
    return false;
  try {
    return await nav.xr.isSessionSupported('immersive-vr');
  }
  catch {
    return false;
  }
}

/** Browser entry point: reads the live globals, safe to call anywhere. */
export function detectImmersiveVrSupport(): Promise<boolean> {
  const nav = typeof navigator === 'undefined'
    ? undefined
    : (navigator as XrNavigatorLike);
  const secure = typeof window !== 'undefined' && window.isSecureContext === true;
  return isImmersiveVrSupported(nav, secure);
}
