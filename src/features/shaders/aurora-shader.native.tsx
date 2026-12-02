import type { ShaderLayerProps } from './types';
import { Canvas, Fill, Shader, Skia } from '@shopify/react-native-skia';
import { View } from 'react-native';
import { useDerivedValue, useFrameCallback, useReducedMotion, useSharedValue } from 'react-native-reanimated';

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
  const reducedMotion = useReducedMotion();
  const elapsedMs = useSharedValue(0);
  useFrameCallback((frame) => {
    'worklet';
    elapsedMs.value += frame.timeSincePreviousFrame ?? 16;
  }, !reducedMotion);
  const uniforms = useDerivedValue(() => ({
    uResolution: [width, height],
    uTime: shaderClockSeconds(elapsedMs.value, speed, !reducedMotion),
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
