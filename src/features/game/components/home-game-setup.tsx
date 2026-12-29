import type { ReactNode } from 'react';
import type { GameMode } from '@/lib/game';
import Feather from '@expo/vector-icons/Feather';
import { useState } from 'react';
import { StyleSheet, Text, View } from 'react-native';
import { HoverPressable } from '@/components/ui/hover-pressable';
import { ComputerLevelPicker } from '@/features/game/components/computer-level-picker';
import { HomeMatchOptions } from '@/features/game/components/home-match-options';
import { HomeSetupChoice } from '@/features/game/components/home-setup-choice';
import { GAME_PALETTE } from '@/features/game/game-palette';
import { useGamePreferences } from '@/lib/game-preferences/use-game-preferences';
import i18n, { translate } from '@/lib/i18n';
import { interFont } from '@/lib/ui/fonts';

export function HomeGameSetup({ onStart, columns = false, tight = false, secondary = false, aside = null }: {
  onStart: (mode: GameMode, length: number | null, crawfordRule: boolean) => void;
  /** Landscape phones: the choices (and `aside`) on the left, match details and Start on the right. */
  columns?: boolean;
  /** Very short portrait screens: tighter gaps, no "Match length" label. */
  tight?: boolean;
  secondary?: boolean;
  aside?: ReactNode;
}) {
  const [mode, setMode] = useState<GameMode>('vs-computer');
  const [format, setFormat] = useState<'single' | 'match'>('single');
  const [length, setLength] = useState(3);
  const [crawford, setCrawford] = useState(true);
  // Per visit only: a money game with the cube is opt-in from Single.
  const [doublingCube, setDoublingCube] = useState(false);
  const matchProps = { format, length, crawford, doublingCube, onFormatChange: setFormat, onLengthChange: setLength, onCrawfordChange: setCrawford, onDoublingCubeChange: setDoublingCube };
  const { preferences, setComputerLevel } = useGamePreferences();
  const opponentChoice = (
    <HomeSetupChoice
      label={i18n.t('home.setup.opponent', { defaultValue: 'Opponent' })}
      value={mode}
      onChange={setMode}
      options={[
        { value: 'vs-computer', label: translate('home.vs_computer'), accessibilityLabel: translate('home.vs_computer_a11y'), testID: 'home-opponent-vs-computer' },
        { value: 'vs-human', label: translate('home.two_players'), accessibilityLabel: translate('home.two_players_a11y'), testID: 'home-opponent-vs-human' },
      ]}
    />
  );
  // The level is a preference: the next game starts at the level last picked.
  const opponent = mode === 'vs-computer'
    ? (
        <View style={[styles.opponent, tight && styles.opponentTight]}>
          {opponentChoice}
          <ComputerLevelPicker value={preferences.computerLevel} onChange={setComputerLevel} testIDPrefix="home-computer-level" />
        </View>
      )
    : opponentChoice;
  const start = (
    <HoverPressable
      testID="home-start-game"
      accessibilityRole="button"
      onPress={() => onStart(mode, format === 'match' ? length : doublingCube ? 0 : null, crawford && length > 1)}
      style={({ pressed, hovered }) => [styles.start, (columns || tight) && styles.startColumns, hovered && styles.hovered, secondary && styles.secondary, pressed && styles.pressed]}
    >
      <Text style={[styles.startText, secondary && styles.secondaryLabel]}>
        {format === 'match'
          ? i18n.t('home.setup.start_match', { length, defaultValue: 'Start {{length}}-point match' })
          : i18n.t('home.setup.start_single', { defaultValue: 'Start game' })}
      </Text>
      <Feather name="play" size={18} color={secondary ? '#f3ddbb' : GAME_PALETTE.controlInk} accessible={false} />
    </HoverPressable>
  );
  if (columns) {
    return (
      <View style={styles.columns}>
        <View style={styles.column}>
          {opponent}
          <HomeMatchOptions {...matchProps} part="format" />
          {aside}
        </View>
        <View style={[styles.column, styles.columnEnd]}>
          <HomeMatchOptions {...matchProps} part="details" />
          {start}
        </View>
      </View>
    );
  }
  return (
    <View style={[styles.setup, tight && styles.setupTight]}>
      {opponent}
      <HomeMatchOptions {...matchProps} bare={tight} />
      {/* The only amber block on the screen: everything above feeds this. */}
      {start}
    </View>
  );
}

const styles = StyleSheet.create({
  secondary: { backgroundColor: '#452919', borderColor: '#815631', borderWidth: 1, boxShadow: 'none' },
  secondaryLabel: { color: '#f3ddbb' },
  setup: { width: '100%', gap: 10 },
  setupTight: { gap: 8 },
  opponent: { gap: 6 },
  opponentTight: { gap: 4 },
  columns: { width: '100%', flexDirection: 'row', gap: 16 },
  column: { flex: 1, minWidth: 0, gap: 8 },
  // Start sits at the bottom of its column, level with the cards on the left.
  columnEnd: { justifyContent: 'flex-end' },
  startColumns: { marginTop: 0, minHeight: 48 },
  start: {
    marginTop: 6,
    minHeight: 56,
    paddingHorizontal: 20,
    flexDirection: 'row',
    gap: 10,
    alignItems: 'center',
    justifyContent: 'center',
    borderRadius: 14,
    backgroundColor: GAME_PALETTE.control,
    shadowColor: GAME_PALETTE.control,
    shadowOpacity: 0.3,
    shadowRadius: 12,
    shadowOffset: { width: 0, height: 4 },
    elevation: 4,
  },
  startText: { color: GAME_PALETTE.controlInk, fontSize: 17, textAlign: 'center', ...interFont('bold') },
  hovered: { backgroundColor: GAME_PALETTE.controlHover },
  pressed: { opacity: 0.85, transform: [{ scale: 0.99 }] },
});
