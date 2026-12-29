import { classifyStrategy } from '@/features/game/strategy';
import { createPositionState } from '@/lib/game/create-position';
import { applyMove, calculatePipCount, getLegalMoves } from '@/lib/game/moves';
import { resources } from '@/lib/i18n/resources';
import en from '@/translations/en.json';

import {
  GRADUATION_QUIZ,
  LESSON_CHAPTERS,
  LESSON_IDS,
  LESSONS,
} from './curriculum';
import { buildLessonDemo } from './demo';

describe('curriculum', () => {
  it('ensures every tryMove accepted path is legal from its position', () => {
    for (const lesson of LESSONS) {
      for (const step of lesson.steps) {
        if (step.kind !== 'tryMove') {
          continue;
        }
        const state = createPositionState(step.position);
        for (const move of step.acceptedMoves) {
          const legal = getLegalMoves(state).some(
            candidate => candidate.from === move.from && candidate.to === move.to,
          );
          expect({
            lesson: lesson.id,
            step: step.id,
            move,
            legal,
          }).toEqual({
            lesson: lesson.id,
            step: step.id,
            move,
            legal: true,
          });
        }
      }
    }
  });

  it('keeps blot quiz distractors in taught concepts, not the doubling cube', () => {
    const blot = GRADUATION_QUIZ.find(question => question.id === 'blot');
    expect(blot?.options.find(option => option.id === 'c')?.labelKey).toBe('learn.quiz.blot.c');
    expect(en.learn.quiz.blot.c.toLowerCase()).not.toMatch(/doubl/);
    expect(en.learn.quiz.blot.c.toLowerCase()).toMatch(/made point|two or more/);
  });

  it('praises home-stack in teacher language, not a pip dump', () => {
    const praise = en.learn.lessons.direction_setup.steps.home_stack.praise;
    expect(praise).not.toMatch(/2-5-3-5/);
    expect(praise.toLowerCase()).toContain('home stack');
  });

  it('explains bar entry in board language, not 25−N arithmetic', () => {
    const enter = en.learn.lessons.hitting_bar.steps.enter;
    expect(enter.wrong).not.toMatch(/25/);
    expect(enter.body).not.toMatch(/25/);
    expect(enter.wrong.toLowerCase()).toContain('point 21');
  });

  it('explains the single route as matching the current player', () => {
    const body = en.learn.lessons.direction_setup.steps.explain.body;
    expect(body.toLowerCase()).toContain('player whose turn it is');
    expect(body.toLowerCase()).toContain('player\'s route');
    expect(body.toLowerCase()).not.toMatch(/dashed|cooler|opposite/);
  });
});

describe('strategy lesson boards (#300)', () => {
  const strategies = LESSONS.find(lesson => lesson.id === 'strategies')!;

  it.each(strategies.steps.map(step => [step.id, step] as const))('%s has 15 checkers per side', (_id, step) => {
    const state = createPositionState(step.position);
    for (const player of ['white', 'black'] as const) {
      const onBoard = state.points.reduce((sum, point) => sum + (point.player === player ? point.count : 0), 0);
      expect(onBoard + state.bar[player] + state.borneOff[player]).toBe(15);
    }
  });
});

it('puts every lesson on the journey once and in the recommended order', () => {
  expect(LESSON_CHAPTERS.flatMap(chapter => chapter.lessonIds)).toEqual([...LESSON_IDS]);
});

it('supplies a complete, legal sequence for every demonstration', () => {
  for (const step of LESSONS.flatMap(lesson => lesson.steps)) {
    if (step.demoMoves) {
      const beats = buildLessonDemo(createPositionState(step.position), step.demoMoves);
      expect({ step: step.id, length: beats.length }).toEqual({ step: step.id, length: step.demoMoves.length });
    }
  }
});

