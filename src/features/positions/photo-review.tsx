import type { PhotoDraft, PhotoTransform } from './photo-draft';
import type { SavedReview } from './photo-history';
import type { Field } from './photo-options';
import type { BoardPhoto } from '@/lib/board-vision/load-photo';
import type { BoardCalibration, BoardObservation } from '@/lib/board-vision/types';
import type { Player } from '@/lib/game/types';
import type { Position } from '@/lib/positions/position';
import Feather from '@expo/vector-icons/Feather';
import { useEffect, useRef, useState } from 'react';
import { Pressable, ScrollView, useWindowDimensions, View } from 'react-native';
import { Text } from '@/components/ui/text';
import { GAME_PALETTE } from '@/features/game/game-palette';
import { photoDetails } from '@/lib/board-vision/photo-details';
import { translate } from '@/lib/i18n';
import { newPosition, validatePosition } from '@/lib/positions/position';
import { PhotoBarEditor, PhotoCountEditor } from './photo-count-editor';
import { mapPhotoPoint, photoDraftPosition, photoTotals, transformPhotoDraft } from './photo-draft';
import { PhotoHint } from './photo-hint';
import { PhotoOptions } from './photo-options';
import { PhotoPreview } from './photo-preview';
import { PhotoReconstructed } from './photo-reconstructed';
import { photoStyles } from './photo-styles';
import { PositionAction } from './position-controls';
import { styles } from './position-styles';

type ReviewProps = { saved?: SavedReview; remember?: (review: SavedReview) => void; wide?: boolean; source: { photo: BoardPhoto; crop: BoardCalibration }; observation: BoardObservation; onImport: (position: Position) => void; onRecalibrate: () => void };

function useReview({ source, observation, saved, remember }: ReviewProps) {
  const [details] = useState(() => photoDetails(source.photo.image, source.crop));
  const [options, setOptions] = useState(() => {
    if (saved)
      return saved.options;
    const position = newPosition(true);
    if (details.dice)
      position.dice = [details.dice[0].value, details.dice[1].value];
    return position;
  });
  const [swapped, setSwapped] = useState(saved?.swapped ?? false);
  const [mapping, setMapping] = useState(() => saved?.mapping ?? observation.points.map((_, i) => i));
  const [field, open] = useState<Field>(null);
  const [compare, setCompare] = useState(false);
  const [draft, setDraft] = useState<PhotoDraft>(saved?.draft ?? observation);
  const [reviewed, setReviewed] = useState(false);
  const [player, setPlayer] = useState<Player | null>(saved?.player ?? null);
  const [corrections, setCorrections] = useState(false);
  const [point, setPoint] = useState(observation.conflicts?.[0] ?? 1);
  useEffect(() => {
    remember?.({ draft, swapped, mapping, player, options });
  }, [remember, draft, swapped, mapping, player, options]);
  const totals = photoTotals(draft);
  const unresolved = draft.conflicts?.length ?? 0;
  const valid = !unresolved && totals.white <= 15 && totals.black <= 15 && totals.white + totals.black > 0;
  const change = (next: PhotoDraft) => {
    setDraft(next);
    setReviewed(false);
  };
  const transform = (kind: PhotoTransform) => {
    if (kind === 'colors')
      setSwapped(value => !value);
    setMapping(mapping.map(p => p ? mapPhotoPoint(p, kind) : 0));
    setPoint(mapPhotoPoint(point, kind));
    change(transformPhotoDraft(draft, kind));
  };
  const select = (next: number) => {
    setPoint(next);
    setCorrections(true);
    open(null);
  };
  const edit = (next: Field) => {
    open(next);
    setCorrections(false);
  };
  const missingOwner = options.context.cubeExponent > 0 && !options.context.cubeOwner;
  const partial = !!options.dice[0] !== !!options.dice[1];
  const ready = valid && !missingOwner && !partial && reviewed && player;
  const position = ready ? validatePosition({ ...photoDraftPosition(draft, ready, reviewed), dice: options.dice, context: { ...options.context, turnOwner: ready } }) : null;
  return { details, swapped, options, setOptions, mapping, field, compare, setCompare, draft, reviewed, setReviewed, player, setPlayer, corrections, setCorrections, point, setPoint, totals, unresolved, valid, change, transform, select, edit, partial, missingOwner, position, open };
}

