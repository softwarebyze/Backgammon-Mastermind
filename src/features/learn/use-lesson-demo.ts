import type { PathSegment } from '@/features/game/components/board/move-path-overlay';
import type { MoveAnimationFrame } from '@/features/game/move-animation';
import type { GameState } from '@/lib/game/types';
import type { LessonArrowPreview, LessonStep } from '@/lib/learn/curriculum';
import { useCallback, useEffect, useMemo, useState } from 'react';
import { useReducedMotion } from 'react-native-reanimated';

import { buildMoveAnimationFrame } from '@/features/game/move-animation';
import { sfxKindsForMove } from '@/lib/game-sfx/move-sfx';
import { ensureGameSfxReady, playGameSfxSequence } from '@/lib/game-sfx/play-game-sfx';
import { createPositionState } from '@/lib/game/create-position';
import { buildLessonDemo } from '@/lib/learn/demo';

export function buildLearnPathSegments(
  baseState: GameState,
  arrows: readonly LessonArrowPreview[],
): PathSegment[] {
  return arrows.map((arrow, index) => ({
    entry: {
      from: arrow.from,
      to: arrow.to,
      dice: baseState.dice,
      player: baseState.currentPlayer,
      ply: index + 1,
    },
    beforeState: baseState,
    tone: arrow.tone,
  }));
}

export function useLessonDemo(step: LessonStep) {
  const reducedMotion = useReducedMotion();
  const baseState = useMemo(() => createPositionState(step.position), [step.position]);
  const moves = useMemo(() => buildLessonDemo(baseState, step.demoMoves), [baseState, step.demoMoves]);
  const [run, setRun] = useState(0);
  const [playback, setPlayback] = useState<{
    stepId: string;
    run: number;
    state: GameState;
    frame: MoveAnimationFrame | null;
    done: boolean;
  } | null>(null);
  const current = playback?.stepId === step.id && playback.run === run ? playback : null;

  useEffect(() => {
    if (!moves.length) {
      return;
    }
    let cancelled = false;
    let timer: ReturnType<typeof setTimeout>;
    const display = (state: GameState, frame: MoveAnimationFrame | null, done = false) => {
      setPlayback({ stepId: step.id, run, state, frame, done });
    };
    const play = (index: number) => {
      const beat = moves[index];
      if (!beat) {
        display(moves[moves.length - 1]!.after, null, true);
        return;
      }
      const finish = () => {
        if (cancelled) {
          return;
        }
        if (run > 0) {
          playGameSfxSequence(sfxKindsForMove(beat.before, beat.move, beat.after));
        }
        display(beat.after, null);
        timer = setTimeout(() => play(index + 1), 240);
      };
      if (reducedMotion) {
        finish();
        return;
      }
      display(beat.before, buildMoveAnimationFrame(beat.before, beat.move, {
        onFinish: finish,
        durationMs: 360,
      }));
    };
    timer = setTimeout(() => play(0), 380);
    return () => {
      cancelled = true;
      clearTimeout(timer);
    };
  }, [moves, reducedMotion, run, step.id]);

  const replayDemo = useCallback(() => {
    void ensureGameSfxReady();
    setRun(value => value + 1);
  }, []);

  const demoSegments = useMemo(
    () => moves.flatMap((beat, index) => buildLearnPathSegments(beat.before, [
      { from: beat.move.from, to: beat.move.to, tone: 'engine' },
    ]).map(segment => ({ ...segment, entry: { ...segment.entry, ply: index + 1 } }))),
    [moves],
  );

  return {
    hasDemo: moves.length > 0,
    demoPlaying: moves.length > 0 && !current?.done,
    demoState: current?.state ?? baseState,
    demoAnimation: current?.frame ?? null,
    demoSegments,
    replayDemo,
  };
}
