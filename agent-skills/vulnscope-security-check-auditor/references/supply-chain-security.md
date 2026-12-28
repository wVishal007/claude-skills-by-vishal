# Dependency and supply-chain security

## Known vulnerabilities
1. Take resolved versions from lockfiles, not version ranges.
2. Check them against a live advisory source (OSV, GitHub Advisory Database, NVD, the vendor) by search or an already installed scanner that only reads the lockfile. Do not install the project's dependencies to do this.
3. Cite an ID only if you retrieved it in this session and the affected range includes the resolved version.
4. Judge reachability: is the vulnerable function or feature used? Report "affected version present, reachability not established" when that is the truth.

If no advisory source is reachable, say "dependency vulnerabilities not assessed" and list packages worth checking without claiming they are vulnerable. Outdated is not the same as vulnerable.

## Integrity and provenance
- Missing, duplicate or manifest-inconsistent lockfiles; missing hashes.
- Git, URL or mirror dependencies; unpinned refs.
- Typosquat indicators: near-miss names, unexpected publisher, very new package. Verify in the registry before alleging anything.
- Dependency confusion: internal names resolvable from a public registry; multiple indexes without scoping.
- Install and build scripts that download and execute code; committed binaries.
- CI actions and base images (see infrastructure-security).
- Licence or provenance concerns where metadata shows them; this is not legal advice.

CWE: 1104, 1357, 829, 494, 427. OWASP A03:2025.
