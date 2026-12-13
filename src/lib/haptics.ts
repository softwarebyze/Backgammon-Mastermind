import * as Haptics from 'expo-haptics';

/** Space repeated impacts so a fast drag reads as separate checkers, not one buzz. */
const PULSE_GAP_MS = 30;
const MAX_PULSES = 15;

/** Haptics can throw on some Android emulators/devices — never block UI. */
function safeHaptic(fn: () => Promise<void>) {
  void fn().catch(() => {});
}

function repeatHaptic(fn: () => Promise<void>, times: number) {
  const count = Math.min(MAX_PULSES, Math.max(1, Math.floor(times)));
  for (let index = 0; index < count; index++) {
    if (index === 0)
      safeHaptic(fn);
    else
      setTimeout(() => safeHaptic(fn), index * PULSE_GAP_MS);
  }
}

/** One light impact per checker added. */
export function hapticLight(times = 1) {
  repeatHaptic(() => Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light), times);
}

/** One selection tick per checker removed. */
export function hapticSelection(times = 1) {
  repeatHaptic(() => Haptics.selectionAsync(), times);
}

/** A rejected action (blocked move, exhausted checkers) — stronger than a tick. */
export function hapticWarning() {
  safeHaptic(() => Haptics.notificationAsync(Haptics.NotificationFeedbackType.Warning));
}
