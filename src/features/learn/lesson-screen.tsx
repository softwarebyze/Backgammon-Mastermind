import type { TxKeyPath } from '@/lib/i18n';
import type { DecisionOption, LessonId } from '@/lib/learn/curriculum';
import type { LearnProgress, MasteryStars } from '@/lib/learn/progress';
import Feather from '@expo/vector-icons/Feather';
import FontAwesome from '@expo/vector-icons/FontAwesome';
import { router, useNavigation } from 'expo-router';
import { usePostHog } from 'posthog-react-native';
import { useCallback, useEffect, useLayoutEffect, useMemo, useRef } from 'react';
import { Pressable, ScrollView, StyleSheet, View } from 'react-native';

import { FocusAwareStatusBar, Text } from '@/components/ui';
import { cubeCornerClearance } from '@/features/game/bear-off-layout';
import { BoardDiceOverlay } from '@/features/game/components/board/board-dice-overlay';
import { BoardView } from '@/features/game/components/board/board-view';
import { MovePathOverlay } from '@/features/game/components/board/move-path-overlay';
import { playingSurfaceOffset } from '@/features/game/components/board/playing-surface-offset';
import { GAME_PALETTE } from '@/features/game/game-palette';
import {
  MIN_LEARN_BOARD_SLOT_HEIGHT,
  useBoardDimensions,
} from '@/features/game/hooks/use-board-dimensions';
import { usePublishBoardSlot } from '@/features/game/hooks/use-publish-board-slot';
import { CoachCaption } from '@/features/learn/coach-caption';
import { LearnBoardHud } from '@/features/learn/learn-board-hud';
import { attachCubeToState, buildLearnBoardDice } from '@/features/learn/learn-board-state';
import { learnPrimaryCtaKey, learnPrimaryCtaKind } from '@/features/learn/learn-primary-cta';
import { lessonShowsPointNumbers } from '@/features/learn/lesson-point-numbers';
import { lessonVisual } from '@/features/learn/lesson-visuals';
import { useAnnounceFeedback } from '@/features/learn/use-announce-feedback';
import { useLearnProgress } from '@/features/learn/use-learn-progress';
import { useLessonSession } from '@/features/learn/use-lesson-session';
import { useGamePreferences } from '@/lib/game-preferences/use-game-preferences';
import { hapticLight } from '@/lib/haptics';
import { translate } from '@/lib/i18n';
import { getLesson } from '@/lib/learn/curriculum';
import { isLastStepComplete, nextAfterLesson } from '@/lib/learn/progress';
import { interFont } from '@/lib/ui/fonts';
import { LANDSCAPE_GAP } from '@/lib/ui/game-chrome';
import { useLayoutMetrics } from '@/lib/ui/layout-metrics';
import { continuousRadius } from '@/lib/ui/native-styles';

type Props = {
  lessonId: LessonId;
};

function DecisionBar({
  options,
  selectedId,
  stepComplete,
  onSelect,
}: {
  options: DecisionOption[];
  selectedId: string | null;
  stepComplete: boolean;
  onSelect: (id: string) => void;
}) {
  return (
    <View style={styles.decisionGroup} testID="learn-decision-options">
      {options.map((option) => {
        const picked = option.id === selectedId;
        const solved = stepComplete && option.correct;
        const wrong = picked && !option.correct;
        return (
          <Pressable
            key={option.id}
            accessibilityRole="button"
            accessibilityState={{ selected: picked }}
            testID={`learn-decision-${option.id}`}
            disabled={stepComplete}
            style={({ pressed }) => [
              styles.decisionBtn,
              solved && styles.decisionCorrect,
              wrong && styles.decisionWrong,
              pressed && !stepComplete && styles.pressed,
            ]}
            onPress={() => onSelect(option.id)}
          >
            <Text
              style={[
                styles.decisionLabel,
                solved && styles.decisionLabelCorrect,
                wrong && styles.decisionLabelWrong,
              ]}
            >
              {translate(option.labelKey as TxKeyPath)}
            </Text>
          </Pressable>
        );
      })}
    </View>
  );
}

