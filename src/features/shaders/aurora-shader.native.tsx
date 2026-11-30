import type { ShaderLayerProps } from './types';
import { Canvas, Fill, Shader, Skia, useClock } from '@shopify/react-native-skia';
import { View } from 'react-native';
import { useDerivedValue, useReducedMotion } from 'react-native-reanimated';

import { GAME_PALETTE } from '@/features/game/game-palette';

import { clampShaderIntensity, hexToVec3, shaderClockSeconds } from './shader-utils';
import { AURORA_SHADER_SOURCE } from './sksl';

const AURORA_EFFECT = Skia.RuntimeEffect.Make(AURORA_SHADER_SOURCE);
const BACKGROUND = hexToVec3(GAME_PALETTE.bg);
const GLOW_A = hexToVec3('#E8C547');
const GLOW_B = hexToVec3('#B23A1A');

export function AuroraShaderBackground({
  width,
  height,
  intensity = 0.55,
  speed = 1,
  testID,
}: ShaderLayerProps) {
  const clock = useClock();
  const reducedMotion = useReducedMotion();
  const uniforms = useDerivedValue(() => ({
    uResolution: [width, height],
    uTime: shaderClockSeconds(clock.value, speed, !reducedMotion),
    uBg: [...BACKGROUND],
    uGlowA: [...GLOW_A],
    uGlowB: [...GLOW_B],
    uIntensity: clampShaderIntensity(intensity),
  }));

  if (width <= 0 || height <= 0) {
    return null;
  }

  const frame = { width, height };

  return (
    <View testID={testID} pointerEvents="none" style={[frame, { backgroundColor: GAME_PALETTE.bg }]}>
      {AURORA_EFFECT
        ? (
            <Canvas style={frame}>
              <Fill>
                <Shader source={AURORA_EFFECT} uniforms={uniforms} />
              </Fill>
            </Canvas>
          )
        : null}
    </View>
  );
}
