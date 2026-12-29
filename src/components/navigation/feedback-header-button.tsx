import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { router } from 'expo-router';
import { HeaderButton } from 'expo-router/react-navigation';

import { GAME_PALETTE } from '@/features/game/game-palette';
import { hapticLight } from '@/lib/haptics';
import { translate } from '@/lib/i18n';

/** Settings header: one tap to tell us about a bug or an idea. */
export function FeedbackHeaderButton() {
  return (
    <HeaderButton
      testID="open-feedback-button"
      accessibilityLabel={translate('feedback.open_a11y')}
      onPress={() => {
        hapticLight();
        router.push('/feedback');
      }}
    >
      <MaterialCommunityIcons name="message-alert-outline" size={22} color={GAME_PALETTE.accentDim} accessible={false} />
    </HeaderButton>
  );
}
