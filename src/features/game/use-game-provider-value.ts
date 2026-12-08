import type { GameContextType } from '@/features/game/game-context';
import type { GameAbandonReason } from '@/features/game/use-game-completed-capture';
import type { GameState, Move } from '@/lib/game';
import type { MoveLogEntry } from '@/lib/game/move-log';
import { useCallback, useRef, useState } from 'react';
import { clearGuidance, getGuidance, setGuidanceVerdictPending, useGuidance, useGuidanceVerdictPending } from '@/features/game/guidance-store';
import { countUndoableTurnPlies } from '@/features/game/timeline-history-runner';
import { runTakeBackAnimation } from '@/features/game/tutor-takeback-animation';
import { useAnimatedMoves } from '@/features/game/use-animated-moves';
import { useComputerOpponent } from '@/features/game/use-computer-opponent';
import { useCubeTutor } from '@/features/game/use-cube-tutor';
import { useGameCompletedCapture } from '@/features/game/use-game-completed-capture';
import { useGameDiceActions } from '@/features/game/use-game-dice-actions';
import { useGameLifecycle } from '@/features/game/use-game-lifecycle';
import { useGameSelectPoint } from '@/features/game/use-game-select-point';
import { useGameTimeline } from '@/features/game/use-game-timeline';
import { useGameUndoRedo } from '@/features/game/use-game-undo-redo';
import { useGameplayHelpers } from '@/features/game/use-gameplay-helpers';
import { useMoneyCubeHistory } from '@/features/game/use-money-cube-history';
import { useMoveLog } from '@/features/game/use-move-log';
import { usePersistActiveGame } from '@/features/game/use-persist-active-game';
import { useRestoreGameTimeline } from '@/features/game/use-restore-game-timeline';
import { passTurn } from '@/lib/game';
import { isAwaitingMoveConfirm } from '@/lib/game-preferences/confirm-move';
import { loadGamePreferences } from '@/lib/game-preferences/storage';
import { useGamePreferences } from '@/lib/game-preferences/use-game-preferences';
import { sfxKindsForMove } from '@/lib/game-sfx/move-sfx';
import { playGameSfxSequence } from '@/lib/game-sfx/play-game-sfx';
import { currentTimelineState, undoTimeline } from '@/lib/game/game-timeline';
import { acceptDouble, beaverDouble, canOfferDouble, dropDouble, nextMatchGame, offerDouble } from '@/lib/game/match';
import { loadPersistedGame } from '@/lib/game/persistence';

