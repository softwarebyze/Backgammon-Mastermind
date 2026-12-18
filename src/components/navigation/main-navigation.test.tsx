import { router, usePathname } from 'expo-router';
import { fireEvent, render, screen } from '@/lib/test-utils';
import { MainNavigation } from './main-navigation';

jest.mock('expo-router', () => ({
  router: { replace: jest.fn() },
  usePathname: jest.fn(),
}));
jest.mock('react-native-safe-area-context', () => ({
  useSafeAreaInsets: () => ({ top: 0, bottom: 0, left: 0, right: 0 }),
}));

it.each([
  ['/', 'play'],
  ['/learn', 'book-open'],
  ['/stats', 'user'],
])('selects the tab for %s', (path, icon) => {
  jest.mocked(usePathname).mockReturnValue(path);
  render(<MainNavigation />);
  expect(screen.getByTestId(`main-navigation-${icon}`).props.accessibilityState.selected).toBe(true);
});

it.each(['/game', '/position', '/learn/hitting-bar', '/settings'])('keeps the tabs out of %s', (path) => {
  jest.mocked(usePathname).mockReturnValue(path);
  render(<MainNavigation />);
  expect(screen.queryByTestId('main-navigation')).toBeNull();
});

it('does not replace the current tab, and opens the requested existing route', () => {
  jest.mocked(usePathname).mockReturnValue('/');
  jest.mocked(router.replace).mockClear();
  render(<MainNavigation />);
  fireEvent.press(screen.getByTestId('main-navigation-play'));
  expect(router.replace).not.toHaveBeenCalled();
  fireEvent.press(screen.getByTestId('main-navigation-user'));
  expect(router.replace).toHaveBeenCalledWith('/stats');
});
