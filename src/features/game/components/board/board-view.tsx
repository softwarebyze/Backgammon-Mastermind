import type { StackEditHandlers } from './use-stack-edit-gesture';
import type { BoardDimensions } from '@/features/game/hooks/use-board-dimensions';
import type { MoveAnimationFrame } from '@/features/game/move-animation';
import type { GameState, Player } from '@/lib/game/types';
import * as React from 'react';
import { useMemo, useRef } from 'react';
import { Platform, View } from 'react-native';

import { cubeCenterY, maxCubeEdge } from '@/features/game/bear-off-layout';
import {
  boardHitExtraCandidates,
  remapTapIndex,
  resolvePanOrigin,
} from '@/features/game/hit-test-board';
import { displayBarCountDuringAnimation, displayCommittedCount, displayPointDuringAnimation, isBoardHighlightActive } from '@/features/game/move-animation';

import { useGamePreferences } from '@/lib/game-preferences/use-game-preferences';
import { BAR_POINT, BEAR_OFF } from '@/lib/game/constants';
import { getMovableSources } from '@/lib/game/move-hints';
import { getReachableDestinations, opponent } from '@/lib/game/moves';
import { forceLtrStyle, forceLtrWebDir } from '@/lib/ui/force-ltr';
import { MatchCube } from '../match-cube';
import { BarArea } from './bar-area';
import { BearOffArea } from './bear-off-area';
import { BOARD_THEME } from './board-theme';
import { DirectionOverlay } from './direction-overlay';
import { DragCheckerOverlay } from './drag-checker-overlay';
import { MoveAnimationOverlay } from './move-animation-overlay';
import { PointColumn } from './point-column';
import { PointNumberRail } from './point-number-rail';
import { useBoardDragOverlay } from './use-board-drag-overlay';
import { WoodSurface } from './wood-surface';

const TOP_LEFT = [13, 14, 15, 16, 17, 18];
const TOP_RIGHT = [19, 20, 21, 22, 23, 24];
const BOT_LEFT = [12, 11, 10, 9, 8, 7];
const BOT_RIGHT = [6, 5, 4, 3, 2, 1];

type SideSectionProps = {
  topIndices: number[];
  botIndices: number[];
  pointHeight: number;
  middleHeight: number;
  renderColumn: (idx: number, isTop: boolean) => React.ReactNode;
};

function SideSection({ topIndices, botIndices, pointHeight, middleHeight, renderColumn }: SideSectionProps) {
  const boardHeight = pointHeight * 2 + middleHeight;
  return (
    <View style={{ flex: 6, height: boardHeight, flexDirection: 'column' }}>
      <View style={{ height: pointHeight, flexDirection: 'row' }}>
        {topIndices.map(i => renderColumn(i, true))}
      </View>
      <View style={{ height: middleHeight, backgroundColor: BOARD_THEME.bar.groove }} />
      <View style={{ height: pointHeight, flexDirection: 'row' }}>
        {botIndices.map(i => renderColumn(i, false))}
      </View>
    </View>
  );
}

type BoardAidsOverride = {
  showMoveHints?: boolean;
  showDirectionOverlay?: boolean;
  showPointNumbers?: boolean;
};

type Props = {
  state: GameState;
  boardPresentation?: boolean;
  dimensions: BoardDimensions;
  previewTarget: number | null;
  moveAnimation: MoveAnimationFrame | null;
  dragFrom?: number | null;
  onPointPress: (index: number) => void;
  onPointPressIn: (index: number) => void;
  onPointPressOut: () => void;
  onDragAttempt?: (from: number) => void;
  onDragStart?: (from: number, boardX: number, boardY: number) => void;
  onDragMove?: (boardX: number, boardY: number) => void;
  onDragEnd?: (boardX: number, boardY: number) => void;
  onDragCancel?: () => void;
  onBarPress: () => void;
  onBearOffPress: () => void;
  interactionEnabled?: boolean;
  /** Setup editor: target the exact point, without gameplay fat-finger remapping. */
  editMode?: boolean;
  stackEditor?: StackEditHandlers;
  isReviewing?: boolean;
  /** Optional overrides for learn mode (does not persist preferences). */
  aidsOverride?: BoardAidsOverride;
  /** Extra points to paint as targets (identify / coach emphasis). */
  emphasisPoints?: ReadonlySet<number>;
  /** Whose point of view the point-number rails are labeled from. */
  numberPerspective?: Player;
  emphasisBar?: boolean;
  /**
   * Taps go to the point actually touched, with no fat-finger snapping. Learn's
   * "tap the point" questions need this, or a near miss snaps to the answer (#299).
   */
  exactTaps?: boolean;
};

