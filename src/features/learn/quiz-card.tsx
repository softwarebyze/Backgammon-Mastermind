import type { ReactNode } from 'react';
import type { TxKeyPath } from '@/lib/i18n';
import type { QuizQuestion } from '@/lib/learn/curriculum';
import Feather from '@expo/vector-icons/Feather';
import { Pressable, StyleSheet, View } from 'react-native';

import { Text } from '@/components/ui';
import { GAME_PALETTE } from '@/features/game/game-palette';
import { StepProgressPips } from '@/features/learn/step-progress-pips';
import { translate } from '@/lib/i18n';
import { interFont } from '@/lib/ui/fonts';
import { continuousRadius } from '@/lib/ui/native-styles';

type Props = {
  question: QuizQuestion;
  questionIndex: number;
  total: number;
  selectedOptionId: string | null;
  correct: boolean;
  board: ReactNode;
  wide: boolean;
  onSelectOption: (optionId: string) => void;
  onContinue: () => void;
};

export function QuizCard({
  question,
  questionIndex,
  total,
  selectedOptionId,
  correct,
  board,
  wide,
  onSelectOption,
  onContinue,
}: Props) {
  return (
    <View style={styles.card}>
      <StepProgressPips
        currentIndex={questionIndex}
        total={total}
        stepComplete={correct}
        accent={GAME_PALETTE.accent}
        accessibilityLabel={translate('learn.step_progress', { current: questionIndex + 1, total })}
      />
      <Text accessibilityRole="header" style={styles.prompt} testID={`learn-quiz-${question.id}`}>
        {translate(question.promptKey as TxKeyPath)}
      </Text>
      <View style={[styles.body, wide && styles.wide]}>
        <View style={[styles.board, wide && styles.column]}>{board}</View>
        <View style={[styles.answers, wide && styles.column]}>
          {question.options.map((option) => {
            const selected = option.id === selectedOptionId;
            return (
              <Pressable
                key={option.id}
                accessibilityRole="button"
                accessibilityState={{ selected, disabled: correct }}
                testID={`quiz-option-${option.id}`}
                disabled={correct}
                style={({ pressed }) => [
                  styles.option,
                  selected && (correct ? styles.right : styles.wrong),
                  pressed && styles.pressed,
                ]}
                onPress={() => onSelectOption(option.id)}
              >
                <Text style={[styles.optionLabel, selected && correct && styles.rightLabel]}>
                  {translate(option.labelKey as TxKeyPath)}
                </Text>
                {selected
                  ? <Feather name={correct ? 'check-circle' : 'rotate-ccw'} size={17} color={correct ? '#A0D080' : GAME_PALETTE.accent} />
                  : null}
              </Pressable>
            );
          })}
          <View style={styles.action} accessibilityLiveRegion="polite">
            {correct
              ? (
                  <Pressable
                    testID="learn-quiz-continue"
                    accessibilityRole="button"
                    style={({ pressed }) => [styles.continue, pressed && styles.pressed]}
                    onPress={onContinue}
                  >
                    <Text style={styles.continueLabel}>{translate('learn.continue')}</Text>
                  </Pressable>
                )
              : selectedOptionId
                ? (
                    <Text style={styles.retry}>
                      {translate('learn.graduation.quiz_wrong')}
                    </Text>
                  )
                : null}
          </View>
        </View>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    gap: 12,
    padding: 13,
    backgroundColor: GAME_PALETTE.surface,
    borderWidth: 1,
    borderColor: GAME_PALETTE.surfaceBorder,
    ...continuousRadius(18),
  },
  prompt: { color: GAME_PALETTE.text, fontSize: 18, lineHeight: 24, ...interFont('bold') },
  body: { gap: 12 },
  wide: { flexDirection: 'row', alignItems: 'center' },
  board: { alignItems: 'center' },
  column: { flex: 1, minWidth: 0 },
  answers: { gap: 7 },
  option: {
    minHeight: 45,
    paddingVertical: 9,
    paddingHorizontal: 12,
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    borderWidth: 1,
    borderColor: GAME_PALETTE.surfaceBorder,
    backgroundColor: GAME_PALETTE.bg,
    ...continuousRadius(12),
  },
  optionLabel: { flex: 1, color: GAME_PALETTE.text, fontSize: 14, lineHeight: 19, ...interFont('medium') },
  right: { backgroundColor: '#28321D', borderColor: '#8CB56E' },
  rightLabel: { color: '#C3E8A8' },
  wrong: { borderColor: GAME_PALETTE.accent },
  action: { minHeight: 44, justifyContent: 'center' },
  retry: { color: GAME_PALETTE.accent, fontSize: 13, ...interFont('medium') },
  continue: {
    minHeight: 44,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: GAME_PALETTE.accent,
    ...continuousRadius(12),
  },
  continueLabel: { color: GAME_PALETTE.bg, fontSize: 15, ...interFont('bold') },
  pressed: { opacity: 0.87 },
});
