import { StyleSheet, View } from 'react-native';

import { BOARD_THEME } from '@/features/game/components/board/board-theme';
import { CheckerToken } from '@/features/game/components/board/checker-token';
import { SingleDie } from '@/features/game/components/board/dice-display';
import { PointTriangle } from '@/features/game/components/board/point-triangle';
import { continuousRadius } from '@/lib/ui/native-styles';

const COLUMNS = [
  { id: 'ivory-left', palette: BOARD_THEME.points.light },
  { id: 'red-left', palette: BOARD_THEME.points.dark },
  { id: 'ivory-right', palette: BOARD_THEME.points.light },
  { id: 'red-right', palette: BOARD_THEME.points.dark },
];

export function LearnCoverBoard() {
  return (
    <View style={styles.frame} accessibilityElementsHidden importantForAccessibility="no-hide-descendants">
      <View style={styles.felt}>
        {COLUMNS.map(({ id, palette }) => (
          <View key={id} style={styles.point}>
            <PointTriangle isTop width={27} height={43} palette={palette} />
            <PointTriangle isTop={false} width={27} height={43} palette={palette} />
          </View>
        ))}
        <CheckerToken player="black" size={25} style={styles.dark} />
        <CheckerToken player="white" size={25} style={styles.light} />
        <CheckerToken player="white" size={25} style={styles.lightSecond} />
        <View style={styles.die}>
          <SingleDie value={5} playerColor="white" size={20} animateRoll={false} />
        </View>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  frame: {
    width: 117,
    padding: 3,
    backgroundColor: '#7C4827',
    borderColor: '#AA6D3E',
    borderWidth: 1,
    ...continuousRadius(10),
  },
  felt: {
    height: 92,
    flexDirection: 'row',
    overflow: 'hidden',
    borderRadius: 6,
    backgroundColor: BOARD_THEME.wood.base,
  },
  point: { width: 27, height: '100%' },
  dark: { position: 'absolute', top: 3, left: 29 },
  light: { position: 'absolute', bottom: 1, right: 2 },
  lightSecond: { position: 'absolute', bottom: 20, right: 2 },
  die: { position: 'absolute', top: 38, left: 16, transform: [{ rotate: '-12deg' }] },
});
