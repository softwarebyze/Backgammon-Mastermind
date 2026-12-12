import type { BoardPoint, Player } from '@/lib/game/types';

/** XGID board field: black bar, points 1–24, white bar. */
export type BoardFieldCounts = {
  points: BoardPoint[];
  bar: Record<Player, number>;
};

const token = (count: number, white: boolean) => (count ? String.fromCharCode((white ? 64 : 96) + count) : '-');

/** Encode on-board and bar checkers into the 26-character XGID board field. */
export function encodeBoardField(counts: BoardFieldCounts): string {
  return token(counts.bar.black, false)
    + counts.points.slice(1).map(point => token(point.count, point.player === 'white')).join('')
    + token(counts.bar.white, true);
}

/** Parse a 26-character XGID board field. Returns null when the string is malformed. */
export function decodeBoardField(raw: string): BoardFieldCounts | null {
  const field = raw.trim();
  if (!/^[a-o-]{26}$/i.test(field))
    return null;
  if (!/^[-a-o]$/.test(field[0]!) || !/^[-A-O]$/.test(field[25]!))
    return null;
  const points: BoardPoint[] = Array.from({ length: 25 }, () => ({ player: null, count: 0 }));
  const bar = {
    black: field[0] === '-' ? 0 : field.charCodeAt(0) - 96,
    white: field[25] === '-' ? 0 : field.charCodeAt(25) - 64,
  };
  for (let i = 1; i <= 24; i++) {
    const char = field[i]!;
    points[i] = char === '-'
      ? { player: null, count: 0 }
      : { player: char === char.toUpperCase() ? 'white' : 'black', count: char.toLowerCase().charCodeAt(0) - 96 };
  }
  return { points, bar };
}

/** Visible checkers on points and bar. Borne-off pieces are never inferred from a photo. */
export function boardFieldTotals(counts: BoardFieldCounts): Record<Player, number> {
  const totals = { ...counts.bar };
  for (const point of counts.points) {
    if (point.player)
      totals[point.player] += point.count;
  }
  return totals;
}

/** Reject incomplete or overfull sides so a bad model string cannot invent borne-off checkers. */
export function isLegalVisibleBoard(counts: BoardFieldCounts): boolean {
  const totals = boardFieldTotals(counts);
  return totals.white <= 15 && totals.black <= 15 && totals.white + totals.black > 0
    && counts.bar.white >= 0 && counts.bar.black >= 0
    && counts.points.every(point => point.count >= 0 && point.count <= 15 && (point.count === 0) === (point.player === null));
}
