/**
 * Web haptics: the Vibration API on Android/desktop Chrome, plus iOS Safari's
 * switch-control haptic where the Vibration API is missing. Desktop browsers
 * without a vibration motor stay silent; that cannot be emulated.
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
 * iOS Safari has no Vibration API. Toggling a hidden switch control produces
 * the system switch haptic, which is the only web haptic iOS exposes.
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
