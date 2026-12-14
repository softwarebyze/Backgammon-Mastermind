import * as React from 'react';
import { View } from 'react-native';

import { BoardWoodShader } from '@/features/shaders/board-wood-shader';

import { BOARD_THEME } from './board-theme';

type Props = {
  width: number;
  height: number;
};

/**
 * Polished-wood playing surface. On native this is an animated SkSL grain +
 * sheen shader; web/tests fall back to a static tinted gradient. The base
 * color stays the same so checker contrast is unchanged.
 */
export function WoodSurface({ width, height }: Props) {
  if (width <= 0 || height <= 0) {
    return null;
  }

  return (
    <View
      pointerEvents="none"
      style={{
        position: 'absolute',
        top: 0,
        left: 0,
        width,
        height,
        backgroundColor: BOARD_THEME.wood.base,
      }}
    >
      <BoardWoodShader width={width} height={height} testID="board-wood-shader" />
    </View>
  );
}
