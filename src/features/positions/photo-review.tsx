import type { PositionPhoto } from './use-position-photo';
import { useState } from 'react';
import { View } from 'react-native';
import { Text } from '@/components/ui/text';
import { translate } from '@/lib/i18n';
import { PhotoCountEditor } from './photo-count-editor';
import { photoTotals } from './photo-draft';
import { photoStyles } from './photo-styles';
import { PositionAction } from './position-controls';
import { styles } from './position-styles';

export function PhotoReview({ session, onCrop, point, setPoint }: { session: PositionPhoto; onCrop: () => void; point: number; setPoint: (point: number) => void }) {
  const [more, setMore] = useState(false);
  const { review, pending, transform, correct, close } = session;
  if (!review)
    return null;
  const { draft } = review;
  const totals = photoTotals(draft);
  return (
    <View style={photoStyles.panel} testID="photo-review">
      {!!draft.conflicts?.length && <Text accessibilityRole="alert" style={styles.error} testID="photo-conflicts">{translate('positions.photo.conflicts', { points: draft.conflicts.join(', ') })}</Text>}
      {(['white', 'black'] as const).map(side => totals[side] > 15 && (
        <Text key={side} testID={`photo-extra-${side}`} accessibilityRole="alert" style={styles.error}>
          {translate('positions.photo.total_error', { side: translate(`positions.photo.${side}`), extra: totals[side] - 15 })}
        </Text>
      ))}
      <Text style={[styles.caption, photoStyles.label, { textAlign: 'center' }]} testID="photo-totals">{translate('positions.photo.totals', totals)}</Text>
      {!pending && (totals.white < 15 || totals.black < 15) && <Text style={styles.caption} testID="photo-missing">{translate('positions.photo.missing')}</Text>}
      {pending && <PhotoCountEditor draft={draft} onChange={correct} point={point} setPoint={setPoint} />}
      <View style={photoStyles.row}>
        <PositionAction compact symbol="crop" label={translate('positions.photo.recalibrate')} onPress={onCrop} testID="photo-recalibrate" />
        {!pending && <PositionAction compact iconOnly symbol="more-horizontal" label={translate('positions.photo.orientation')} selected={more} onPress={() => setMore(!more)} testID="photo-more" />}
        <View style={styles.toolbarSpacer} />
        <PositionAction compact label={translate(pending ? 'positions.photo.cancel' : 'positions.done')} onPress={close} testID="photo-done" />
      </View>
      {more && !pending && (
        <View style={photoStyles.row}>
          <PositionAction compact symbol="repeat" label={translate('positions.photo.mirror')} onPress={() => transform('mirror')} testID="photo-mirror" />
          <PositionAction compact symbol="rotate-cw" label={translate('positions.photo.rotate')} onPress={() => transform('rotate')} testID="photo-rotate" />
          <PositionAction compact symbol="refresh-cw" label={translate('positions.photo.swap')} onPress={() => transform('colors')} testID="photo-swap" />
        </View>
      )}
    </View>
  );
}
