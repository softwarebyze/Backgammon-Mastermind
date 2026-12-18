import type { Dispatch, SetStateAction } from 'react';
import type { PathSegment } from '@/features/game/components/board/move-path-overlay';
import type { MoveAnimationFrame } from '@/features/game/move-animation';
import type { GameState, Move } from '@/lib/game/types';
import type { TxKeyPath } from '@/lib/i18n';
import type { LessonCubeVisual, LessonDefinition, LessonStep } from '@/lib/learn/curriculum';

import { usePostHog } from 'posthog-react-native';
import { useCallback, useMemo, useRef, useState } from 'react';
import { useReducedMotion } from 'react-native-reanimated';
import { buildMoveAnimationFrame } from '@/features/game/move-animation';
import { useBoardPlayInput } from '@/features/game/use-board-play-input';
import { useGameSelectPoint } from '@/features/game/use-game-select-point';
import { attachCubeToState } from '@/features/learn/learn-board-state';
import { buildLearnPathSegments, useLessonDemo } from '@/features/learn/use-lesson-demo';
import { sfxKindsForMove } from '@/lib/game-sfx/move-sfx';
import { ensureGameSfxReady, playGameSfx, playGameSfxSequence } from '@/lib/game-sfx/play-game-sfx';
import { createPositionState } from '@/lib/game/create-position';
import { applyDiceRoll, applyMove } from '@/lib/game/moves';
import { hapticLight, hapticSelection } from '@/lib/haptics';
import { calculateLessonStars } from '@/lib/learn/progress';
import {
  resolveAcceptedMove,
  validateIdentify,
  validateTryMove,
} from '@/lib/learn/validate-step';

export type LessonFeedback = {
  tone: 'hint' | 'praise' | 'soft';
  messageKey: TxKeyPath;
  messageOptions?: Record<string, string | number>;
};

type UndoSnapshot = {
  state: GameState;
  correctMoves: number;
};

function buildState(step: LessonStep): GameState {
  return createPositionState(step.kind === 'tryMove' && step.rollToStart
    ? { ...step.position, dice: undefined }
    : step.position);
}

/** Keep the learner as white after a correct try-move lands. */
function patchAfterLessonMove(state: GameState, nextState: GameState): GameState {
  if (nextState.winner) {
    return nextState;
  }
  return {
    ...nextState,
    currentPlayer: 'white',
    phase: 'moving',
    dice: nextState.dice[0] === 0 && nextState.dice[1] === 0 ? state.dice : nextState.dice,
    remainingDice:
      nextState.phase === 'rolling' || nextState.phase === 'no-move'
        ? []
        : nextState.remainingDice,
    selectedPoint: null,
    legalMovesForSelected: [],
  };
}

