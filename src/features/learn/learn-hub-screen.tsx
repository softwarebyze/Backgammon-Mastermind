import type { TxKeyPath } from '@/lib/i18n';
import type { LessonChapter, LessonId } from '@/lib/learn/curriculum';
import type { LearnProgress } from '@/lib/learn/progress';
import Feather from '@expo/vector-icons/Feather';
import FontAwesome from '@expo/vector-icons/FontAwesome';
import { router } from 'expo-router';
import { usePostHog } from 'posthog-react-native';
import { useCallback, useEffect, useState } from 'react';
import { Pressable, ScrollView, StyleSheet, View } from 'react-native';

import { FocusAwareStatusBar, Text } from '@/components/ui';
import { GAME_PALETTE } from '@/features/game/game-palette';
import { requestReplaceActiveGame } from '@/features/game/request-new-game';
import { useGame } from '@/features/game/use-game';
import { LearnNextCard } from '@/features/learn/learn-next-card';
import { LearnProgressRing } from '@/features/learn/learn-progress-ring';
import { LessonRow } from '@/features/learn/lesson-row';
import { useLearnProgress } from '@/features/learn/use-learn-progress';
import { enableBeginnerGameAids } from '@/lib/game-preferences/beginner-aids';
import { hapticLight, hapticSelection } from '@/lib/haptics';
import { translate } from '@/lib/i18n';
import {
  getLesson,
  LESSON_CHAPTERS,
  LESSON_IDS,
} from '@/lib/learn/curriculum';
import {
  allLessonsComplete,
  completedLessonCount,
  isReadyToPlay,
  MAX_MASTERY_STARS,
  nextToStudy,
  totalMasteryStars,
} from '@/lib/learn/progress';
import { interFont } from '@/lib/ui/fonts';
import { GAME_CHROME_MAX_WIDTH, PAGE_STAGE_MAX_WIDTH } from '@/lib/ui/game-chrome';
import { contentEdgePadding, useLayoutMetrics } from '@/lib/ui/layout-metrics';
import { continuousRadius } from '@/lib/ui/native-styles';

function ChapterSection({
  chapter,
  progress,
  nextLessonId,
  wide,
  onOpenLesson,
}: {
  chapter: LessonChapter;
  progress: LearnProgress;
  nextLessonId: LessonId | 'graduation';
  wide: boolean;
  onOpenLesson: (id: LessonId) => void;
}) {
  const chapterDone = chapter.lessonIds.filter(id => progress.completedLessons.includes(id)).length;
  return (
    <View
      key={chapter.id}
      testID={`learn-chapter-${chapter.id}`}
      style={[styles.chapterCard, wide && styles.chapterCardWide]}
    >
      <View style={styles.chapterHeader}>
        <Text accessibilityRole="header" style={styles.chapterTitle}>
          {translate(chapter.titleKey as TxKeyPath)}
        </Text>
        <Text style={styles.chapterCount}>
          {chapterDone}
          /
          {chapter.lessonIds.length}
        </Text>
      </View>
      <View style={styles.chapterList}>
        {chapter.lessonIds.map((id, index) => {
          const lesson = getLesson(id);
          if (!lesson) {
            return null;
          }
          const completed = progress.completedLessons.includes(id);
          return (
            <LessonRow
              key={id}
              lesson={lesson}
              completed={completed}
              stars={progress.starsByLesson[id] ?? 3}
              isNext={id === nextLessonId}
              isLast={index === chapter.lessonIds.length - 1}
              onPress={() => onOpenLesson(id)}
            />
          );
        })}
      </View>
    </View>
  );
}