function LessonCompleteBadge({ stars }: { stars: MasteryStars }) {
  return (
    <View style={styles.completeBadge} testID="learn-complete-banner">
      <View style={styles.completeStars}>
        {[1, 2, 3].map(level => (
          <FontAwesome
            key={level}
            name={level <= stars ? 'star' : 'star-o'}
            size={15}
            color={level <= stars ? '#FBBF24' : 'rgba(255, 196, 153, 0.3)'}
          />
        ))}
      </View>
      <Text style={styles.completeText}>{translate('learn.lesson_complete')}</Text>
    </View>
  );
}

export function LessonScreen({ lessonId }: Props) {
  const lesson = getLesson(lessonId);
  const navigation = useNavigation();
  const { progress, completeLesson, startLearning } = useLearnProgress();
  const { preferences } = useGamePreferences();

  useEffect(() => {
    startLearning();
  }, [startLearning]);

  useLayoutEffect(() => {
    if (!lesson) {
      return;
    }
    navigation.setOptions({
      title: translate(lesson.titleKey as TxKeyPath),
    });
  }, [lesson, navigation]);

  if (!lesson) {
    return (
      <View style={styles.root}>
        <FocusAwareStatusBar />
      </View>
    );
  }

  return (
    <LessonScreenBody
      key={lessonId}
      lesson={lesson}
      lessonId={lessonId}
      completeLesson={completeLesson}
      progress={progress}
      diceDisplayStyle={preferences.diceDisplayStyle}
    />
  );
}

