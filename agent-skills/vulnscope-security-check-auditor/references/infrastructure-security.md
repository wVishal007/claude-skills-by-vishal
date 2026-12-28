# Infrastructure, deployment and CI/CD

Repository files show intent, not live state. Say so, and name what would need checking in the running environment.

- **Secrets:** committed env files, secrets in Dockerfile layers or build args, compose or manifests, CI logs, client build variables.
- **Containers:** runs as root, privileged, host mounts or network, Docker socket mounted, unpinned base images, secrets copied in, missing .dockerignore.
- **Kubernetes:** privileged or hostPath pods, missing securityContext, broad RBAC or cluster-admin service accounts, auto-mounted tokens, no NetworkPolicy, plain secrets, exposed dashboards.
- **Cloud IAM:** wildcard actions or resources, public principals, long-lived keys, over-privileged function roles, open trust policies.
- **Network and storage:** 0.0.0.0/0 to admin or data ports, public buckets, missing encryption or logging.
- **Serverless:** unauthenticated triggers, event data trusted, shared warm-instance state.
- **Web server and proxy:** TLS versions, forwarded header handling, path normalization, exposed status or admin paths, directory listing.
- **Headers:** CSP, HSTS, frame-ancestors, nosniff, Referrer-Policy. Check app, proxy and CDN before calling one missing.
- **Debug:** debug mode, profilers, actuator-style endpoints, verbose errors in production configuration.
- **CI/CD:** untrusted pull request code run with secrets or write tokens (for GitHub Actions, `pull_request_target` or `workflow_run` with PR checkout); event fields interpolated into shell; actions or images not pinned to a commit or digest; broad token permissions; self-hosted runners on public repos; cache or artifact poisoning; unprotected deploy environments.

Use CIS Benchmarks and the provider's guidance where the technology is present. CWE: 16, 250, 276, 489, 522, 538, 732, 829, 1104.