/* eslint-disable max-lines-per-function -- provider composes all game slices */
export function useGameProviderValue(active: boolean): GameContextType {
  const [reviewing, setReviewing] = useState(false);
  const [state, setState] = useState(() => loadPersistedGame());
  const {
    moveLog,
    cubeEvents,
    recordCubeEvent,
    getCubeEvents,
    replaceCubeEvents,
    replayBaseline,
    recordMove,
    recordNoMove,
    resetMoveLog,
    reloadMoveLog,
    getMoveLog,
    popLastMove,
    restoreMove,
  } = useMoveLog(state);
  // Take-back animation reads these inside chained animation callbacks, so it
  // needs refs — the state values would go stale between steps.
  const moveLogRef = useRef(moveLog);
  moveLogRef.current = moveLog;
  const replayBaselineRef = useRef(replayBaseline);
  replayBaselineRef.current = replayBaseline;
  const { timeline, getTimeline, setTimeline, resetTimeline, clearTimeline, recordTimelineMove } = useGameTimeline();
  const { noteMoveApplied, resetForNewGame } = useGameCompletedCapture(state, moveLog.length);
  const handleMoveRecorded = useCallback((snapshot: GameState, move: Move, next: GameState) => {
    recordMove(snapshot, move, next);
    recordTimelineMove(snapshot, next);
    noteMoveApplied(snapshot, next);
  }, [recordMove, recordTimelineMove, noteMoveApplied]);
  /**
   * A blocked roll gets one log entry and one timeline ply, like a move, so
   * undo's cursor and the move log never drift apart.
   */
  const handleNoMoveRecorded = useCallback((before: GameState) => {
    if (recordNoMove(before, before)) {
      recordTimelineMove(before, passTurn(before));
    }
  }, [recordNoMove, recordTimelineMove]);
  /**
   * Move SFX plays when the animation begins (~20ms after tap), not at the
   * ~360ms landing — the old settle-time trigger felt "late", especially the
   * bear-off sound. `next` is a pure applyMove preview, identical to what
   * settle will commit.
   */
  const handleMoveStarted = useCallback((snapshot: GameState, move: Move, next: GameState) => {
    playGameSfxSequence(sfxKindsForMove(snapshot, move, next));
  }, []);
  const {
    moveAnimation,
    isAnimating,
    doMove,
    doMoveSequence,
    getMoveState,
    commitHistoryState,
    addHistoryFrame,
    prepareHistory,
    playMove,
    resetAnimation,
    armAnimationFinish,
    setMoveAnimation,
  } = useAnimatedMoves(state, setState, { onMoveApplied: handleMoveRecorded, onMoveStarted: handleMoveStarted });
  const guidance = useGuidance();
  const guidanceVerdictPending = useGuidanceVerdictPending();
  /**
   * Blunder prompt open or a completed turn waiting on its verdict — pause
   * everything. (Hint sessions never pause: the player keeps playing.)
   */
  const baseTutorPaused = guidance?.kind === 'blunder' || guidanceVerdictPending || reviewing;
  const { session: cubeTutorSession, run: checkCubeAction, keep: keepCubeDecision, takeBack: takeBackCubeDecision, dismiss: cancelCubeTutor } = useCubeTutor({
    state,
    active,
    blocked: baseTutorPaused || isAnimating,
    enabled: loadGamePreferences().tutorMode,
  });
  const tutorPaused = baseTutorPaused || !!cubeTutorSession;
  const selectPoint = useGameSelectPoint(setState, isAnimating && (!moveAnimation?.committed || !!moveAnimation.inputBlocked));
  const { doUndo: undoCheckers, doRedo: redoCheckers, canUndo: canUndoCheckers, canRedo: canRedoCheckers, historyPath, clearHistoryPath } = useGameUndoRedo({
    state,
    getTimeline,
    getMoveLog,
    getMoveState,
    commitHistoryState,
    startCommittedFrame: addHistoryFrame,
    prepareHistory,
    timeline,
    setTimeline,
    setState,
    replayBaseline,
    moveLog,
    isAnimating,
    setMoveAnimation,
    armAnimationFinish,
    popLastMove,
    restoreMove,
    gameMode: state?.mode,
    shouldSuppressHistoryPath: () => (
      state != null && isAwaitingMoveConfirm(state, loadGamePreferences().confirmMove)
    ),
  });
  const { canUndo: canUndoCube, canRedo: canRedoCube, undo: undoCube, redo: redoCube, reset: resetCubeHistory } = useMoneyCubeHistory({
    state,
    active,
    blocked: isAnimating || tutorPaused,
    ply: moveLog.length,
    events: cubeEvents,
    getEvents: getCubeEvents,
    replaceEvents: replaceCubeEvents,
    getState: getMoveState,
    getTimeline,
    setTimeline,
    commitState: commitHistoryState,
    prepareHistory,
  });
  const canUndo = canUndoCheckers || canUndoCube;
  const canRedo = canRedoCheckers || canRedoCube;
  const historyBlocked = useRef(false);
  // A pending verdict blocks; an open blunder prompt does not: undo dismisses it.
  historyBlocked.current = !active || guidanceVerdictPending || !!cubeTutorSession || reviewing;
  /**
   * Completes an in-flight Undo all instantly. Its reverse slides pop the move
   * log one by one but rewind the timeline only at the end, so any other
   * history action mid-chain would leave the two out of step.
   */
  const turnUndoInFlight = useRef<(() => void) | null>(null);
  const isAnimatingNow = useRef(isAnimating);
  isAnimatingNow.current = isAnimating;
  /** True while Undo all is still sliding: callers drop the tap. */
  const turnUndoBusy = useCallback(() => {
    const complete = turnUndoInFlight.current;
    if (!complete)
      return false;
    if (isAnimatingNow.current)
      return true;
    // Its animation was cut off elsewhere: land the rewind now.
    complete();
    return false;
  }, []);
  const resetForNewSession = useCallback((reason: GameAbandonReason) => {
    turnUndoInFlight.current = null;
    resetCubeHistory();
    cancelCubeTutor();
    resetForNewGame(reason);
  }, [resetCubeHistory, cancelCubeTutor, resetForNewGame]);
  const computerLevel = useGamePreferences().preferences.computerLevel;
  const commitCubeDecision = useCallback((kind: 'offer' | 'accept' | 'drop' | 'beaver', before: GameState, after: GameState) => {
    recordCubeEvent(kind, before, after);
    noteMoveApplied(before, after);
    setState(after);
  }, [recordCubeEvent, noteMoveApplied]);
  const { clearAITimeout, resumeAIScheduling, computerCubeError, retryCubeAnalysis } = useComputerOpponent({
    enabled: active,
    state,
    setState,
    playMove,
    isAnimating,
    moveCount: moveLog.length,
    hasRedo: canRedo,
    recordNoMove: handleNoMoveRecorded,
    recordCubeEvent,
    applyCubeDecision: commitCubeDecision,
    paused: tutorPaused,
    level: computerLevel,
  });
  const { doPassTurn, doRollDice } = useGameDiceActions({
    state,
    setState,
    isAnimating,
    recordNoMove: handleNoMoveRecorded,
    moveCount: moveLog.length,
  });
  const resetAllAnimation = useCallback(() => {
    resetAnimation();
    clearHistoryPath();
  }, [resetAnimation, clearHistoryPath]);
  // All entry points (header, confirm bar, keyboard and tutor) share this path.
  // An unavailable undo leaves guidance intact.
  const doUndo = useCallback(() => {
    if (historyBlocked.current || turnUndoBusy())
      return;
    if (!undoCube() && !undoCheckers())
      return;
    clearAITimeout();
    clearGuidance();
    setGuidanceVerdictPending(false);
  }, [clearAITimeout, undoCube, undoCheckers, turnUndoBusy]);
  /**
   * Tutor "Take back & retry": undo every action of the judged turn, so two
   * separate taps both go back. A compound is one action; redo stays per action.
   */
  const tutorTakeBack = useCallback((movesMade: number) => {
    const turn = getMoveLog().slice(-movesMade);
    const actions = turn.filter((entry, i) => !entry.actionId || entry.actionId !== turn[i + 1]?.actionId).length;
    for (let i = 0; i < actions; i++) {
      if (!undoCheckers()) {
        break;
      }
    }
    clearAITimeout();
    clearGuidance();
    setGuidanceVerdictPending(false);
  }, [clearAITimeout, getMoveLog, undoCheckers]);
  const doRedo = useCallback(() => {
    if (historyBlocked.current || turnUndoBusy())
      return;
    if (!redoCube() && !redoCheckers())
      return;
    clearGuidance();
    setGuidanceVerdictPending(false);
  }, [redoCube, redoCheckers, turnUndoBusy]);
  usePersistActiveGame(state, moveLog, replayBaseline, cubeEvents);
  const { startGame, startFromPosition, resumeGame, resetGame } = useGameLifecycle({
    state,
    clearAITimeout,
    resetAnimation: resetAllAnimation,
    resetMoveLog,
    reloadMoveLog,
    resetTimeline,
    clearTimeline,
    setState,
    onNewGame: resetForNewSession,
  });
  useRestoreGameTimeline({ enabled: active, state, timeline, moveLog, replayBaseline, resetTimeline, setTimeline });
  useGameplayHelpers({
    enabled: active,
    state,
    isAnimating,
    hasRedo: canRedo,
    paused: tutorPaused,
    doRollDice,
    doMove,
    doMoveSequence,
    doPassTurn,
  });

  /**
   * Instant revert: pop N moves, rewind the timeline, and restore the exact
   * turn-start state. Used directly when there is nothing to animate, and as
   * the final commit after the take-back animation finishes (which pops the
   * log itself as each reverse slide lands — so the animated path passes
   * `skipPop` to avoid popping twice).
   */
  const revertTurnInstant = useCallback((startState: GameState, n: number, opts?: { skipPop?: boolean }) => {
    if (!opts?.skipPop) {
      for (let i = 0; i < n; i++) {
        popLastMove();
      }
    }
    setTimeline((prev) => {
      if (!prev)
        return prev;
      const newCursor = Math.max(0, prev.cursor - n);
      return {
        snapshots: prev.snapshots.slice(0, newCursor + 1),
        cursor: newCursor,
        redo: [],
        redoMoves: [],
      };
    });
    setState({
      ...startState,
      points: startState.points.map(p => ({ ...p })),
      bar: { ...startState.bar },
      borneOff: { ...startState.borneOff },
      remainingDice: [...startState.remainingDice],
      selectedPoint: null,
      legalMovesForSelected: [],
    });
  }, [popLastMove, setTimeline, setState]);

  /**
   * Take back & retry: animate the player's checkers back to their turn-start
   * spots, then commit the exact turn-start state. Falls back to an instant
   * revert when there is no move log to animate from.
   */
  const tutorRevertTurn = useCallback((startState: GameState, movesMade: number, onComplete?: () => void) => {
    clearAITimeout();
    resetAllAnimation();
    const baseline = replayBaselineRef.current;
    const log = moveLogRef.current;
    if (!baseline || log.length === 0) {
      revertTurnInstant(startState, Math.max(0, Math.min(movesMade, 8)));
      onComplete?.();
      return;
    }
    runTakeBackAnimation(
      {
        replayBaseline: baseline,
        moveLog: log,
        popLastMove,
        setState,
        setMoveAnimation,
        armAnimationFinish,
        finish: (undone) => {
          // Clear the animation frame — otherwise isAnimating stays true and
          // the board is stuck unresponsive after the take-back slides land.
          setMoveAnimation(null);
          revertTurnInstant(startState, undone, { skipPop: true });
          onComplete?.();
        },
      },
      movesMade,
    );
  }, [
    clearAITimeout,
    resetAllAnimation,
    revertTurnInstant,
    popLastMove,
    setState,
    setMoveAnimation,
    armAnimationFinish,
  ]);

  /**
   * Undo all: rewind every checker the player has moved this turn, newest
   * first, back to the rolled position. Same reverse slides as the tutor's
   * take-back, but each ply goes onto the redo stack like a plain Undo, so
   * Redo can replay the turn move by move.
   */
  const undoTurnPlies = countUndoableTurnPlies({ timeline, moveLog, state, gameMode: state?.mode });
  const canUndoTurn = undoTurnPlies > 0;
  const doUndoTurn = useCallback(() => {
    if (historyBlocked.current || getGuidance()?.kind === 'blunder' || turnUndoBusy())
      return;
    prepareHistory();
    const liveState = getMoveState() ?? state;
    const log = getMoveLog();
    const plies = countUndoableTurnPlies({ timeline: getTimeline(), moveLog: log, state: liveState, gameMode: liveState?.mode });
    if (plies === 0)
      return;
    clearAITimeout();
    resetAllAnimation();
    const undone: MoveLogEntry[] = [];
    const popTurnMove = () => {
      const entry = popLastMove();
      if (entry)
        undone.push(entry);
      return entry;
    };
    let done = false;
    const finish = () => {
      if (done)
        return;
      done = true;
      turnUndoInFlight.current = null;
      setMoveAnimation(null);
      let next = getTimeline();
      if (!next)
        return;
      undone.forEach((entry, i) => {
        next = undoTimeline(next!, entry, i === 0 ? liveState : null);
      });
      setTimeline(next);
      // Commit through the animation hook so a history action that follows in
      // the same tick reads the rolled position, not the held turn.
      commitHistoryState(currentTimelineState(next));
    };
    const completeNow = () => {
      while (undone.length < plies) {
        if (!popTurnMove())
          break;
      }
      finish();
    };
    const baseline = replayBaselineRef.current;
    if (!baseline) {
      completeNow();
      return;
    }
    turnUndoInFlight.current = completeNow;
    runTakeBackAnimation(
      {
        replayBaseline: baseline,
        moveLog: log,
        popLastMove: popTurnMove,
        setState,
        setMoveAnimation,
        // `completeNow` can land the rewind while a reverse slide is still
        // armed (two taps before React paints it). The next prepareHistory
        // fires that stale callback; it must not pop into the previous turn.
        armAnimationFinish: onFinish => armAnimationFinish(() => {
          if (!done)
            onFinish();
        }),
        finish,
      },
      plies,
    );
  }, [
    state,
    turnUndoBusy,
    prepareHistory,
    getMoveState,
    getMoveLog,
    getTimeline,
    setTimeline,
    clearAITimeout,
    resetAllAnimation,
    popLastMove,
    setState,
    commitHistoryState,
    setMoveAnimation,
    armAnimationFinish,
  ]);

  const cubeActionEligibility = useRef({ active, isAnimating, canRedo: canRedoCheckers, tutorPaused });
  cubeActionEligibility.current = { active, isAnimating, canRedo: canRedoCheckers, tutorPaused };
  const cubeActionStateRef = useRef(state);
  cubeActionStateRef.current = state;
  const matchAction = useCallback((action: 'offer' | 'accept' | 'drop' | 'beaver' | 'next') => {
    const eligibility = cubeActionEligibility.current;
    if (!eligibility.active || !state?.match || cubeActionStateRef.current !== state || eligibility.isAnimating || eligibility.canRedo || eligibility.tutorPaused)
      return;
    if (action === 'next') {
      const next = nextMatchGame(state);
      if (next !== state)
        startFromPosition(next);
      return;
    }
    if (state.mode === 'vs-computer' && (action === 'offer' ? state.currentPlayer !== 'white' : state.match.pendingOffer !== 'black'))
      return;
    const next = action === 'offer'
      ? offerDouble(state, moveLog.length)
      : action === 'accept' ? acceptDouble(state) : action === 'beaver' ? beaverDouble(state) : dropDouble(state);
    if (next !== state) {
      void checkCubeAction(state, action, () => {
        const latest = cubeActionEligibility.current;
        if (!latest.active || latest.isAnimating || latest.canRedo || cubeActionStateRef.current !== state)
          return;
        cubeActionStateRef.current = next;
        commitCubeDecision(action, state, next);
      });
    }
  }, [state, startFromPosition, moveLog.length, commitCubeDecision, checkCubeAction]);

  // These are the public human entry points. The AI uses playMove directly;
  // rejecting Black here also protects hint/board callers from playing for it.
  const humanCanPlay = active && !tutorPaused && !!state && !state.match?.pendingOffer
    && (state.mode !== 'vs-computer' || state.currentPlayer === 'white');
  // Tutor guidance retains callbacks across a rewind. Read eligibility and
  // actions at invocation time so a previously paused render cannot veto replay.
  const humanActionsRef = useRef({ state, humanCanPlay, canRedo, doRollDice, doPassTurn, doMove, doMoveSequence, selectPoint });
  humanActionsRef.current = { state, humanCanPlay, canRedo: canRedoCheckers, doRollDice, doPassTurn, doMove, doMoveSequence, selectPoint };
  const humanRoll = useCallback(() => {
    const latest = humanActionsRef.current;
    if (!latest.humanCanPlay || latest.canRedo)
      return;
    if (latest.state && canOfferDouble(latest.state))
      void checkCubeAction(latest.state, 'roll', latest.doRollDice);
    else
      latest.doRollDice();
  }, [checkCubeAction]);
  const humanPass = useCallback(() => {
    const latest = humanActionsRef.current;
    if (latest.humanCanPlay && !latest.canRedo)
      latest.doPassTurn();
  }, []);
  const humanMove = useCallback((...args: Parameters<typeof doMove>) => {
    const latest = humanActionsRef.current;
    if (latest.humanCanPlay)
      latest.doMove(...args);
  }, []);
  const humanMoveSequence = useCallback((...args: Parameters<typeof doMoveSequence>) => {
    const latest = humanActionsRef.current;
    if (latest.humanCanPlay)
      latest.doMoveSequence(...args);
  }, []);
  const humanSelectPoint = useCallback((point: number | null) => {
    const latest = humanActionsRef.current;
    if (latest.humanCanPlay)
      latest.selectPoint(point);
  }, []);

  return {
    active,
    cubeTutorSession,
    computerCubeError,
    retryCubeAnalysis,
    keepCubeDecision,
    takeBackCubeDecision,
    matchAction,
    setReviewing,
    cubeEvents,
    state,
    moveLog,
    replayBaseline,
    startGame,
    startFromPosition,
    resumeGame,
    resetGame,
    doRollDice: humanRoll,
    doPassTurn: humanPass,
    selectPoint: humanSelectPoint,
    doMove: humanMove,
    doMoveSequence: humanMoveSequence,
    getMoveState,
    doUndo,
    doRedo,
    canUndo,
    canRedo,
    doUndoTurn,
    canUndoTurn,
    canBranchCubeHistory: canRedoCube && !canRedoCheckers,
    isAnimating,
    moveAnimation,
    historyPath,
    resetAnimation: resetAllAnimation,
    clearAITimeout,
    resumeAIScheduling,
    tutorRevertTurn,
    tutorTakeBack,
  };
}
