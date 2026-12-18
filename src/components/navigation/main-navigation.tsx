import Feather from '@expo/vector-icons/Feather';
import { router, usePathname } from 'expo-router';
import { useTranslation } from 'react-i18next';
import { Platform, Pressable, StyleSheet, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { Text } from '@/components/ui';
import { GAME_PALETTE } from '@/features/game/game-palette';
import { useLayoutIsRTL } from '@/lib/i18n';

const tabs = [
  { href: '/', icon: 'play', label: 'tabs.play' },
  { href: '/learn', icon: 'book-open', label: 'tabs.learn' },
  { href: '/stats', icon: 'user', label: 'tabs.you' },
] as const;

/** Keep existing stack destinations so links and contextual Back still work. */
export function MainNavigation() {
  const path = usePathname();
  const { t } = useTranslation();
  const insets = useSafeAreaInsets();
  const isRTL = useLayoutIsRTL();
  if (!tabs.some(tab => tab.href === path)) {
    return null;
  }

  return (
    <View
      testID="main-navigation"
      accessibilityRole="tablist"
      style={[styles.bar, { direction: isRTL ? 'rtl' : 'ltr', paddingBottom: Platform.OS === 'web' ? 4 : Math.max(4, insets.bottom) }]}
    >
      {tabs.map(({ href, icon, label }) => {
        const active = href === path;
        return (
          <View key={href} style={styles.tabCell}>
            <Pressable
              testID={`main-navigation-${icon}`}
              accessibilityRole="tab"
              accessibilityState={{ selected: active }}
              aria-selected={active}
              onPress={() => {
                if (!active)
                  router.replace(href);
              }}
              style={({ pressed }) => [styles.tab, active && styles.selected, pressed && styles.pressed]}
            >
              <Feather name={icon} color={active ? GAME_PALETTE.accent : '#dfc5a4'} size={19} accessible={false} />
              <Text style={[styles.label, active && styles.active]}>{t(label)}</Text>
            </Pressable>
          </View>
        );
      })}
    </View>
  );
}

const styles = StyleSheet.create({
  active: { color: GAME_PALETTE.accent },
  bar: {
    alignItems: 'stretch',
    backgroundColor: GAME_PALETTE.bg,
    borderTopColor: '#68462f',
    borderTopWidth: StyleSheet.hairlineWidth,
    flexDirection: 'row',
    justifyContent: 'center',
    gap: 4,
    paddingHorizontal: 8,
    paddingTop: 4,
  },
  label: { color: '#dfc5a4', fontSize: 12, fontWeight: '600' },
  pressed: { opacity: 0.8 },
  selected: { backgroundColor: '#482819' },
  tab: {
    alignItems: 'center',
    borderRadius: 16,
    gap: 2,
    justifyContent: 'center',
    minHeight: 44,
    paddingHorizontal: 4,
    paddingVertical: 5,
  },
  tabCell: { flex: 1, maxWidth: 136, minWidth: 0 },
});
