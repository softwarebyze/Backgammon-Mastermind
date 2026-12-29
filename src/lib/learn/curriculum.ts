import type { StrategyKey } from '@/features/game/strategy';
import type { CreatePositionOptions } from '@/lib/game/create-position';
import type { AcceptedMove } from '@/lib/learn/validate-step';

import { BEAR_OFF } from '@/lib/game/constants';

export const LESSON_IDS = [
  'goal-board',
  'direction-setup',
  'moving-dice',
  'hitting-bar',
  'bearing-off',
  'pip-count',
  'strategies',
  'doubling-cube',
  'match-play',
  'app-tools',
] as const;

export type LessonId = (typeof LESSON_IDS)[number];

type ChapterId = 'foundations' | 'reading' | 'stakes';

export type LessonChapter = {
  id: ChapterId;
  titleKey: string;
  lessonIds: readonly LessonId[];
};

export const LESSON_CHAPTERS: readonly LessonChapter[] = [
  {
    id: 'foundations',
    titleKey: 'learn.chapters.foundations',
    lessonIds: ['goal-board', 'direction-setup', 'moving-dice', 'hitting-bar', 'bearing-off'],
  },
  {
    id: 'reading',
    titleKey: 'learn.chapters.reading',
    lessonIds: ['pip-count', 'strategies'],
  },
  {
    id: 'stakes',
    titleKey: 'learn.chapters.stakes',
    lessonIds: ['doubling-cube', 'match-play', 'app-tools'],
  },
] as const;

type LessonAids = {
  showMoveHints?: boolean;
  showDirectionOverlay?: boolean;
  showPointNumbers?: boolean;
};

export type LessonCubeVisual = {
  value: number;
  owner?: 'center' | 'white' | 'black';
  pendingOffer?: 'white' | 'black' | null;
  unavailable?: boolean;
};

export type LessonMatchHud = {
  you: number;
  opponent: number;
  target: number;
  crawford?: boolean;
  postCrawford?: boolean;
};

export type LessonArrowPreview = {
  from: number;
  to: number;
  tone: 'mine' | 'engine';
};

type LessonStepBase = {
  id: string;
  titleKey: string;
  bodyKey: string;
  aids?: LessonAids;
  position: CreatePositionOptions;
  /** Points to emphasize on the board (green target style). On identify steps, revealed on hint/solve. */
  emphasisPoints?: number[];
  emphasisBar?: boolean;
  /** Animated moves played automatically on demo/explain steps (with Replay control). */
  demoMoves?: readonly AcceptedMove[];
  /** Optional static move-path comparison arrows (e.g. Tutor blunder comparison). */
  previewSegments?: readonly LessonArrowPreview[];
  /** Show live pip counters for both players. */
  showPips?: boolean;
  /** Show a live match scoreboard above the board. */
  matchHud?: LessonMatchHud;
  /** Render the dice in opening-roll split mode (white left, black right). */
  openingDice?: boolean;
  /** The game plan this step shows: the caption carries the same icon as the in-game plan chip. */
  strategy?: StrategyKey;
  /** The doubling cube as this step describes it, drawn like the cube in a game. */
  cube?: LessonCubeVisual;
};

type ExplainStep = LessonStepBase & {
  kind: 'explain';
};

type IdentifyStep = LessonStepBase & {
  kind: 'identify';
  hintKey: string;
  praiseKey: string;
  /** Accepted tap targets (0 = bar, 1-24 = points). */
  targets: number[];
};

type TryMoveStep = LessonStepBase & {
  kind: 'tryMove';
  hintKey: string;
  praiseKey: string;
  legalButWrongKey: string;
  acceptedMoves: AcceptedMove[];
  /** How many dice/moves must succeed before the step completes. Default 1. */
  requiredMoveCount?: number;
  rollToStart?: boolean;
  /** Require the learner to take back a move during this step. */
  practiceUndo?: boolean;
};

export type DecisionOption = {
  id: string;
  labelKey: string;
  correct: boolean;
  feedbackKey?: string;
  afterCube?: LessonCubeVisual;
  afterSegments?: readonly LessonArrowPreview[];
};

type DecisionStep = LessonStepBase & {
  kind: 'decision';
  hintKey?: string;
  praiseKey: string;
  options: DecisionOption[];
};

export type LessonStep = ExplainStep | IdentifyStep | TryMoveStep | DecisionStep;

export type LessonDefinition = {
  id: LessonId;
  order: number;
  chapter: ChapterId;
  titleKey: string;
  subtitleKey: string;
  steps: LessonStep[];
};

const HOME_POINTS = [1, 2, 3, 4, 5, 6] as const;

/** White has a big racing lead and no contact: a position worth doubling. */
const RACE_WHITE_AHEAD: CreatePositionOptions = {
  borneOff: { black: 8 },
  placements: [
    { point: 6, player: 'white', count: 4 },
    { point: 5, player: 'white', count: 4 },
    { point: 4, player: 'white', count: 3 },
    { point: 3, player: 'white', count: 2 },
    { point: 2, player: 'white', count: 2 },
    { point: 12, player: 'black', count: 3 },
    { point: 16, player: 'black', count: 2 },
    { point: 17, player: 'black', count: 2 },
  ],
};

/** Black is nearly off while White still has most of the board to cross. */
const BLACK_CRUSHING_LEAD: CreatePositionOptions = {
  borneOff: { black: 10 },
  placements: [
    { point: 24, player: 'white', count: 2 },
    { point: 20, player: 'white', count: 2 },
    { point: 13, player: 'white', count: 5 },
    { point: 8, player: 'white', count: 3 },
    { point: 6, player: 'white', count: 3 },
    { point: 22, player: 'black', count: 2 },
    { point: 23, player: 'black', count: 3 },
  ],
};

/** White is bearing off; black has borne off nothing and still has checkers in white's home board. */
const GAMMON_IN_SIGHT: CreatePositionOptions = {
  placements: [
    { point: 6, player: 'white', count: 2 },
    { point: 5, player: 'white', count: 2 },
    { point: 4, player: 'white', count: 1 },
    { point: 1, player: 'black', count: 5 },
    { point: 7, player: 'black', count: 5 },
    { point: 12, player: 'black', count: 5 },
  ],
  borneOff: { white: 10 },
};

