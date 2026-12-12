import type { PhotoDraft, PhotoTransform } from './photo-draft';
import type { BoardPhoto } from '@/lib/board-vision/load-photo';
import type { BoardCalibration, BoardObservation } from '@/lib/board-vision/types';
import type { Player } from '@/lib/game/types';
import type { Position } from '@/lib/positions/position';
import Feather from '@expo/vector-icons/Feather';
import { useState } from 'react';
import { Pressable, View } from 'react-native';
import { Text } from '@/components/ui/text';
import { GAME_PALETTE } from '@/features/game/game-palette';
import { translate } from '@/lib/i18n';
import { PhotoCountEditor } from './photo-count-editor';
import { photoDraftPosition, photoTotals, transformPhotoDraft } from './photo-draft';
import { PhotoPreview } from './photo-preview';
import { PhotoReconstructed } from './photo-reconstructed';
import { photoStyles } from './photo-styles';
import { PositionAction } from './position-controls';
import { styles } from './position-styles';

export function PhotoReview({ source, observation, onImport, onRecalibrate }: { source: { photo: BoardPhoto; crop: BoardCalibration }; observation: BoardObservation; onImport: (position: Position) => void; onRecalibrate: () => void }) {
  const [compare, setCompare] = useState(false);
  const [draft, setDraft] = useState<PhotoDraft>(observation);
  const [reviewed, setReviewed] = useState(false);
  const [player, setPlayer] = useState<Player | null>(null);
  const [corrections, setCorrections] = useState(false);
  const [point, setPoint] = useState(observation.conflicts?.[0] ?? 1);
  const totals = photoTotals(draft);
  const unresolved = draft.conflicts?.length ?? 0;
  const valid = !unresolved && totals.white <= 15 && totals.black <= 15 && totals.white + totals.black > 0;
  const change = (next: PhotoDraft) => {
    setDraft(next);
    setReviewed(false);
  };
  const transform = (kind: PhotoTransform) => change(transformPhotoDraft(draft, kind));
  return (
    <View style={photoStyles.review} testID="photo-review">
      <View style={styles.segmented}>
        <PositionAction segment symbol="grid" label={translate('positions.photo.board')} selected={!compare} onPress={() => setCompare(false)} testID="photo-board" />
        <PositionAction segment symbol="image" label={translate('positions.photo.original')} selected={compare} onPress={() => setCompare(true)} testID="photo-original" />
      </View>
      {compare
        ? <View style={photoStyles.comparison}><PhotoPreview {...source} /></View>
        : (
            <PhotoReconstructed
              draft={draft}
              point={corrections ? point : null}
              onPoint={(selected) => {
                setPoint(selected);
                setCorrections(true);
              }}
            />
          )}
      {corrections && !compare && <PhotoCountEditor draft={draft} onChange={change} point={point} setPoint={setPoint} />}
      {!!unresolved && <Text accessibilityRole="alert" style={styles.error} testID="photo-conflicts">{translate('positions.photo.conflicts', { points: draft.conflicts!.join(', ') })}</Text>}
      <Text style={photoStyles.label} testID="photo-totals">{translate('positions.photo.totals', { white: totals.white, black: totals.black })}</Text>
      {valid && (totals.white < 15 || totals.black < 15) && (
        <Text style={[photoStyles.label, photoStyles.selected, { lineHeight: 21 }]} testID="photo-missing">{translate('positions.photo.missing')}</Text>
      )}
      <View style={photoStyles.row}>
        <PositionAction
          compact
          symbol="edit-3"
          label={translate('positions.photo.correct')}
          selected={corrections}
          onPress={() => {
            setCompare(false);
            setCorrections(!corrections || compare);
          }}
          testID="photo-correct"
        />
        <PositionAction compact symbol="crop" label={translate('positions.photo.recalibrate')} onPress={onRecalibrate} testID="photo-recalibrate" />
      </View>
      {corrections && !compare && (
        <>
          <Text style={styles.caption}>{translate('positions.photo.orientation')}</Text>
          <View style={photoStyles.row}>
            <PositionAction compact symbol="repeat" label={translate('positions.photo.mirror')} onPress={() => transform('mirror')} testID="photo-mirror" />
            <PositionAction compact symbol="rotate-cw" label={translate('positions.photo.rotate')} onPress={() => transform('rotate')} testID="photo-rotate" />
            <PositionAction compact symbol="refresh-cw" label={translate('positions.photo.swap')} onPress={() => transform('colors')} testID="photo-swap" />
          </View>
        </>
      )}
      {!valid && <Text accessibilityRole="alert" style={styles.error}>{translate('positions.photo.total_error')}</Text>}
      <View style={photoStyles.row}>
        <Text style={photoStyles.label}>{translate('positions.photo.on_roll')}</Text>
        {(['white', 'black'] as const).map(side => (
          <PositionAction
            key={side}
            label={translate(`positions.photo.${side}`)}
            selected={player === side}
            onPress={() => {
              setPlayer(side);
              setReviewed(false);
            }}
            testID={`photo-turn-${side}`}
          />
        ))}
      </View>
      {valid && (
        <Pressable accessibilityRole="checkbox" accessibilityState={{ checked: reviewed }} accessibilityLabel={translate('positions.photo.confirm', { white: 15 - totals.white, black: 15 - totals.black })} onPress={() => setReviewed(!reviewed)} style={photoStyles.check} testID="photo-confirm">
          <View style={[photoStyles.checkbox, reviewed && photoStyles.checked]}>
            {reviewed && <Feather name="check" size={18} color={GAME_PALETTE.controlInk} />}
          </View>
          <Text style={photoStyles.checkText}>{translate('positions.photo.confirm', { white: 15 - totals.white, black: 15 - totals.black })}</Text>
        </Pressable>
      )}
      <PositionAction
        primary
        label={translate('positions.photo.use_position')}
        symbol="check"
        disabled={!valid || !reviewed || !player}
        testID="photo-use-position"
        onPress={() => {
          if (valid && reviewed && player)
            onImport(photoDraftPosition(draft, player, reviewed));
        }}
      />
    </View>
  );
}
