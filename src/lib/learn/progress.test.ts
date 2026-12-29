import { setItem } from '@/lib/storage';

import { LESSON_IDS } from './curriculum';
import {
  allLessonsComplete,
  calculateLessonStars,
  EMPTY_LEARN_PROGRESS,
  isLastStepComplete,
  isReadyToPlay,
  loadLearnProgress,
  markLessonComplete,
  markQuizPassed,
  nextAfterLesson,
  totalMasteryStars,
} from './progress';

jest.mock('@/lib/storage', () => {
  const store = new Map<string, string>();
  return {
    getItem: <T>(key: string): T | null => {
      const value = store.get(key);
      return value ? (JSON.parse(value) as T) : null;
    },
    setItem: async <T>(key: string, value: T) => {
      store.set(key, JSON.stringify(value));
    },
    removeItem: async (key: string) => {
      store.delete(key);
    },
  };
});

describe('learn progress', () => {
  it('records completed lessons and quiz', () => {
    let progress = { ...EMPTY_LEARN_PROGRESS };
    for (const id of LESSON_IDS) {
      progress = markLessonComplete(progress, id);
    }
    expect(allLessonsComplete(progress)).toBe(true);
    expect(isReadyToPlay(progress)).toBe(false);

    progress = markQuizPassed(progress);
    expect(isReadyToPlay(progress)).toBe(true);
  });

  it('is idempotent when completing the same lesson twice', () => {
    let progress = markLessonComplete(EMPTY_LEARN_PROGRESS, 'goal-board');
    progress = markLessonComplete(progress, 'goal-board');
    expect(progress.completedLessons).toEqual(['goal-board']);
  });

  it('scores an attempt using mistakes and first-time hints', () => {
    expect(calculateLessonStars(0, 0)).toBe(3);
    expect(calculateLessonStars(1, 0)).toBe(2);
    expect(calculateLessonStars(0, 1)).toBe(2);
    expect(calculateLessonStars(1, 1)).toBe(1);
  });

  it('keeps a lesson’s best result on replay', () => {
    const first = markLessonComplete(EMPTY_LEARN_PROGRESS, 'goal-board', 1);
    const best = markLessonComplete(first, 'goal-board', 2);
    expect(markLessonComplete(best, 'goal-board', 1)).toBe(best);
    expect(totalMasteryStars(best)).toBe(2);
    expect(best.completedLessons).toEqual(['goal-board']);
  });

  it('keeps legacy completions and ignores stars on unfinished lessons', async () => {
    await setItem('LEARN_PROGRESS', {
      completedLessons: ['goal-board', 'invalid', 'moving-dice'],
      starsByLesson: { 'moving-dice': 2, 'hitting-bar': 3 },
    });
    const progress = loadLearnProgress();
    expect(progress.completedLessons).toEqual(['goal-board', 'moving-dice']);
    expect(progress.starsByLesson).toEqual({ 'goal-board': 3, 'moving-dice': 2 });
    expect(totalMasteryStars(progress)).toBe(5);
  });

  it('treats the last successful step as ready to persist', () => {
    expect(isLastStepComplete(true, 1, 2)).toBe(true);
    expect(isLastStepComplete(true, 0, 2)).toBe(false);
    expect(isLastStepComplete(false, 1, 2)).toBe(false);
  });
});

describe('nextAfterLesson', () => {
  const progressWith = (completedLessons: typeof LESSON_IDS[number][]) => ({ ...EMPTY_LEARN_PROGRESS, completedLessons, hasStarted: true });

  it('goes to the next lesson in course order', () => {
    expect(nextAfterLesson(progressWith([]), LESSON_IDS[0])).toBe(LESSON_IDS[1]);
  });

  it('wraps round to an earlier lesson when the last one is finished first', () => {
    // Finishing the last lesson before the others used to open the quick check, which then showed only a gate.
    expect(nextAfterLesson(progressWith([]), LESSON_IDS[LESSON_IDS.length - 1])).toBe(LESSON_IDS[0]);
  });

  it('skips lessons already done', () => {
    expect(nextAfterLesson(progressWith([LESSON_IDS[1], LESSON_IDS[2]]), LESSON_IDS[0])).toBe(LESSON_IDS[3]);
  });

  it('opens the quick check once this lesson completes the set', () => {
    const others = LESSON_IDS.filter(id => id !== LESSON_IDS[2]);
    expect(nextAfterLesson(progressWith([...others]), LESSON_IDS[2])).toBe('graduation');
  });
});
