import type { SavedReview } from './photo-history';
import type { Position } from '@/lib/positions/position';
import { preparePositionAnalysis } from 'expo-bgsage';
import { useCallback, useEffect, useState } from 'react';
import { ActivityIndicator, Modal, Platform, ScrollView, useWindowDimensions, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Text } from '@/components/ui/text';
import { GAME_PALETTE } from '@/features/game/game-palette';
import { refineDrawnBox } from '@/lib/board-vision/locate-board';
import { translate } from '@/lib/i18n';
import { savePhoto } from './photo-history';
import { PhotoHistoryList } from './photo-history-list';
import { PhotoPreview } from './photo-preview';
import { PhotoReview } from './photo-review';
import { photoStyles } from './photo-styles';
import { usePhotoImport } from './photo-use-import';
import { PositionAction } from './position-controls';
import { styles } from './position-styles';

export function PhotoImport({ onImport }: { onImport: (position: Position) => void }) {
  useEffect(() => {
    if (Platform.OS === 'web')
      void preparePositionAnalysis().catch(() => { /* Hint can retry. Reading a photo needs no engine. */ });
  }, []);
  const [session, setSession] = useState(0);
  const [loaded, setLoaded] = useState(false);
  const close = () => setSession(n => n + 1);
  return (
    <View>
      <PhotoImportWorkspace
        key={session}
        onImport={(position) => {
          onImport(position);
          setLoaded(true);
          close();
        }}
        onClose={close}
      />
      {loaded && <Text style={styles.caption} accessibilityLiveRegion="polite" testID="photo-imported">{translate('positions.photo.imported')}</Text>}
    </View>
  );
}

function PhotoSources({ busy, load }: Pick<ReturnType<typeof usePhotoImport>, 'busy' | 'load'>) {
  return (
    <View style={photoStyles.row}>
      <View style={photoStyles.importButton}>
        <PositionAction
          compact
          symbol="image"
          label={translate(Platform.OS === 'web' ? 'positions.photo.title' : 'positions.photo.library')}
          disabled={busy}
          onPress={() => void load('library')}
          testID="photo-library"
        />
      </View>
      {/* Mobile browsers already offer the camera in their image picker. */}
      {Platform.OS !== 'web' && (
        <PositionAction iconOnly symbol="camera" label={translate('positions.photo.camera')} disabled={busy} onPress={() => void load('camera')} testID="photo-camera" />
      )}
      <PositionAction compact label={translate('positions.photo.demo')} disabled={busy} onPress={() => void load('demo')} testID="photo-demo" />
    </View>
  );
}

function usePhotoHistory({ saved, photo, calibration, observation, needsBox, editing, busy }: ReturnType<typeof usePhotoImport>) {
  const [failed, setFailed] = useState(false);
  const [created] = useState(Date.now);
  const id = saved?.id ?? photo?.capturedAt ?? created;
  const remember = useCallback((review?: SavedReview) => {
    if (!calibration || !photo || busy || (observation && editing))
      return;
    try {
      if (!photo.jpeg)
        throw new Error('Missing photo copy');
      savePhoto({ id, width: photo.image.width, height: photo.image.height, jpeg: photo.jpeg, crop: calibration, needsBox, observation, review });
      setFailed(false);
    }
    catch { setFailed(true); }
  }, [id, photo, calibration, needsBox, observation, busy, editing]);
  useEffect(() => {
    if (photo && calibration && !observation && !busy) {
      const timer = setTimeout(remember, 150);
      return () => clearTimeout(timer);
    }
  }, [photo, calibration, observation, busy, remember]);
  return { failed, remember };
}

