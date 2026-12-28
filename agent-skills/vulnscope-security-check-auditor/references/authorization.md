# Authorization and access control

## Build the matrix
For each entry point: who may call it, on which objects, which fields. Compare with what the code enforces. Sibling handlers are the best baseline: if nine check ownership and one does not, investigate the one.

## Checks
- **Object level (IDOR/BOLA):** every lookup by a client-supplied ID is scoped to the caller or passes a policy, including nested IDs, bulk operations, exports, downloads and GraphQL node lookups. Random IDs are not authorization.
- **Function level:** admin and staff operations enforce role on the server, not by hidden UI or obscure URL.
- **Property level:** caller cannot read or write fields beyond their role (role, ownerId, tenantId, price, verified).
- **Tenant isolation:** tenant derived from the authenticated principal, never only from request input; applied in queries, joins, caches, search and vector filters, jobs, storage keys, events and analytics. Check raw queries that bypass ORM global scopes.
- **Vertical and horizontal escalation:** invitation, role change, team transfer and impersonation flows; can a user grant more than they hold?
- **RBAC/ABAC:** default deny; policy errors fail closed; wildcard permissions; inheritance through groups or parent resources; stale claims after revocation.
- **Indirect paths:** background jobs, webhooks, WebSocket subscriptions, signed URLs and internal services that trust the caller.
- **Database-enforced access** (RLS, Firebase rules): policy enabled on every exposed table or collection, covering read and write; service keys never reach clients.

## Disproving a candidate
Check policy layers, query scopes, repository base classes, database RLS (and whether the app's DB role bypasses it) and resolver-level directives.

CWE: 639, 862, 863, 284, 269, 732, 915.
