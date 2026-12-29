import type { LearnProgress } from '@/lib/learn/progress';
import Feather from '@expo/vector-icons/Feather';
import FontAwesome from '@expo/vector-icons/FontAwesome';
import { StyleSheet, View } from 'react-native';
import Animated, { FadeInUp, ReduceMotion } from 'react-native-reanimated';

import { Text } from '@/components/ui';
import { GAME_PALETTE } from '@/features/game/game-palette';
import { translate } from '@/lib/i18n';
import { LESSON_IDS } from '@/lib/learn/curriculum';
import { completedLessonCount, MAX_MASTERY_STARS, totalMasteryStars } from '@/lib/learn/progress';
import { interFont } from '@/lib/ui/fonts';
import { continuousRadius } from '@/lib/ui/native-styles';

const ENTER = FadeInUp.duration(350).reduceMotion(ReduceMotion.System);

export function GraduationCertificate({ progress }: { progress: LearnProgress }) {
  return (
    <Animated.View entering={ENTER} style={styles.frame} testID="learn-certificate">
      <View style={styles.inner}>
        <View style={styles.sealRow} accessibilityElementsHidden importantForAccessibility="no-hide-descendants">
          <View style={styles.rule} />
          <View style={styles.seal}>
            <View style={styles.stamp}>
              <Feather name="award" size={36} color="#F5C978" />
            </View>
          </View>
          <View style={styles.rule} />
        </View>
        <Text accessibilityRole="header" style={styles.title}>
          {translate('learn.graduation.title')}
        </Text>
        <Text style={styles.stat}>
          {translate('learn.home_cta_progress', { done: completedLessonCount(progress), total: LESSON_IDS.length })}
        </Text>
        <View style={styles.stars}>
          <FontAwesome name="star" size={15} color="#F5C978" />
          <Text style={styles.starText}>
            {translate('learn.stars_earned', { stars: totalMasteryStars(progress), max: MAX_MASTERY_STARS })}
          </Text>
        </View>
      </View>
    </Animated.View>
  );
}

const styles = StyleSheet.create({
  frame: {
    padding: 8,
    backgroundColor: '#3A200F',
    borderColor: '#B47D43',
    borderWidth: 1,
    ...continuousRadius(20),
  },
  inner: {
    alignItems: 'center',
    gap: 12,
    padding: 22,
    backgroundColor: '#2D170D',
    borderColor: '#85562E',
    borderWidth: 1,
    ...continuousRadius(14),
  },
  sealRow: { width: '90%', flexDirection: 'row', gap: 15, alignItems: 'center' },
  rule: { flex: 1, height: 1, backgroundColor: '#85562E' },
  seal: {
    width: 88,
    height: 88,
    borderRadius: 44,
    borderWidth: 2,
    borderColor: '#B47D43',
    backgroundColor: '#69401F',
    justifyContent: 'center',
    alignItems: 'center',
  },
  stamp: {
    width: 72,
    height: 72,
    borderRadius: 36,
    borderWidth: 1,
    borderColor: '#BC884D',
    backgroundColor: '#4D2B17',
    justifyContent: 'center',
    alignItems: 'center',
  },
  title: { color: GAME_PALETTE.text, textAlign: 'center', fontSize: 28, ...interFont('bold') },
  stat: { color: GAME_PALETTE.textMuted, textAlign: 'center', fontSize: 14, ...interFont('medium') },
  stars: { flexDirection: 'row', alignItems: 'center', gap: 7 },
  starText: { color: '#F5C978', fontSize: 15, ...interFont('semibold') },
});
