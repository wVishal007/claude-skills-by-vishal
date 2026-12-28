# Rate limiting and resource abuse

## List expensive or abusable operations
Login, signup, reset, OTP send and verify, invitation, coupon redemption, search, export, report and file processing, outbound email or SMS, paid third-party calls, model calls.

## Checks
- Limit exists and is actually wired to the route (order of middleware, skipped paths, alternate versions, GraphQL batching).
- Key: per account and per source together for auth; per tenant or API key for quotas. Account lockout must not let attackers lock others out.
- Client IP: `X-Forwarded-For` and similar trusted only from known proxies; configuration matches the real proxy depth.
- Distributed: in-memory counters multiply with instances or reset on restart and serverless cold start.
- Atomicity: check-then-increment races; counters updated after the costly work.
- Failure mode: what happens when the limiter store is down.
- Bounds: page size, offset, query complexity, body size, file count, decompressed size, regex backtracking, recursion, timeouts, connection pools, queue depth.
- Quotas and credits: cannot be reset by the client, replayed, or bypassed by parallel requests (see business-logic-security).

Confirm these from code and configuration. Do not load test. A limit may live at a gateway or WAF you cannot see: then status is at most "strongly suspected". Testing the user's own limits is in scope; evading third-party limits is not.

CWE: 770, 799, 400, 307, 362, 1333, 348.