/* eslint-disable max-lines-per-function -- lesson board + coach composition */
function LessonScreenBody({
  lesson,
  lessonId,
  completeLesson,
  progress,
  diceDisplayStyle,
}: {
  lesson: NonNullable<ReturnType<typeof getLesson>>;
  lessonId: LessonId;
  completeLesson: (id: LessonId, stars?: MasteryStars) => void;
  progress: LearnProgress;
  diceDisplayStyle: 'numbers' | 'dots';
}) {
  const session = useLessonSession(lesson);
  useAnnounceFeedback(session.feedback);
  const posthog = usePostHog();
  const { insets, landscape, height, chromeWidth, boardPaneWidth, boardMaxWidth, stageMaxWidth } = useLayoutMetrics();
  const { preferences } = useGamePreferences();
  const showPointNumbers = lessonShowsPointNumbers(session.aids, preferences.showPointNumbers);
  const { onTopLayout, onControlsLayout, onSlotLayout, captionMaxHeight } = usePublishBoardSlot({
    reviewHeight: 0,
    minBoardHeight: landscape ? 0 : MIN_LEARN_BOARD_SLOT_HEIGHT,
  });
  const baseDimensions = useBoardDimensions({ showPointNumbers });
  const dimensions = useMemo(
    () =>
      session.activeCube
        ? { ...baseDimensions, bearOffCubeClearance: cubeCornerClearance(baseDimensions.pointHeight) }
        : baseDimensions,
    [baseDimensions, session.activeCube],
  );
  const surface = playingSurfaceOffset(dimensions.boardFrameWidth, showPointNumbers);
  const completedEventRef = useRef(false);
  const visual = lessonVisual(lessonId);
  const portraitCoachHeight = Math.min(captionMaxHeight ?? 198, Math.max(134, Math.round(height * 0.23)), 198);
  const hasHud = lesson.steps.some(step => step.showPips || step.matchHud);

  const { setBoardDimensions } = session;
  useEffect(() => {
    setBoardDimensions(dimensions);
  }, [dimensions, setBoardDimensions]);

  useEffect(() => {
    if (!isLastStepComplete(session.stepComplete, session.stepIndex, session.totalSteps)) {
      return;
    }
    completeLesson(lessonId, session.earnedStars);
    if (completedEventRef.current) {
      return;
    }
    completedEventRef.current = true;
    posthog.capture('learn_lesson_completed', {
      lesson_id: lessonId,
      stars: session.earnedStars,
    });
  }, [
    completeLesson,
    lessonId,
    posthog,
    session.earnedStars,
    session.stepComplete,
    session.stepIndex,
    session.totalSteps,
  ]);

  const goNext = useCallback(() => {
    if (session.step.kind === 'explain' && session.stepComplete) {
      posthog.capture('learn_step_completed', {
        lesson_id: lessonId,
        step_id: session.step.id,
        step_kind: session.step.kind,
        step_index: session.stepIndex,
      });
    }
    if (session.stepIndex >= session.totalSteps - 1) {
      hapticLight();
      completeLesson(lessonId, session.earnedStars);
      const next = nextAfterLesson(progress, lessonId);
      router.replace(next === 'graduation' ? '/learn/graduation' : `/learn/${next}`);
      return;
    }
    session.advance();
  }, [completeLesson, lessonId, posthog, progress, session]);

  const awaitingBoardAction
    = !session.stepComplete
      && !session.awaitingRoll
      && !session.awaitingUndo
      && session.step.kind !== 'explain';

  const onPrimary = useCallback(() => {
    if (session.awaitingUndo) {
      session.undoLastMove();
      return;
    }
    if (session.awaitingRoll) {
      session.roll();
      return;
    }
    if (awaitingBoardAction) {
      session.showHint();
      return;
    }
    goNext();
  }, [awaitingBoardAction, goNext, session]);

  const nextLessonId = nextAfterLesson(progress, lessonId);
  const ctaKind = learnPrimaryCtaKind({
    awaitingBoardAction,
    stepComplete: session.stepComplete,
    stepIndex: session.stepIndex,
    totalSteps: session.totalSteps,
    nextLessonId,
  });
  const primaryKey = session.awaitingRoll
    ? 'game.controls.roll_dice'
    : session.awaitingUndo ? 'game.controls.undo_move' : learnPrimaryCtaKey(ctaKind);
  const primaryLabel = translate(primaryKey);
  const boardState = useMemo(
    () => attachCubeToState(session.state, session.activeCube, session.step.matchHud),
    [session.activeCube, session.state, session.step.matchHud],
  );
  const boardDice = useMemo(
    () => buildLearnBoardDice(session.state, diceDisplayStyle, {
      openingRoll: session.step.openingDice,
      animateRoll: session.step.kind === 'tryMove' && session.step.rollToStart,
    }),
    [diceDisplayStyle, session.state, session.step],
  );
  const showCompleteBanner
    = session.stepComplete && session.stepIndex >= session.totalSteps - 1;

  const caption = (
    <CoachCaption
      titleKey={session.step.titleKey}
      bodyKey={session.step.bodyKey}
      strategy={session.step.strategy}
      cube={session.activeCube}
      feedback={session.feedback}
      stepLabel={translate('learn.step_progress', {
        current: session.stepIndex + 1,
        total: session.totalSteps,
      })}
      stepIndex={session.stepIndex}
      totalSteps={session.totalSteps}
      stepComplete={session.stepComplete}
      accent={visual.tint}
      hasDemo={session.hasDemo}
      demoPlaying={session.demoPlaying}
      onReplayDemo={session.replayDemo}
      compact={landscape || portraitCoachHeight < 160}
    />
  );

  const footer = (
    <View style={styles.footer} testID="learn-lesson-footer" onLayout={onControlsLayout}>
      {session.step.kind === 'decision'
        ? (
            <DecisionBar
              options={session.step.options}
              selectedId={session.selectedDecisionId}
              stepComplete={session.stepComplete}
              onSelect={session.selectDecision}
            />
          )
        : null}

      {session.canUndo && !session.awaitingUndo
        ? (
            <Pressable
              accessibilityRole="button"
              testID="learn-undo-btn"
              style={({ pressed }) => [styles.undoChip, pressed && styles.pressed]}
              onPress={session.undoLastMove}
            >
              <Feather name="corner-up-left" size={14} color={GAME_PALETTE.accent} />
              <Text style={styles.undoLabel}>{translate('game.controls.undo_move')}</Text>
            </Pressable>
          )
        : null}

      {showCompleteBanner ? <LessonCompleteBadge stars={session.earnedStars} /> : null}

      {awaitingBoardAction && session.step.kind === 'decision' && !session.step.hintKey
        ? null
        : (
            <Pressable
              key="learn-primary-cta"
              testID="learn-primary-cta"
              accessibilityRole="button"
              accessibilityLabel={primaryLabel}
              style={({ pressed }) => [
                ctaKind === 'hint' ? styles.hintBtn : styles.primaryBtn,
                pressed && styles.pressed,
              ]}
              onPress={onPrimary}
            >
              <Text style={ctaKind === 'hint' ? styles.hintLabel : styles.primaryLabel}>
                {primaryLabel}
              </Text>
            </Pressable>
          )}
    </View>
  );

  const portraitCaption = (
    <View
      style={[
        styles.captionHost,
        { height: portraitCoachHeight },
      ]}
      testID="learn-caption-host"
      onLayout={onTopLayout}
    >
      <ScrollView
        contentContainerStyle={styles.captionScrollContent}
        bounces={false}
        overScrollMode="never"
        nestedScrollEnabled
        keyboardShouldPersistTaps="handled"
        testID="learn-caption-scroll"
      >
        {caption}
      </ScrollView>
    </View>
  );

  return (
    <>
      <FocusAwareStatusBar />
      <View
        style={[
          styles.root,
          landscape ? styles.rootLandscape : null,
          {
            paddingLeft: insets.left,
            paddingRight: insets.right,
            paddingBottom: Math.max(8, insets.bottom),
          },
          landscape && stageMaxWidth != null
            ? { maxWidth: stageMaxWidth, width: '100%', alignSelf: 'center' }
            : null,
        ]}
      >
        {landscape ? null : portraitCaption}

        <View
          style={[
            styles.boardWrap,
            landscape ? styles.boardWrapLandscape : styles.boardWrapPortrait,
            { maxWidth: boardPaneWidth ?? boardMaxWidth },
          ]}
          pointerEvents="box-none"
        >
          {hasHud
            ? (
                <View style={styles.hudSlot}>
                  <LearnBoardHud
                    state={boardState}
                    showPips={session.step.showPips}
                    matchHud={session.step.matchHud && boardState.match
                      ? { ...session.step.matchHud, you: boardState.match.score.white, opponent: boardState.match.score.black }
                      : session.step.matchHud}
                  />
                </View>
              )
            : null}
          <View
            style={styles.boardStage}
            pointerEvents="box-none"
            testID="learn-board-slot"
            onLayout={onSlotLayout}
          >
            <View
              style={[styles.boardContainer, { maxWidth: dimensions.boardOuterWidth }]}
              pointerEvents="box-none"
            >
              <BoardView
                boardPresentation={Boolean(session.activeCube)}
                state={boardState}
                dimensions={dimensions}
                previewTarget={session.previewTarget}
                moveAnimation={session.moveAnimation}
                dragFrom={session.canDrag ? session.dragFrom : null}
                onPointPress={session.onPointPress}
                onPointPressIn={session.onPointPressIn}
                onPointPressOut={session.onPointPressOut}
                onDragAttempt={session.canDrag ? session.handleDragAttempt : undefined}
                onDragStart={session.canDrag ? session.handleDragStart : undefined}
                onDragMove={session.canDrag ? session.handleDragMove : undefined}
                onDragEnd={session.canDrag ? session.handleDragEnd : undefined}
                onDragCancel={session.canDrag ? session.handleDragCancel : undefined}
                onBarPress={session.onBarPress}
                onBearOffPress={session.onBearOffPress}
                interactionEnabled={session.boardInteractive}
                aidsOverride={session.aids}
                emphasisPoints={session.emphasisPoints}
                emphasisBar={session.emphasisBar}
                exactTaps={session.exactTaps}
              />
              {boardDice
                ? <BoardDiceOverlay value={boardDice} dimensions={dimensions} surface={surface} />
                : null}
              {session.pathSegments.length > 0
                ? (
                    <View
                      style={{
                        position: 'absolute',
                        width: dimensions.boardWidth,
                        height: dimensions.boardHeight,
                        left: surface.left,
                        top: surface.top,
                      }}
                      pointerEvents="none"
                    >
                      <MovePathOverlay
                        segments={session.pathSegments}
                        dimensions={dimensions}
                        animation={session.moveAnimation}
                      />
                    </View>
                  )
                : null}
            </View>
          </View>
        </View>

        {landscape
          ? (
              <View style={[styles.sidePanel, { width: chromeWidth }]}>
                <ScrollView
                  style={styles.captionScroll}
                  contentContainerStyle={styles.captionScrollContent}
                  bounces={false}
                  overScrollMode="never"
                >
                  {caption}
                </ScrollView>
                {footer}
              </View>
            )
          : footer}
      </View>
    </>
  );
}

