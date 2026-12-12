import ExpoHorizon from 'expo-horizon-core';

/**
 * Meta Horizon OS detection for the Quest panel build.
 *
 * `expo-horizon-core` ships a web stub and an iOS module that both report
 * false, so importing this file is safe on every platform. Only the Android
 * `quest` flavor running on a headset reports true.
 */
export const isHorizonDevice = ExpoHorizon.isHorizonDevice === true;

/** True when this binary was built with the Android `quest` flavor. */
export const isHorizonBuild = ExpoHorizon.isHorizonBuild === true;
