import type { BoardObservation } from '../types';
import { decodeBoardField, isLegalVisibleBoard } from '../board-field';
import { BOARD_VLM_UNREADABLE } from './prompt';

export type VlmParseResult
  = { ok: true; observation: BoardObservation }
    | { ok: false; reason: 'unreadable' | 'invalid' };

/** Pull the first legal 26-character board field out of free-form model text. */
export function parseVlmBoardText(text: string): VlmParseResult {
  const trimmed = text.trim();
  if (!trimmed || trimmed.toUpperCase().includes(BOARD_VLM_UNREADABLE))
    return { ok: false, reason: 'unreadable' };
  const match = trimmed.match(/[a-o-]{26}/i);
  if (!match)
    return { ok: false, reason: 'invalid' };
  const counts = decodeBoardField(match[0]!);
  if (!counts || !isLegalVisibleBoard(counts))
    return { ok: false, reason: 'invalid' };
  return {
    ok: true,
    observation: {
      points: counts.points,
      bar: counts.bar,
      checkers: [],
      reviewRequired: true,
    },
  };
}