/* eslint-disable max-lines-per-function -- board layout composition */
export function BoardView({
  state,
  boardPresentation = false,
  dimensions,
  previewTarget,
  moveAnimation,
  dragFrom = null,
  onPointPress,
  onPointPressIn,
  onPointPressOut,
  onDragAttempt,
  onDragStart,
  onDragMove,
  onDragEnd,
  onDragCancel,
  onBarPress,
  onBearOffPress,
  interactionEnabled = true,
  editMode = false,
  stackEditor,
  isReviewing = false,
  aidsOverride,
  emphasisPoints,
  emphasisBar = false,
  exactTaps = false,
  numberPerspective = 'white',
}: Props) {
  const { preferences } = useGamePreferences();
  const showMoveHints = aidsOverride?.showMoveHints ?? preferences.showMoveHints;
  const showDirectionOverlay
    = aidsOverride?.showDirectionOverlay ?? preferences.showDirectionOverlay;
  const showPointNumbers = aidsOverride?.showPointNumbers ?? preferences.showPointNumbers;
  const surfaceRef = useRef<View>(null);
  const {
    overlay: dragOverlay,
    measureSurface,
    handleDragStartAbs,
    handleDragMoveAbs,
    handleDragEndAbs,
    handleDragCancel: handleDragCancelLocal,
  } = useBoardDragOverlay(surfaceRef, {
    onDragStart,
    onDragMove,
    onDragEnd,
    onDragCancel,
  });

  const showHighlights = isBoardHighlightActive(moveAnimation);
  const selectedPoint = showHighlights ? state.selectedPoint : null;
  const showLiveHints = interactionEnabled && !isReviewing;

  const {
    boardWidth,
    boardHeight,
    boardFrameWidth,
    boardOuterWidth,
    colWidth,
    checkerSize,
    pointHeight,
    barWidth,
    bearOffWidth,
    middleHeight,
  } = dimensions;

  const legalTargets = useMemo(() => {
    if (editMode || !showHighlights || state.selectedPoint === null) {
      return new Set<number>();
    }
    return new Set(getReachableDestinations(state, state.selectedPoint).keys());
  }, [editMode, showHighlights, state]);

  const movableSources = useMemo(() => {
    if (!showLiveHints || !showHighlights || !showMoveHints || state.phase !== 'moving' || state.selectedPoint !== null) {
      return new Set<number>();
    }
    return getMovableSources(state);
  }, [showLiveHints, showHighlights, showMoveHints, state]);

  // The bar keeps its hint while its checker is preselected: entering is the only move.
  const barHinted = movableSources.has(BAR_POINT)
    || (showLiveHints && showHighlights && showMoveHints && state.phase === 'moving' && state.selectedPoint === BAR_POINT);

  // Web hover: any checker the player could pick up, independent of the hint pref.
  const hoverSources = useMemo(() => {
    if (Platform.OS !== 'web' || !interactionEnabled || !showHighlights
      || state.phase !== 'moving' || state.selectedPoint !== null) {
      return new Set<number>();
    }
    return getMovableSources(state);
  }, [interactionEnabled, showHighlights, state]);

  const bearOffLegal = useMemo(
    () => showHighlights
      && state.selectedPoint !== null
      && getReachableDestinations(state, state.selectedPoint).has(25),
    [showHighlights, state],
  );

  const showDirection = showDirectionOverlay
    && !isReviewing
    && state.phase !== 'game-over'
    && state.phase !== 'opening-roll';

  const canDrag = interactionEnabled
    && !!onDragStart
    && !(state.mode === 'vs-computer' && state.currentPlayer === 'black')
    && (state.phase === 'moving'
      || state.phase === 'rolling'
      || state.phase === 'opening-roll');

  const hitExtra = boardHitExtraCandidates(emphasisPoints, emphasisBar);

  const dispatchFatFingerPress = (geometricIndex: number) => {
    if (!interactionEnabled) {
      return;
    }
    if (editMode) {
      if (geometricIndex === BAR_POINT)
        onBarPress();
      else if (geometricIndex >= 1 && geometricIndex <= 24)
        onPointPress(geometricIndex);
      return;
    }
    const resolved = exactTaps
      ? geometricIndex
      : remapTapIndex({
          state,
          pointIndex: geometricIndex,
          dims: dimensions,
          extraCandidates: hitExtra,
        });
    if (resolved === BAR_POINT) {
      onBarPress();
      return;
    }
    if (resolved === BEAR_OFF) {
      onBearOffPress();
      return;
    }
    onPointPress(resolved);
  };

  const dispatchFatFingerPressIn = (geometricIndex: number) => {
    if (editMode || !interactionEnabled) {
      return;
    }
    const resolved = remapTapIndex({
      state,
      pointIndex: geometricIndex,
      dims: dimensions,
      extraCandidates: hitExtra,
    });
    if (resolved === BAR_POINT || resolved === BEAR_OFF) {
      return;
    }
    onPointPressIn(resolved);
  };

  const renderColumn = (idx: number, isTop: boolean) => {
    const point = displayPointDuringAnimation(idx, state.points[idx], moveAnimation);
    const panFrom = canDrag
      ? resolvePanOrigin({
          state,
          pointIndex: idx,
          dims: dimensions,
          extraCandidates: hitExtra,
        })
      : null;

    return (
      <PointColumn
        key={idx}
        stackEditor={editMode ? stackEditor : undefined}
        pointIndex={idx}
        point={point}
        isTop={isTop}
        isSelected={selectedPoint === idx}
        isLegalTarget={legalTargets.has(idx) || (emphasisPoints?.has(idx) ?? false)}
        // With point numbers on, the rail carries the hint instead (#265).
        isMovableSource={!showPointNumbers && movableSources.has(idx)}
        isHoverable={hoverSources.has(idx)}
        showGhost={showHighlights && previewTarget === idx}
        ghostPlayer={state.currentPlayer}
        onPress={() => dispatchFatFingerPress(idx)}
        onPressIn={() => dispatchFatFingerPressIn(idx)}
        onPressOut={() => {
          if (interactionEnabled) {
            onPointPressOut();
          }
        }}
        dragEnabled={panFrom !== null}
        dragOrigin={panFrom ?? idx}
        isDragging={dragFrom !== null && dragFrom === (panFrom ?? idx)}
        dragOverlay={dragOverlay}
        onDragAttempt={onDragAttempt}
        onDragStart={handleDragStartAbs}
        onDragMove={handleDragMoveAbs}
        onDragEnd={handleDragEndAbs}
        onDragCancel={handleDragCancelLocal}
        colWidth={colWidth}
        pointHeight={pointHeight}
        checkerSize={checkerSize}
      />
    );
  };

  // The match cube is 30px wide; shrink it to whatever the tray can hold.
  const cubeScale = Math.min(1, maxCubeEdge(dimensions) / 30);
  const barWhite = displayBarCountDuringAnimation('white', state.bar.white, moveAnimation);
  const barBlack = displayBarCountDuringAnimation('black', state.bar.black, moveAnimation);
  const barPanFrom = canDrag
    ? resolvePanOrigin({
        state,
        pointIndex: BAR_POINT,
        dims: dimensions,
        extraCandidates: hitExtra,
      })
    : null;

  return (
    <View
      testID="board-view"
      {...forceLtrWebDir}
      style={[
        {
          width: boardOuterWidth,
          borderRadius: 10,
          borderWidth: boardFrameWidth,
          borderColor: BOARD_THEME.frame.rim,
          backgroundColor: BOARD_THEME.frame.outer,
          shadowColor: '#000',
          shadowOffset: { width: 0, height: 6 },
          shadowOpacity: 0.45,
          shadowRadius: 10,
          elevation: 8,
          overflow: 'hidden',
        },
        forceLtrStyle,
      ]}
    >
      {showPointNumbers && (
        <PointNumberRail side="top" dimensions={dimensions} perspective={numberPerspective} highlighted={movableSources} barLit={barHinted && state.currentPlayer === 'black'} />
      )}

      <View
        testID="board-playing-surface"
        ref={surfaceRef}
        onLayout={measureSurface}
        style={{
          width: boardWidth,
          height: boardHeight,
          alignSelf: 'center',
          flexDirection: 'row',
          overflow: 'hidden',
          borderRadius: 6,
        }}
      >
        <WoodSurface width={boardWidth} height={boardHeight} />
        <SideSection
          topIndices={TOP_LEFT}
          botIndices={BOT_LEFT}
          pointHeight={pointHeight}
          middleHeight={middleHeight}
          renderColumn={renderColumn}
        />

        <BarArea
          stackEditor={editMode ? stackEditor : undefined}
          whiteCount={barWhite}
          blackCount={barBlack}
          currentPlayer={state.currentPlayer}
          selectedPoint={selectedPoint}
          emphasized={emphasisBar}
          onPressBar={() => dispatchFatFingerPress(BAR_POINT)}
          dragEnabled={barPanFrom !== null}
          panFrom={barPanFrom ?? BAR_POINT}
          isDragging={dragFrom !== null && dragFrom === (barPanFrom ?? BAR_POINT)}
          dragOverlay={dragOverlay}
          showMoveHint={!showPointNumbers && movableSources.has(BAR_POINT)}
          onDragAttempt={onDragAttempt}
          onDragStart={handleDragStartAbs}
          onDragMove={handleDragMoveAbs}
          onDragEnd={handleDragEndAbs}
          onDragCancel={handleDragCancelLocal}
          barWidth={barWidth}
          boardHeight={boardHeight}
          middleHeight={middleHeight}
          checkerSize={checkerSize}
        />

        <SideSection
          topIndices={TOP_RIGHT}
          botIndices={BOT_RIGHT}
          pointHeight={pointHeight}
          middleHeight={middleHeight}
          renderColumn={renderColumn}
        />

        <BearOffArea
          cubeClearance={dimensions.bearOffCubeClearance}
          cubeCorner={dimensions.bearOffCubeCorner ?? null}
          whiteBorneOff={displayCommittedCount({ point: BEAR_OFF, player: 'white', count: state.borneOff.white }, moveAnimation)}
          blackBorneOff={displayCommittedCount({ point: BEAR_OFF, player: 'black', count: state.borneOff.black }, moveAnimation)}
          isLegalTarget={bearOffLegal && interactionEnabled}
          currentPlayer={state.currentPlayer}
          onPress={() => dispatchFatFingerPress(BEAR_OFF)}
          width={bearOffWidth}
          boardHeight={boardHeight}
          middleHeight={middleHeight}
          checkerSize={checkerSize}
        />

        {boardPresentation && state.match && (
          <View pointerEvents="none" testID="board-cube-slot" style={{ position: 'absolute', left: boardWidth - bearOffWidth / 2 - 15, top: cubeCenterY(dimensions, state.match.pendingOffer ? opponent(state.match.pendingOffer) : state.match.cube.owner === 'center' ? null : state.match.cube.owner) - 14, zIndex: 45, transform: [{ scale: cubeScale }] }}>
            <MatchCube cube={state.match.cube} crawford={state.match.crawford} pendingOffer={state.match.pendingOffer} pendingBeaver={state.match.pendingBeaver} mode={state.mode} />
          </View>
        )}

        {showDirection && (
          <DirectionOverlay
            width={boardWidth}
            height={boardHeight}
            player={state.currentPlayer}
          />
        )}

        {moveAnimation && (
          <MoveAnimationOverlay animation={moveAnimation} dimensions={dimensions} />
        )}

        {dragFrom !== null
          ? (
              <DragCheckerOverlay
                player={state.currentPlayer}
                checkerSize={checkerSize}
                overlay={dragOverlay}
              />
            )
          : null}
      </View>

      {showPointNumbers && (
        <PointNumberRail side="bottom" dimensions={dimensions} perspective={numberPerspective} highlighted={movableSources} barLit={barHinted && state.currentPlayer === 'white'} />
      )}
    </View>
  );
}