it('finishes every practice turn using its accepted moves', () => {
  for (const step of LESSONS.flatMap(lesson => lesson.steps)) {
    if (step.kind !== 'tryMove') {
      continue;
    }
    let state = createPositionState(step.position);
    for (let i = 0; i < (step.requiredMoveCount ?? 1); i++) {
      const next = getLegalMoves(state).find(
        move => step.acceptedMoves.some(accepted => accepted.from === move.from && accepted.to === move.to),
      );
      if (!next) {
        throw new Error(`${step.id} has no accepted move for the remaining dice: ${state.remainingDice}`);
      }
      state = applyMove(state, next);
    }
    if (step.matchHud?.you === 4) {
      expect(state.winner).toBe('white');
    }
  }
});

it('uses the same pip counts on the quiz board as in the question', () => {
  const question = GRADUATION_QUIZ.find(item => item.id === 'pip-ahead')!;
  const state = createPositionState(question.position);
  expect(calculatePipCount(state, 'white')).toBe(85);
  expect(calculatePipCount(state, 'black')).toBe(102);
});

it('has a localized label for every authored step, option, and quiz prompt', () => {
  const lessonKeys = LESSONS.flatMap(lesson => lesson.steps.flatMap((step) => {
    const keys = [step.titleKey, step.bodyKey];
    if (step.kind !== 'explain') {
      keys.push(step.praiseKey);
      if (step.hintKey) {
        keys.push(step.hintKey);
      }
    }
    if (step.kind === 'decision') {
      keys.push(...step.options.flatMap(option => [option.labelKey, ...(option.feedbackKey ? [option.feedbackKey] : [])]));
    }
    return keys;
  }));
  const quizKeys = GRADUATION_QUIZ.flatMap(question => [question.promptKey, ...question.options.map(option => option.labelKey)]);
  for (const [locale, { translation }] of Object.entries(resources)) {
    for (const key of new Set([...lessonKeys, ...quizKeys])) {
      const value = key.split('.').reduce<unknown>(
        (object, part) => (object as Record<string, unknown> | undefined)?.[part],
        translation,
      );
      expect({ locale, key, value }).toEqual({ locale, key, value: expect.stringMatching(/\S/) });
    }
  }
});

describe('game plan steps', () => {
  const planSteps = LESSONS.flatMap(lesson => lesson.steps).filter(step => step.strategy);

  // The five core plans. The game's early "Opening" chip means no plan has formed yet, so it is not taught as one.
  it('cover the five core game plans', () => {
    expect(new Set(planSteps.map(step => step.strategy))).toEqual(
      new Set(['running', 'blitz', 'priming', 'holding', 'backgame']),
    );
  });

  // The lesson and the in-game plan chip must agree, or the icon teaches the wrong thing.
  it.each(planSteps.map(step => [step.id, step] as const))('%s shows the plan the game would name', (_id, step) => {
    const state = createPositionState({ currentPlayer: 'white', ...step.position });
    expect(classifyStrategy(state, 'white').key).toBe(step.strategy);
  });
});

describe('cube, match and app lessons', () => {
  const lesson = (id: string) => LESSONS.find(item => item.id === id)!;

  it('teach the cube, match play with Crawford, and the app tools', () => {
    expect(lesson('doubling-cube').steps.map(step => step.id)).toEqual(['cube-what', 'cube-offer', 'cube-take-pass', 'cube-own', 'cube-gammon']);
    expect(lesson('match-play').steps.map(step => step.id)).toEqual(['match-what', 'match-crawford', 'match-dead-cube', 'match-start']);
    expect(lesson('app-tools').steps.map(step => step.id)).toEqual(['tools-hint', 'tools-tutor', 'tools-history', 'tools-levels']);
  });

  it('show only cube values a game can reach, greyed only in the Crawford game', () => {
    const cubeSteps = LESSONS.flatMap(item => item.steps).filter(step => step.cube);
    for (const step of cubeSteps)
      expect(Math.log2(step.cube!.value) % 1).toBe(0);
    expect(cubeSteps.filter(step => step.cube!.unavailable).map(step => step.id)).toEqual(['match-crawford']);
  });

  it('quiz the cube and the Crawford rule, with one right answer each', () => {
    for (const id of ['cube-pass', 'crawford']) {
      const question = GRADUATION_QUIZ.find(item => item.id === id)!;
      expect(question.options.filter(option => option.correct)).toHaveLength(1);
    }
  });
});
