import type { StrategyKey } from '@/features/game/strategy';
import type { LessonFeedback } from '@/features/learn/use-lesson-session';
import type { TxKeyPath } from '@/lib/i18n';
import type { LessonCubeVisual } from '@/lib/learn/curriculum';
import Feather from '@expo/vector-icons/Feather';
import { Platform, Pressable, StyleSheet, View } from 'react-native';

import { Text } from '@/components/ui';
import { DoublingCubeFace } from '@/features/game/components/doubling-cube-face';
import { StrategyMark } from '@/features/game/components/strategy-icon';
import { GAME_PALETTE } from '@/features/game/game-palette';
import { StepProgressPips } from '@/features/learn/step-progress-pips';
import { translate } from '@/lib/i18n';
import { interFont } from '@/lib/ui/fonts';
import { continuousRadius } from '@/lib/ui/native-styles';

type Props = {
  titleKey: string;
  bodyKey: string;
  feedback: LessonFeedback | null;
  stepLabel: string;
  stepIndex?: number;
  totalSteps?: number;
  stepComplete?: boolean;
  accent?: string;
  compact?: boolean;
  strategy?: StrategyKey;
  cube?: LessonCubeVisual;
  hasDemo?: boolean;
  demoPlaying?: boolean;
  onReplayDemo?: () => void;
};

/** A fresh key per feedback, so the same message twice is a new node to announce. */
const feedbackKeys = new WeakMap<LessonFeedback, number>();
let nextFeedbackKey = 0;
function feedbackKey(feedback: LessonFeedback): number {
  let key = feedbackKeys.get(feedback);
  if (key === undefined) {
    nextFeedbackKey += 1;
    key = nextFeedbackKey;
    feedbackKeys.set(feedback, key);
  }
  return key;
}

function feedbackColors(tone: LessonFeedback['tone'] | undefined) {
  if (tone === 'praise') {
    return {
      text: '#A0D080',
      border: 'rgba(160, 208, 128, 0.35)',
      icon: 'check-circle' as const,
    };
  }
  if (tone === 'soft') {
    return {
      text: GAME_PALETTE.accent,
      border: 'rgba(255, 137, 51, 0.35)',
      icon: 'alert-circle' as const,
    };
  }
  return {
    text: GAME_PALETTE.accentDim,
    border: 'rgba(255, 196, 153, 0.25)',
    icon: 'compass' as const,
  };
}

export function CoachCaption({
  titleKey,
  bodyKey,
  feedback,
  stepLabel,
  stepIndex = 0,
  totalSteps = 1,
  stepComplete = false,
  accent = GAME_PALETTE.accent,
  compact = false,
  strategy,
  cube,
  hasDemo = false,
  demoPlaying = false,
  onReplayDemo,
}: Props) {
  const tone = feedbackColors(feedback?.tone);

  return (
    <View style={[styles.root, compact && styles.rootCompact]}>
      <StepProgressPips
        currentIndex={stepIndex}
        total={totalSteps}
        stepComplete={stepComplete}
        accessibilityLabel={stepLabel}
        accent={accent}
      />

      <View style={styles.titleRow}>
        {strategy
          ? (
              <View
                testID={`learn-strategy-${strategy}`}
                accessibilityElementsHidden
                importantForAccessibility="no-hide-descendants"
              >
                <StrategyMark strategy={strategy} size={compact ? 18 : 22} />
              </View>
            )
          : null}
        {cube
          ? (
              <View
                testID="learn-cube"
                accessibilityElementsHidden
                importantForAccessibility="no-hide-descendants"
                style={styles.cube}
              >
                <DoublingCubeFace value={cube.value} unavailable={cube.unavailable} size={compact ? 22 : 26} />
              </View>
            )
          : null}
        <Text accessibilityRole="header" style={[styles.title, compact && styles.titleCompact]}>
          {translate(titleKey as TxKeyPath)}
        </Text>
        {hasDemo && onReplayDemo
          ? (
              <Pressable
                accessibilityRole="button"
                accessibilityLabel={translate('learn.replay')}
                testID="learn-replay-demo"
                style={({ pressed }) => [
                  styles.replayChip,
                  demoPlaying && styles.replayChipActive,
                  pressed && styles.pressed,
                ]}
                onPress={onReplayDemo}
              >
                <Feather name="rotate-ccw" size={12} color={GAME_PALETTE.accentDim} />
                <Text style={styles.replayLabel}>{translate('learn.replay')}</Text>
              </Pressable>
            )
          : null}
      </View>

      <Text style={[styles.body, compact && styles.bodyCompact]}>
        {translate(bodyKey as TxKeyPath)}
      </Text>

      {/* react-native-web's announceForAccessibility does nothing, so on web
          the feedback sits in a live region; native already announces it. */}
      <View
        testID="learn-feedback-live"
        accessibilityLiveRegion={Platform.OS === 'web' ? 'polite' : undefined}
        style={styles.feedbackSlot}
      >
        {feedback
          ? (
              <View
                key={feedbackKey(feedback)}
                style={[styles.feedbackBox, { borderColor: tone.border }]}
              >
                <Feather name={tone.icon} size={15} color={tone.text} />
                <Text testID="learn-feedback" style={[styles.feedbackText, { color: tone.text }]}>
                  {translate(feedback.messageKey, feedback.messageOptions)}
                </Text>
              </View>
            )
          : null}
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  root: {
    width: '100%',
    maxWidth: 540,
    paddingHorizontal: 20,
    paddingTop: 6,
    paddingBottom: 4,
    gap: 6,
    flexShrink: 1,
  },
  rootCompact: {
    paddingHorizontal: 12,
    paddingTop: 4,
    paddingBottom: 0,
    maxWidth: '100%',
    gap: 4,
  },
  cube: {
    paddingVertical: 1,
  },
  titleRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  title: {
    flex: 1,
    flexShrink: 1,
    color: GAME_PALETTE.accent,
    fontSize: 18,
    ...interFont('bold'),
  },
  titleCompact: {
    fontSize: 16,
  },
  replayChip: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 5,
    paddingHorizontal: 10,
    paddingVertical: 5,
    backgroundColor: GAME_PALETTE.surface,
    borderWidth: 1,
    borderColor: GAME_PALETTE.surfaceBorder,
    ...continuousRadius(999),
  },
  replayChipActive: {
    borderColor: 'rgba(255, 137, 51, 0.5)',
  },
  replayLabel: {
    color: GAME_PALETTE.accentDim,
    fontSize: 12,
    ...interFont('medium'),
  },
  body: {
    color: GAME_PALETTE.text,
    fontSize: 14,
    lineHeight: 20,
    flexShrink: 1,
    ...interFont('regular'),
  },
  bodyCompact: {
    fontSize: 13,
    lineHeight: 18,
  },
  feedbackSlot: {
    minHeight: 4,
  },
  feedbackBox: {
    marginTop: 2,
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    backgroundColor: GAME_PALETTE.surface,
    borderWidth: 1,
    paddingHorizontal: 12,
    paddingVertical: 8,
    ...continuousRadius(12),
  },
  feedbackText: {
    flex: 1,
    fontSize: 13,
    lineHeight: 18,
    ...interFont('medium'),
  },
  pressed: {
    opacity: 0.86,
    transform: [{ scale: 0.97 }],
  },
});
