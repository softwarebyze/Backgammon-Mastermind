import type { Position } from '@/lib/positions/position';
import { useState } from 'react';
import { ActivityIndicator, View } from 'react-native';
import { Text } from '@/components/ui/text';
import { GAME_PALETTE } from '@/features/game/game-palette';
import { translate } from '@/lib/i18n';
import { PhotoPreview } from './photo-preview';
import { PhotoReview } from './photo-review';
import { photoStyles } from './photo-styles';
import { usePhotoImport } from './photo-use-import';
import { PositionAction } from './position-controls';
import { styles } from './position-styles';

const CORNER_KEYS = ['top_left', 'top_right', 'bottom_right', 'bottom_left'] as const;

export function PhotoImport({ onImport }: { onImport: (position: Position) => void }) {
  const [open, setOpen] = useState(false);
  const [loaded, setLoaded] = useState(false);
  return (
    <View>
      <PositionAction
        symbol="camera"
        label={translate('positions.photo.title')}
        selected={open}
        testID="position-photo-toggle"
        onPress={() => {
          setOpen(!open);
          setLoaded(false);
        }}
      />
      {open && (
        <PhotoImportWorkspace
          onImport={(position) => {
            onImport(position);
            setOpen(false);
            setLoaded(true);
          }}
          onClose={() => setOpen(false)}
        />
      )}
      {loaded && <Text style={styles.caption} accessibilityLiveRegion="polite" testID="photo-imported">{translate('positions.photo.imported')}</Text>}
    </View>
  );
}

function PhotoImportWorkspace({ onImport, onClose }: { onImport: (position: Position) => void; onClose: () => void }) {
  const state = usePhotoImport();
  return (
    <View style={photoStyles.panel} testID="photo-workspace">
      <Text style={styles.caption}>{translate('positions.photo.intro')}</Text>
      <View style={photoStyles.row}>
        <PositionAction symbol="image" label={translate('positions.photo.library')} disabled={state.busy} onPress={() => { void state.load('library'); }} testID="photo-library" />
        <PositionAction symbol="camera" label={translate('positions.photo.camera')} disabled={state.busy} onPress={() => { void state.load('camera'); }} testID="photo-camera" />
        <PositionAction label={translate('positions.photo.demo')} disabled={state.busy} onPress={() => { void state.load('demo'); }} testID="photo-demo" />
      </View>
      {state.photo && (
        <>
          {!state.observation && <Text style={styles.caption}>{translate('positions.photo.mark_corners')}</Text>}
          {!state.observation && state.corners.length < 4 && <Text style={photoStyles.label} accessibilityLiveRegion="polite" testID="photo-next-corner">{translate(`positions.photo.${CORNER_KEYS[state.corners.length]!}`)}</Text>}
          <PhotoPreview uri={state.photo.uri} image={state.photo.image} corners={state.corners} barRatio={state.barRatio} observation={state.observation} onCorner={point => state.setCorners([...state.corners, point])} />
          {!state.observation && (
            <>
              <View style={photoStyles.row}>
                <PositionAction compact label={translate('positions.photo.undo_corner')} symbol="corner-up-left" disabled={state.busy || !state.corners.length} onPress={() => state.setCorners(state.corners.slice(0, -1))} testID="photo-corner-undo" />
                <Text style={styles.caption}>{translate('positions.photo.bar_width', { percent: Math.round(state.barRatio * 100) })}</Text>
                <PositionAction compact iconOnly symbol="minus" label={translate('positions.photo.narrow_bar')} testID="photo-narrow-bar" disabled={state.busy || state.barRatio <= 0} onPress={() => state.setBarRatio(Math.max(0, Math.round(state.barRatio * 100) - 1) / 100)} />
                <PositionAction compact iconOnly symbol="plus" label={translate('positions.photo.widen_bar')} testID="photo-widen-bar" disabled={state.busy || state.barRatio >= 0.2} onPress={() => state.setBarRatio(Math.min(20, Math.round(state.barRatio * 100) + 1) / 100)} />
              </View>
              <PositionAction primary label={translate('positions.photo.detect')} disabled={state.busy || state.corners.length !== 4} onPress={() => { void state.recognize(); }} testID="photo-detect" />
            </>
          )}
        </>
      )}
      {state.busy && (
        <View accessibilityLiveRegion="polite" style={photoStyles.row}>
          <ActivityIndicator color={GAME_PALETTE.accent} />
          <Text style={styles.caption}>{translate('positions.photo.processing')}</Text>
        </View>
      )}
      {!!state.error && <Text accessibilityRole="alert" style={styles.error} testID="photo-error">{state.error}</Text>}
      {state.observation && <PhotoReview observation={state.observation} onImport={onImport} onRecalibrate={state.recalibrate} />}
      <PositionAction label={translate('positions.photo.cancel')} onPress={onClose} testID="photo-cancel" />
    </View>
  );
}
