import { StyleSheet } from 'react-native';
import { GAME_PALETTE as palette } from '@/features/game/game-palette';
import { interFont } from '@/lib/ui/fonts';

export const photoStyles = StyleSheet.create({
  panel: { gap: 8 },
  importButton: { flexGrow: 1 },
  heading: { flexShrink: 1, ...interFont('semibold'), fontSize: 18, color: palette.text },
  screen: { flex: 1, backgroundColor: palette.bg },
  body: { width: '100%', maxWidth: 680, alignSelf: 'center', flex: 1, paddingHorizontal: 16, paddingVertical: 8 },
  header: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', gap: 8 },
  tools: { flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 8, flexWrap: 'wrap' },
  stage: { flex: 1, minHeight: 200, alignItems: 'center', justifyContent: 'center' },
  lens: { position: 'absolute', top: 0, width: 100, height: 100, borderRadius: 50, overflow: 'hidden', borderWidth: 2, borderColor: palette.accent, backgroundColor: palette.surface, justifyContent: 'center', alignItems: 'center' },
  review: { gap: 10, paddingVertical: 10 },
  comparison: { width: '100%', height: 380, backgroundColor: palette.surface, borderRadius: 10 },
  grow: { flexGrow: 1, gap: 10, paddingBottom: 8 },
  overlay: { position: 'absolute', top: 0, right: 0, bottom: 0, left: 0 },
  row: { flexDirection: 'row', flexWrap: 'wrap', alignItems: 'center', gap: 8 },
  check: { flexDirection: 'row', alignItems: 'center', gap: 12, minHeight: 48, paddingVertical: 8 },
  checkText: { ...interFont('medium'), flex: 1, fontSize: 14, lineHeight: 21, color: palette.text },
  checkbox: { width: 24, height: 24, borderRadius: 5, borderWidth: 1, borderColor: palette.accent, alignItems: 'center', justifyContent: 'center' },
  checked: { backgroundColor: palette.control },
  input: { minWidth: 60, minHeight: 48, padding: 10, textAlign: 'center', color: palette.text, borderRadius: 8, borderWidth: 1, borderColor: palette.surfaceBorder, ...interFont('medium'), fontSize: 16 },
  correction: { borderTopWidth: 1, borderColor: palette.surfaceBorder, paddingTop: 12, gap: 12 },
  label: { ...interFont('medium'), color: palette.text, fontSize: 14 },
  selected: { color: palette.accent },
});
