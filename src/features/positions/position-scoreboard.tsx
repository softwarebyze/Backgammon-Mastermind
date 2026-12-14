import type { Player } from '@/lib/game/types';
import type { Position } from '@/lib/positions/position';
import { Text, View } from 'react-native';
import { translate } from '@/lib/i18n';
import { withCrawfordGame } from '@/lib/positions/position';
import { crawfordPossible, nextMatchLength } from './match-length';
import { PositionAction } from './position-controls';
import { PositionStepper } from './position-stepper';
import { styles } from './position-styles';

/** Longest match the stepper offers; imported positions may still carry longer ones. */
const MAX_MATCH = 25;

/** A scorecard: ivory for White, black for Black. */
function ScoreCard({ score, player }: { score: number; player: Player }) {
  const text = String(score);
  return (
    <View style={[styles.scoreCard, player === 'black' && styles.scoreCardDark]}>
      <Text style={[styles.scoreCardText, player === 'black' && styles.scoreCardTextDark, text.length > 2 && styles.scoreCardTextSmall]}>{text}</Text>
    </View>
  );
}

type Props = { position: Position; onChange: (position: Position) => void };

export function PlayerScore({ position: p, player, onChange }: Props & { player: Player }) {
  const c = p.context;
  if (!c.matchLength)
    return null;
  const rule = c.crawfordRule !== false;
  return (
    <PositionStepper
      label={translate(`positions.${player}_score`)}
      testID={`position-score-${player}`}
      value={c.scores[player]}
      min={0}
      max={Math.max(c.matchLength - 1, c.scores[player])}
      onChange={(score) => {
        const scores = { ...c.scores, [player]: score };
        const possible = rule && crawfordPossible({ matchLength: c.matchLength, scores });
        // Reaching match point starts the Crawford game, as in play.
        onChange({ ...p, context: withCrawfordGame({ ...c, scores }, possible && (c.crawford || !crawfordPossible(c))) });
      }}
    >
      <ScoreCard score={c.scores[player]} player={player} />
    </PositionStepper>
  );
}

export function PositionScoreboard({ position: p, onChange }: Props) {
  const c = p.context;
  const money = c.matchLength === 0;
  const context = (patch: Partial<Position['context']>) => onChange({ ...p, context: { ...c, ...patch } });
  // A side that reached the target has already won the match.
  const setLength = (matchLength: number) => context({
    matchLength,
    scores: matchLength
      ? { white: Math.min(matchLength - 1, c.scores.white), black: Math.min(matchLength - 1, c.scores.black) }
      : { white: 0, black: 0 },
    crawford: false,
    jacoby: false,
    beavers: false,
  });
  return (
    <View style={styles.scorePanel} testID="position-scoreboard">
      <PositionStepper
        label={translate('positions.match_to')}
        testID="position-match-length"
        value={c.matchLength}
        display={money ? translate('positions.money_short') : String(c.matchLength)}
        min={0}
        max={Math.max(MAX_MATCH, c.matchLength)}
        step={nextMatchLength}
        onChange={setLength}
      >
        <Text style={styles.targetLabel}>
          {money ? translate('positions.money_short') : `${translate('positions.match_to')} ${c.matchLength}`}
        </Text>
      </PositionStepper>
      <View style={styles.scoreRules}>
        {money
          ? (
              <>
                <PositionAction compact chip label={translate('positions.jacoby')} testID="position-jacoby" selected={c.jacoby} onPress={() => context({ jacoby: !c.jacoby })} />
                <PositionAction compact chip label={translate('positions.beavers')} testID="position-beavers" selected={c.beavers} onPress={() => context({ beavers: !c.beavers })} />
              </>
            )
          : (
              (crawfordPossible(c) || c.crawford) && <PositionAction compact chip label={translate('positions.crawford_game')} testID="position-crawford" selected={c.crawford} onPress={() => onChange({ ...p, context: withCrawfordGame(c, !c.crawford) })} />
            )}
      </View>
    </View>
  );
}
