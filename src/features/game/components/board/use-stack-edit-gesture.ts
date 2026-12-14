import { useMemo, useRef } from 'react';
import { Gesture } from 'react-native-gesture-handler';
import { runOnJS, useSharedValue } from 'react-native-reanimated';

export type StackEditHandlers = {
  onStart: (point: number, localY: number) => void;
  onDelta: (point: number, steps: number) => void;
  onEnd: (point: number, tap: boolean, steps?: number) => void;
  /** The stroke on `point` was cancelled or failed (it may never have started). */
  onCancel: (point: number) => void;
  onAdjust: (point: number, delta: number) => void;
};

/** Quantize on the UI thread: React only updates when a checker count changes. */
export function useStackEditGesture(point: number, step: number, handlers?: StackEditHandlers) {
  const latest = useRef(handlers);
  latest.current = handlers;
  const quantum = useSharedValue(0);
  const originX = useSharedValue(0);
  const originY = useSharedValue(0);
  const finalX = useSharedValue(0);
  const finalY = useSharedValue(0);
  // -1 means no active stroke. A second finger must not fail this recognizer
  // once the first finger has started, or the editor would unlock page scroll
  // while that finger is still dragging.
  const pointerId = useSharedValue(-1);
  const callbacks = useMemo(() => ({
    start: (y: number) => latest.current?.onStart(point, y),
    move: (value: number) => latest.current?.onDelta(point, value),
    end: (tap: boolean, steps: number) => latest.current?.onEnd(point, tap, steps),
    cancel: () => latest.current?.onCancel(point),
  }), [point]);
  const enabled = !!handlers;
  return useMemo(() => Gesture.Manual()
    .enabled(enabled)
    .shouldCancelWhenOutside(false)
    .onTouchesDown((event, manager) => {
      if (event.numberOfTouches !== 1) {
        if (pointerId.value < 0)
          manager.fail();
        return;
      }
      const touch = event.changedTouches[0];
      if (!touch)
        return;
      pointerId.value = touch.id ?? 0;
      quantum.value = 0;
      originX.value = touch.absoluteX;
      originY.value = touch.absoluteY;
      finalX.value = touch.absoluteX;
      finalY.value = touch.absoluteY;
      // gesture-handler 3.3 on iOS delivers this touch before it records BEGAN
      // and drops activate() from an UNDETERMINED handler, so the recognizer
      // stayed Possible and the page's UIScrollView pan took the drag ~10pt in
      // (fixed upstream in 3.4, software-mansion/react-native-gesture-handler#4535).
      // begin() records BEGAN synchronously; elsewhere it is a no-op.
      manager.begin();
      manager.activate();
      runOnJS(callbacks.start)(touch.y);
    })
    .onTouchesMove((event) => {
      const touch = event.changedTouches[0];
      if (!touch || (touch.id ?? 0) !== pointerId.value)
        return;
      finalX.value = touch.absoluteX;
      finalY.value = touch.absoluteY;
      const value = Math.trunc((touch.absoluteY - originY.value) / step);
      if (value !== quantum.value) {
        quantum.value = value;
        runOnJS(callbacks.move)(value);
      }
    })
    .onTouchesUp((event, manager) => {
      const touch = event.changedTouches[0];
      if (touch) {
        if ((touch.id ?? 0) !== pointerId.value)
          return;
        finalX.value = touch.absoluteX;
        finalY.value = touch.absoluteY;
      }
      manager.end();
    })
    // onEnd only fires when the recognizer reached ACTIVE. On iOS with
    // gesture-handler 3 a stroke can finish from BEGAN, so onEnd never runs and
    // the page's scroll lock would stay on. onFinalize runs on every exit.
    .onFinalize((_event, success) => {
      const dy = finalY.value - originY.value;
      const dx = finalX.value - originX.value;
      pointerId.value = -1;
      if (success)
        runOnJS(callbacks.end)(Math.abs(dy) < 5 && Math.abs(dx) < 5, Math.trunc(dy / step));
      else
        runOnJS(callbacks.cancel)();
    }), [enabled, step, callbacks, quantum, originX, originY, finalX, finalY, pointerId]);
}
