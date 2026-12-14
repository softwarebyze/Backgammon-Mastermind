import type { ShaderLayerProps } from './types';
import { View } from 'react-native';
import Svg, { Defs, Ellipse, LinearGradient, RadialGradient, Rect, Stop } from 'react-native-svg';

import { GAME_PALETTE } from '@/features/game/game-palette';

/** Static gradient fallback for web and tests; the native build renders the animated SkSL version. */
export function AuroraShaderBackground({ width, height, testID }: ShaderLayerProps) {
  if (width <= 0 || height <= 0) {
    return null;
  }

  return (
    <View testID={testID} pointerEvents="none" style={{ width, height, backgroundColor: GAME_PALETTE.bg }}>
      <Svg width={width} height={height}>
        <Defs>
          <LinearGradient id="aurora-base" x1="0" y1="0" x2="0" y2="1">
            <Stop offset="0" stopColor={GAME_PALETTE.bg} />
            <Stop offset="0.55" stopColor="#2A1408" />
            <Stop offset="1" stopColor={GAME_PALETTE.bg} />
          </LinearGradient>
          <RadialGradient id="aurora-gold" cx="50%" cy="50%" r="50%">
            <Stop offset="0" stopColor="#E8C547" stopOpacity={0.45} />
            <Stop offset="1" stopColor="#E8C547" stopOpacity={0} />
          </RadialGradient>
          <RadialGradient id="aurora-ember" cx="50%" cy="50%" r="50%">
            <Stop offset="0" stopColor="#B23A1A" stopOpacity={0.4} />
            <Stop offset="1" stopColor="#B23A1A" stopOpacity={0} />
          </RadialGradient>
        </Defs>
        <Rect width={width} height={height} fill="url(#aurora-base)" />
        <Ellipse cx={width * 0.28} cy={height * 0.22} rx={width * 0.5} ry={height * 0.3} fill="url(#aurora-gold)" />
        <Ellipse cx={width * 0.75} cy={height * 0.75} rx={width * 0.55} ry={height * 0.35} fill="url(#aurora-ember)" />
      </Svg>
    </View>
  );
}
