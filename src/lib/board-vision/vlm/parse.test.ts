import { createInitialState } from '@/lib/game/constants';
import { encodeBoardField } from '../board-field';
import { parseVlmBoardText } from './parse';

const opening = encodeBoardField({
  points: createInitialState('vs-human').points,
  bar: createInitialState('vs-human').bar,
});

it('accepts a bare board field and marks review required', () => {
  const parsed = parseVlmBoardText(opening);
  expect(parsed.ok).toBe(true);
  if (!parsed.ok)
    return;
  expect(parsed.observation.reviewRequired).toBe(true);
  expect(parsed.observation.bar).toEqual({ white: 0, black: 0 });
  expect(parsed.observation.points[13]).toEqual({ player: 'white', count: 5 });
});

it('extracts the field from noisy model prose', () => {
  const parsed = parseVlmBoardText(`Here is the board:\n${opening}\nThanks`);
  expect(parsed.ok).toBe(true);
});

it('declines unreadable and illegal outputs instead of inventing a position', () => {
  expect(parseVlmBoardText('UNREADABLE')).toEqual({ ok: false, reason: 'unreadable' });
  expect(parseVlmBoardText('no board here')).toEqual({ ok: false, reason: 'invalid' });
  expect(parseVlmBoardText('--------------------------')).toEqual({ ok: false, reason: 'invalid' });
});
