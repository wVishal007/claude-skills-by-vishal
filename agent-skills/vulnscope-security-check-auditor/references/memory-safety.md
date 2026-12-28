# Native code and memory safety

- Unbounded copies and formatting; format strings from input.
- Integer overflow or truncation in size and index arithmetic; signedness confusion.
- Out-of-bounds read or write, use-after-free, double free, uninitialized memory.
- Parsers of network or file input: length fields trusted before validation.
- Races on shared state; TOCTOU on files.
- Rust `unsafe` blocks, FFI and cgo boundaries: document and check the invariant each relies on.
- Build flags: stack protector, PIE, RELRO, FORTIFY; sanitizers and fuzzing in CI.
- Privileged processes: privilege dropping, environment and library search paths.

Manual review cannot establish memory safety. State that, and recommend sanitizers, fuzzing and static analyzers.

CWE: 120, 125, 787, 416, 415, 190, 134, 457, 362.
