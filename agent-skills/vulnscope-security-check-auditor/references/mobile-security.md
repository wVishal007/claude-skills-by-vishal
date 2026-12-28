# Mobile application security

Map to OWASP MASVS control groups: STORAGE, CRYPTO, AUTH, NETWORK, PLATFORM, CODE, RESILIENCE, PRIVACY.

- Secrets and tokens in plain preferences, files, logs or backups instead of Keystore or Keychain.
- Hardcoded API secrets in the app package.
- Cleartext traffic allowed, certificate validation overridden, trust-all managers.
- Android exported components, intent handling, content providers, PendingIntent flags; iOS URL schemes and universal links.
- WebViews: JavaScript bridges exposed to untrusted content, file access, unvalidated URLs.
- Biometric checks that only return a boolean and unlock nothing cryptographic.
- Permissions, trackers and data collection beyond need; screenshots and clipboard for sensitive screens.
- Release build flags: debuggable, test endpoints.

Missing obfuscation or root detection is a resilience observation unless the threat model requires it. The backend still needs the full API and authorization review.
