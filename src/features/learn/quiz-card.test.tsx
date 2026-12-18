import { GRADUATION_QUIZ } from '@/lib/learn/curriculum';
import { cleanup, screen, setup } from '@/lib/test-utils';

import { QuizCard } from './quiz-card';

jest.mock('@/lib/i18n', () => ({
  ...jest.requireActual('@/lib/i18n'),
  translate: (key: string) => key,
}));

afterEach(cleanup);

describe('quiz card', () => {
  it('keeps the selected answer visible until the learner continues', async () => {
    const select = jest.fn();
    const next = jest.fn();
    const { user } = setup(
      <QuizCard
        question={GRADUATION_QUIZ[0]!}
        questionIndex={0}
        total={9}
        selectedOptionId="b"
        correct
        wide={false}
        board={null}
        onSelectOption={select}
        onContinue={next}
      />,
    );
    expect(screen.getByTestId('quiz-option-b').props.accessibilityState.selected).toBe(true);
    expect(screen.getByTestId('quiz-option-a').props.accessibilityState.disabled).toBe(true);
    await user.press(screen.getByTestId('quiz-option-a'));
    expect(select).not.toHaveBeenCalled();
    expect(next).not.toHaveBeenCalled();
    await user.press(screen.getByTestId('learn-quiz-continue'));
    expect(next).toHaveBeenCalledTimes(1);
  });
});
