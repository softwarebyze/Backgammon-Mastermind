import type { Position } from '@/lib/positions/position';
import { useState } from 'react';
import { View } from 'react-native';
import { Text } from '@/components/ui/text';
import { cubeChoiceLabel } from '@/features/game/components/cube-tutor-copy';
import { analyzeCubeDecision } from '@/features/game/cube-analysis';
import { primaryEngine } from '@/features/game/engine';
import { formatHintNotation } from '@/features/game/guidance-copy';
import { canOfferDouble } from '@/lib/game/match';
import { hasAnyLegalMove } from '@/lib/game/moves';
import { translate } from '@/lib/i18n';
import { positionGame } from '@/lib/positions/position';
import { photoStyles } from './photo-styles';
import { PositionAction } from './position-controls';

export function PhotoHint({ position, onAnswerLayout }: { position: Position; onAnswerLayout: () => void }) {
  const [answer, setAnswer] = useState('');
  const [busy, setBusy] = useState(false);
  const rolled = position.dice[0] > 0;
  const analyze = async (checker: boolean) => {
    setBusy(true);
    setAnswer('');
    try {
      const state = positionGame(checker ? position : { ...position, dice: [0, 0] });
      if (checker) {
        if (!hasAnyLegalMove(state)) {
          setAnswer(translate('game.controls.no_legal_moves'));
          return;
        }
        const plan = await primaryEngine.planTurn(state);
        setAnswer(formatHintNotation(plan.moves) || translate('game.hint.error'));
      }
      else if (canOfferDouble(state)) {
        const decision = await analyzeCubeDecision(state);
        setAnswer(cubeChoiceLabel(decision.best));
      }
      else {
        setAnswer(translate('game.money.no_double'));
      }
    }
    catch { setAnswer(translate('game.hint.error')); }
    finally { setBusy(false); }
  };
  return (
    <>
      <View style={photoStyles.row}>
        {rolled && <PositionAction compact symbol="zap" label={translate('game.tutor.reveal')} testID="photo-analyze" disabled={busy} onPress={() => void analyze(true)} />}
        <PositionAction compact symbol="box" label={translate('game.money.cube_hint')} testID="photo-analyze-cube" disabled={busy || position.context.crawford} onPress={() => void analyze(false)} />
      </View>
      {busy && <Text style={photoStyles.label}>{translate('game.hint.finding')}</Text>}
      {!!answer && <Text onLayout={onAnswerLayout} selectable accessibilityLiveRegion="polite" testID="photo-answer" style={[photoStyles.label, photoStyles.selected, { textAlign: 'center', fontSize: 19 }]}>{answer}</Text>}
    </>
  );
}
