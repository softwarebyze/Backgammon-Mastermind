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
  const [selectedCorner, selectCorner] = useState<number | null>(null);
  const geometry = state.calibration;
  const detect = () => {
    selectCorner(null);
    void state.recognize();
  };
  const load = (source: 'library' | 'camera' | 'demo') => {
    selectCorner(null);
    void state.load(source);
  };
  return (
    <View style={photoStyles.panel} testID="photo-workspace">
      <Text style={styles.caption}>{translate('positions.photo.intro')}</Text>
      <View style={photoStyles.row}>
        <PositionAction symbol="image" label={translate('positions.photo.library')} disabled={state.busy} onPress={() => load('library')} testID="photo-library" />
        <PositionAction symbol="camera" label={translate('positions.photo.camera')} disabled={state.busy} onPress={() => load('camera')} testID="photo-camera" />
        <PositionAction label={translate('positions.photo.demo')} disabled={state.busy} onPress={() => load('demo')} testID="photo-demo" />
      </View>
      {state.photo && geometry && (
        <>
          {!state.observation && <Text style={styles.caption}>{translate('positions.photo.mark_corners')}</Text>}
          <PhotoPreview
            uri={state.photo.uri}
            image={state.photo.image}
            corners={geometry.corners}
            barRatio={geometry.barRatio}
            observation={state.observation}
            busy={state.busy}
            selectedCorner={selectedCorner}
            onCorner={(point) => {
              state.moveCorner(point, selectedCorner);
              selectCorner(null);
            }}
          />
          {!state.observation && (
            <>
              <View style={photoStyles.row}>
                {CORNER_KEYS.map((key, index) => (
                  <PositionAction key={key} compact label={translate(`positions.photo.${key}`)} selected={selectedCorner === index} disabled={state.busy} onPress={() => selectCorner(selectedCorner === index ? null : index)} testID={`photo-corner-${index + 1}`} />
                ))}
              </View>
              <View style={photoStyles.row}>
                <Text style={styles.caption}>{translate('positions.photo.bar_width', { percent: Math.round(geometry.barRatio * 100) })}</Text>
                <PositionAction compact iconOnly symbol="minus" label={translate('positions.photo.narrow_bar')} testID="photo-narrow-bar" disabled={state.busy || geometry.barRatio <= 0} onPress={() => state.setBarRatio(Math.max(0, Math.round(geometry.barRatio * 100) - 1) / 100)} />
                <PositionAction compact iconOnly symbol="plus" label={translate('positions.photo.widen_bar')} testID="photo-widen-bar" disabled={state.busy || geometry.barRatio >= 0.2} onPress={() => state.setBarRatio(Math.min(20, Math.round(geometry.barRatio * 100) + 1) / 100)} />
              </View>
              <PositionAction primary label={translate('positions.photo.detect')} disabled={state.busy} onPress={detect} testID="photo-detect" />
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
