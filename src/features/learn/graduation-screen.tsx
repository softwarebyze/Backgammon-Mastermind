import type { ComponentRef } from 'react';
import type { QuizTapResult } from '@/features/learn/quiz-selection';
import Feather from '@expo/vector-icons/Feather';
import { Redirect, router, useNavigation } from 'expo-router';
import { usePostHog } from 'posthog-react-native';
import { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react';
import { Pressable, ScrollView, StyleSheet, View } from 'react-native';

import { FocusAwareStatusBar, Text } from '@/components/ui';
import { GAME_PALETTE } from '@/features/game/game-palette';
import { requestReplaceActiveGame } from '@/features/game/request-new-game';
import { useGame } from '@/features/game/use-game';
import { GraduationCertificate } from '@/features/learn/graduation-certificate';
import { QuizBoard } from '@/features/learn/quiz-board';
import { QuizCard } from '@/features/learn/quiz-card';
import { resolveQuizTap } from '@/features/learn/quiz-selection';
import { useLearnProgress } from '@/features/learn/use-learn-progress';
import { enableBeginnerGameAids } from '@/lib/game-preferences/beginner-aids';
import { playGameSfx } from '@/lib/game-sfx/play-game-sfx';
import { hapticLight, hapticSelection } from '@/lib/haptics';
import { translate, useLayoutIsRTL } from '@/lib/i18n';
import { GRADUATION_QUIZ } from '@/lib/learn/curriculum';
import { allLessonsComplete } from '@/lib/learn/progress';
import { interFont } from '@/lib/ui/fonts';
import { GAME_CHROME_MAX_WIDTH, PAGE_STAGE_MAX_WIDTH } from '@/lib/ui/game-chrome';
import { contentEdgePadding, useLayoutMetrics } from '@/lib/ui/layout-metrics';
import { continuousRadius } from '@/lib/ui/native-styles';

/* eslint-disable max-lines-per-function -- graduation flow and responsive composition */
export function GraduationScreen() {
  const { progress, completeQuiz } = useLearnProgress();
  const { startGame, state } = useGame();
  const posthog = usePostHog();
  const navigation = useNavigation();
  const scrollRef = useRef<ComponentRef<typeof ScrollView>>(null);
  const [questionIndex, setQuestionIndex] = useState(0);
  const [answer, setAnswer] = useState<Exclude<QuizTapResult, { kind: 'ignore' }> | null>(null);
  const { width, insets, landscape } = useLayoutMetrics();
  const rtl = useLayoutIsRTL();
  const canOpen = allLessonsComplete(progress);
  const passed = progress.quizPassed;
  const question = GRADUATION_QUIZ[questionIndex]!;
  const correct = answer?.kind === 'correct';

  useLayoutEffect(() => {
    navigation.setOptions({ title: translate('learn.graduation.quiz_title') });
  }, [navigation]);

  useEffect(() => {
    if (canOpen) {
      posthog.capture('learn_graduation_opened', { source: 'screen' });
    }
  }, [canOpen, posthog]);

  const playFirstGame = useCallback(() => {
    hapticSelection();
    posthog.capture('learn_play_first_game', { source: 'graduation' });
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

  function selectOption(optionId: string) {
    const option = question.options.find(item => item.id === optionId);
    if (!option) {
      return;
    }
    const result = resolveQuizTap({
      optionId,
      correct: option.correct,
      isLastQuestion: questionIndex === GRADUATION_QUIZ.length - 1,
      locked: correct,
      quizPassed: passed,
    });
    if (result.kind === 'ignore') {
      return;
    }
    posthog.capture('learn_quiz_answered', {
      question_id: question.id,
      option_id: optionId,
      correct: option.correct,
      question_index: questionIndex,
    });
    setAnswer(result);
    if (result.kind === 'wrong') {
      hapticLight();
      return;
    }
    hapticSelection();
  }

  function advanceQuiz() {
    if (!correct) {
      return;
    }
    hapticLight();
    scrollRef.current?.scrollTo({ y: 0, animated: false });
    if (answer.complete) {
      completeQuiz();
      playGameSfx('win');
      posthog.capture('learn_quiz_completed');
      return;
    }
    setAnswer(null);
    setQuestionIndex(questionIndex + 1);
  }

  if (!canOpen) {
    return <Redirect href="/learn" />;
  }

  const wide = landscape && width >= 700;
  const availableWidth = width - insets.left - insets.right - 40;
  const boardWidth = wide ? (Math.min(availableWidth, 1000) - 52) / 2 : availableWidth - 28;

  return (
    <>
      <FocusAwareStatusBar />
      <ScrollView
        ref={scrollRef}
        contentContainerStyle={[
          styles.content,
          wide && !passed && styles.contentWide,
          passed && styles.contentComplete,
          contentEdgePadding(insets, { left: 20, right: 20, bottom: 24 }),
        ]}
        style={styles.scroll}
        keyboardShouldPersistTaps="handled"
      >
        {passed
          ? <GraduationCertificate progress={progress} />
          : (
              <View style={[styles.challenge, wide && styles.challengeWide]} testID="learn-graduation-quiz">
                <QuizCard
                  question={question}
                  questionIndex={questionIndex}
                  total={GRADUATION_QUIZ.length}
                  selectedOptionId={answer?.optionId ?? null}
                  correct={correct}
                  onSelectOption={selectOption}
                  onContinue={advanceQuiz}
                  board={<QuizBoard question={question} width={boardWidth} />}
                  wide={wide}
                />
              </View>
            )}
        {passed
          ? (
              <Pressable
                testID="learn-first-game"
                accessibilityRole="button"
                style={({ pressed }) => [styles.primary, pressed && styles.pressed]}
                onPress={playFirstGame}
              >
                <Text style={styles.primaryLabel}>{translate('learn.graduation.play_cta')}</Text>
                <Feather name={rtl ? 'arrow-left' : 'arrow-right'} size={18} color={GAME_PALETTE.bg} />
              </Pressable>
            )
          : null}
        <Pressable
          accessibilityRole="button"
          style={({ pressed }) => [styles.secondary, pressed && styles.pressed]}
          onPress={() => router.dismissTo('/learn')}
        >
          <Text style={styles.secondaryLabel}>{translate('learn.back_to_hub')}</Text>
        </Pressable>
      </ScrollView>
    </>
  );
}

const styles = StyleSheet.create({
  scroll: { flex: 1, backgroundColor: GAME_PALETTE.bg },
  content: { width: '100%', maxWidth: GAME_CHROME_MAX_WIDTH, alignSelf: 'center', paddingTop: 14, gap: 10 },
  contentComplete: { flexGrow: 1, justifyContent: 'center' },
  contentWide: { maxWidth: PAGE_STAGE_MAX_WIDTH },
  challenge: { width: '100%', alignSelf: 'center' },
  challengeWide: { maxWidth: 1000 },
  primary: {
    minHeight: 52,
    backgroundColor: GAME_PALETTE.accent,
    alignItems: 'center',
    justifyContent: 'center',
    flexDirection: 'row',
    gap: 8,
    paddingHorizontal: 16,
    ...continuousRadius(14),
  },
  primaryLabel: { color: GAME_PALETTE.bg, fontSize: 16, textAlign: 'center', ...interFont('bold') },
  secondary: { minHeight: 46, justifyContent: 'center', alignItems: 'center' },
  secondaryLabel: { color: GAME_PALETTE.accentDim, fontSize: 14, ...interFont('medium') },
  pressed: { opacity: 0.88 },
});
