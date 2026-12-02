import type { ShaderLayerProps } from './types';
import { Canvas, Fill, Shader, Skia } from '@shopify/react-native-skia';
import { View } from 'react-native';
import { useDerivedValue, useFrameCallback, useReducedMotion, useSharedValue } from 'react-native-reanimated';

import { BOARD_THEME } from '@/features/game/components/board/board-theme';

import { clampShaderIntensity, hexToVec3, shaderClockSeconds } from './shader-utils';
import { BOARD_WOOD_SHADER_SOURCE } from './sksl';

const WOOD_EFFECT = Skia.RuntimeEffect.Make(BOARD_WOOD_SHADER_SOURCE);
const BASE = hexToVec3(BOARD_THEME.wood.base);
const GRAIN = hexToVec3('#2A1006');
const SHEEN = hexToVec3('#B89438');

export function BoardWoodShader({
  width,
  height,
  intensity = 0.85,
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
    uBase: [...BASE],
    uGrain: [...GRAIN],
    uSheen: [...SHEEN],
    uIntensity: clampShaderIntensity(intensity),
  }));

  if (width <= 0 || height <= 0) {
    return null;
  }

  const frame = { width, height };

  return (
    <View testID={testID} pointerEvents="none" style={[frame, { backgroundColor: BOARD_THEME.wood.base }]}>
      {WOOD_EFFECT
        ? (
            <Canvas style={frame}>
              <Fill>
                <Shader source={WOOD_EFFECT} uniforms={uniforms} />
              </Fill>
            </Canvas>
          )
        : null}
    </View>
  );
}
