# Authentication

## Trace
Registration, login, token or session issue, every verification point, refresh, logout, recovery, email or phone change, account linking, MFA enrol and reset.

## Checks
- **Bypass:** routes outside the guard; default-allow routing; path or case differences between proxy and app; debug or test login paths; identity read from a client header or body.
- **JWT:** signature verified (not only decoded); algorithm pinned by the server; `none` and HS/RS confusion impossible; `iss`, `aud`, `exp`, `nbf` and token type checked; `kid`, `jku`, `x5u` not used to fetch attacker keys; strong secret not in source; revocation story matches lifetime.
- **OAuth/OIDC:** authorization code with PKCE; exact redirect URI match; `state` and `nonce` bound to the browser session; ID token validated; access token not treated as proof of login; accounts not linked on an unverified email.
- **Sessions:** ID regenerated at login and privilege change; Secure, HttpOnly, SameSite cookies; idle and absolute expiry; server-side invalidation on logout, password change and disable.
- **Passwords:** Argon2id, scrypt, bcrypt or PBKDF2 with current parameters and per-user salt; no plain or fast hash; bcrypt 72-byte truncation handled; length-based policy and breached-password screening preferred over composition rules.
- **Reset and verification:** CSPRNG token, hashed at rest, single use, short expiry, bound to the account; link host not taken from the Host header; other sessions revoked.
- **Refresh tokens:** rotated, reuse detected and the family revoked, stored hashed, bound to client.
- **MFA:** enforced server-side on every login path including OAuth, API and recovery; OTP limited, single use, expiring; enrolment and reset need recent authentication.
- **Enumeration:** messages, status codes, timing and signup or reset flows that reveal accounts.
- **Guessing:** per-account and per-source controls against brute force and credential stuffing (see rate-limiting).
- **Remember-me:** random revocable token, never a password or plain user ID.
- **Machine auth:** API keys scoped, hashed, revocable; webhook signatures verified over the raw body with replay window.

## Disproving a candidate
Check for a global guard, identity provider settings, gateway authentication and framework defaults for the installed version. A provider-hosted login removes password storage concerns, not session or token validation.

CWE: 287, 306, 307, 345, 347, 384, 521, 613, 640, 916, 204.
