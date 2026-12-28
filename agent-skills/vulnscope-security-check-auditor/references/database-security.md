# Database, cache and search security

- Injection, including raw ORM escapes, stored procedures with dynamic SQL, and second-order use of stored values.
- ORM misuse: user-controlled filters, includes, sort fields or operators; unscoped bulk update or delete; lazy loading that serializes related private records.
- Privileges: app connects as superuser or owner; migrations and runtime share credentials; broad grants.
- Exposure: database, Redis or search ports public; no authentication; TLS off or verification disabled.
- Connection strings and passwords in source, images, logs or client code.
- Tenant isolation: missing predicate, shared cache keys, RLS disabled or bypassed by the app role, pooled connections keeping session tenant settings.
- Integrity: uniqueness, foreign key and check constraints backing security rules; transactions and locking for balances and stock.
- Sensitive columns: hashed or encrypted as appropriate; not copied into analytics or search.
- Errors: driver messages or queries returned to clients.
- Migrations: destructive steps without safeguards, permissive defaults, seed accounts with known passwords, data copied to unprotected tables.
- Backups and dumps: location, access, encryption, presence in repo or public storage.
- Firebase and similar client-accessed stores: rules files are the authorization layer; review every path.

CWE: 89, 943, 250, 798, 311, 209, 362.