export const LESSONS: LessonDefinition[] = [
  {
    id: 'goal-board',
    order: 1,
    chapter: 'foundations',
    titleKey: 'learn.lessons.goal_board.title',
    subtitleKey: 'learn.lessons.goal_board.subtitle',
    steps: [
      {
        id: 'goal-explain',
        kind: 'explain',
        titleKey: 'learn.lessons.goal_board.steps.explain.title',
        bodyKey: 'learn.lessons.goal_board.steps.explain.body',
        aids: { showPointNumbers: true },
        position: {
          placements: [
            { point: 5, player: 'white', count: 2 },
            { point: 3, player: 'white', count: 2 },
            { point: 2, player: 'white', count: 1 },
            { point: 20, player: 'black', count: 3 },
            { point: 22, player: 'black', count: 2 },
          ],
          borneOff: { white: 10, black: 10 },
          dice: [3, 2],
        },
        demoMoves: [
          { from: 3, to: BEAR_OFF },
          { from: 2, to: BEAR_OFF },
        ],
        emphasisPoints: [...HOME_POINTS],
      },
      {
        id: 'goal-home',
        kind: 'identify',
        titleKey: 'learn.lessons.goal_board.steps.home.title',
        bodyKey: 'learn.lessons.goal_board.steps.home.body',
        hintKey: 'learn.lessons.goal_board.steps.home.hint',
        praiseKey: 'learn.lessons.goal_board.steps.home.praise',
        aids: { showPointNumbers: true },
        position: { useStandardSetup: true },
        targets: [...HOME_POINTS],
        emphasisPoints: [...HOME_POINTS],
      },
      {
        id: 'goal-bar',
        kind: 'identify',
        titleKey: 'learn.lessons.goal_board.steps.bar.title',
        bodyKey: 'learn.lessons.goal_board.steps.bar.body',
        hintKey: 'learn.lessons.goal_board.steps.bar.hint',
        praiseKey: 'learn.lessons.goal_board.steps.bar.praise',
        aids: { showPointNumbers: true },
        position: { useStandardSetup: true },
        targets: [0],
        emphasisBar: true,
      },
      {
        id: 'goal-blot',
        kind: 'identify',
        titleKey: 'learn.quiz.blot.prompt',
        bodyKey: 'learn.lessons.goal_board.steps.blot.body',
        hintKey: 'learn.lessons.goal_board.steps.blot.body',
        praiseKey: 'learn.quiz.blot.b',
        aids: { showPointNumbers: true },
        position: {
          placements: [
            { point: 24, player: 'white', count: 2 },
            { point: 13, player: 'white', count: 4 },
            { point: 10, player: 'white', count: 1 },
            { point: 8, player: 'white', count: 3 },
            { point: 6, player: 'white', count: 5 },
            { point: 1, player: 'black', count: 2 },
            { point: 12, player: 'black', count: 5 },
            { point: 17, player: 'black', count: 3 },
            { point: 19, player: 'black', count: 5 },
          ],
        },
        targets: [10],
        emphasisPoints: [10],
      },
    ],
  },
  {
    id: 'direction-setup',
    order: 2,
    chapter: 'foundations',
    titleKey: 'learn.lessons.direction_setup.title',
    subtitleKey: 'learn.lessons.direction_setup.subtitle',
    steps: [
      {
        id: 'dir-explain',
        kind: 'explain',
        titleKey: 'learn.lessons.direction_setup.steps.explain.title',
        bodyKey: 'learn.lessons.direction_setup.steps.explain.body',
        aids: { showDirectionOverlay: true, showPointNumbers: true },
        position: { useStandardSetup: true, dice: [5, 2] },
        demoMoves: [
          { from: 13, to: 8 },
          { from: 8, to: 6 },
        ],
      },
      {
        id: 'dir-far',
        kind: 'identify',
        titleKey: 'learn.lessons.direction_setup.steps.far.title',
        bodyKey: 'learn.lessons.direction_setup.steps.far.body',
        hintKey: 'learn.lessons.direction_setup.steps.far.hint',
        praiseKey: 'learn.lessons.direction_setup.steps.far.praise',
        aids: { showDirectionOverlay: true, showPointNumbers: true },
        position: { useStandardSetup: true },
        targets: [24],
        emphasisPoints: [24],
      },
      {
        id: 'dir-home-stack',
        kind: 'identify',
        titleKey: 'learn.lessons.direction_setup.steps.home_stack.title',
        bodyKey: 'learn.lessons.direction_setup.steps.home_stack.body',
        hintKey: 'learn.lessons.direction_setup.steps.home_stack.hint',
        praiseKey: 'learn.lessons.direction_setup.steps.home_stack.praise',
        aids: { showDirectionOverlay: true, showPointNumbers: true },
        position: { useStandardSetup: true },
        targets: [6],
        emphasisPoints: [6],
      },
      {
        id: 'dir-opening',
        kind: 'decision',
        titleKey: 'learn.lessons.direction_setup.steps.opening.title',
        bodyKey: 'learn.lessons.direction_setup.steps.opening.body',
        hintKey: 'learn.lessons.direction_setup.steps.opening.praise',
        praiseKey: 'learn.lessons.direction_setup.steps.opening.praise',
        aids: { showPointNumbers: true },
        position: { useStandardSetup: true, dice: [5, 2] },
        openingDice: true,
        options: [
          {
            id: 'white',
            labelKey: 'game.match.white',
            correct: true,
          },
          {
            id: 'black',
            labelKey: 'game.match.black',
            correct: false,
            feedbackKey: 'learn.lessons.direction_setup.steps.opening.praise',
          },
          {
            id: 'reroll',
            labelKey: 'learn.lessons.direction_setup.steps.opening.reroll',
            correct: false,
            feedbackKey: 'learn.lessons.direction_setup.steps.opening.praise',
          },
        ],
      },
    ],
  },
  {
    id: 'moving-dice',
    order: 3,
    chapter: 'foundations',
    titleKey: 'learn.lessons.moving_dice.title',
    subtitleKey: 'learn.lessons.moving_dice.subtitle',
    steps: [
      {
        id: 'move-explain',
        kind: 'explain',
        titleKey: 'learn.lessons.moving_dice.steps.explain.title',
        bodyKey: 'learn.lessons.moving_dice.steps.explain.body',
        aids: { showPointNumbers: true, showMoveHints: true },
        position: {
          placements: [
            { point: 8, player: 'white', count: 1 },
            { point: 6, player: 'white', count: 1 },
          ],
          dice: [3, 1],
        },
        demoMoves: [
          { from: 8, to: 5 },
          { from: 6, to: 5 },
        ],
      },
      {
        id: 'move-blocked',
        kind: 'identify',
        titleKey: 'learn.lessons.moving_dice.steps.blocked.title',
        bodyKey: 'learn.lessons.moving_dice.steps.blocked.body',
        hintKey: 'learn.lessons.moving_dice.steps.blocked.hint',
        praiseKey: 'learn.lessons.moving_dice.steps.blocked.praise',
        aids: { showPointNumbers: true },
        position: {
          placements: [
            { point: 8, player: 'white', count: 1 },
            { point: 5, player: 'black', count: 2 },
          ],
          dice: [3, 1],
        },
        targets: [5],
        emphasisPoints: [5],
      },
      {
        id: 'move-two-dice',
        kind: 'tryMove',
        rollToStart: true,
        titleKey: 'learn.lessons.moving_dice.steps.two_dice.title',
        bodyKey: 'learn.lessons.moving_dice.steps.two_dice.body',
        hintKey: 'learn.lessons.moving_dice.steps.two_dice.hint',
        praiseKey: 'learn.lessons.moving_dice.steps.two_dice.praise',
        legalButWrongKey: 'learn.feedback.legal_but_wrong',
        aids: { showPointNumbers: true, showMoveHints: true },
        position: {
          placements: [
            { point: 8, player: 'white', count: 1 },
            { point: 6, player: 'white', count: 1 },
          ],
          dice: [3, 1],
        },
        acceptedMoves: [
          { from: 8, to: 5 },
          { from: 6, to: 5 },
        ],
        requiredMoveCount: 2,
      },
      {
        id: 'move-doubles',
        kind: 'tryMove',
        titleKey: 'learn.lessons.moving_dice.steps.doubles.title',
        bodyKey: 'learn.lessons.moving_dice.steps.doubles.body',
        hintKey: 'learn.lessons.moving_dice.steps.doubles.hint',
        praiseKey: 'learn.lessons.moving_dice.steps.doubles.praise',
        legalButWrongKey: 'learn.feedback.legal_but_wrong',
        aids: { showPointNumbers: true, showMoveHints: true },
        position: {
          placements: [{ point: 8, player: 'white', count: 4 }],
          dice: [2, 2],
        },
        acceptedMoves: [{ from: 8, to: 6 }],
        requiredMoveCount: 4,
      },
    ],
  },
  {
    id: 'hitting-bar',
    order: 4,
    chapter: 'foundations',
    titleKey: 'learn.lessons.hitting_bar.title',
    subtitleKey: 'learn.lessons.hitting_bar.subtitle',
    steps: [
      {
        id: 'hit-blot',
        kind: 'tryMove',
        titleKey: 'learn.lessons.hitting_bar.steps.hit.title',
        bodyKey: 'learn.lessons.hitting_bar.steps.hit.body',
        hintKey: 'learn.lessons.hitting_bar.steps.hit.hint',
        praiseKey: 'learn.lessons.hitting_bar.steps.hit.praise',
        legalButWrongKey: 'learn.feedback.legal_but_wrong',
        aids: { showPointNumbers: true, showMoveHints: true },
        position: {
          placements: [
            { point: 8, player: 'white', count: 1 },
            { point: 5, player: 'black', count: 1 },
          ],
          dice: [3, 1],
        },
        acceptedMoves: [{ from: 8, to: 5 }],
        emphasisPoints: [5],
      },
      {
        id: 'hit-enter',
        kind: 'tryMove',
        titleKey: 'learn.lessons.hitting_bar.steps.enter.title',
        bodyKey: 'learn.lessons.hitting_bar.steps.enter.body',
        hintKey: 'learn.lessons.hitting_bar.steps.enter.hint',
        praiseKey: 'learn.lessons.hitting_bar.steps.enter.praise',
        legalButWrongKey: 'learn.lessons.hitting_bar.steps.enter.wrong',
        aids: { showPointNumbers: true, showMoveHints: true },
        position: {
          bar: { white: 1 },
          dice: [4, 2],
        },
        acceptedMoves: [{ from: 0, to: 21 }],
        emphasisBar: true,
        emphasisPoints: [21],
      },
      {
        id: 'hit-priority',
        kind: 'decision',
        titleKey: 'learn.lessons.hitting_bar.steps.enter.title',
        bodyKey: 'learn.lessons.hitting_bar.steps.priority.body',
        hintKey: 'learn.quiz.bar.b',
        praiseKey: 'learn.quiz.bar.b',
        aids: { showPointNumbers: true },
        position: {
          bar: { white: 1 },
          placements: [
            { point: 8, player: 'white', count: 2 },
            { point: 5, player: 'black', count: 1 },
          ],
          dice: [3, 1],
        },
        emphasisBar: true,
        options: [
          {
            id: 'bar',
            labelKey: 'learn.lessons.hitting_bar.steps.enter.title',
            correct: true,
            afterSegments: [{ from: 0, to: 24, tone: 'engine' }],
          },
          {
            id: 'hit',
            labelKey: 'learn.lessons.hitting_bar.steps.hit.title',
            correct: false,
            feedbackKey: 'learn.quiz.bar.b',
          },
        ],
      },
    ],
  },
  {
    id: 'bearing-off',
    order: 5,
    chapter: 'foundations',
    titleKey: 'learn.lessons.bearing_off.title',
    subtitleKey: 'learn.lessons.bearing_off.subtitle',
    steps: [
      {
        id: 'bear-off',
        kind: 'tryMove',
        titleKey: 'learn.lessons.bearing_off.steps.try.title',
        bodyKey: 'learn.lessons.bearing_off.steps.try.body',
        hintKey: 'learn.lessons.bearing_off.steps.try.hint',
        praiseKey: 'learn.lessons.bearing_off.steps.try.praise',
        legalButWrongKey: 'learn.feedback.legal_but_wrong',
        aids: { showPointNumbers: true, showMoveHints: true },
        position: {
          placements: [
            { point: 6, player: 'white', count: 2 },
            { point: 3, player: 'white', count: 1 },
          ],
          borneOff: { white: 12 },
          dice: [3, 1],
        },
        acceptedMoves: [{ from: 3, to: BEAR_OFF }],
        emphasisPoints: [...HOME_POINTS],
      },
      {
        id: 'bear-overshoot',
        kind: 'tryMove',
        titleKey: 'learn.lessons.bearing_off.steps.overshoot.title',
        bodyKey: 'learn.lessons.bearing_off.steps.overshoot.body',
        hintKey: 'learn.lessons.bearing_off.steps.overshoot.hint',
        praiseKey: 'learn.lessons.bearing_off.steps.overshoot.praise',
        legalButWrongKey: 'learn.feedback.legal_but_wrong',
        aids: { showPointNumbers: true, showMoveHints: true },
        position: {
          placements: [
            { point: 3, player: 'white', count: 1 },
            { point: 2, player: 'white', count: 1 },
          ],
          borneOff: { white: 13 },
          dice: [5, 1],
        },
        acceptedMoves: [{ from: 3, to: BEAR_OFF }],
        emphasisPoints: [3],
      },
      {
        id: 'bear-gate',
        kind: 'decision',
        titleKey: 'learn.quiz.bear.prompt',
        bodyKey: 'learn.lessons.bearing_off.steps.gate.body',
        hintKey: 'learn.quiz.bear.c',
        praiseKey: 'learn.quiz.bear.c',
        aids: { showPointNumbers: true },
        position: {
          placements: [
            { point: 8, player: 'white', count: 1 },
            { point: 3, player: 'white', count: 2 },
          ],
          borneOff: { white: 12 },
          dice: [3, 2],
        },
        options: [
          {
            id: 'bring-home',
            labelKey: 'learn.lessons.bearing_off.steps.gate.opt_home',
            correct: true,
            afterSegments: [{ from: 8, to: 5, tone: 'engine' }],
          },
          {
            id: 'bear-now',
            labelKey: 'learn.lessons.bearing_off.steps.gate.opt_bear',
            correct: false,
            feedbackKey: 'learn.quiz.bear.c',
          },
        ],
      },
    ],
  },
  {
    id: 'pip-count',
    order: 6,
    chapter: 'reading',
    titleKey: 'learn.lessons.pip_count.title',
    subtitleKey: 'learn.lessons.pip_count.subtitle',
    steps: [
      {
        id: 'pip-explain',
        kind: 'explain',
        titleKey: 'learn.lessons.pip_count.steps.explain.title',
        bodyKey: 'learn.lessons.pip_count.steps.explain.body',
        aids: { showPointNumbers: true },
        showPips: true,
        position: {
          placements: [
            { point: 13, player: 'white', count: 2 },
            { point: 6, player: 'white', count: 4 },
            { point: 5, player: 'white', count: 4 },
            { point: 12, player: 'black', count: 5 },
            { point: 17, player: 'black', count: 5 },
            { point: 19, player: 'black', count: 5 },
          ],
          borneOff: { white: 5 },
          dice: [6, 1],
        },
        demoMoves: [{ from: 13, to: 7 }],
      },
      {
        id: 'pip-ahead',
        kind: 'identify',
        titleKey: 'learn.lessons.pip_count.steps.ahead.title',
        bodyKey: 'learn.lessons.pip_count.steps.ahead.body',
        hintKey: 'learn.lessons.pip_count.steps.ahead.hint',
        praiseKey: 'learn.lessons.pip_count.steps.ahead.praise',
        aids: { showPointNumbers: true },
        showPips: true,
        position: {
          placements: [
            { point: 6, player: 'white', count: 5 },
            { point: 5, player: 'white', count: 3 },
            { point: 13, player: 'white', count: 2 },
            { point: 1, player: 'black', count: 2 },
            { point: 12, player: 'black', count: 5 },
            { point: 17, player: 'black', count: 3 },
            { point: 19, player: 'black', count: 5 },
          ],
          borneOff: { white: 5 },
        },
        targets: [6, 5, 13],
        emphasisPoints: [6, 5, 13],
      },
      {
        id: 'pip-behind',
        kind: 'identify',
        titleKey: 'learn.lessons.pip_count.steps.behind.title',
        bodyKey: 'learn.lessons.pip_count.steps.behind.body',
        hintKey: 'learn.lessons.pip_count.steps.behind.hint',
        praiseKey: 'learn.lessons.pip_count.steps.behind.praise',
        aids: { showPointNumbers: true },
        showPips: true,
        position: {
          placements: [
            { point: 6, player: 'white', count: 5 },
            { point: 5, player: 'white', count: 3 },
            { point: 13, player: 'white', count: 2 },
            { point: 1, player: 'black', count: 2 },
            { point: 12, player: 'black', count: 5 },
            { point: 17, player: 'black', count: 3 },
            { point: 19, player: 'black', count: 5 },
          ],
          borneOff: { white: 5 },
        },
        targets: [1, 12, 17, 19],
        emphasisPoints: [1, 12, 17, 19],
      },
      {
        id: 'pip-race-move',
        kind: 'tryMove',
        titleKey: 'learn.lessons.pip_count.steps.race.title',
        bodyKey: 'learn.lessons.pip_count.steps.race.body',
        hintKey: 'learn.lessons.pip_count.steps.race.body',
        praiseKey: 'learn.lessons.pip_count.steps.race.praise',
        legalButWrongKey: 'learn.feedback.legal_but_wrong',
        aids: { showPointNumbers: true, showMoveHints: true },
        showPips: true,
        position: {
          placements: [
            { point: 13, player: 'white', count: 1 },
            { point: 8, player: 'white', count: 1 },
            { point: 6, player: 'white', count: 4 },
            { point: 5, player: 'white', count: 4 },
            { point: 12, player: 'black', count: 5 },
            { point: 17, player: 'black', count: 5 },
            { point: 19, player: 'black', count: 5 },
          ],
          borneOff: { white: 5 },
          dice: [6, 5],
        },
        acceptedMoves: [
          { from: 13, to: 7 },
          { from: 8, to: 3 },
        ],
        requiredMoveCount: 2,
      },
    ],
  },
  {
    id: 'strategies',
    order: 7,
    chapter: 'reading',
    titleKey: 'learn.lessons.strategies.title',
    subtitleKey: 'learn.lessons.strategies.subtitle',
    steps: [
      {
        id: 'strat-running',
        kind: 'explain',
        titleKey: 'game.strategy.label.running',
        strategy: 'running',
        bodyKey: 'learn.lessons.strategies.steps.running.body',
        aids: { showPointNumbers: true },
        showPips: true,
        position: {
          placements: [
            { point: 6, player: 'white', count: 4 },
            { point: 5, player: 'white', count: 3 },
            { point: 8, player: 'white', count: 2 },
            { point: 13, player: 'white', count: 2 },
            { point: 1, player: 'black', count: 2 },
            { point: 12, player: 'black', count: 4 },
            { point: 17, player: 'black', count: 3 },
            { point: 19, player: 'black', count: 3 },
            { point: 20, player: 'black', count: 3 },
          ],
          borneOff: { white: 4 },
          dice: [5, 2],
        },
        demoMoves: [{ from: 13, to: 8 }, { from: 8, to: 6 }],
        emphasisPoints: [6, 5, 8],
      },
      {
        id: 'strat-blitz',
        kind: 'explain',
        titleKey: 'game.strategy.label.blitz',
        strategy: 'blitz',
        bodyKey: 'learn.lessons.strategies.steps.blitz.body',
        aids: { showPointNumbers: true },
        position: {
          placements: [
            { point: 6, player: 'white', count: 2 },
            { point: 5, player: 'white', count: 2 },
            { point: 4, player: 'white', count: 2 },
            { point: 8, player: 'white', count: 2 },
            { point: 13, player: 'white', count: 5 },
            { point: 24, player: 'white', count: 2 },
            { point: 7, player: 'black', count: 1 },
            { point: 12, player: 'black', count: 5 },
            { point: 17, player: 'black', count: 3 },
            { point: 19, player: 'black', count: 3 },
            { point: 21, player: 'black', count: 2 },
          ],
          bar: { black: 1 },
          dice: [5, 1],
        },
        demoMoves: [{ from: 8, to: 7 }, { from: 13, to: 8 }],
        emphasisPoints: [6, 5, 4],
        emphasisBar: true,
      },
      {
        id: 'strat-prime',
        kind: 'explain',
        titleKey: 'game.strategy.label.priming',
        strategy: 'priming',
        bodyKey: 'learn.lessons.strategies.steps.prime.body',
        aids: { showPointNumbers: true },
        position: {
          placements: [
            { point: 6, player: 'white', count: 2 },
            { point: 5, player: 'white', count: 2 },
            { point: 4, player: 'white', count: 2 },
            { point: 3, player: 'white', count: 2 },
            { point: 8, player: 'white', count: 3 },
            { point: 13, player: 'white', count: 4 },
            { point: 24, player: 'black', count: 2 },
            { point: 23, player: 'black', count: 2 },
            { point: 20, player: 'black', count: 3 },
            { point: 19, player: 'black', count: 3 },
            { point: 12, player: 'black', count: 3 },
            { point: 1, player: 'black', count: 2 },
          ],
          dice: [6, 1],
        },
        demoMoves: [{ from: 13, to: 7 }, { from: 8, to: 7 }],
        emphasisPoints: [6, 5, 4, 3],
      },
      {
        id: 'strat-holding',
        kind: 'explain',
        titleKey: 'game.strategy.label.holding',
        bodyKey: 'learn.lessons.strategies.steps.holding.body',
        strategy: 'holding',
        aids: { showPointNumbers: true },
        position: {
          placements: [
            { point: 20, player: 'white', count: 2 },
            { point: 13, player: 'white', count: 4 },
            { point: 8, player: 'white', count: 3 },
            { point: 6, player: 'white', count: 4 },
            { point: 5, player: 'white', count: 2 },
            { point: 19, player: 'black', count: 3 },
            { point: 21, player: 'black', count: 2 },
            { point: 22, player: 'black', count: 2 },
            { point: 18, player: 'black', count: 3 },
            { point: 12, player: 'black', count: 3 },
            { point: 7, player: 'black', count: 2 },
          ],
          dice: [4, 3],
        },
        demoMoves: [{ from: 13, to: 9 }, { from: 9, to: 6 }],
        emphasisPoints: [20],
      },
      {
        id: 'strat-backgame',
        kind: 'explain',
        titleKey: 'game.strategy.label.backgame',
        bodyKey: 'learn.lessons.strategies.steps.backgame.body',
        strategy: 'backgame',
        aids: { showPointNumbers: true },
        position: {
          placements: [
            { point: 24, player: 'white', count: 2 },
            { point: 22, player: 'white', count: 2 },
            { point: 13, player: 'white', count: 3 },
            { point: 8, player: 'white', count: 2 },
            { point: 6, player: 'white', count: 3 },
            { point: 5, player: 'white', count: 3 },
            { point: 19, player: 'black', count: 3 },
            { point: 20, player: 'black', count: 3 },
            { point: 21, player: 'black', count: 2 },
            { point: 18, player: 'black', count: 2 },
            { point: 17, player: 'black', count: 2 },
            { point: 7, player: 'black', count: 3 },
          ],
          dice: [5, 2],
        },
        demoMoves: [{ from: 13, to: 8 }, { from: 8, to: 6 }],
        emphasisPoints: [24, 22],
      },
      {
        id: 'strat-identify',
        kind: 'identify',
        strategy: 'priming',
        titleKey: 'learn.lessons.strategies.steps.identify.title',
        bodyKey: 'learn.lessons.strategies.steps.identify.body',
        hintKey: 'learn.lessons.strategies.steps.identify.hint',
        praiseKey: 'learn.lessons.strategies.steps.identify.praise',
        aids: { showPointNumbers: true },
        position: {
          placements: [
            { point: 6, player: 'white', count: 2 },
            { point: 5, player: 'white', count: 2 },
            { point: 4, player: 'white', count: 2 },
            { point: 3, player: 'white', count: 2 },
            { point: 8, player: 'white', count: 3 },
            { point: 13, player: 'white', count: 4 },
            { point: 24, player: 'black', count: 2 },
            { point: 23, player: 'black', count: 2 },
            { point: 20, player: 'black', count: 3 },
            { point: 19, player: 'black', count: 3 },
            { point: 12, player: 'black', count: 3 },
            { point: 1, player: 'black', count: 2 },
          ],
        },
        targets: [6, 5, 4, 3],
        emphasisPoints: [6, 5, 4, 3],
      },
      {
        id: 'strat-extend-prime',
        kind: 'tryMove',
        strategy: 'priming',
        titleKey: 'learn.lessons.strategies.steps.extend.title',
        bodyKey: 'learn.lessons.strategies.steps.extend.body',
        hintKey: 'learn.lessons.strategies.steps.extend.body',
        praiseKey: 'learn.quiz.strat_prime.b',
        legalButWrongKey: 'learn.feedback.legal_but_wrong',
        aids: { showPointNumbers: true, showMoveHints: true },
        position: {
          placements: [
            { point: 6, player: 'white', count: 2 },
            { point: 5, player: 'white', count: 2 },
            { point: 4, player: 'white', count: 2 },
            { point: 3, player: 'white', count: 2 },
            { point: 8, player: 'white', count: 3 },
            { point: 13, player: 'white', count: 4 },
            { point: 24, player: 'black', count: 2 },
            { point: 23, player: 'black', count: 2 },
            { point: 20, player: 'black', count: 3 },
            { point: 19, player: 'black', count: 3 },
            { point: 12, player: 'black', count: 3 },
            { point: 1, player: 'black', count: 2 },
          ],
          dice: [6, 1],
        },
        acceptedMoves: [
          { from: 13, to: 7 },
          { from: 8, to: 7 },
        ],
        requiredMoveCount: 2,
      },
    ],
  },
  {
    id: 'doubling-cube',
    order: 8,
    chapter: 'stakes',
    titleKey: 'learn.lessons.doubling_cube.title',
    subtitleKey: 'learn.lessons.doubling_cube.subtitle',
    steps: [
      {
        id: 'cube-what',
        kind: 'explain',
        titleKey: 'learn.lessons.doubling_cube.steps.what.title',
        bodyKey: 'learn.lessons.doubling_cube.steps.what.body',
        cube: { value: 1, owner: 'center' },
        position: { useStandardSetup: true },
      },
      {
        id: 'cube-offer',
        kind: 'decision',
        titleKey: 'learn.lessons.doubling_cube.steps.offer.title',
        bodyKey: 'learn.lessons.doubling_cube.steps.offer.prompt',
        hintKey: 'game.money.rules',
        praiseKey: 'learn.lessons.doubling_cube.steps.offer.praise',
        showPips: true,
        cube: { value: 1, owner: 'center' },
        position: RACE_WHITE_AHEAD,
        options: [
          {
            id: 'double',
            labelKey: 'game.match.double',
            correct: true,
            afterCube: { value: 2, owner: 'black' },
          },
          {
            id: 'roll',
            labelKey: 'game.controls.roll_dice',
            correct: false,
            feedbackKey: 'game.cube_tutor.missed_double',
          },
        ],
      },
      {
        id: 'cube-take-pass',
        kind: 'decision',
        titleKey: 'learn.lessons.doubling_cube.steps.take_pass.title',
        bodyKey: 'learn.lessons.doubling_cube.steps.take_pass.prompt',
        hintKey: 'learn.lessons.doubling_cube.steps.take_pass.body',
        praiseKey: 'learn.quiz.cube_pass.b',
        showPips: true,
        cube: { value: 1, owner: 'center', pendingOffer: 'black' },
        position: BLACK_CRUSHING_LEAD,
        options: [
          {
            id: 'pass',
            labelKey: 'game.match.drop',
            correct: true,
          },
          {
            id: 'take',
            labelKey: 'game.match.accept',
            correct: false,
            feedbackKey: 'game.cube_tutor.wrong_take',
          },
        ],
      },
      {
        id: 'cube-own',
        kind: 'decision',
        titleKey: 'learn.lessons.doubling_cube.steps.own.title',
        bodyKey: 'learn.lessons.doubling_cube.steps.own.prompt',
        hintKey: 'learn.lessons.doubling_cube.steps.own.body',
        praiseKey: 'learn.lessons.doubling_cube.steps.own.body',
        cube: { value: 2, owner: 'black' },
        position: RACE_WHITE_AHEAD,
        options: [
          {
            id: 'owner',
            labelKey: 'game.match.black',
            correct: true,
            afterCube: { value: 4, owner: 'white' },
          },
          {
            id: 'either',
            labelKey: 'learn.lessons.doubling_cube.steps.own.opt_either',
            correct: false,
            feedbackKey: 'learn.lessons.doubling_cube.steps.own.body',
          },
        ],
      },
      {
        id: 'cube-gammon',
        kind: 'decision',
        titleKey: 'learn.lessons.doubling_cube.steps.gammon.title',
        bodyKey: 'learn.lessons.doubling_cube.steps.gammon.prompt',
        hintKey: 'learn.quiz.cube_pass.b',
        praiseKey: 'learn.lessons.doubling_cube.steps.gammon.body',
        cube: { value: 2, owner: 'white' },
        emphasisPoints: [1],
        position: GAMMON_IN_SIGHT,
        options: [
          {
            id: 'play-gammon',
            labelKey: 'learn.lessons.doubling_cube.steps.gammon.opt_play',
            correct: true,
          },
          {
            id: 'redouble',
            labelKey: 'game.match.beaver',
            correct: false,
            feedbackKey: 'learn.quiz.cube_pass.b',
          },
        ],
      },
    ],
  },
  {
    id: 'match-play',
    order: 9,
    chapter: 'stakes',
    titleKey: 'learn.lessons.match_play.title',
    subtitleKey: 'learn.lessons.match_play.subtitle',
    steps: [
      {
        id: 'match-what',
        kind: 'explain',
        titleKey: 'learn.lessons.match_play.steps.what.title',
        bodyKey: 'learn.lessons.match_play.steps.what.body',
        matchHud: { you: 2, opponent: 1, target: 5 },
        cube: { value: 1, owner: 'center' },
        position: { useStandardSetup: true },
      },
      {
        id: 'match-crawford',
        kind: 'decision',
        titleKey: 'learn.lessons.match_play.steps.crawford.title',
        bodyKey: 'learn.lessons.match_play.steps.crawford.prompt',
        hintKey: 'learn.lessons.match_play.steps.crawford.body',
        praiseKey: 'learn.lessons.match_play.steps.crawford.body',
        matchHud: { you: 4, opponent: 2, target: 5, crawford: true },
        cube: { value: 1, unavailable: true },
        position: { useStandardSetup: true },
        options: [
          {
            id: 'locked',
            labelKey: 'learn.quiz.crawford.a',
            correct: true,
          },
          {
            id: 'leader',
            labelKey: 'learn.lessons.match_play.steps.crawford.opt_leader',
            correct: false,
            feedbackKey: 'game.match.crawford',
          },
        ],
      },
      {
        id: 'match-dead-cube',
        kind: 'decision',
        titleKey: 'learn.lessons.match_play.steps.dead_cube.title',
        bodyKey: 'learn.lessons.match_play.steps.dead_cube.prompt',
        hintKey: 'learn.lessons.match_play.steps.dead_cube.praise',
        praiseKey: 'learn.lessons.match_play.steps.dead_cube.praise',
        matchHud: { you: 3, opponent: 4, target: 5, postCrawford: true },
        cube: { value: 1, owner: 'center' },
        position: RACE_WHITE_AHEAD,
        options: [
          {
            id: 'double-now',
            labelKey: 'game.match.double',
            correct: true,
            afterCube: { value: 2, owner: 'black' },
          },
          {
            id: 'wait',
            labelKey: 'game.controls.roll_dice',
            correct: false,
            feedbackKey: 'learn.lessons.match_play.steps.dead_cube.praise',
          },
        ],
      },
      {
        id: 'match-start',
        kind: 'tryMove',
        titleKey: 'learn.lessons.match_play.steps.start.title',
        bodyKey: 'learn.lessons.match_play.steps.start.prompt',
        hintKey: 'learn.lessons.match_play.steps.start.prompt',
        praiseKey: 'learn.graduation.quiz_done',
        legalButWrongKey: 'learn.feedback.legal_but_wrong',
        aids: { showPointNumbers: true, showMoveHints: true },
        matchHud: { you: 4, opponent: 4, target: 5, postCrawford: true },
        cube: { value: 1, owner: 'center' },
        position: {
          placements: [
            { point: 6, player: 'white', count: 1 },
            { point: 1, player: 'white', count: 1 },
            { point: 24, player: 'black', count: 3 },
          ],
          borneOff: { white: 13, black: 12 },
          dice: [6, 1],
        },
        acceptedMoves: [
          { from: 6, to: BEAR_OFF },
          { from: 1, to: BEAR_OFF },
        ],
        requiredMoveCount: 2,
      },
    ],
  },
  {
    id: 'app-tools',
    order: 10,
    chapter: 'stakes',
    titleKey: 'learn.lessons.app_tools.title',
    subtitleKey: 'learn.lessons.app_tools.subtitle',
    steps: [
      {
        id: 'tools-hint',
        kind: 'decision',
        titleKey: 'learn.lessons.app_tools.steps.hint.title',
        bodyKey: 'learn.lessons.app_tools.steps.hint.prompt',
        praiseKey: 'learn.lessons.app_tools.steps.hint.body',
        aids: { showPointNumbers: true },
        position: {
          placements: [
            { point: 8, player: 'white', count: 1 },
            { point: 6, player: 'white', count: 1 },
            { point: 5, player: 'black', count: 1 },
          ],
          dice: [3, 1],
        },
        options: [
          {
            id: 'preview-hint',
            labelKey: 'game.hint.button',
            correct: true,
            afterSegments: [
              { from: 8, to: 5, tone: 'engine' },
              { from: 6, to: 5, tone: 'engine' },
            ],
          },
          {
            id: 'guess',
            labelKey: 'learn.lessons.app_tools.steps.hint.opt_guess',
            correct: false,
            feedbackKey: 'game.hint.button_a11y',
          },
        ],
      },
      {
        id: 'tools-tutor',
        kind: 'decision',
        titleKey: 'learn.lessons.app_tools.steps.tutor.title',
        bodyKey: 'learn.lessons.app_tools.steps.tutor.prompt',
        hintKey: 'game.tutor.take_back_a11y',
        praiseKey: 'learn.lessons.app_tools.steps.tutor.body',
        aids: { showPointNumbers: true },
        position: {
          placements: [
            { point: 8, player: 'white', count: 2 },
            { point: 6, player: 'white', count: 2 },
            { point: 5, player: 'black', count: 1 },
          ],
          dice: [3, 1],
        },
        previewSegments: [
          { from: 8, to: 7, tone: 'mine' },
          { from: 6, to: 3, tone: 'mine' },
          { from: 8, to: 5, tone: 'engine' },
          { from: 6, to: 5, tone: 'engine' },
        ],
        options: [
          {
            id: 'take-back',
            labelKey: 'game.tutor.take_back',
            correct: true,
            afterSegments: [
              { from: 8, to: 5, tone: 'engine' },
              { from: 6, to: 5, tone: 'engine' },
            ],
          },
          {
            id: 'keep',
            labelKey: 'game.tutor.keep',
            correct: false,
            feedbackKey: 'game.tutor.take_back_retry_a11y',
          },
        ],
      },
      {
        id: 'tools-history',
        kind: 'tryMove',
        titleKey: 'learn.lessons.app_tools.steps.history.title',
        bodyKey: 'learn.lessons.app_tools.steps.history.prompt',
        hintKey: 'game.controls.undo_a11y',
        praiseKey: 'learn.lessons.app_tools.steps.history.body',
        legalButWrongKey: 'learn.feedback.legal_but_wrong',
        aids: { showPointNumbers: true, showMoveHints: true },
        practiceUndo: true,
        position: {
          placements: [
            { point: 8, player: 'white', count: 2 },
            { point: 6, player: 'white', count: 3 },
          ],
          borneOff: { white: 10 },
          dice: [3, 1],
        },
        acceptedMoves: [
          { from: 8, to: 5 },
          { from: 6, to: 5 },
        ],
        requiredMoveCount: 2,
      },
      {
        id: 'tools-levels',
        kind: 'explain',
        titleKey: 'learn.lessons.app_tools.steps.levels.title',
        bodyKey: 'learn.lessons.app_tools.steps.levels.body',
        position: { useStandardSetup: true },
      },
    ],
  },
];

