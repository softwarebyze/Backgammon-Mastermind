/** Fixed offline prompt. The answer is only the 26-character XGID board field. */
export const BOARD_VLM_PROMPT = [
  'Read this backgammon board photo.',
  'Reply with exactly 26 characters: black bar, points 1-24, white bar.',
  'Use a-o for black stacks, A-O for white stacks, and - for empty.',
  'Do not invent borne-off checkers, dice, cube, or who is on roll.',
  'If the board is unreadable, reply with UNREADABLE.',
].join(' ');

export const BOARD_VLM_UNREADABLE = 'UNREADABLE';
