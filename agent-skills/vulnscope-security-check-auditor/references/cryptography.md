# Cryptography

First ask what the value protects. MD5 for a cache key is not a finding; MD5 for passwords is.

- Passwords: Argon2id, scrypt, bcrypt or PBKDF2 with current work factors (check current OWASP guidance).
- Integrity and signatures: no MD5 or SHA-1 where collisions matter; MAC compared in constant time; no home-made `hash(secret + data)`.
- Encryption: authenticated modes (AES-GCM, ChaCha20-Poly1305); no ECB; CBC only with correct MAC-then-verify; unique nonce per key for GCM and ChaCha; unpredictable IV for CBC.
- Randomness: CSPRNG for tokens, codes, keys and IDs that act as capabilities; enough length.
- Keys: not hardcoded, not derived from guessable values, separated by purpose and environment, rotatable, held in KMS or secret manager where available.
- TLS: verification never disabled; hostname checked; old protocols off.
- Custom primitives or protocols: flag and recommend a vetted library.

CWE: 327, 328, 916, 330, 338, 321, 323, 329, 295, 347, 208.
