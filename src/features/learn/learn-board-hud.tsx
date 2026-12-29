import type { GameState } from '@/lib/game/types';
import type { LessonMatchHud } from '@/lib/learn/curriculum';
import Feather from '@expo/vector-icons/Feather';
import { StyleSheet, View } from 'react-native';

import { Text } from '@/components/ui';
import { AnimatedNumber } from '@/components/ui/animated-number';
import { GAME_PALETTE } from '@/features/game/game-palette';
import { calculatePipCount } from '@/lib/game/moves';
import { translate } from '@/lib/i18n';
import { interFont } from '@/lib/ui/fonts';
import { continuousRadius } from '@/lib/ui/native-styles';

type Props = {
  state: GameState;
  showPips?: boolean;
  matchHud?: LessonMatchHud;
};

function PipBadge({
  player,
  pips,
  leading,
}: {
  player: 'white' | 'black';
  pips: number;
  leading: boolean;
}) {
  const isWhite = player === 'white';
  return (
    <View
      testID={`learn-pip-${player}`}
      style={[styles.pipPill, leading && styles.pipPillLead]}
    >
      <View style={[styles.disc, isWhite ? styles.discWhite : styles.discBlack]} />
      <Text style={styles.hudName}>
        {translate(isWhite ? 'game.players.you' : 'game.match.black')}
      </Text>
      <AnimatedNumber value={pips} style={[styles.pipValue, leading && styles.pipValueLead]} />
      <Text style={styles.pipUnit}>{translate('game.players.pips')}</Text>
    </View>
  );
}

export function LearnBoardHud({ state, showPips, matchHud }: Props) {
  if (!showPips && !matchHud) {
    return null;
  }

  const whitePips = showPips ? calculatePipCount(state, 'white') : 0;
  const blackPips = showPips ? calculatePipCount(state, 'black') : 0;

  return (
    <View style={styles.row} testID="learn-board-hud">
      {showPips
        ? (
            <View style={styles.pipGroup}>
              <PipBadge player="white" pips={whitePips} leading={whitePips < blackPips} />
              <PipBadge player="black" pips={blackPips} leading={blackPips < whitePips} />
            </View>
          )
        : null}

      {matchHud
        ? (
            <View testID="learn-match-hud" style={styles.matchPill}>
              <Text style={styles.matchScore}>
                {translate('game.match.score', { white: matchHud.you, black: matchHud.opponent })}
              </Text>
              <Text style={styles.hudName}>
                {translate('game.match.length', { length: matchHud.target })}
              </Text>
              {matchHud.crawford
                ? (
                    <View style={styles.crawfordTag}>
                      <Feather name="lock" size={11} color={GAME_PALETTE.accent} />
                      <Text style={styles.crawfordText}>
                        {translate('game.match.crawford')}
                      </Text>
                    </View>
                  )
                : null}
            </View>
          )
        : null}
    </View>
  );
}

const styles = StyleSheet.create({
  row: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
    paddingHorizontal: 12,
    marginBottom: 4,
  },
  pipGroup: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  pipPill: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 5,
    backgroundColor: GAME_PALETTE.surface,
    borderWidth: 1,
    borderColor: GAME_PALETTE.surfaceBorder,
    paddingHorizontal: 10,
    paddingVertical: 5,
    ...continuousRadius(999),
  },
  pipPillLead: {
    borderColor: 'rgba(160, 208, 128, 0.45)',
  },
  disc: {
    width: 10,
    height: 10,
    borderRadius: 5,
  },
  discWhite: {
    backgroundColor: '#F2EAD3',
  },
  discBlack: {
    backgroundColor: '#3A3A5A',
    borderWidth: 1,
    borderColor: '#7A7AC0',
  },
  hudName: {
    color: GAME_PALETTE.textMuted,
    fontSize: 12,
    ...interFont('medium'),
  },
  pipValue: {
    color: GAME_PALETTE.text,
    fontSize: 13,
    fontVariant: ['tabular-nums'],
    ...interFont('bold'),
  },
  pipValueLead: {
    color: '#A0D080',
  },
  pipUnit: {
    color: GAME_PALETTE.textMuted,
    fontSize: 11,
    ...interFont('regular'),
  },
  matchPill: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    backgroundColor: GAME_PALETTE.surface,
    borderWidth: 1,
    borderColor: GAME_PALETTE.surfaceBorder,
    paddingHorizontal: 12,
    paddingVertical: 5,
    ...continuousRadius(999),
  },
  matchScore: {
    color: GAME_PALETTE.text,
    fontSize: 12,
    fontVariant: ['tabular-nums'],
    ...interFont('semibold'),
  },
  crawfordTag: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
    paddingHorizontal: 7,
    paddingVertical: 2,
    backgroundColor: 'rgba(255, 137, 51, 0.14)',
    ...continuousRadius(999),
  },
  crawfordText: {
    color: GAME_PALETTE.accent,
    fontSize: 11,
    ...interFont('bold'),
  },
});
