import { createInitialState } from '@/lib/game/constants';
import { exportXgid, parseXgid } from '@/lib/positions/xgid';
import { boardFieldTotals, decodeBoardField, encodeBoardField, isLegalVisibleBoard } from './board-field';

it('round-trips the XGID board field for the standard opening', () => {
  const opening = createInitialState('vs-human');
  const field = encodeBoardField({ points: opening.points, bar: opening.bar });
  expect(field).toHaveLength(26);
  expect(decodeBoardField(field)).toEqual({ points: opening.points, bar: opening.bar });
  expect(boardFieldTotals(decodeBoardField(field)!)).toEqual({ white: 15, black: 15 });
});

it('matches exportXgid board characters for varied positions', () => {
  const samples = [
    'XGID=-a-B--E-B-a-dDB--b-bcb----:1:1:-1:63:0:0:0:3:8',
    'XGID=----B-Ca----ABAa----A-C-AA:1:1:1:00:0:0:3:0:10',
    'XGID=aBBBB-B----BcA---cbdB---b-:0:0:1:51:1:2:0:5:10',
  ];
  for (const xgid of samples) {
    const position = parseXgid(xgid);
    const field = encodeBoardField({ points: position.points, bar: position.bar });
    expect(field).toBe(exportXgid(position).slice(5, 31));
    expect(isLegalVisibleBoard(decodeBoardField(field)!)).toBe(true);
  }
});

it('rejects malformed and illegal fields', () => {
  expect(decodeBoardField('')).toBeNull();
  expect(decodeBoardField('--------------------------')).not.toBeNull();
  expect(isLegalVisibleBoard(decodeBoardField('--------------------------')!)).toBe(false);
  expect(decodeBoardField('A-------------------------')).toBeNull();
});