function PhotoImportWorkspace({ onImport, onClose }: { onImport: (position: Position) => void; onClose: () => void }) {
  const state = usePhotoImport();
  const { failed, remember } = usePhotoHistory(state);
  const { width, height } = useWindowDimensions();
  const wide = width >= 740 && height < 660;
  const [drawMode, setDrawing] = useState<boolean>();
  const [barOpen, setBarOpen] = useState(false);
  const { calibration, photo, observation, busy, editing } = state;
  const progress = busy && (
    <View accessibilityLiveRegion="polite" style={photoStyles.tools}>
      <ActivityIndicator color={GAME_PALETTE.accent} />
      <Text style={styles.caption}>{translate('positions.photo.processing')}</Text>
    </View>
  );
  const error = !!state.error && <Text accessibilityRole="alert" style={styles.error} testID="photo-error">{state.error}</Text>;
  if (!photo || !calibration) {
    return (
      <View style={photoStyles.panel} testID="photo-workspace">
        <PhotoSources busy={busy} load={state.load} />
        <PhotoHistoryList busy={busy} reopen={state.load} />
        {progress}
        {error}
      </View>
    );
  }
  const drawing = drawMode ?? state.needsBox;
  const back = editing && observation ? state.cancelAdjustment : onClose;
  const percent = Math.round(calibration.barRatio * 100);
  const changeBar = (value: number) => state.adjust({ corners: calibration.corners, barRatio: value / 100 });
  return (
    <Modal visible onRequestClose={busy ? undefined : back} supportedOrientations={['portrait', 'landscape']}>
      <SafeAreaView style={photoStyles.screen}>
        <View style={[photoStyles.body, !editing && { maxWidth: wide ? 920 : 448 }]}>
          <View style={photoStyles.header}>
            <Text style={photoStyles.heading}>{translate(editing ? 'positions.photo.recalibrate' : 'positions.photo.review_title')}</Text>
            <PositionAction iconOnly symbol="x" label={translate(editing && observation ? 'positions.photo.cancel_crop' : 'positions.photo.cancel')} disabled={busy} onPress={back} testID="photo-cancel" />
          </View>
          {failed && <Text style={styles.error}>{translate('positions.photo.history_error')}</Text>}
          {editing && (
            <ScrollView contentContainerStyle={photoStyles.grow}>
              <Text style={styles.caption}>{translate(drawing ? 'positions.photo.draw_hint' : 'positions.photo.mark_corners')}</Text>
              <PhotoPreview
                photo={photo}
                crop={calibration}
                busy={busy}
                drawing={drawing}
                onChange={corners => state.adjust({ barRatio: calibration.barRatio, corners })}
                onFinish={() => {
                  if (drawing) {
                    const fit = refineDrawnBox(photo.image, calibration.corners);
                    if (fit) {
                      state.adjust(fit);
                      if (!observation)
                        void state.recognize(fit);
                    }
                  }
                  setDrawing(false);
                }}
              />
              <View style={photoStyles.tools}>
                <PositionAction compact symbol="crop" label={translate('positions.photo.draw')} selected={drawing} disabled={busy} onPress={() => setDrawing(!drawing)} testID="photo-draw" />
                <PositionAction compact symbol="sliders" label={translate('positions.photo.bar_width', { percent })} selected={barOpen} disabled={busy} onPress={() => setBarOpen(!barOpen)} testID="photo-bar" />
                <PositionAction
                  iconOnly
                  symbol="rotate-ccw"
                  label={translate('timer.reset')}
                  disabled={busy}
                  testID="photo-reset"
                  onPress={() => {
                    if (state.initial)
                      state.adjust(state.initial);
                    setDrawing(false);
                  }}
                />
              </View>
              {barOpen && (
                <View style={photoStyles.tools}>
                  <PositionAction iconOnly symbol="minus" label={translate('positions.photo.narrow_bar')} testID="photo-narrow-bar" disabled={busy || percent <= 0} onPress={() => changeBar(percent - 1)} />
                  <Text style={photoStyles.label}>{translate('positions.photo.bar_width', { percent })}</Text>
                  <PositionAction iconOnly symbol="plus" label={translate('positions.photo.widen_bar')} testID="photo-widen-bar" disabled={busy || percent >= 20} onPress={() => changeBar(percent + 1)} />
                </View>
              )}
              {error}
              {progress}
              <PositionAction primary label={translate('positions.photo.detect')} disabled={busy} onPress={() => void state.recognize()} testID="photo-detect" />
            </ScrollView>
          )}
          {observation && (
            <View style={{ flex: 1, display: editing ? 'none' : 'flex' }}>
              <PhotoReview
                key={state.revision}
                wide={wide}
                saved={state.revision === 0 ? state.saved?.review : undefined}
                remember={remember}
                source={{ photo, crop: calibration }}
                observation={observation}
                onImport={onImport}
                onRecalibrate={() => {
                  setDrawing(false);
                  setBarOpen(false);
                  state.recalibrate();
                }}
              />
            </View>
          )}
        </View>
      </SafeAreaView>
    </Modal>
  );
}
