import { usePostHog } from 'posthog-react-native';
import { useEffect, useState } from 'react';
import { Platform, Pressable, StyleSheet, View } from 'react-native';

import { Text } from '@/components/ui/text';

import { HOME_INK } from '@/features/game/components/home-ink';
import { GAME_PALETTE } from '@/features/game/game-palette';
import { translate } from '@/lib/i18n';
import { getItem, setItem } from '@/lib/storage';
import { interFont } from '@/lib/ui/fonts';
import { continuousRadius } from '@/lib/ui/native-styles';
import { isHorizonBuild } from '@/lib/vr/horizon';
import { detectImmersiveVrSupport, WEBXR_OFFER_DISMISSED_KEY } from '@/lib/vr/webxr';

/**
 * "Enter VR" offer for the web build, shown only when the browser can
 * actually start an immersive-vr session (for example Quest Browser).
 * Native builds, including the Quest panel build, never render it.
 */
export function WebXrOffer() {
  const posthog = usePostHog();
  const [supported, setSupported] = useState(false);
  const [dismissed, setDismissed] = useState(
    () => getItem<boolean>(WEBXR_OFFER_DISMISSED_KEY) === true,
  );
  const [starting, setStarting] = useState(false);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    if (Platform.OS !== 'web' || isHorizonBuild || dismissed)
      return;
    let cancelled = false;
    void detectImmersiveVrSupport().then((result) => {
      if (!cancelled && result) {
        setSupported(true);
        posthog.capture('webxr_offer_shown');
      }
    });
    return () => {
      cancelled = true;
    };
  }, [dismissed, posthog]);

  if (Platform.OS !== 'web' || isHorizonBuild || dismissed || !supported)
    return null;

  const handleEnter = async () => {
    setStarting(true);
    setFailed(false);
    try {
      // Dynamic import keeps the WebXR scene out of the native bundle path
      // and out of web pages that never enter VR.
      const { startExperimentalWebXrSession } = await import(
        '@/lib/vr/webxr-session',
      );
      await startExperimentalWebXrSession();
      posthog.capture('webxr_session_started');
    }
    catch {
      setFailed(true);
      posthog.capture('webxr_session_failed');
    }
    finally {
      setStarting(false);
    }
  };

  const handleDismiss = () => {
    setDismissed(true);
    void setItem(WEBXR_OFFER_DISMISSED_KEY, true);
    posthog.capture('webxr_offer_dismissed');
  };

  return (
    <View testID="webxr-offer" style={styles.banner}>
      <Text style={styles.title}>{translate('vr.title')}</Text>
      <Text style={styles.body}>{translate('vr.body')}</Text>
      {failed && (
        <Text accessibilityRole="alert" style={styles.error}>
          {translate('vr.error')}
        </Text>
      )}
      <View style={styles.actions}>
        <Pressable
          accessibilityRole="button"
          accessibilityLabel={translate('vr.enter')}
          accessibilityState={{ disabled: starting }}
          disabled={starting}
          testID="webxr-enter"
          style={({ pressed }) => [styles.enter, pressed && styles.pressed]}
          onPress={() => void handleEnter()}
        >
          <Text style={styles.enterLabel}>{translate('vr.enter')}</Text>
        </Pressable>
        <Pressable
          accessibilityRole="button"
          accessibilityLabel={translate('vr.dismiss')}
          testID="webxr-dismiss"
          style={({ pressed }) => [styles.dismiss, pressed && styles.pressed]}
          onPress={handleDismiss}
        >
          <Text style={styles.dismissLabel}>{translate('vr.dismiss')}</Text>
        </Pressable>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  banner: {
    width: '100%',
    backgroundColor: GAME_PALETTE.surface,
    borderWidth: 1,
    borderColor: HOME_INK.hairline,
    paddingVertical: 12,
    paddingHorizontal: 14,
    gap: 6,
    ...continuousRadius(12),
  },
  title: {
    color: HOME_INK.ivory,
    fontSize: 14,
    ...interFont('bold'),
  },
  body: {
    color: GAME_PALETTE.textMuted,
    fontSize: 12,
    lineHeight: 18,
    ...interFont('regular'),
  },
  error: {
    color: '#F0C0B0',
    fontSize: 12,
    lineHeight: 18,
    ...interFont('regular'),
  },
  actions: {
    flexDirection: 'row',
    gap: 10,
    marginTop: 4,
  },
  enter: {
    minHeight: 48,
    justifyContent: 'center',
    paddingVertical: 10,
    paddingHorizontal: 16,
    backgroundColor: HOME_INK.ivory,
    ...continuousRadius(10),
  },
  enterLabel: {
    color: GAME_PALETTE.bg,
    fontSize: 14,
    ...interFont('semibold'),
  },
  dismiss: {
    minHeight: 48,
    justifyContent: 'center',
    paddingVertical: 10,
    paddingHorizontal: 16,
    borderWidth: 1,
    borderColor: HOME_INK.hairline,
    ...continuousRadius(10),
  },
  dismissLabel: {
    color: HOME_INK.ivory,
    fontSize: 14,
    ...interFont('semibold'),
  },
  pressed: {
    opacity: 0.88,
  },
});
