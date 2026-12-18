import type { TxKeyPath } from '@/lib/i18n';
import type { LessonDefinition } from '@/lib/learn/curriculum';
import type { MasteryStars } from '@/lib/learn/progress';
import Feather from '@expo/vector-icons/Feather';
import FontAwesome from '@expo/vector-icons/FontAwesome';
import { Pressable, StyleSheet, View } from 'react-native';

import { Text } from '@/components/ui';
import { GAME_PALETTE } from '@/features/game/game-palette';
import { lessonNavigationIcons, lessonVisual } from '@/features/learn/lesson-visuals';
import { translate, useLayoutIsRTL } from '@/lib/i18n';
import { interFont } from '@/lib/ui/fonts';
import { continuousRadius } from '@/lib/ui/native-styles';

type Props = {
  lesson: LessonDefinition;
  completed: boolean;
  stars?: MasteryStars;
  isNext?: boolean;
  isLast?: boolean;
  onPress: () => void;
};

function StarStrip({ stars }: { stars: MasteryStars }) {
  return (
    <View
      testID="lesson-row-stars"
      accessible={false}
      importantForAccessibility="no-hide-descendants"
      style={styles.starsRow}
    >
      {[1, 2, 3].map(level => (
        <FontAwesome
          key={level}
          name={level <= stars ? 'star' : 'star-o'}
          size={11}
          color={level <= stars ? '#FBBF24' : 'rgba(255, 196, 153, 0.25)'}
        />
      ))}
    </View>
  );
}

export function LessonRow({
  lesson,
  completed,
  stars = 3,
  isNext = false,
  isLast = true,
  onPress,
}: Props) {
  const rtl = useLayoutIsRTL();
  const visual = lessonVisual(lesson.id);
  const icons = lessonNavigationIcons(rtl);
  const title = translate(lesson.titleKey as TxKeyPath);
  const a11yLabel = completed
    ? `${title}, ${translate('learn.stars_earned', { stars, max: 3 })}, ${translate('learn.replay')}`
    : title;

  return (
    <View style={styles.trackRow}>
      <View style={styles.rail} pointerEvents="none" accessibilityElementsHidden importantForAccessibility="no-hide-descendants">
        <View style={[styles.railLineTop, isNext && styles.railLineActive]} />
        <View
          style={[
            styles.nodeDot,
            completed && styles.nodeDotDone,
            isNext && !completed && { borderColor: visual.tint, backgroundColor: GAME_PALETTE.bg },
          ]}
        >
          {completed
            ? <Feather name="check" size={12} color={GAME_PALETTE.bg} />
            : <View style={[styles.nodeCenter, isNext && { backgroundColor: visual.tint }]} />}
        </View>
        {!isLast ? <View style={[styles.railLineBottom, completed && styles.railLineDone]} /> : <View style={styles.railSpacer} />}
      </View>

      <Pressable
        accessibilityRole="button"
        testID={`learn-lesson-${lesson.id}`}
        accessibilityLabel={a11yLabel}
        accessibilityState={{ disabled: false }}
        accessibilityHint={completed ? translate('learn.replay') : undefined}
        style={({ pressed }) => [
          styles.lessonRow,
          isNext && !completed && styles.lessonRowNext,
          pressed && styles.pressed,
        ]}
        onPress={onPress}
      >
        <View
          style={[
            styles.iconChip,
            { backgroundColor: `${visual.tint}1F`, borderColor: `${visual.tint}55` },
          ]}
        >
          <Feather name={visual.icon} size={17} color={visual.tint} />
        </View>
        <View style={styles.lessonText}>
          <Text style={styles.lessonTitle}>{title}</Text>
        </View>
        <View style={styles.trailing}>
          {completed ? <StarStrip stars={stars} /> : null}
          <Feather
            name={completed ? 'refresh-cw' : icons.start}
            size={16}
            color={isNext ? GAME_PALETTE.accent : GAME_PALETTE.textMuted}
          />
        </View>
      </Pressable>
    </View>
  );
}

const styles = StyleSheet.create({
  trackRow: {
    flexDirection: 'row',
    alignItems: 'stretch',
    gap: 10,
  },
  rail: {
    width: 26,
    alignItems: 'center',
  },
  railLineTop: {
    width: 2,
    height: 16,
    backgroundColor: 'rgba(255, 196, 153, 0.16)',
  },
  railLineBottom: {
    width: 2,
    flex: 1,
    minHeight: 16,
    backgroundColor: 'rgba(255, 196, 153, 0.16)',
  },
  railLineActive: {
    backgroundColor: 'rgba(255, 137, 51, 0.5)',
  },
  railLineDone: {
    backgroundColor: 'rgba(160, 208, 128, 0.45)',
  },
  railSpacer: {
    flex: 1,
  },
  nodeDot: {
    width: 24,
    height: 24,
    borderRadius: 12,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: GAME_PALETTE.surface,
    borderWidth: 1.5,
    borderColor: 'rgba(255, 196, 153, 0.3)',
  },
  nodeDotDone: {
    backgroundColor: '#A0D080',
    borderColor: '#A0D080',
  },
  nodeCenter: {
    width: 6,
    height: 6,
    borderRadius: 3,
    backgroundColor: GAME_PALETTE.accentDim,
  },
  lessonRow: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
    paddingVertical: 13,
    paddingHorizontal: 14,
    marginBottom: 8,
    backgroundColor: GAME_PALETTE.surface,
    borderWidth: 1,
    borderColor: GAME_PALETTE.surfaceBorder,
    ...continuousRadius(14),
  },
  lessonRowNext: {
    borderColor: 'rgba(255, 137, 51, 0.52)',
    backgroundColor: '#31180A',
  },
  iconChip: {
    width: 36,
    height: 36,
    alignItems: 'center',
    justifyContent: 'center',
    borderWidth: 1,
    ...continuousRadius(10),
  },
  lessonText: {
    flex: 1,
    gap: 2,
  },
  lessonTitle: {
    color: GAME_PALETTE.text,
    fontSize: 15,
    ...interFont('bold'),
  },
  trailing: {
    alignItems: 'flex-end',
    gap: 4,
  },
  starsRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 2,
  },
  pressed: {
    opacity: 0.9,
    transform: [{ scale: 0.985 }],
  },
});
