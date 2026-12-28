# Logging, monitoring and error handling

- Sensitive data in logs or traces: passwords, tokens, cookies, full request bodies, PII.
- Audit trail for login success and failure, recovery, MFA and role changes, admin actions, data export, deletion and money movement, with actor, target, time and outcome.
- Alerting or hooks for suspicious behaviour. Monitoring may live outside the repo: record as unverified rather than absent.
- Log injection: unsanitized newlines or markup into logs and log viewers.
- Log access, retention and tamper resistance.
- Errors: stack traces or internals to clients; inconsistent handling that leaks existence of records.
- Exceptional conditions: security checks that fail open on exception, timeout or null; partial transactions; swallowed errors; resources not released.

CWE: 532, 117, 778, 209, 755, 636, 703. OWASP A09:2025 and A10:2025.
