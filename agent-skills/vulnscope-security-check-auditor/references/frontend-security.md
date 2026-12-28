# Frontend security

Everything shipped to the browser is public and controllable by the user. Client checks are usability, not security; verify each on the server.

- **XSS:** trace stored, reflected and DOM sources to raw HTML sinks (innerHTML, dangerouslySetInnerHTML, v-html, `{@html}`, Angular bypassSecurityTrust, document.write), URL sinks (`javascript:` in href or src), eval, and third-party widgets. Template auto-escaping covers text, not every context. Check markdown and rich text sanitizers and their config.
- **Server rendering:** server-only secrets or private records serialized into page data; server actions and API routes need their own authorization.
- **Storage:** tokens or PII in localStorage, sessionStorage, IndexedDB, service worker caches; data surviving logout. Token in localStorage is an XSS impact amplifier; rate it in context.
- **Keys:** distinguish publishable keys (restrict them) from secret keys (a finding if in the bundle).
- **Redirects and messaging:** open redirects; postMessage without origin checks.
- **Clickjacking:** frame-ancestors or X-Frame-Options on state-changing pages.
- **CSP:** unsafe-inline, unsafe-eval, wildcards. Missing CSP alone is hardening, not an exploit.
- **Third-party scripts:** unpinned CDN scripts without integrity; tags that read form data.
- **Source maps:** public maps expose code; severity depends on what they reveal.
- **Dependencies:** see supply-chain-security.

CWE: 79, 601, 922, 1021, 345, 540.
