import assert from 'node:assert/strict';
import { decodeBoardField, encodeBoardField, isLegalVisibleBoard } from '../../src/lib/board-vision/board-field';
import { parseVlmBoardText } from '../../src/lib/board-vision/vlm/parse';
import { BOARD_VLM_PROMPT, BOARD_VLM_UNREADABLE } from '../../src/lib/board-vision/vlm/prompt';
import { createInitialState } from '../../src/lib/game/constants';

const opening = encodeBoardField({
  points: createInitialState('vs-human').points,
  bar: createInitialState('vs-human').bar,
});

assert.equal(opening.length, 26);
assert.ok(isLegalVisibleBoard(decodeBoardField(opening)!));
assert.equal(parseVlmBoardText(`prefix ${opening} suffix`).ok, true);
assert.deepEqual(parseVlmBoardText(BOARD_VLM_UNREADABLE), { ok: false, reason: 'unreadable' });
assert.match(BOARD_VLM_PROMPT, /26 characters/);
process.stdout.write('board-vision-vlm schema checks passed\n');
