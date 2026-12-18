import type { LessonId } from '@/lib/learn/curriculum';

import { LESSON_IDS } from '@/lib/learn/curriculum';
import { getItem, setItem } from '@/lib/storage';

const STORAGE_KEY = 'LEARN_PROGRESS';

export type MasteryStars = 1 | 2 | 3;

export type LearnProgress = {
  completedLessons: LessonId[];
  starsByLesson: Partial<Record<LessonId, MasteryStars>>;
  quizPassed: boolean;
  hasStarted: boolean;
};

export const EMPTY_LEARN_PROGRESS: LearnProgress = {
  completedLessons: [],
  starsByLesson: {},
  quizPassed: false,
  hasStarted: false,
};

export const MAX_MASTERY_STARS = LESSON_IDS.length * 3;

function sanitizeStars(
  raw: Partial<Record<string, unknown>> | undefined,
  completed: readonly LessonId[],
): Partial<Record<LessonId, MasteryStars>> {
  const result: Partial<Record<LessonId, MasteryStars>> = {};
  for (const id of completed) {
    const value = raw?.[id];
    if (value === 1 || value === 2 || value === 3) {
      result[id] = value;
    }
    else {
      // Preserve full mastery credit for lessons completed before stars existed.
      result[id] = 3;
    }
  }
  return result;
}

function sanitize(raw: Partial<LearnProgress> | null): LearnProgress {
  if (!raw) {
    return { ...EMPTY_LEARN_PROGRESS };
  }
  const completedLessons = (raw.completedLessons ?? []).filter(
    (id): id is LessonId => (LESSON_IDS as readonly string[]).includes(id),
  );
  return {
    completedLessons,
    starsByLesson: sanitizeStars(raw.starsByLesson, completedLessons),
    quizPassed: Boolean(raw.quizPassed),
    hasStarted: Boolean(raw.hasStarted) || completedLessons.length > 0,
  };
}

export function loadLearnProgress(): LearnProgress {
  return sanitize(getItem<Partial<LearnProgress>>(STORAGE_KEY));
}

function saveLearnProgress(progress: LearnProgress): void {
  void setItem(STORAGE_KEY, progress);
}

export function calculateLessonStars(mistakes: number, hintsUsed: number): MasteryStars {
  const penalty = Math.max(0, mistakes) + Math.max(0, hintsUsed);
  if (penalty === 0) {
    return 3;
  }
  if (penalty === 1) {
    return 2;
  }
  return 1;
}

export function markLessonStarted(progress: LearnProgress): LearnProgress {
  if (progress.hasStarted) {
    return progress;
  }
  const next = { ...progress, hasStarted: true };
  saveLearnProgress(next);
  return next;
}

export function markLessonComplete(
  progress: LearnProgress,
  lessonId: LessonId,
  stars: MasteryStars = 3,
): LearnProgress {
  const alreadyDone = progress.completedLessons.includes(lessonId);
  const existingStars = progress.starsByLesson[lessonId] ?? 0;
  const bestStars = Math.max(existingStars, stars) as MasteryStars;
  if (alreadyDone && existingStars >= bestStars) {
    return progress;
  }
  const next: LearnProgress = {
    ...progress,
    hasStarted: true,
    completedLessons: alreadyDone
      ? progress.completedLessons
      : [...progress.completedLessons, lessonId],
    starsByLesson: {
      ...progress.starsByLesson,
      [lessonId]: bestStars,
    },
  };
  saveLearnProgress(next);
  return next;
}

/** Last step succeeded — persist even if the player leaves before Next lesson. */
export function isLastStepComplete(
  stepComplete: boolean,
  stepIndex: number,
  totalSteps: number,
): boolean {
  return stepComplete && totalSteps > 0 && stepIndex >= totalSteps - 1;
}

export function markQuizPassed(progress: LearnProgress): LearnProgress {
  const next: LearnProgress = {
    ...progress,
    hasStarted: true,
    quizPassed: true,
  };
  saveLearnProgress(next);
  return next;
}

export function completedLessonCount(progress: LearnProgress): number {
  return progress.completedLessons.length;
}

export function totalMasteryStars(progress: LearnProgress): number {
  return LESSON_IDS.reduce((sum, id) => {
    if (!progress.completedLessons.includes(id)) {
      return sum;
    }
    return sum + (progress.starsByLesson[id] ?? 3);
  }, 0);
}

export function allLessonsComplete(progress: LearnProgress): boolean {
  return LESSON_IDS.every(id => progress.completedLessons.includes(id));
}

/** The next lesson to study from the hub, or graduation once every lesson is done. */
export function nextToStudy(progress: LearnProgress): LessonId | 'graduation' {
  for (const id of LESSON_IDS) {
    if (!progress.completedLessons.includes(id)) {
      return id;
    }
  }
  return 'graduation';
}

/**
 * Where finishing `lessonId` leads: the next lesson not done yet, in course
 * order and wrapping round, or the quick check once every lesson is done.
 * Lessons open in any order, so the last lesson in the list is not the end.
 */
export function nextAfterLesson(progress: LearnProgress, lessonId: LessonId): LessonId | 'graduation' {
  const done = new Set<LessonId>([...progress.completedLessons, lessonId]);
  const start = LESSON_IDS.indexOf(lessonId);
  for (let step = 1; step <= LESSON_IDS.length; step++) {
    const id = LESSON_IDS[(start + step) % LESSON_IDS.length]!;
    if (!done.has(id))
      return id;
  }
  return 'graduation';
}

export function isReadyToPlay(progress: LearnProgress): boolean {
  return allLessonsComplete(progress) && progress.quizPassed;
}
