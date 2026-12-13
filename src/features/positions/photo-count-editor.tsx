import type { PhotoDraft } from './photo-draft';
import type { Player } from '@/lib/game/types';
import { useState } from 'react';
import { TextInput, View } from 'react-native';
import { Text } from '@/components/ui/text';
import { translate } from '@/lib/i18n';
import { photoStyles } from './photo-styles';
import { PositionAction } from './position-controls';

function CountInput({ value, label, testID, onChange }: { value: number; label: string; testID: string; onChange: (value: number) => void }) {
  return (
    <TextInput
      testID={testID}
      accessibilityLabel={label}
      keyboardType="number-pad"
      selectTextOnFocus
      value={String(value)}
      maxLength={2}
      onChangeText={(text) => {
        if (/^\d{0,2}$/.test(text))
          onChange(Math.min(15, Number(text)));
      }}
      style={[photoStyles.input, { width: 64 }]}
    />
  );
}

export function PhotoCountEditor({ draft, onChange, point, setPoint }: { draft: PhotoDraft; point: number; setPoint: (point: number) => void; onChange: (draft: PhotoDraft) => void }) {
  const [color, setColor] = useState<Player>('white');
  const stack = draft.points[point]!;
  const changeStack = (count: number, player = stack.player ?? color) => {
    const points = draft.points.map(p => ({ ...p }));
    points[point] = { count, player: count ? player : null };
    onChange({ ...draft, points, conflicts: draft.conflicts?.filter(value => value !== point) });
  };
  return (
    <View style={photoStyles.correction} testID="photo-corrections">
      <View style={photoStyles.row}>
        <PositionAction label={translate('positions.photo.previous_point')} symbol="chevron-left" iconOnly disabled={point === 1} onPress={() => setPoint(point - 1)} testID="photo-point-previous" />
        <Text style={photoStyles.label}>{translate('positions.photo.point', { point })}</Text>
        <PositionAction label={translate('positions.photo.next_point')} symbol="chevron-right" iconOnly disabled={point === 24} onPress={() => setPoint(point + 1)} testID="photo-point-next" />
      </View>
      <View style={[photoStyles.row, { justifyContent: 'space-between' }]}>
        <View style={photoStyles.row}>
          {(['white', 'black'] as const).map(player => (
            <PositionAction
              compact
              key={player}
              label={translate(`positions.photo.${player}`)}
              selected={(stack.player ?? color) === player}
              onPress={() => {
                setColor(player);
                if (stack.count)
                  changeStack(stack.count, player);
              }}
              testID={`photo-point-${player}`}
            />
          ))}
        </View>
        <View style={photoStyles.row}>
          <PositionAction iconOnly symbol="minus" label={`${translate('positions.photo.count')} −`} disabled={!stack.count} onPress={() => changeStack(stack.count - 1)} testID="photo-decrement" />
          <CountInput value={stack.count} label={translate('positions.photo.count')} testID="photo-point-count" onChange={count => changeStack(count)} />
          <PositionAction iconOnly symbol="plus" label={`${translate('positions.photo.count')} +`} disabled={stack.count >= 15} onPress={() => changeStack(stack.count + 1)} testID="photo-increment" />
        </View>
      </View>
      <PhotoBarEditor draft={draft} onChange={onChange} />
    </View>
  );
}

export function PhotoBarEditor({ draft, onChange }: { draft: PhotoDraft; onChange: (draft: PhotoDraft) => void }) {
  return (
    <>
      {(['white', 'black'] as const).map((player) => {
        const count = draft.bar[player];
        const label = translate(`positions.photo.bar_${player}`);
        const set = (n: number) => onChange({ ...draft, bar: { ...draft.bar, [player]: n } });
        return (
          <View key={player} style={photoStyles.row}>
            <Text style={[photoStyles.label, { flex: 1 }]}>{label}</Text>
            <PositionAction iconOnly symbol="minus" label={`${label} −`} disabled={!count} onPress={() => set(count - 1)} testID={`photo-bar-minus-${player}`} />
            <CountInput value={count} label={label} testID={`photo-bar-${player}`} onChange={set} />
            <PositionAction iconOnly symbol="plus" label={`${label} +`} disabled={count >= 15} onPress={() => set(count + 1)} testID={`photo-bar-plus-${player}`} />
          </View>
        );
      })}
    </>
  );
}
