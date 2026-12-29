import Feather from '@expo/vector-icons/Feather';
import { useEffect } from 'react';
import { StyleSheet, View } from 'react-native';
import Animated, {
  Easing,
  useAnimatedProps,
  useReducedMotion,
  useSharedValue,
  withTiming,
} from 'react-native-reanimated';
import Svg, { Circle } from 'react-native-svg';

import { GAME_PALETTE } from '@/features/game/game-palette';

const AnimatedCircle = Animated.createAnimatedComponent(Circle);
const RING_EASE = Easing.bezier(0.23, 1, 0.32, 1);

type Props = {
  done: number;
  total: number;
  size?: number;
  strokeWidth?: number;
};

export function LearnProgressRing({
  done,
  total,
  size = 56,
  strokeWidth = 5,
}: Props) {
  const reducedMotion = useReducedMotion();
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const ratio = total > 0 ? Math.min(1, Math.max(0, done / total)) : 0;
  const progress = useSharedValue(ratio);

  useEffect(() => {
    if (reducedMotion) {
      progress.set(ratio);
      return;
    }
    progress.set(withTiming(ratio, { duration: 420, easing: RING_EASE }));
  }, [progress, ratio, reducedMotion]);

  const animatedProps = useAnimatedProps(() => ({
    strokeDashoffset: circumference * (1 - progress.get()),
  }));

  const isComplete = total > 0 && done >= total;
  const strokeColor = isComplete ? '#A0D080' : GAME_PALETTE.accent;

  return (
    <View style={[styles.wrap, { width: size, height: size }]} accessibilityElementsHidden importantForAccessibility="no-hide-descendants">
      <Svg width={size} height={size}>
        <Circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke="rgba(255, 196, 153, 0.14)"
          strokeWidth={strokeWidth}
          fill="none"
        />
        <AnimatedCircle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke={strokeColor}
          strokeWidth={strokeWidth}
          strokeLinecap="round"
          strokeDasharray={circumference}
          animatedProps={animatedProps}
          transform={`rotate(-90 ${size / 2} ${size / 2})`}
          fill="none"
        />
      </Svg>
      <View style={styles.center}>
        <Feather name={isComplete ? 'check' : 'flag'} size={17} color={strokeColor} />
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  wrap: {
    alignItems: 'center',
    justifyContent: 'center',
  },
  center: {
    ...StyleSheet.absoluteFill,
    alignItems: 'center',
    justifyContent: 'center',
  },
});
