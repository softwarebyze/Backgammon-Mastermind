/**
 * Web haptics: the Vibration API on Android/desktop Chrome. iOS Safari has no
 * Vibration API, and since iOS 26.5 its switch control only ticks for a real
 * tap, not a scripted click. Tappable surfaces can use a visible label over a
 * hidden switch (see the position editor); this fallback remains best-effort
 * for callers without one. Desktop browsers without a motor stay silent.
 */

/**
 * Short patterns keep rapid stack drags crisp instead of one long buzz. Phones
 * need roughly 20ms before a motor is felt at all; the old 8–12ms ticks were
 * imperceptible on Android, so web sits slightly above the native impulse.
 */
const LIGHT = 24;
const SELECTION = 16;
const WARNING = [32, 60, 32];

function canVibrate(): boolean {
  return typeof navigator !== 'undefined' && typeof navigator.vibrate === 'function';
}

function vibrate(pattern: number | number[]): boolean {
  try {
    return navigator.vibrate(pattern);
  }
  catch {
    return false;
  }
}

function isIOS(): boolean {
  if (typeof navigator === 'undefined')
    return false;
  return /iP(hone|ad|od)/.test(navigator.userAgent)
    || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
}

/**
 * iOS Safari has no Vibration API. Scripted toggles of a hidden switch produce
 * the system tick through iOS 26.4; 26.5+ ignores them. Position stacks use a
 * real-tap label overlay instead, so this is only a best-effort fallback.
 */
function iosSwitchHaptic() {
  try {
    const label = document.createElement('label');
    label.setAttribute('aria-hidden', 'true');
    label.style.display = 'none';
    const input = document.createElement('input');
    input.type = 'checkbox';
    input.setAttribute('switch', '');
    label.appendChild(input);
    document.head.appendChild(label);
    label.click();
    label.remove();
  }
  catch {
    // Haptics must never interrupt editing.
  }
}

function pulse(pattern: number | number[]) {
  if (canVibrate()) {
    vibrate(pattern);
    return;
  }
  if (isIOS())
    iosSwitchHaptic();
}

export function hapticLight() {
  pulse(LIGHT);
}

export function hapticSelection() {
  pulse(SELECTION);
}

/** A rejected action (blocked move, exhausted checkers) — stronger than a tick. */
export function hapticWarning() {
  pulse(WARNING);
}