type QuizOption = {
  id: string;
  labelKey: string;
  correct: boolean;
};

export type QuizQuestion = {
  id: string;
  promptKey: string;
  options: QuizOption[];
  position: CreatePositionOptions;
  aids?: LessonAids;
  cube?: LessonCubeVisual;
  matchHud?: LessonMatchHud;
  showPips?: boolean;
};

export const GRADUATION_QUIZ: QuizQuestion[] = [
  {
    id: 'bar',
    promptKey: 'learn.quiz.bar.prompt',
    position: {
      bar: { white: 1 },
      placements: [
        { point: 8, player: 'white', count: 2 },
        { point: 6, player: 'white', count: 5 },
      ],
      dice: [4, 2],
    },
    aids: { showPointNumbers: true },
    options: [
      { id: 'a', labelKey: 'learn.quiz.bar.a', correct: false },
      { id: 'b', labelKey: 'learn.quiz.bar.b', correct: true },
      { id: 'c', labelKey: 'learn.quiz.bar.c', correct: false },
    ],
  },
  {
    id: 'blot',
    promptKey: 'learn.quiz.blot.prompt',
    position: {
      placements: [
        { point: 10, player: 'white', count: 1 },
        { point: 8, player: 'white', count: 3 },
        { point: 6, player: 'white', count: 5 },
      ],
    },
    aids: { showPointNumbers: true },
    options: [
      { id: 'a', labelKey: 'learn.quiz.blot.a', correct: false },
      { id: 'b', labelKey: 'learn.quiz.blot.b', correct: true },
      { id: 'c', labelKey: 'learn.quiz.blot.c', correct: false },
    ],
  },
  {
    id: 'bear',
    promptKey: 'learn.quiz.bear.prompt',
    position: {
      placements: [
        { point: 6, player: 'white', count: 3 },
        { point: 4, player: 'white', count: 2 },
        { point: 2, player: 'white', count: 2 },
      ],
      borneOff: { white: 8 },
    },
    aids: { showPointNumbers: true },
    options: [
      { id: 'a', labelKey: 'learn.quiz.bear.a', correct: false },
      { id: 'b', labelKey: 'learn.quiz.bear.b', correct: false },
      { id: 'c', labelKey: 'learn.quiz.bear.c', correct: true },
    ],
  },
  {
    id: 'pip-ahead',
    promptKey: 'learn.quiz.pip_ahead.prompt',
    showPips: true,
    position: {
      placements: [
        { point: 6, player: 'white', count: 5 },
        { point: 5, player: 'white', count: 5 },
        { point: 10, player: 'white', count: 3 },
        { point: 13, player: 'black', count: 6 },
        { point: 15, player: 'black', count: 3 },
      ],
      borneOff: { white: 2, black: 6 },
    },
    aids: { showPointNumbers: true },
    options: [
      { id: 'a', labelKey: 'learn.quiz.pip_ahead.a', correct: false },
      { id: 'b', labelKey: 'learn.quiz.pip_ahead.b', correct: true },
      { id: 'c', labelKey: 'learn.quiz.pip_ahead.c', correct: false },
    ],
  },
  {
    id: 'pip-meaning',
    promptKey: 'learn.quiz.pip_meaning.prompt',
    position: { useStandardSetup: true },
    aids: { showDirectionOverlay: true, showPointNumbers: true },
    options: [
      { id: 'a', labelKey: 'learn.quiz.pip_meaning.a', correct: true },
      { id: 'b', labelKey: 'learn.quiz.pip_meaning.b', correct: false },
      { id: 'c', labelKey: 'learn.quiz.pip_meaning.c', correct: false },
    ],
  },
  {
    id: 'strat-prime',
    promptKey: 'learn.quiz.strat_prime.prompt',
    position: {
      placements: [
        { point: 7, player: 'white', count: 2 },
        { point: 6, player: 'white', count: 2 },
        { point: 5, player: 'white', count: 2 },
        { point: 4, player: 'white', count: 2 },
        { point: 3, player: 'white', count: 2 },
        { point: 24, player: 'black', count: 2 },
      ],
    },
    aids: { showPointNumbers: true },
    options: [
      { id: 'a', labelKey: 'learn.quiz.strat_prime.a', correct: false },
      { id: 'b', labelKey: 'learn.quiz.strat_prime.b', correct: true },
      { id: 'c', labelKey: 'learn.quiz.strat_prime.c', correct: false },
    ],
  },
  {
    id: 'strat-blitz',
    promptKey: 'learn.quiz.strat_blitz.prompt',
    position: {
      placements: [
        { point: 6, player: 'white', count: 2 },
        { point: 5, player: 'white', count: 2 },
        { point: 4, player: 'white', count: 2 },
        { point: 8, player: 'white', count: 2 },
        { point: 3, player: 'black', count: 1 },
      ],
    },
    aids: { showPointNumbers: true },
    options: [
      { id: 'a', labelKey: 'learn.quiz.strat_blitz.a', correct: true },
      { id: 'b', labelKey: 'learn.quiz.strat_blitz.b', correct: false },
      { id: 'c', labelKey: 'learn.quiz.strat_blitz.c', correct: false },
    ],
  },
  {
    id: 'cube-pass',
    promptKey: 'learn.quiz.cube_pass.prompt',
    cube: { value: 1, pendingOffer: 'black' },
    position: BLACK_CRUSHING_LEAD,
    options: [
      { id: 'a', labelKey: 'learn.quiz.cube_pass.a', correct: false },
      { id: 'b', labelKey: 'learn.quiz.cube_pass.b', correct: true },
      { id: 'c', labelKey: 'learn.quiz.cube_pass.c', correct: false },
    ],
  },
  {
    id: 'crawford',
    promptKey: 'learn.quiz.crawford.prompt',
    matchHud: { you: 4, opponent: 2, target: 5, crawford: true },
    cube: { value: 1, unavailable: true },
    position: { useStandardSetup: true },
    options: [
      { id: 'a', labelKey: 'learn.quiz.crawford.a', correct: true },
      { id: 'b', labelKey: 'learn.quiz.crawford.b', correct: false },
      { id: 'c', labelKey: 'learn.quiz.crawford.c', correct: false },
    ],
  },
];

export function getLesson(id: string): LessonDefinition | undefined {
  return LESSONS.find(lesson => lesson.id === id);
}

export function isLessonId(id: string): id is LessonId {
  return (LESSON_IDS as readonly string[]).includes(id);
}