const styles = StyleSheet.create({
  root: {
    flex: 1,
    minHeight: 0,
    minWidth: 0,
    backgroundColor: GAME_PALETTE.bg,
    alignItems: 'center',
  },
  rootLandscape: {
    flexDirection: 'row',
    alignItems: 'stretch',
    justifyContent: 'center',
    gap: LANDSCAPE_GAP,
  },
  sidePanel: {
    flexGrow: 0,
    flexShrink: 0,
    minHeight: 0,
    alignItems: 'center',
  },
  captionHost: {
    width: '100%',
    flexGrow: 0,
    flexShrink: 1,
    minHeight: 0,
  },
  captionScroll: {
    flexGrow: 1,
    flexShrink: 1,
    minHeight: 0,
    width: '100%',
  },
  captionScrollContent: {
    flexGrow: 0,
    alignItems: 'center',
  },
  boardWrap: {
    flexGrow: 1,
    flexShrink: 1,
    flexBasis: 0,
    minHeight: 0,
    overflow: 'hidden',
    justifyContent: 'center',
    alignItems: 'center',
  },
  boardWrapPortrait: {
    width: '100%',
    minHeight: MIN_LEARN_BOARD_SLOT_HEIGHT,
  },
  boardWrapLandscape: {
    alignSelf: 'stretch',
    minWidth: 0,
    minHeight: 0,
  },
  hudSlot: {
    minHeight: 34,
    justifyContent: 'center',
  },
  boardStage: {
    flex: 1,
    width: '100%',
    alignItems: 'center',
    justifyContent: 'center',
  },
  boardContainer: {
    width: '100%',
    alignItems: 'center',
    position: 'relative',
  },
  footer: {
    width: '100%',
    maxWidth: 540,
    paddingHorizontal: 20,
    alignItems: 'center',
    flexGrow: 0,
    flexShrink: 0,
    paddingBottom: 4,
    gap: 8,
  },
  decisionGroup: {
    width: '100%',
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
    justifyContent: 'center',
  },
  decisionBtn: {
    flexGrow: 1,
    flexBasis: 140,
    backgroundColor: GAME_PALETTE.surface,
    borderWidth: 1.5,
    borderColor: 'rgba(255, 196, 153, 0.28)',
    paddingVertical: 12,
    paddingHorizontal: 14,
    alignItems: 'center',
    justifyContent: 'center',
    ...continuousRadius(12),
  },
  decisionCorrect: {
    backgroundColor: 'rgba(160, 208, 128, 0.2)',
    borderColor: '#A0D080',
  },
  decisionWrong: {
    borderColor: GAME_PALETTE.accent,
    backgroundColor: 'rgba(255, 137, 51, 0.14)',
  },
  decisionLabel: {
    color: GAME_PALETTE.text,
    fontSize: 14,
    textAlign: 'center',
    ...interFont('semibold'),
  },
  decisionLabelCorrect: {
    color: '#A0D080',
    ...interFont('bold'),
  },
  decisionLabelWrong: {
    color: GAME_PALETTE.accent,
  },
  undoChip: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    paddingVertical: 7,
    paddingHorizontal: 12,
    backgroundColor: GAME_PALETTE.surface,
    borderWidth: 1,
    borderColor: GAME_PALETTE.surfaceBorder,
    ...continuousRadius(999),
  },
  undoLabel: {
    color: GAME_PALETTE.accent,
    fontSize: 13,
    ...interFont('semibold'),
  },
  completeBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    paddingHorizontal: 14,
    paddingVertical: 6,
    backgroundColor: 'rgba(160, 208, 128, 0.12)',
    borderWidth: 1,
    borderColor: 'rgba(160, 208, 128, 0.35)',
    ...continuousRadius(999),
  },
  completeStars: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 3,
  },
  completeText: {
    color: '#A0D080',
    fontSize: 14,
    ...interFont('bold'),
  },
  primaryBtn: {
    width: '100%',
    backgroundColor: GAME_PALETTE.accent,
    paddingVertical: 15,
    paddingHorizontal: 24,
    alignItems: 'center',
    ...continuousRadius(14),
  },
  hintBtn: {
    width: '100%',
    backgroundColor: 'transparent',
    borderWidth: 1.5,
    borderColor: 'rgba(232, 224, 208, 0.35)',
    paddingVertical: 14,
    paddingHorizontal: 24,
    alignItems: 'center',
    ...continuousRadius(14),
  },
  primaryLabel: {
    color: GAME_PALETTE.bg,
    fontSize: 16,
    ...interFont('bold'),
  },
  hintLabel: {
    color: 'rgba(232, 224, 208, 0.8)',
    fontSize: 15,
    ...interFont('semibold'),
  },
  pressed: {
    opacity: 0.88,
    transform: [{ scale: 0.98 }],
  },
});