export function PhotoReview(props: ReviewProps) {
  const { source, observation, onImport, onRecalibrate, wide = false } = props;
  const review = useReview(props);
  const scroll = useRef<ScrollView>(null);
  const { options, setOptions, field, draft, reviewed, setReviewed, player, setPlayer, corrections, setCorrections, point, setPoint, totals, unresolved, valid, change, transform, edit, partial, missingOwner, position, open } = review;
  const visual = <ReviewVisual source={source} observation={observation} wide={wide} review={review} />;
  const controls = (
    <>
      {field === 'bar' && (
        <>
          <PhotoBarEditor draft={draft} onChange={change} />
          <PositionAction compact symbol="check" label={translate('positions.done')} onPress={() => open(null)} testID="photo-bar-done" />
        </>
      )}
      {corrections && <PhotoCountEditor draft={draft} onChange={change} point={point} setPoint={setPoint} />}
      {!!unresolved && <Text accessibilityRole="alert" style={styles.error} testID="photo-conflicts">{translate('positions.photo.conflicts', { points: draft.conflicts!.join(', ') })}</Text>}
      {(['white', 'black'] as const).map(side => totals[side] > 15 && (
        <Text key={side} testID={`photo-extra-${side}`} accessibilityRole="alert" style={[photoStyles.label, styles.error]}>
          {translate('positions.photo.total_error', { side: translate(`positions.photo.${side}`), extra: totals[side] - 15 })}
        </Text>
      ))}
      {!totals.white && !totals.black && <Text style={styles.error}>{translate('positions.photo.no_checkers')}</Text>}
      {totals.white <= 15 && totals.black <= 15 && <Text style={photoStyles.label} testID="photo-totals">{translate('positions.photo.totals', { white: totals.white, black: totals.black })}</Text>}
      {valid && (totals.white < 15 || totals.black < 15) && (
        <Text style={[photoStyles.label, photoStyles.selected, { lineHeight: 21 }]} testID="photo-missing">{translate('positions.photo.missing')}</Text>
      )}
      <View style={photoStyles.row}>
        <PositionAction
          compact
          symbol="edit-3"
          label={translate(corrections ? 'positions.done' : 'positions.photo.correct')}
          selected={corrections}
          onPress={() => {
            open(null);
            setCorrections(!corrections);
          }}
          testID="photo-correct"
        />
        <PositionAction compact symbol="crop" label={translate('positions.photo.recalibrate')} onPress={onRecalibrate} testID="photo-recalibrate" />
      </View>
      {corrections && (
        <>
          <Text style={styles.caption}>{translate('positions.photo.orientation')}</Text>
          <View style={photoStyles.row}>
            <PositionAction compact symbol="repeat" label={translate('positions.photo.mirror')} onPress={() => transform('mirror')} testID="photo-mirror" />
            <PositionAction compact symbol="rotate-cw" label={translate('positions.photo.rotate')} onPress={() => transform('rotate')} testID="photo-rotate" />
            <PositionAction compact symbol="refresh-cw" label={translate('positions.photo.swap')} onPress={() => transform('colors')} testID="photo-swap" />
          </View>
        </>
      )}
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
      <PhotoOptions
        position={options}
        field={field}
        open={edit}
        onChange={(next) => {
          setOptions(next);
          setReviewed(false);
        }}
      />
      {partial && <Text style={styles.caption}>{translate('positions.error_dice')}</Text>}
      {missingOwner && <Text style={styles.error}>{translate('positions.cube_owner')}</Text>}
      {valid && !partial && !missingOwner && (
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
        disabled={!position}
        testID="photo-use-position"
        onPress={() => {
          if (position)
            onImport(position);
        }}
      />
      {position && totals.white > 0 && totals.black > 0 && <PhotoHint position={position} onAnswerLayout={() => scroll.current?.scrollToEnd()} />}
    </>
  );
  return <ReviewLayout scroll={scroll} wide={wide} controls={controls} visual={visual} />;
}

function ReviewVisual({ source, observation, wide, review }: Pick<ReviewProps, 'source' | 'observation' | 'wide'> & { review: ReturnType<typeof useReview> }) {
  const { details, swapped, options, mapping, compare, setCompare, draft, corrections, point, select, edit } = review;
  const { width } = useWindowDimensions();
  return (
    <View style={{ gap: 8, ...(wide ? { flex: 1 } : {}) }}>
      <View style={styles.segmented}>
        <PositionAction segment symbol="grid" label={translate('positions.photo.board')} selected={!compare} onPress={() => setCompare(false)} testID="photo-board" />
        <PositionAction segment symbol="image" label={translate('positions.photo.original')} selected={compare} onPress={() => setCompare(true)} testID="photo-original" />
      </View>
      {compare
        ? <View style={[photoStyles.comparison, { ...(wide ? { flex: 1, maxHeight: 660 } : { height: Math.min(500, Math.max(286, width * 0.88)) }), overflow: 'hidden' }]}><PhotoPreview {...source} markers={{ swapped, selectBar: () => edit('bar'), observation, draft, mapping, details, dice: options.dice, point: corrections ? point : null, select, edit }} /></View>
        : (
            <PhotoReconstructed
              fitHeight={wide}
              draft={draft}
              point={corrections ? point : null}
              onPoint={select}
              onBar={() => edit('bar')}
            />
          )}
    </View>
  );
}

function ReviewLayout({ scroll, wide, controls, visual }: { scroll: React.RefObject<ScrollView | null>; wide: boolean; controls: React.ReactNode; visual: React.ReactNode }) {
  return (
    <View style={{ flex: 1 }} testID="photo-review">
      {wide
        ? (
            <View style={{ flexDirection: 'row', gap: 16, flex: 1, paddingTop: 6 }}>
              {visual}
              <ScrollView ref={scroll} keyboardShouldPersistTaps="handled" automaticallyAdjustKeyboardInsets style={{ flexGrow: 0, width: '43%', maxWidth: 410 }} contentContainerStyle={photoStyles.review}>
                {controls}
              </ScrollView>
            </View>
          )
        : (
            <ScrollView ref={scroll} keyboardShouldPersistTaps="handled" automaticallyAdjustKeyboardInsets contentContainerStyle={photoStyles.review}>
              {visual}
              {controls}
            </ScrollView>
          )}
    </View>
  );
}
