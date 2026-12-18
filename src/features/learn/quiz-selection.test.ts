import { resolveQuizTap } from './quiz-selection';

describe('quiz selection', () => {
  it('keeps a wrong tap on the chosen option', () => {
    expect(resolveQuizTap({
      optionId: 'a',
      correct: false,
      isLastQuestion: false,
      locked: false,
      quizPassed: false,
    })).toEqual({ kind: 'wrong', optionId: 'a' });
  });

  it('reports whether a correct answer is the last one', () => {
    expect(resolveQuizTap({
      optionId: 'b',
      correct: true,
      isLastQuestion: false,
      locked: false,
      quizPassed: false,
    })).toEqual({ kind: 'correct', optionId: 'b', complete: false });
    expect(resolveQuizTap({
      optionId: 'c',
      correct: true,
      isLastQuestion: true,
      locked: false,
      quizPassed: false,
    })).toEqual({ kind: 'correct', optionId: 'c', complete: true });
  });

  it('ignores taps after the player answers correctly', () => {
    expect(resolveQuizTap({
      optionId: 'a',
      correct: true,
      isLastQuestion: false,
      locked: true,
      quizPassed: false,
    })).toEqual({ kind: 'ignore' });
  });
});
