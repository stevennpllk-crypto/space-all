# Live Android validation without Ramus or GitHub Actions

## Current gate

A live Android session requires a universal APK or AAB. The Unity source project does not yet have a verified APK. This repository's README explicitly records that the Unity Editor build has not been completed. Do not substitute the old WebView package and label it a Unity-native app.

## Build the scientific Earth viewer

1. Open this Unity 6 project in Unity Editor 6000.0.32f1 or a compatible Unity 6 release.
2. Wait for Package Manager and C# compilation to finish.
3. Run **JASSIM SPACE → Build Scientific Earth Viewer Scene**.
4. Place the generated, validated Earth GLB at `Assets/StreamingAssets/ScientificBodies/earth.glb`.
5. Open `Assets/Scenes/ScientificEarthViewer.unity` and press Play.
6. Confirm the scientific GLB loads, drag rotates the globe, and two-finger pinch zoom works in a touch build.
7. Configure Android Build Support, ARM64, IL2CPP, landscape orientation, and build a universal APK. Keep the GLB bundled so the first test is offline.

The scene uses a separate (10^{-6}) display scale. Do not change the physical Earth radii in the GLB metadata to make the model fit the camera.

## Run the APK in a live hosted Android session

SpawnDroid's published Hobby tier advertises Android 12–16, one concurrent runner, 200 device-minutes per month, and manual sessions up to 15 minutes with a 3-minute idle stop. It accepts a universal APK or AAB up to 512 MB; split APKs are not supported.

1. An eligible account holder creates/signs into a SpawnDroid workspace.
2. Upload the universal APK/AAB in Builds.
3. Select an Android phone profile (Android 14 is the default).
4. Start the session and wait for the live Android screen.
5. Test touch rotation, pinch zoom, orientation, app relaunch and offline loading.
6. Inspect Live Logcat. Treat a missing GLB, import failure, shader error, or out-of-memory event as a failed test.
7. Stop the session after evidence is captured so the device-minute allowance is preserved.

Official entry point: https://spawndroid.io/run-apk-in-browser/

## Acceptance checklist

- [ ] APK built from the Unity 6 project, not the legacy WebView project.
- [ ] APK installs and launches on Android 14.
- [ ] Earth GLB loads from bundled StreamingAssets without network access.
- [ ] Globe rotates smoothly with touch.
- [ ] Pinch zoom remains within the configured camera range.
- [ ] No GLB, shader, or fatal runtime errors in Logcat.
- [ ] Memory and sustained frame pacing are acceptable on the selected Android profile.
- [ ] A screenshot and Logcat excerpt are retained as test evidence.

## Explicit exclusions

This workflow does not use Ramus or GitHub Actions. No cloud billing, paid Unity service, or paid SpawnDroid tier may be enabled without the account holder's explicit approval. Account creation and terms acceptance must be completed by an eligible account holder.
