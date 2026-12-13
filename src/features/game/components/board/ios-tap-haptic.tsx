/** Native builds use their real haptic engine; Safari's switch trick is web-only. */
export function IosTapHaptic() {
  return null;
}
