import type { QuizQuestion } from '@/lib/learn/curriculum';
import { useMemo } from 'react';
import { StyleSheet, View } from 'react-native';

import { cubeCornerClearance } from '@/features/game/bear-off-layout';
import { BoardDiceOverlay } from '@/features/game/components/board/board-dice-overlay';
import { BoardView } from '@/features/game/components/board/board-view';
import { playingSurfaceOffset } from '@/features/game/components/board/playing-surface-offset';
import { fitBoardToViewport } from '@/features/game/hooks/use-board-dimensions';
import { LearnBoardHud } from '@/features/learn/learn-board-hud';
import { attachCubeToState, buildLearnBoardDice } from '@/features/learn/learn-board-state';
import { useGamePreferences } from '@/lib/game-preferences/use-game-preferences';
import { createPositionState } from '@/lib/game/create-position';

function noop() {}

export function QuizBoard({ question, width }: { question: QuizQuestion; width: number }) {
  const { preferences } = useGamePreferences();
  const showPointNumbers = question.aids?.showPointNumbers ?? true;
  const state = useMemo(
    () => attachCubeToState(createPositionState(question.position), question.cube, question.matchHud),
    [question],
  );
  const base = useMemo(
    () => fitBoardToViewport(Math.min(width, 460), 255, { compact: true }),
    [width],
  );
  const dimensions = question.cube
    ? { ...base, bearOffCubeClearance: cubeCornerClearance(base.pointHeight) }
    : base;
  const dice = buildLearnBoardDice(state, preferences.diceDisplayStyle);

  return (
    <View style={styles.root} testID="learn-quiz-board">
      <LearnBoardHud state={state} matchHud={question.matchHud} showPips={question.showPips} />
      <View style={styles.board}>
        <BoardView
          state={state}
          dimensions={dimensions}
          interactionEnabled={false}
          boardPresentation={Boolean(question.cube)}
          aidsOverride={{ ...question.aids, showPointNumbers, showMoveHints: false }}
          previewTarget={null}
          moveAnimation={null}
          onPointPress={noop}
          onPointPressIn={noop}
          onPointPressOut={noop}
          onBarPress={noop}
          onBearOffPress={noop}
        />
        {dice
          ? (
              <BoardDiceOverlay
                value={dice}
                dimensions={dimensions}
                surface={playingSurfaceOffset(dimensions.boardFrameWidth, showPointNumbers)}
              />
            )
          : null}
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  root: { alignItems: 'center', justifyContent: 'center', minWidth: 0, gap: 4 },
  board: { position: 'relative', alignSelf: 'center' },
});
