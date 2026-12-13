import type { ReactElement } from 'react';
import type { StackEditHandlers } from './use-stack-edit-gesture';
import { Platform, View } from 'react-native';
import { GestureDetector } from 'react-native-gesture-handler';
import { IosTapHaptic } from './ios-tap-haptic';
import { useStackEditGesture } from './use-stack-edit-gesture';

/** Only setup boards allocate edit gestures; gameplay keeps its existing path. */
export function StackEditTarget({ point, checkerSize, width, height, editor, children }: {
  point: number;
  checkerSize: number;
  width: number;
  height: number;
  editor: StackEditHandlers;
  children: ReactElement;
}) {
  const gesture = useStackEditGesture(point, Math.max(12, checkerSize * 0.75), editor);
  const content = Platform.OS === 'web'
    ? (
        <View style={{ width, height, position: 'relative' }}>
          {children}
          <IosTapHaptic />
        </View>
      )
    : children;
  return <GestureDetector gesture={gesture} touchAction="none">{content}</GestureDetector>;
}
