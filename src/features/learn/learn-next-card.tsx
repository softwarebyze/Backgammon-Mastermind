import type { TxKeyPath } from '@/lib/i18n';
import type { LessonDefinition } from '@/lib/learn/curriculum';
import Feather from '@expo/vector-icons/Feather';
import { Pressable, StyleSheet, View } from 'react-native';

import { Text } from '@/components/ui';
import { GAME_PALETTE } from '@/features/game/game-palette';
import { LearnCoverBoard } from '@/features/learn/learn-cover-board';
import { lessonNavigationIcons, lessonVisual } from '@/features/learn/lesson-visuals';
import { translate, useLayoutIsRTL } from '@/lib/i18n';
import { interFont } from '@/lib/ui/fonts';
import { continuousRadius } from '@/lib/ui/native-styles';

type Props = {
  nextLesson?: LessonDefinition;
  ready: boolean;
  onPress: () => void;
};

export function LearnNextCard({ nextLesson, ready, onPress }: Props) {
  const rtl = useLayoutIsRTL();
  const icons = lessonNavigationIcons(rtl);

  const visual = nextLesson
    ? lessonVisual(nextLesson.id)
    : { icon: ready ? ('play' as const) : ('award' as const), tint: ready ? '#A0D080' : '#FBBF24' };

  const heading = nextLesson
    ? translate(nextLesson.titleKey as TxKeyPath)
    : ready
      ? translate('learn.graduation.play_cta')
      : translate('learn.graduation.quiz_title');

  const meta = nextLesson
    ? translate('learn.lesson_steps_count', { count: nextLesson.steps.length })
    : undefined;

  const ctaLabel = nextLesson
    ? translate('learn.start_lesson')
    : ready
      ? translate('learn.graduation.play_cta')
      : translate('learn.graduation.quiz_title');

  return (
    <View style={[styles.card, { borderColor: `${visual.tint}55` }]} testID="learn-next-card">
      {nextLesson
        ? (
            <View style={styles.topRow}>
              <View style={styles.headingWrap}>
                <Text accessibilityRole="header" style={styles.heading}>{heading}</Text>
                <Text style={styles.meta}>{meta}</Text>
              </View>
              <LearnCoverBoard />
            </View>
          )
        : null}

      <Pressable
        accessibilityRole="button"
        accessibilityLabel={nextLesson ? `${heading}. ${ctaLabel}` : ctaLabel}
        testID="learn-next-cta"
        style={({ pressed }) => [
          styles.cta,
          ready && styles.ctaReady,
          pressed && styles.pressed,
        ]}
        onPress={onPress}
      >
        {!nextLesson ? <Feather name={visual.icon} size={17} color={GAME_PALETTE.bg} /> : null}
        <Text style={styles.ctaLabel}>{ctaLabel}</Text>
        <Feather name={icons.next} size={17} color={GAME_PALETTE.bg} />
      </Pressable>
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: '#2E1609',
    borderWidth: 1,
    padding: 16,
    gap: 14,
    ...continuousRadius(18),
  },
  topRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
  },
  headingWrap: {
    flex: 1,
    gap: 2,
  },
  heading: {
    color: GAME_PALETTE.text,
    fontSize: 25,
    lineHeight: 29,
    ...interFont('bold'),
  },
  meta: {
    color: GAME_PALETTE.textMuted,
    fontSize: 13,
    ...interFont('medium'),
  },
  cta: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
    backgroundColor: GAME_PALETTE.accent,
    paddingVertical: 14,
    paddingHorizontal: 18,
    ...continuousRadius(13),
  },
  ctaReady: {
    backgroundColor: '#A0D080',
  },
  ctaLabel: {
    color: GAME_PALETTE.bg,
    fontSize: 15,
    ...interFont('bold'),
  },
  pressed: {
    opacity: 0.9,
    transform: [{ scale: 0.98 }],
  },
});
