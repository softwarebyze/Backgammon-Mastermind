type Vec3 = [number, number, number];

const HEX_PATTERN = /^[\da-f]{6}$/i;

/** Parse a CSS hex color (#rgb or #rrggbb) into normalized RGB for SkSL uniforms. */
export function hexToVec3(hex: string): Vec3 {
  const value = hex.trim().replace(/^#/, '');
  const expanded = value.length === 3
    ? value.split('').map(char => char + char).join('')
    : value;

  if (!HEX_PATTERN.test(expanded)) {
    throw new Error(`Invalid hex color: ${hex}`);
  }

  return [
    Number.parseInt(expanded.slice(0, 2), 16) / 255,
    Number.parseInt(expanded.slice(2, 4), 16) / 255,
    Number.parseInt(expanded.slice(4, 6), 16) / 255,
  ];
}

/**
 * Convert a frame clock (milliseconds) into shader seconds.
 * Reduced-motion users get a frozen frame so the effect stays still.
 */
export function shaderClockSeconds(elapsedMs: number, speed = 1, animate = true): number {
  'worklet';
  if (!animate || !Number.isFinite(elapsedMs)) {
    return 0;
  }
  const safeSpeed = Number.isFinite(speed) && speed > 0 ? speed : 1;
  return (Math.max(0, elapsedMs) / 1000) * safeSpeed;
}

/** Keep shader strength inside the 0..1 range SkSL expects. */
export function clampShaderIntensity(value: number): number {
  'worklet';
  if (!Number.isFinite(value)) {
    return 0;
  }
  return Math.min(1, Math.max(0, value));
}
