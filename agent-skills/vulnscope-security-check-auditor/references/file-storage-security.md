# File and storage security

- **Paths:** user input in file paths or object keys; canonicalize then verify the result stays under the base; watch absolute paths, encodings, symlinks, Windows separators.
- **Downloads:** ownership checked per file; no direct public path to private files.
- **Uploads:** size and count limits; extension allowlist; content sniffing rather than client MIME; server-generated names; stored outside the web root or on a separate origin; never executable; safe Content-Disposition and nosniff; SVG and HTML treated as active content.
- **Processing:** image, video, document and PDF tools parsing hostile files (version, sandbox, SSRF, command arguments, decompression bombs).
- **Archives:** zip slip, symlink and hardlink entries, total size and entry count.
- **Object storage:** public ACLs or policies, listing, long-lived or over-broad signed URLs, signed uploads without content and size conditions, guessable keys.
- **Temporary files:** predictable names, shared directories, not deleted on error.
- **Permissions:** world-readable keys or data; race between check and use.

CWE: 22, 23, 59, 434, 409, 377, 379, 367, 732.
