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

/** Space repeated pulses so a fast drag reads as separate checkers, not one buzz. */
const PULSE_GAP_MS = 30;
const MAX_PULSES = 15;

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

function pulseOnce(pattern: number | number[]) {
  if (canVibrate()) {
    vibrate(pattern);
    return;
  }
  if (isIOS())
    iosSwitchHaptic();
}

function pulse(pattern: number | number[], times = 1) {
  const count = Math.min(MAX_PULSES, Math.max(1, Math.floor(times)));
  for (let index = 0; index < count; index++) {
    if (index === 0)
      pulseOnce(pattern);
    else
      setTimeout(() => pulseOnce(pattern), index * PULSE_GAP_MS);
  }
}

/** One light pulse per checker added. */
export function hapticLight(times = 1) {
  pulse(LIGHT, times);
}

/** One selection pulse per checker removed. */
export function hapticSelection(times = 1) {
  pulse(SELECTION, times);
}

/** A rejected action (blocked move, exhausted checkers) — stronger than a tick. */
export function hapticWarning() {
  pulse(WARNING);
}
