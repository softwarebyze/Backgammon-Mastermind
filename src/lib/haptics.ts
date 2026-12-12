import * as Haptics from 'expo-haptics';

/** Haptics can throw on some Android emulators/devices — never block UI. */
function safeHaptic(fn: () => Promise<void>) {
  void fn().catch(() => {});
}

export function hapticLight() {
  safeHaptic(() => Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light));
}

export function hapticSelection() {
  safeHaptic(() => Haptics.selectionAsync());
}

/** A rejected action (blocked move, exhausted checkers) — stronger than a tick. */
export function hapticWarning() {
  safeHaptic(() => Haptics.notificationAsync(Haptics.NotificationFeedbackType.Warning));
}