/* eslint-disable max-lines-per-function -- lesson step + demo + animation orchestration */
export function useLessonSession(lesson: LessonDefinition) {
  const posthog = usePostHog();
  const reducedMotion = useReducedMotion();
  const [stepIndex, setStepIndex] = useState(0);
  const [state, setState] = useState<GameState>(() => buildState(lesson.steps[0]!));
  const [moveAnimation, setMoveAnimation] = useState<MoveAnimationFrame | null>(null);
  const [undoStack, setUndoStack] = useState<UndoSnapshot[]>([]);
  const [correctMoves, setCorrectMoves] = useState(0);
  const [practicedUndo, setPracticedUndo] = useState(false);
  const [stepComplete, setStepComplete] = useState(
    () => lesson.steps[0]?.kind === 'explain',
  );
  const [feedback, setFeedback] = useState<LessonFeedback | null>(null);
  const [mistakes, setMistakes] = useState(0);
  const [hintsUsed, setHintsUsed] = useState(0);
  const [hintRevealed, setHintRevealed] = useState(false);
  const [selectedDecisionId, setSelectedDecisionId] = useState<string | null>(null);
  const [cubeOverride, setCubeOverride] = useState<LessonCubeVisual | undefined>(undefined);
  const [segmentsOverride, setSegmentsOverride] = useState<PathSegment[] | null>(null);
  const animatingRef = useRef(false);

  const step = lesson.steps[stepIndex]!;
  const totalSteps = lesson.steps.length;
  const demo = useLessonDemo(step);

  const awaitingRoll = step.kind === 'tryMove' && Boolean(step.rollToStart) && state.phase === 'rolling';
  const awaitingUndo = step.kind === 'tryMove' && Boolean(step.practiceUndo) && !practicedUndo && correctMoves > 0;
  const playEnabled = !awaitingUndo && step.kind === 'tryMove' && !awaitingRoll && !stepComplete && moveAnimation === null;

  const roll = useCallback(() => {
    if (!awaitingRoll || !step.position.dice) {
      return;
    }
    const dice = step.position.dice;
    hapticSelection();
    void ensureGameSfxReady().then(() => playGameSfx('roll'));
    setState(previous => applyDiceRoll(previous, dice));
  }, [awaitingRoll, step.position.dice]);

  const selectPoint = useGameSelectPoint(
    setState as Dispatch<SetStateAction<GameState | null>>,
    false,
  );

  // Unspoiled identify: only highlight target points after Hint or completion.
  const emphasisPoints = useMemo(() => {
    if (step.kind === 'identify' && !hintRevealed && !stepComplete) {
      return undefined;
    }
    if (!step.emphasisPoints?.length) {
      return undefined;
    }
    return new Set(step.emphasisPoints);
  }, [hintRevealed, step, stepComplete]);

  const emphasisBar = useMemo(() => {
    if (step.kind === 'identify' && !hintRevealed && !stepComplete) {
      return false;
    }
    return Boolean(step.emphasisBar);
  }, [hintRevealed, step, stepComplete]);

  const resetStep = useCallback((nextStep: LessonStep) => {
    animatingRef.current = false;
    setMoveAnimation(null);
    setUndoStack([]);
    setState(buildState(nextStep));
    setCorrectMoves(0);
    setPracticedUndo(false);
    setStepComplete(nextStep.kind === 'explain');
    setFeedback(null);
    setHintRevealed(false);
    setSelectedDecisionId(null);
    setCubeOverride(undefined);
    setSegmentsOverride(null);
  }, []);

  const goToStep = useCallback((index: number) => {
    const next = lesson.steps[index];
    if (!next) {
      return;
    }
    setStepIndex(index);
    resetStep(next);
  }, [lesson.steps, resetStep]);

  const advance = useCallback(() => {
    hapticLight();
    if (stepIndex >= totalSteps - 1) {
      return;
    }
    goToStep(stepIndex + 1);
  }, [goToStep, stepIndex, totalSteps]);

  const showHint = useCallback(() => {
    if (step.kind === 'explain' || !step.hintKey) {
      return;
    }
    void ensureGameSfxReady();
    if (!hintRevealed) {
      setHintsUsed(count => count + 1);
      setHintRevealed(true);
    }
    posthog.capture('learn_hint_shown', {
      lesson_id: lesson.id,
      step_id: step.id,
      step_kind: step.kind,
    });
    setFeedback({ tone: 'hint', messageKey: step.hintKey as TxKeyPath });
  }, [hintRevealed, lesson.id, posthog, step]);

  const completeInteractiveStep = useCallback((praiseKey: string, messageOptions?: LessonFeedback['messageOptions']) => {
    hapticSelection();
    setStepComplete(true);
    setFeedback({ tone: 'praise', messageKey: praiseKey as TxKeyPath, messageOptions });
    posthog.capture('learn_step_completed', {
      lesson_id: lesson.id,
      step_id: step.id,
      step_kind: step.kind,
      step_index: stepIndex,
    });
  }, [lesson.id, posthog, step.id, step.kind, stepIndex]);

  const handleIdentifyTap = useCallback((point: number) => {
    if (step.kind !== 'identify' || stepComplete) {
      return;
    }
    void ensureGameSfxReady();
    const result = validateIdentify(step.targets, point);
    if (result.status === 'correct') {
      playGameSfx('place');
      completeInteractiveStep(step.praiseKey);
      return;
    }
    setMistakes(count => count + 1);
    hapticLight();
    playGameSfx('blocked');
    setFeedback({ tone: 'soft', messageKey: 'learn.feedback.find_again' });
  }, [completeInteractiveStep, step, stepComplete]);

  const commitAcceptedMove = useCallback((from: number, to: number) => {
    if (step.kind !== 'tryMove' || stepComplete || animatingRef.current) {
      return;
    }
    const move = resolveAcceptedMove(state, from, to);
    if (!move) {
      setFeedback({ tone: 'soft', messageKey: 'learn.feedback.illegal' });
      return;
    }

    const snapBefore = state;
    const prevCorrect = correctMoves;
    const nextRaw = applyMove(snapBefore, move);
    const patched = patchAfterLessonMove(snapBefore, nextRaw);
    const sfx = sfxKindsForMove(snapBefore, move, nextRaw);

    const finalize = () => {
      animatingRef.current = false;
      setMoveAnimation(null);
      setUndoStack(prev => [...prev, { state: snapBefore, correctMoves: prevCorrect }]);
      setState(patched);
      playGameSfxSequence(sfx);
      const needed = step.requiredMoveCount ?? 1;
      const nextCount = prevCorrect + 1;
      setCorrectMoves(nextCount);
      if (step.practiceUndo && !practicedUndo) {
        hapticLight();
        setFeedback({ tone: 'hint', messageKey: 'game.controls.undo_a11y' });
      }
      else if (nextCount >= needed) {
        const won = step.matchHud && attachCubeToState(patched, step.cube, step.matchHud).match?.result;
        if (won) {
          completeInteractiveStep('game.match.winner_you', { points: won.points });
        }
        else {
          completeInteractiveStep(step.praiseKey);
        }
      }
      else {
        hapticLight();
        setFeedback({
          tone: 'praise',
          messageKey: 'learn.feedback.move_progress',
          messageOptions: { done: nextCount, needed },
        });
      }
    };

    if (reducedMotion) {
      finalize();
      return;
    }

    animatingRef.current = true;
    setMoveAnimation(
      buildMoveAnimationFrame(snapBefore, move, {
        onFinish: finalize,
        durationMs: 320,
      }),
    );
  }, [completeInteractiveStep, correctMoves, practicedUndo, reducedMotion, state, step, stepComplete]);

  const tryApplyDestination = useCallback((from: number, to: number) => {
    if (step.kind !== 'tryMove' || stepComplete || animatingRef.current) {
      return;
    }
    void ensureGameSfxReady();
    const result = validateTryMove({
      state,
      accepted: step.acceptedMoves,
      from,
      to,
    });
    if (result.status === 'illegal') {
      setMistakes(count => count + 1);
      hapticLight();
      playGameSfx('blocked');
      posthog.capture('learn_move_feedback', {
        lesson_id: lesson.id,
        step_id: step.id,
        status: 'illegal',
      });
      setFeedback({ tone: 'soft', messageKey: 'learn.feedback.illegal' });
      selectPoint(null);
      return;
    }
    if (result.status === 'legalButWrong') {
      setMistakes(count => count + 1);
      hapticLight();
      playGameSfx('blocked');
      posthog.capture('learn_move_feedback', {
        lesson_id: lesson.id,
        step_id: step.id,
        status: 'legal_but_wrong',
      });
      setFeedback({
        tone: 'soft',
        messageKey: (step.legalButWrongKey ?? 'learn.feedback.legal_but_wrong') as TxKeyPath,
      });
      selectPoint(null);
      return;
    }

    commitAcceptedMove(from, to);
  }, [commitAcceptedMove, lesson.id, posthog, selectPoint, state, step, stepComplete]);

  const undoLastMove = useCallback(() => {
    if (undoStack.length === 0 || animatingRef.current) {
      return;
    }
    hapticLight();
    const previous = undoStack[undoStack.length - 1]!;
    setUndoStack(prev => prev.slice(0, -1));
    setState({ ...previous.state, selectedPoint: null, legalMovesForSelected: [] });
    setCorrectMoves(previous.correctMoves);
    setPracticedUndo(true);
    setStepComplete(false);
    setFeedback({ tone: 'hint', messageKey: 'learn.feedback.undone' });
  }, [undoStack]);

  const selectDecision = useCallback((optionId: string) => {
    if (step.kind !== 'decision' || stepComplete) {
      return;
    }
    void ensureGameSfxReady();
    const option = step.options.find(item => item.id === optionId);
    if (!option) {
      return;
    }
    setSelectedDecisionId(optionId);
    if (!option.correct) {
      setMistakes(count => count + 1);
      hapticLight();
      playGameSfx('blocked');
      setFeedback({
        tone: 'soft',
        messageKey: (option.feedbackKey ?? 'learn.feedback.illegal') as TxKeyPath,
      });
      return;
    }
    if (option.afterCube) {
      setCubeOverride(option.afterCube);
    }
    if (option.afterSegments?.length) {
      setSegmentsOverride(buildLearnPathSegments(state, option.afterSegments));
    }
    playGameSfx('place');
    completeInteractiveStep(step.praiseKey);
  }, [completeInteractiveStep, state, step, stepComplete]);

  const doMove = useCallback((move: Move) => {
    tryApplyDestination(move.from, move.to);
  }, [tryApplyDestination]);

  const doMoveSequence = useCallback((moves: Move[]) => {
    const first = moves[0];
    const last = moves[moves.length - 1];
    if (!first || !last) {
      return;
    }
    tryApplyDestination(first.from, last.to);
  }, [tryApplyDestination]);

  const actions = useMemo(
    () => ({ selectPoint, doMove, doMoveSequence }),
    [selectPoint, doMove, doMoveSequence],
  );

  const {
    previewTarget,
    dragFrom,
    setBoardDimensions,
    handlePointPress,
    handlePointPressIn,
    handlePointPressOut,
    handleDragAttempt,
    handleDragStart,
    handleDragMove,
    handleDragEnd,
    handleDragCancel,
    handleBearOffPress,
    handleBarPress,
    handleBoardPress,
  } = useBoardPlayInput({
    state,
    isAnimating: moveAnimation !== null,
    isHumanTurn: playEnabled,
    enableRollNudge: false,
    actions,
  });

  const onPointPress = useCallback((index: number) => {
    if (step.kind === 'identify' && !stepComplete) {
      handleIdentifyTap(index);
      return;
    }
    handlePointPress(index);
  }, [handleIdentifyTap, handlePointPress, step.kind, stepComplete]);

  const onBarPress = useCallback(() => {
    if (step.kind === 'identify' && !stepComplete) {
      handleIdentifyTap(0);
      return;
    }
    handleBarPress();
  }, [handleBarPress, handleIdentifyTap, step.kind, stepComplete]);

  const activeState = step.kind === 'explain' && demo.hasDemo ? demo.demoState : state;
  const activeAnimation = step.kind === 'explain' && demo.hasDemo ? demo.demoAnimation : moveAnimation;

  const activeSegments = useMemo<PathSegment[]>(() => {
    if (segmentsOverride) {
      return segmentsOverride;
    }
    if (step.kind === 'explain' && demo.hasDemo) {
      return demo.demoSegments;
    }
    if (step.previewSegments?.length) {
      return buildLearnPathSegments(state, step.previewSegments);
    }
    return [];
  }, [demo.demoSegments, demo.hasDemo, segmentsOverride, state, step]);

  const activeCube = cubeOverride ?? step.cube;
  const earnedStars = calculateLessonStars(mistakes, hintsUsed);

  return {
    step,
    stepIndex,
    totalSteps,
    state: activeState,
    moveAnimation: activeAnimation,
    pathSegments: activeSegments,
    activeCube,
    stepComplete,
    awaitingRoll,
    roll,
    feedback,
    emphasisPoints,
    emphasisBar,
    exactTaps: step.kind === 'identify' && !stepComplete,
    aids: step.aids,
    selectedDecisionId,
    canUndo: step.kind === 'tryMove' && Boolean(step.practiceUndo) && undoStack.length > 0 && !stepComplete && moveAnimation === null,
    awaitingUndo,
    hasDemo: demo.hasDemo,
    demoPlaying: demo.demoPlaying,
    earnedStars,
    advance,
    showHint,
    replayDemo: demo.replayDemo,
    undoLastMove,
    selectDecision,
    previewTarget,
    dragFrom,
    canDrag: playEnabled,
    boardInteractive: playEnabled || (step.kind === 'identify' && !stepComplete),
    setBoardDimensions,
    onPointPress,
    onPointPressIn: handlePointPressIn,
    onPointPressOut: handlePointPressOut,
    onBarPress,
    onBearOffPress: handleBearOffPress,
    onBoardPress: handleBoardPress,
    handleDragAttempt,
    handleDragStart,
    handleDragMove,
    handleDragEnd,
    handleDragCancel,
  };
}
