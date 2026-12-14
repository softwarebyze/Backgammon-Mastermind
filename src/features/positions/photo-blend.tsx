import type { GestureResponderEvent } from 'react-native';
import type { PositionPhoto } from './use-position-photo';
import type { BoardDimensions } from '@/features/game/hooks/use-board-dimensions';
import type { BoardCalibration, PixelImage } from '@/lib/board-vision/types';
import { encode } from 'fast-png';
import { useEffect, useMemo, useRef, useState } from 'react';
import { Animated, Image, Platform, View } from 'react-native';
import { playingSurfaceOffset } from '@/features/game/components/board/playing-surface-offset';
import { GAME_PALETTE as palette } from '@/features/game/game-palette';
import { rectifyBoard } from '@/lib/board-vision/geometry';
import { translate } from '@/lib/i18n';
import { PositionAction } from './position-controls';

// Sample once per crop. The three strips independently fit the editor's
// six points, hinge and six points, even when the bar is unusually wide.
function boardUri(image: PixelImage, crop: BoardCalibration) {
  const board = rectifyBoard(image, crop.corners, true);
  const bytes = encode({ ...board, data: new Uint8Array(board.data.buffer) }, { zlib: { level: 1 } });
  let raw = '';
  for (let i = 0; i < bytes.length; i += 8192)
    raw += String.fromCharCode(...bytes.subarray(i, i + 8192));
  return `data:image/png;base64,${globalThis.btoa(raw)}`;
}

export function PhotoLayer({ dimensions: d, session }: { dimensions: BoardDimensions; session: PositionPhoto }) {
  const { scan, review, opacity } = session;
  const { photo, applied: calibration } = scan;
  const uri = useMemo(() => photo && calibration ? boardUri(photo.image, calibration) : null, [photo, calibration]);
  const [covered, setCovered] = useState(false);
  useEffect(() => {
    opacity.stopAnimation(value => setCovered(value === 1));
    const id = opacity.addListener(({ value }) => setCovered(value === 1));
    return () => opacity.removeListener(id);
  }, [opacity]);
  if (!uri || !calibration || !review)
    return null;
  const first = review.mapping[13];
  const half = (1 - calibration.barRatio) / 2;
  const width = 6 * d.colWidth;
  return (
    <Animated.View
      testID="photo-layer"
      pointerEvents={covered ? 'auto' : 'none'}
      onStartShouldSetResponder={() => covered}
      onResponderRelease={() => opacity.setValue(0)}
      style={{ ...playingSurfaceOffset(d.boardFrameWidth, true), position: 'absolute', zIndex: 31, height: d.boardHeight, width: width * 2 + d.barWidth, flexDirection: 'row', direction: 'ltr', opacity, backgroundColor: palette.bg, transform: [{ scaleX: first === 24 || first === 1 ? -1 : 1 }, { scaleY: first === 12 || first === 1 ? -1 : 1 }] }}
    >
      {([['left', 0, half, width], ['bar', half, calibration.barRatio, d.barWidth], ['right', 1 - half, half, width]] as const).map(([key, start, fraction, size]) => (
        <View key={key} style={{ width: size, overflow: 'hidden' }}>
          {!!fraction && <Image accessible={false} fadeDuration={0} source={{ uri }} resizeMode="stretch" style={{ position: 'absolute', height: d.boardHeight, width: size / fraction, left: -start * size / fraction }} />}
        </View>
      ))}
    </Animated.View>
  );
}

const touch = Platform.OS === 'web' ? { touchAction: 'none' as const } : {};
export function PhotoBlend({ opacity }: Pick<PositionPhoto, 'opacity'>) {
  const [compact, setCompact] = useState(false);
  const [value, setValue] = useState(0);
  const [width, setWidth] = useState(0);
  const origin = useRef(0);
  useEffect(() => {
    opacity.stopAnimation(setValue);
    const id = opacity.addListener(e => setValue(e.value));
    return () => opacity.removeListener(id);
  }, [opacity]);
  const update = (next: number) => opacity.setValue(Math.min(1, Math.max(0, next)));
  const web = Platform.OS === 'web'
    ? {
        'role': 'slider' as const,
        'tabIndex': 0 as const,
        'aria-valuenow': Math.round(value * 100),
        'aria-valuemin': 0,
        'aria-valuemax': 100,
        'onKeyDown': (event: { key: string; preventDefault: () => void }) => {
          const keys: Record<string, number> = { ArrowRight: value + 0.05, ArrowUp: value + 0.05, ArrowLeft: value - 0.05, ArrowDown: value - 0.05, Home: 0, End: 1 };
          const next = keys[event.key];
          if (typeof next === 'number') {
            event.preventDefault();
            update(Math.round(next * 100) / 100);
          }
        },
      }
    : {};
  const travel = Math.max(1, width - 24);
  const move = (e: GestureResponderEvent) => update((e.nativeEvent.pageX - origin.current - 12) / travel);
  return (
    <View testID="photo-blend" onLayout={e => setCompact(e.nativeEvent.layout.width < 310)} style={{ flexDirection: 'row', direction: 'ltr', alignItems: 'center', gap: 10, backgroundColor: palette.surface, borderRadius: 12, padding: 3 }}>
      <PositionAction compact symbol={compact ? undefined : 'grid'} label={translate('positions.photo.board')} selected={value === 0} onPress={() => update(0)} testID="photo-board" />
      <View
        {...web}
        testID="photo-slider"
        accessible
        accessibilityRole="adjustable"
        accessibilityLabel={translate('positions.photo.opacity')}
        accessibilityValue={{ min: 0, max: 100, now: Math.round(value * 100) }}
        accessibilityActions={[{ name: 'increment' }, { name: 'decrement' }]}
        onAccessibilityAction={e => update((Math.round(value * 10) + (e.nativeEvent.actionName === 'increment' ? 1 : -1)) / 10)}
        onLayout={e => setWidth(e.nativeEvent.layout.width)}
        style={{ flex: 1, height: 46, justifyContent: 'center', ...touch }}
        onStartShouldSetResponder={() => true}
        onResponderTerminationRequest={() => false}
        onResponderGrant={(e) => {
          origin.current = e.nativeEvent.pageX - e.nativeEvent.locationX;
          move(e);
        }}
        onResponderMove={move}
      >
        <View pointerEvents="none" style={{ marginHorizontal: 10, height: 4, backgroundColor: palette.surfaceBorder, borderRadius: 4 }}>
          <View style={{ width: value * travel, height: 4, backgroundColor: palette.accent, borderRadius: 4 }} />
        </View>
        <View pointerEvents="none" style={{ position: 'absolute', left: value * travel, width: 24, height: 24, borderRadius: 12, backgroundColor: palette.accent, borderColor: palette.surface, borderWidth: 2 }} />
      </View>
      <PositionAction compact symbol={compact ? undefined : 'image'} label={translate('positions.photo.original')} selected={value === 1} onPress={() => update(1)} testID="photo-original" />
    </View>
  );
}