/* eslint-disable max-lines-per-function -- hub spotlight + chaptered journey */
export function LearnHubScreen() {
  const { progress, startLearning } = useLearnProgress();
  const { startGame, state } = useGame();
  const posthog = usePostHog();
  const { insets, landscape } = useLayoutMetrics();
  const done = completedLessonCount(progress);
  const total = LESSON_IDS.length;
  const [masteryExpanded, setMasteryExpanded] = useState(false);
  const stars = totalMasteryStars(progress);
  const ready = isReadyToPlay(progress);
  const lessonsDone = allLessonsComplete(progress);
  const lessonCountLabel = translate('learn.home_cta_progress', { done, total });
  const masteryLabel = translate('learn.stars_earned', { stars, max: MAX_MASTERY_STARS });
  const next = nextToStudy(progress);
  const nextLesson = next === 'graduation' ? undefined : getLesson(next);

  useEffect(() => {
    posthog.capture('learn_hub_opened', {
      lessons_completed: done,
      quiz_passed: progress.quizPassed,
      stars,
    });
  }, [done, posthog, progress.quizPassed, stars]);

  const playFirstGame = useCallback((source: 'hub_cta' | 'hub_skip') => {
    hapticSelection();
    posthog.capture('learn_play_first_game', { source });
    requestReplaceActiveGame({
      source: 'learn',
      liveState: state,
      onReplace: () => {
        enableBeginnerGameAids();
        startGame('vs-computer');
        router.replace('/game');
      },
    });
  }, [posthog, startGame, state]);

  const openLesson = useCallback((id: LessonId) => {
    hapticLight();
    startLearning();
    posthog.capture('learn_lesson_opened', {
      lesson_id: id,
      completed: progress.completedLessons.includes(id),
    });
    router.push(`/learn/${id}`);
  }, [posthog, progress.completedLessons, startLearning]);

  const onNextPress = useCallback(() => {
    if (nextLesson) {
      openLesson(nextLesson.id);
      return;
    }
    if (ready) {
      playFirstGame('hub_cta');
      return;
    }
    hapticLight();
    posthog.capture('learn_graduation_opened', { source: 'hub' });
    router.push('/learn/graduation');
  }, [nextLesson, openLesson, playFirstGame, posthog, ready]);

  return (
    <>
      <FocusAwareStatusBar />
      <ScrollView
        testID="learn-hub-screen"
        style={styles.scroll}
        contentContainerStyle={[
          styles.content,
          landscape ? styles.contentLandscape : null,
          contentEdgePadding(insets, { left: 20, right: 20, bottom: landscape ? 20 : 40 }),
        ]}
        bounces={false}
        overScrollMode="never"
        keyboardShouldPersistTaps="handled"
      >
        <LearnNextCard nextLesson={nextLesson} ready={ready} onPress={onNextPress} />

        <View style={styles.summaryBar} testID="learn-mastery-summary">
          <Pressable
            accessibilityRole="button"
            accessibilityState={{ expanded: masteryExpanded }}
            accessibilityLabel={`${lessonCountLabel}. ${masteryLabel}`}
            testID="learn-mastery-toggle"
            style={styles.summaryToggle}
            onPress={() => setMasteryExpanded(value => !value)}
          >
            <LearnProgressRing done={done} total={total} size={43} strokeWidth={3.5} />
            <View style={styles.summaryText}>
              <Text style={styles.summaryPrimary}>
                {lessonCountLabel}
              </Text>
              <View style={styles.starsLine}>
                <FontAwesome name="star" size={13} color="#FBBF24" />
                <Text style={styles.summaryStars}>
                  {masteryLabel}
                </Text>
              </View>
            </View>
            <Feather name={masteryExpanded ? 'chevron-up' : 'chevron-down'} size={18} color={GAME_PALETTE.accentDim} />
          </Pressable>
          {masteryExpanded
            ? <Text style={styles.masteryDetail} testID="learn-mastery-detail">{translate('learn.mastery_detail')}</Text>
            : null}
        </View>

        <View style={[styles.chapters, landscape && styles.chaptersWide]}>
          {LESSON_CHAPTERS.map(chapter => (
            <ChapterSection
              key={chapter.id}
              chapter={chapter}
              progress={progress}
              nextLessonId={next}
              wide={landscape}
              onOpenLesson={openLesson}
            />
          ))}
        </View>

        {lessonsDone
          ? (
              <Pressable
                accessibilityRole="button"
                testID="learn-review-graduation"
                style={({ pressed }) => [styles.secondaryBtn, pressed && styles.pressed]}
                onPress={() => router.push('/learn/graduation')}
              >
                <Text style={styles.secondaryLabel}>{translate(ready ? 'learn.graduation.title' : 'learn.graduation.quiz_title')}</Text>
              </Pressable>
            )
          : null}

        {!ready
          ? (
              <Pressable
                accessibilityRole="button"
                testID="learn-skip-to-play"
                style={({ pressed }) => [styles.secondaryBtn, pressed && styles.pressed]}
                onPress={() => {
                  posthog.capture('learn_skipped_to_play');
                  playFirstGame('hub_skip');
                }}
              >
                <Text style={styles.secondaryLabel}>{translate('learn.skip_to_play')}</Text>
              </Pressable>
            )
          : null}
      </ScrollView>
    </>
  );
}

const styles = StyleSheet.create({
  scroll: {
    flex: 1,
    backgroundColor: GAME_PALETTE.bg,
  },
  content: {
    width: '100%',
    maxWidth: GAME_CHROME_MAX_WIDTH,
    alignSelf: 'center',
    paddingTop: 14,
    gap: 14,
  },
  contentLandscape: {
    maxWidth: PAGE_STAGE_MAX_WIDTH,
    paddingTop: 10,
  },
  summaryBar: {
    backgroundColor: GAME_PALETTE.surface,
    borderWidth: 1,
    borderColor: GAME_PALETTE.surfaceBorder,
    ...continuousRadius(16),
  },
  summaryToggle: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
    paddingVertical: 10,
    paddingHorizontal: 12,
  },
  masteryDetail: {
    color: GAME_PALETTE.textMuted,
    paddingHorizontal: 13,
    paddingBottom: 13,
    fontSize: 13,
    lineHeight: 19,
    ...interFont('medium'),
  },
  summaryText: {
    flex: 1,
    gap: 3,
  },
  summaryPrimary: {
    color: GAME_PALETTE.text,
    fontSize: 15,
    ...interFont('semibold'),
  },
  starsLine: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
  },
  summaryStars: {
    color: GAME_PALETTE.accentDim,
    fontSize: 13,
    fontVariant: ['tabular-nums'],
    ...interFont('medium'),
  },
  chapters: {
    gap: 14,
  },
  chaptersWide: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    alignItems: 'flex-start',
  },
  chapterCard: {
    gap: 10,
  },
  chapterCardWide: {
    flexGrow: 1,
    flexBasis: 320,
    minWidth: 280,
  },
  chapterHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingHorizontal: 4,
  },
  chapterTitle: {
    color: GAME_PALETTE.accentDim,
    fontSize: 14,
    ...interFont('bold'),
  },
  chapterCount: {
    color: GAME_PALETTE.textMuted,
    fontSize: 12,
    fontVariant: ['tabular-nums'],
    ...interFont('semibold'),
  },
  chapterList: {
    gap: 0,
  },
  secondaryBtn: {
    marginTop: 2,
    paddingVertical: 14,
    alignItems: 'center',
  },
  secondaryLabel: {
    color: GAME_PALETTE.accentDim,
    fontSize: 14,
    ...interFont('medium'),
  },
  pressed: {
    opacity: 0.88,
  },
});
