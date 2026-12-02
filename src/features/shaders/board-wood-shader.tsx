import type { ShaderLayerProps } from './types';
import { View } from 'react-native';
import Svg, { Defs, LinearGradient, Rect, Stop } from 'react-native-svg';

import { BOARD_THEME } from '@/features/game/components/board/board-theme';

/** Static wood fallback for web and tests; the native build renders the animated SkSL version. */
export function BoardWoodShader({ width, height, testID }: ShaderLayerProps) {
  if (width <= 0 || height <= 0) {
    return null;
  }

  return (
    <View testID={testID} pointerEvents="none" style={{ width, height, backgroundColor: BOARD_THEME.wood.base }}>
      <Svg width={width} height={height}>
        <Defs>
          <LinearGradient id="wood-sheen" x1="0" y1="0" x2="1" y2="1">
            <Stop offset="0" stopColor="#B89438" stopOpacity={0.12} />
            <Stop offset="0.45" stopColor={BOARD_THEME.wood.base} stopOpacity={0} />
            <Stop offset="1" stopColor="#120603" stopOpacity={0.35} />
          </LinearGradient>
        </Defs>
        <Rect width={width} height={height} fill="url(#wood-sheen)" />
      </Svg>
    </View>
  );
}
