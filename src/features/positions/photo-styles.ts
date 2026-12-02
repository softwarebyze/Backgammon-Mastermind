import { StyleSheet } from 'react-native';
import { GAME_PALETTE as palette } from '@/features/game/game-palette';
import { interFont } from '@/lib/ui/fonts';

export const photoStyles = StyleSheet.create({
  panel: { gap: 12, paddingVertical: 12 },
  heading: { ...interFont('semibold'), fontSize: 18, color: palette.text },
  image: { width: '100%', backgroundColor: palette.surface, borderRadius: 12, overflow: 'hidden' },
  guides: { zIndex: 1 },
  overlay: { position: 'absolute', top: 0, right: 0, bottom: 0, left: 0 },
  row: { flexDirection: 'row', flexWrap: 'wrap', alignItems: 'center', gap: 8 },
  check: { flexDirection: 'row', alignItems: 'center', gap: 12, minHeight: 48, paddingVertical: 8 },
  checkText: { flex: 1, fontSize: 14, lineHeight: 21, color: palette.text },
  checkbox: { width: 24, height: 24, borderRadius: 5, borderWidth: 1, borderColor: palette.accent, alignItems: 'center', justifyContent: 'center' },
  checked: { backgroundColor: palette.control },
  input: { minWidth: 60, minHeight: 48, padding: 10, textAlign: 'center', color: palette.text, borderRadius: 8, borderWidth: 1, borderColor: palette.surfaceBorder, ...interFont('medium'), fontSize: 16 },
  correction: { borderTopWidth: 1, borderColor: palette.surfaceBorder, paddingTop: 12, gap: 12 },
  label: { ...interFont('medium'), color: palette.text, fontSize: 14 },
  selected: { color: palette.accent },
});
