---
title: Pre-flight Checklist for Expo App Store Rejection Risks
diataxis: How-to Guide
domain: programming
topic: android
source: DEV.to Tech News
source_url: https://dev.to/muhammad_nomanali_0a4ebb/8-app-store-rejection-risks-i-found-in-one-small-expo-app-with-fixes-4h3j
date: '2026-12-29'
keywords:
- knowledge-base
- android
- programming
- how-to
---
# Pre-flight Checklist for Expo App Store Rejection Risks

The source article uses a deliberately flawed Expo demo app to show eight common rejection causes. The useful output is a release checklist, not a promise that a code scan guarantees approval. Commands and policy dates below are source-reported; verify them against current store documentation before submission.

## Release checks

1. **Set a current target SDK.** The article says Google Play requires new apps and updates to target Android 16 (API 36) from 31 August 2026. A demo `app.json` with `targetSdk: 35` is therefore stale. Use a current Expo SDK or configure `android.targetSdkVersion` with `expo-build-properties`, then test permissions and edge-to-edge behavior.
2. **Check 16 KB page-size compatibility.** The article says updates targeting Android 15 or higher must support 16 KB pages from 1 February 2027. It recommends Expo SDK 53 (`expo` 53.0.14 or later), `npx expo install --fix`, and a check of other native libraries. Play Console's App bundle explorer is the final compatibility check.
3. **Remove test purchase flags.** Do not ship `const isPro = true` or a TODO purchase. Derive premium state from the actual purchase result and keep debug unlocks out of release builds.
4. **Replace localhost endpoints.** `http://localhost:3000/api` works only on the developer's machine. Use a production API selected through build-profile environment variables, then test the release build on a phone over mobile data.
5. **Implement account deletion.** Sign-up alone triggers deletion obligations under the policies cited by the article. Add a real in-app deletion flow backed by the server, plus the web request link required by Google Play. Signing out is not deletion.
6. **Explain permission usage.** Replace generic camera text such as `Allow $(PRODUCT_NAME) to access your camera` with the feature-specific reason, for example taking a photo for an outfit wardrobe.
7. **Complete the paywall.** Include working Terms and Privacy links, plan length and price, and Restore Purchases in both the paywall and settings.
8. **Consent before third-party AI processing.** Before sending personal data to an AI provider, identify the provider and data, show an Agree button, and cover the practice in the privacy policy.

Also provide a reviewer demo account with realistic data. A final device test remains necessary because static checks cannot judge every usability or review issue.

## Optional local scanner

The article's PreflightPass tool can be invoked with:

```bash
npx -y preflight-dev-mcp scan
```

It describes 39 code checks, MIT licensing, and local execution without uploading source code. Treat its findings as hints; paid extras and reviewer judgment are separate.

## References

- [DEV.to article with the eight failures and fixes](https://dev.to/muhammad_nomanali_0a4ebb/8-app-store-rejection-risks-i-found-in-one-small-expo-app-with-fixes-4h3j)
- [Google Play target API requirements](https://support.google.com/googleplay/android-developer/answer/11926878)
- [Android 16 KB page-size guidance](https://developer.android.com/guide/practices/page-sizes)
- [PreflightPass project](https://preflightpass.dev/)
