import type { Player } from '@/lib/game/types';
import type { Position, PositionLocation } from '@/lib/positions/position';
import { router, useLocalSearchParams, useNavigation } from 'expo-router';
import { useLayoutEffect, useRef, useState } from 'react';
import { Keyboard, ScrollView, Text, useWindowDimensions, View } from 'react-native';
import { FocusAwareStatusBar } from '@/components/ui';
import { cubeCornerClearance } from '@/features/game/bear-off-layout';
import { fitBoardToViewport } from '@/features/game/hooks/use-board-dimensions';
import { requestReplaceActiveGame } from '@/features/game/request-new-game';
import { useGame } from '@/features/game/use-game';
import { translate } from '@/lib/i18n';
import { newPosition, positionGame, validatePosition } from '@/lib/positions/position';
import { loadSavedPositions } from '@/lib/positions/saved-positions';
import { contentEdgePadding, useLayoutMetrics } from '@/lib/ui/layout-metrics';
import { WEB_SETTINGS_TOP_PADDING } from '@/lib/ui/web-layout';
import { alignPhotoBoard } from './photo-alignment';
import { PhotoBlend, PhotoLayer } from './photo-blend';
import { PhotoHint } from './photo-hint';
import { PhotoImport } from './photo-import';
import { PhotoReconstructed } from './photo-reconstructed';
import { PositionBoardEditor, PositionEditorToolbar } from './position-board-editor';
import { PositionAction } from './position-controls';
import { positionError } from './position-errors';
import { PositionExchange } from './position-exchange';
import { PositionHistoryActions } from './position-history-actions';
import { positionLayout, SIDE_GAP } from './position-layout';
import { PositionPlayerStrip } from './position-players';
import { PositionSaved } from './position-saved';
import { PositionScoreboard } from './position-scoreboard';
import { styles } from './position-styles';
import { usePositionHistory } from './use-position-history';
import { usePositionPhoto } from './use-position-photo';

/** Toolbar, strip, tool row and gaps around the board on a phone. */
function initialPosition(data: string | string[] | undefined): { position: Position; error: string } {
  if (data === undefined)
    return { position: newPosition(), error: '' };
  try {
    if (typeof data !== 'string' || data.length > 10000)
      throw new Error('Invalid position link');
    return { position: validatePosition(JSON.parse(data)), error: '' };
  }
  catch (err) { return { position: newPosition(), error: positionError(err) }; }
}

function validationError(position: Position): string {
  try {
    validatePosition(position);
    return '';
  }
  catch (err) { return positionError(err); }
}

export function PositionScreen() {
  const { data } = useLocalSearchParams<{ data?: string }>();
  // Key the workspace by URL so a second shared link is never ignored on native.
  return <PositionWorkspace key={data ?? 'editor'} data={data} />;
}

