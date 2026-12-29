export type QuizTapResult
  = | { kind: 'ignore' }
    | { kind: 'wrong'; optionId: string }
    | { kind: 'correct'; optionId: string; complete: boolean };

/** A correct answer locks the current question until the learner continues. */
export function resolveQuizTap(opts: {
  optionId: string;
  correct: boolean;
  isLastQuestion: boolean;
  locked: boolean;
  quizPassed: boolean;
}): QuizTapResult {
  if (opts.locked || opts.quizPassed) {
    return { kind: 'ignore' };
  }
  if (!opts.correct) {
    return { kind: 'wrong', optionId: opts.optionId };
  }
  return {
    kind: 'correct',
    optionId: opts.optionId,
    complete: opts.isLastQuestion,
  };
}
