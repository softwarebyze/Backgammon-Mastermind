import { useEffect } from 'react';
import { StyleSheet, View } from 'react-native';
import Animated, {
  Easing,
  useAnimatedStyle,
  useReducedMotion,
  useSharedValue,
  withTiming,
} from 'react-native-reanimated';

import { GAME_PALETTE } from '@/features/game/game-palette';

const PIP_EASE = Easing.bezier(0.23, 1, 0.32, 1);

function StepPip({
  status,
  accent,
}: {
  status: 'done' | 'active' | 'pending';
  accent: string;
}) {
  const reducedMotion = useReducedMotion();
  const scaleY = useSharedValue(status === 'active' ? 1.25 : 1);

  useEffect(() => {
    const target = status === 'active' ? 1.25 : 1;
    if (reducedMotion) {
      scaleY.set(target);
      return;
    }
    scaleY.set(withTiming(target, { duration: 180, easing: PIP_EASE }));
  }, [reducedMotion, scaleY, status]);

  const animStyle = useAnimatedStyle(() => ({
    transform: [{ scaleY: scaleY.get() }],
  }));

  const bg
    = status === 'done'
      ? '#A0D080'
      : status === 'active'
        ? accent
        : 'rgba(255, 196, 153, 0.18)';

  return (
    <Animated.View
      style={[
        styles.pip,
        status === 'active' && styles.pipActive,
        { backgroundColor: bg },
        animStyle,
      ]}
    />
  );
}

type Props = {
  currentIndex: number;
  total: number;
  stepComplete: boolean;
  accessibilityLabel: string;
  accent?: string;
};

export function StepProgressPips({
  currentIndex,
  total,
  stepComplete,
  accessibilityLabel,
  accent = GAME_PALETTE.accent,
}: Props) {
  return (
    <View
      accessible
      accessibilityRole="progressbar"
      accessibilityLabel={accessibilityLabel}
      accessibilityValue={{ min: 1, max: total, now: currentIndex + 1 }}
      testID="learn-step-pips"
      style={styles.row}
    >
      {Array.from({ length: total }, (_, index) => {
        const status
          = index < currentIndex || (index === currentIndex && stepComplete)
            ? 'done'
            : index === currentIndex
              ? 'active'
              : 'pending';
        return <StepPip key={index} status={status} accent={accent} />;
      })}
    </View>
  );
}

const styles = StyleSheet.create({
  row: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 5,
    width: '100%',
    paddingVertical: 2,
  },
  pip: {
    flex: 1,
    height: 4,
    borderRadius: 999,
  },
  pipActive: {
    flex: 1.8,
  },
});
