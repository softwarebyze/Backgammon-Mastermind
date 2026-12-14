import type { ReactNode } from 'react';
import Feather from '@expo/vector-icons/Feather';
import { Pressable, Text, View } from 'react-native';
import { GAME_PALETTE } from '@/features/game/game-palette';
import { hapticSelection } from '@/lib/haptics';
import { styles } from './position-styles';

/** Horizontal score controls keep the value between independent tap targets. */
export function PositionStepper({ label, value, display, min, max, onChange, testID, children, disabled = false, step = (v, d) => v + d }: {
  label: string;
  value: number;
  /** Text shown for the value (e.g. "Money" for 0). */
  display?: string;
  min: number;
  max: number;
  onChange: (value: number) => void;
  testID: string;
  /** Replaces the plain number, e.g. a scorecard or the cube face. */
  children?: ReactNode;
  disabled?: boolean;
  /** The value one step up (1) or down (−1); plain counting by default. */
  step?: (value: number, direction: 1 | -1) => number;
}) {
  const shown = display ?? String(value);
  const change = (next: number) => {
    const clamped = Math.max(min, Math.min(max, next));
    if (clamped !== value) {
      hapticSelection();
      onChange(clamped);
    }
  };
  return (
    <View style={[styles.stepperRow, disabled && styles.disabled]}>
      <StepButton symbol="minus" label={`${label} −`} disabled={disabled || value <= min} onPress={() => change(step(value, -1))} testID={`${testID}-lower`} />
      <View
        testID={testID}
        accessible
        accessibilityLabel={`${label}: ${shown}`}
        accessibilityRole="adjustable"
        accessibilityValue={{ min, max, now: value, text: shown }}
        accessibilityActions={[{ name: 'increment' }, { name: 'decrement' }]}
        onAccessibilityAction={event => !disabled && change(step(value, event.nativeEvent.actionName === 'increment' ? 1 : -1))}
      >
        {children ?? <Text style={[styles.stepperValue, shown.length > 3 && styles.stepperValueSmall]}>{shown}</Text>}
      </View>
      <StepButton symbol="plus" label={`${label} +`} disabled={disabled || value >= max} onPress={() => change(step(value, 1))} testID={`${testID}-higher`} />
    </View>
  );
}

function StepButton({ symbol, label, disabled, onPress, testID }: { symbol: 'plus' | 'minus'; label: string; disabled: boolean; onPress: () => void; testID: string }) {
  return (
    <Pressable
      testID={testID}
      accessibilityRole="button"
      accessibilityLabel={label}
      accessibilityState={{ disabled }}
      disabled={disabled}
      onPress={onPress}
      style={({ pressed }) => [styles.stepButton, pressed && styles.stepButtonPressed]}
    >
      <Feather name={symbol} size={17} color={GAME_PALETTE.text} style={disabled && styles.stepIconDisabled} accessible={false} />
    </Pressable>
  );
}