/* eslint-disable max-lines-per-function -- one workspace composes the board and tools */
function PositionWorkspace({ data }: { data?: string }) {
  const navigation = useNavigation();
  const { state, startFromPosition } = useGame();
  const [initial] = useState(() => initialPosition(data));
  const history = usePositionHistory(() => initial.position);
  const { position } = history;
  const [error, setError] = useState(initial.error);
  const [location, setLocation] = useState<PositionLocation | null>(null);
  const [color, setColor] = useState<Player>('white');
  const [saved, setSaved] = useState(loadSavedPositions);
  const [tool, setTool] = useState<'saved' | 'exchange' | null>(null);
  const scroll = useRef<ScrollView>(null);
  const [point, setPoint] = useState(1);
  const session = usePositionPhoto(history, (first) => {
    setLocation(null);
    setTool(null);
    setError('');
    setPoint(first);
    scroll.current?.scrollTo({ y: 0, animated: false });
  });
  // Same default as Home: most people practise a position against the computer.
  const [mode, setMode] = useState<'vs-human' | 'vs-computer'>('vs-computer');
  const viewport = useWindowDimensions();
  // Size from the space the screen really gets: on web a portrait iPad caps the app column below the window width.
  const [frameWidth, setFrameWidth] = useState<number | null>(null);
  const width = Math.min(viewport.width, frameWidth ?? viewport.width);
  const { height } = viewport;
  const { insets } = useLayoutMetrics();
  const layout = positionLayout(width, height, insets.left + insets.right);
  const base = fitBoardToViewport(layout.boardWidth, layout.boardHeight, { extraHeight: 36, checkerCap: 64 });
  const fitted = alignPhotoBoard(base, session.scan.applied, session.scan.observation);
  // The cube sits in the tray as in a match game: on the hinge or in its owner's corner.
  const dims = { ...fitted, bearOffCubeClearance: cubeCornerClearance(fitted.pointHeight), bearOffCubeCorner: position.context.cubeOwner };

  useLayoutEffect(() => {
    navigation.setOptions({
      headerRight: () => <PositionHistoryActions canUndo={history.canUndo} canRedo={history.canRedo} onUndo={history.undo} onRedo={history.redo} />,
    });
  }, [navigation, history.canUndo, history.canRedo, history.undo, history.redo]);

  const change = (p: Position) => {
    session.change(p);
    setError('');
  };
  const replace = (p: Position) => {
    session.close();
    history.change(p);
    setError('');
    setLocation(null);
  };
  const selectLocation = (next: PositionLocation | null) => setLocation(next);
  const openTool = (next: 'saved' | 'exchange') => {
    Keyboard.dismiss();
    setTool(tool === next ? null : next);
  };

  if (initial.error && data) {
    return (
      <ScrollView style={styles.root} contentContainerStyle={styles.content}>
        <Text accessibilityRole="alert" testID="position-error" style={styles.error}>{initial.error}</Text>
        <PositionAction label={translate('positions.setup')} onPress={() => router.replace('/position')} />
      </ScrollView>
    );
  }
  // Invalid edits (e.g. a half-entered roll) stay visible, with actions disabled.
  const invalid = validationError(position);
  const finished = position.borneOff.white === 15 || position.borneOff.black === 15;
  const play = () => {
    try {
      const next = positionGame(position, mode);
      requestReplaceActiveGame({ source: 'position', liveState: state, onReplace: () => {
        startFromPosition(next);
        router.replace('/game');
      } });
    }
    catch (err) { setError(positionError(err)); }
  };
  const setupActions = (
    <>
      <PositionAction label={translate('positions.standard')} testID="position-standard" compact onPress={() => replace(newPosition())} />
      <PositionAction label={translate('positions.empty')} testID="position-empty" compact iconOnly={layout.side || dims.boardOuterWidth < 420} symbol="trash-2" onPress={() => replace(newPosition(true))} />
    </>
  );
  const layer = session.review ? <PhotoLayer dimensions={dims} session={session} /> : null;
  const blend = session.review && <PhotoBlend opacity={session.opacity} />;
  const editor = session.pending
    ? (
        <PhotoReconstructed draft={session.pending.draft} dimensions={dims} layer={layer} point={point} onPoint={setPoint} onBar={() => scroll.current?.scrollToEnd()} />
      )
    : (
        <PositionBoardEditor
          layer={layer}
          position={position}
          dimensions={dims}
          location={location}
          color={color}
          onColor={setColor}
          onLocation={selectLocation}
          onChange={change}
          onStrokeStart={history.strokeStart}
          onStrokeEnd={history.strokeEnd}
          actions={setupActions}
          showToolbar={!layout.side}
          showStrips={!layout.side}
        />
      );
  const photo = <PhotoImport key={session.scan.photo?.capturedAt ?? session.scan.saved?.id ?? 0} session={session} point={point} setPoint={setPoint} />;
  const target = <PositionScoreboard position={position} onChange={change} />;
  const panel = session.pending
    ? photo
    : (
        <>
          {!layout.side && target}
          {photo}
          {!!invalid && <Text accessibilityRole="alert" testID="position-invalid" style={styles.error}>{invalid}</Text>}
          {!!error && <Text accessibilityRole="alert" testID="position-error" style={styles.error}>{error}</Text>}
          <View style={styles.segmented} accessibilityRole="radiogroup">
            <PositionAction segment label={translate('positions.computer')} symbol="cpu" testID="position-mode-computer" selected={mode === 'vs-computer'} onPress={() => setMode('vs-computer')} />
            <PositionAction segment label={translate('positions.pass_play')} symbol="users" testID="position-mode-human" selected={mode === 'vs-human'} onPress={() => setMode('vs-human')} />
          </View>
          <View style={styles.workspaceActions}>
            <PositionAction compact symbol="share-2" label={translate('positions.exchange_short')} iconOnly={width < 360} testID="position-exchange-toggle" selected={tool === 'exchange'} onPress={() => openTool('exchange')} />
            <PositionAction compact symbol="bookmark" label={translate('positions.saved_short')} testID="position-saved-toggle" selected={tool === 'saved'} onPress={() => openTool('saved')} />
            <View style={styles.toolbarSpacer} />
            <PositionAction compact label={translate('positions.play_short')} symbol="play" testID="position-play" primary inline disabled={!!invalid || finished} onPress={play} />
          </View>
          {session.review && !invalid && !finished && <PhotoHint key={JSON.stringify(position)} position={position} onAnswerLayout={() => scroll.current?.scrollToEnd()} />}
          <PositionExchange open={tool === 'exchange'} position={position} onImport={replace} />
          {tool === 'saved' && (
            <PositionSaved
              position={position}
              valid={!invalid}
              saved={saved}
              onSaved={setSaved}
              onOpen={entry => replace(entry.position)}
            />
          )}
        </>
      );
  return (
    <>
      <FocusAwareStatusBar />
      <ScrollView
        ref={scroll}
        testID="position-screen"
        style={styles.root}
        onLayout={e => setFrameWidth(e.nativeEvent.layout.width)}
        keyboardShouldPersistTaps="handled"
        keyboardDismissMode="on-drag"
        automaticallyAdjustKeyboardInsets
        contentInsetAdjustmentBehavior="automatic"
        contentContainerStyle={[styles.content, { maxWidth: dims.boardOuterWidth + 32 + insets.left + insets.right + (layout.side ? layout.panelWidth + SIDE_GAP : 0), paddingTop: WEB_SETTINGS_TOP_PADDING }, contentEdgePadding(insets, { left: 16, right: 16, bottom: 32 })]}
      >
        {!!data && <Text style={styles.caption}>{translate('positions.shared_intro')}</Text>}
        {layout.side
          ? (
              <View style={styles.sideLayout}>
                {editor}
                <View style={[styles.sidePanel, { width: layout.panelWidth }]}>
                  {blend}
                  {!session.pending && (
                    <>
                      <PositionPlayerStrip position={position} player="black" onChange={change} />
                      <PositionPlayerStrip position={position} player="white" onChange={change} />
                      {target}
                      <PositionEditorToolbar color={color} onColor={setColor} onLocation={selectLocation} actions={setupActions} />
                    </>
                  )}
                  {panel}
                </View>
              </View>
            )
          : (
              <>
                {editor}
                {blend}
                {panel}
              </>
            )}
      </ScrollView>
    </>
  );
}
