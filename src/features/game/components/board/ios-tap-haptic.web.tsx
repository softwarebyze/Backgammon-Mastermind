import type { CSSProperties } from 'react';

function isIOS(): boolean {
  if (typeof navigator === 'undefined')
    return false;
  return /iP(hone|ad|od)/.test(navigator.userAgent)
    || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
}

const labelStyle: CSSProperties = {
  position: 'absolute',
  inset: 0,
  touchAction: 'manipulation',
  WebkitTapHighlightColor: 'transparent',
};

const switchStyle: CSSProperties = {
  position: 'absolute',
  width: 1,
  height: 1,
  margin: 0,
  visibility: 'hidden',
};

/**
 * iOS Safari only plays the native switch tick for a real tap. A transparent
 * label over the stack forwards that trusted tap to a hidden switch; scripted
 * clicks stopped working in iOS 26.5. The switch itself stays out from under
 * the finger, so a drag still reaches the stack gesture.
 */
export function IosTapHaptic() {
  if (!isIOS())
    return null;
  return (
    <label
      aria-hidden
      style={labelStyle}
      onClick={event => event.stopPropagation()}
    >
      <input
        type="checkbox"
        {...{ switch: '' }}
        tabIndex={-1}
        style={switchStyle}
        onClick={event => event.stopPropagation()}
      />
    </label>
  );
}
