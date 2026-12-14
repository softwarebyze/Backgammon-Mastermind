import { createPositionState } from '@/lib/game';
import { createMatch } from '@/lib/game/match';
import { clearActiveGame, savePersistedSession } from '@/lib/game/persistence';
import { act, renderHook } from '@/lib/test-utils';
import { useGameProviderValue } from './use-game-provider-value';

const mockRecordFinishedGame = jest.fn();
jest.mock('@/features/stats/use-game-stats', () => ({
  recordFinishedGame: (...args: unknown[]) => mockRecordFinishedGame(...args),
}));
jest.mock('posthog-react-native', () => ({ usePostHog: jest.fn().mockReturnValue({ capture: jest.fn() }) }));

function board() {
  return createPositionState({ useStandardSetup: true, mode: 'vs-human', match: createMatch(5) });
}

beforeEach(() => {
  mockRecordFinishedGame.mockClear();
  clearActiveGame();
});

it('records a dropped double once and does not count a resumed finished game', () => {
  const { result, unmount } = renderHook(() => useGameProviderValue(true));
  act(() => result.current.startFromPosition(board()));
  act(() => result.current.matchAction!('offer'));
  act(() => result.current.matchAction!('drop'));
  expect(result.current.state).toMatchObject({ phase: 'game-over', winner: 'white' });
  expect(mockRecordFinishedGame).toHaveBeenCalledTimes(1);
  expect(mockRecordFinishedGame).toHaveBeenCalledWith(
    expect.objectContaining({ phase: 'game-over', winner: 'white' }),
    result.current.moveLog.length,
  );

  const finished = result.current.state!;
  unmount();
  mockRecordFinishedGame.mockClear();
  savePersistedSession({ state: finished, moveLog: [], replayBaseline: board() });
  const { result: resumed } = renderHook(() => useGameProviderValue(true));
  expect(resumed.current.state).toMatchObject({ phase: 'game-over', winner: 'white' });
  expect(mockRecordFinishedGame).not.toHaveBeenCalled();
});
