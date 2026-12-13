import type { Position } from '@/lib/positions/position';
import { View } from 'react-native';
import { Text } from '@/components/ui/text';
import { DieFace } from '@/features/game/components/board/dice-display';
import { translate } from '@/lib/i18n';
import { photoStyles } from './photo-styles';
import { PositionAction } from './position-controls';
import { PositionScoreboard } from './position-scoreboard';
import { styles } from './position-styles';

export type Field = 'bar' | 'dice' | 'cube' | 'match' | null;
export function PhotoOptions({ position, onChange, field, open }: { position: Position; onChange: (p: Position) => void; field: Field; open: (field: Field) => void }) {
  const { dice, context: c } = position;
  const toggle = (key: Field) => open(field === key ? null : key);
  const patch = (next: Partial<Position['context']>) => onChange({ ...position, context: { ...c, ...next } });
  return (
    <>
      <View style={photoStyles.row}>
        <PositionAction compact chip selected={field === 'dice'} iconOnly={!!dice[0] && !!dice[1]} label={dice[0] && dice[1] ? `${translate('positions.dice')} ${dice.join(' · ')}` : translate('positions.dice')} icon={dice[0] && dice[1] ? <View style={{ flexDirection: 'row', gap: 3 }}>{([0, 1] as const).map(index => <DieFace key={index} value={dice[index]} used={false} playerColor="white" displayStyle="dots" size={22} />)}</View> : undefined} onPress={() => toggle('dice')} testID="photo-dice" />
        <PositionAction compact chip selected={field === 'cube'} label={`×${2 ** c.cubeExponent}`} symbol="box" disabled={c.crawford} onPress={() => toggle('cube')} testID="photo-cube" />
        <PositionAction compact chip selected={field === 'match'} label={c.matchLength ? `${c.scores.white}–${c.scores.black} / ${c.matchLength}` : translate('positions.money_short')} symbol="sliders" onPress={() => toggle('match')} testID="photo-match" />
      </View>
      {field === 'dice' && (
        <>
          {([0, 1] as const).map(index => (
            <View key={index} style={styles.segmented}>
              {[1, 2, 3, 4, 5, 6].map(face => (
                <PositionAction
                  key={face}
                  segment
                  selected={dice[index] === face}
                  label={String(face)}
                  testID={`photo-die-${index}-${face}`}
                  onPress={() => {
                    const next: Position['dice'] = [...dice];
                    next[index] = face;
                    onChange({ ...position, dice: next });
                  }}
                />
              ))}
            </View>
          ))}
          <PositionAction
            compact
            label={translate('positions.roll_later')}
            testID="photo-roll-later"
            onPress={() => {
              onChange({ ...position, dice: [0, 0] });
              open(null);
            }}
          />
        </>
      )}
      {field === 'cube' && (
        <>
          <Text style={photoStyles.label}>{translate('positions.cube')}</Text>
          <View style={photoStyles.row}>
            {[0, 1, 2, 3, 4, 5, 6].map(exp => <PositionAction key={exp} chip compact selected={c.cubeExponent === exp} label={String(2 ** exp)} testID={`photo-cube-${exp}`} onPress={() => patch({ cubeExponent: exp, cubeOwner: exp ? c.cubeOwner : null })} />)}
          </View>
          <Text style={photoStyles.label}>{translate('positions.cube_owner')}</Text>
          <View style={styles.segmented}>
            {(['white', 'center', 'black'] as const).map(side => <PositionAction key={side} segment label={translate(`positions.${side}`)} testID={`photo-owner-${side}`} selected={(c.cubeExponent ? c.cubeOwner : 'center') === side} onPress={() => patch({ cubeOwner: side === 'center' ? null : side, cubeExponent: side === 'center' ? 0 : Math.max(1, c.cubeExponent) })} />)}
          </View>
        </>
      )}
      {field === 'match' && <PositionScoreboard position={position} onChange={onChange} />}
      {field && field !== 'bar' && <PositionAction compact symbol="check" label={translate('positions.done')} testID="photo-options-done" onPress={() => open(null)} />}
    </>
  );
}
