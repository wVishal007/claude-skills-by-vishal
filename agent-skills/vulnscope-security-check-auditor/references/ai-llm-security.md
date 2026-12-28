# AI, LLM and agent security

Use only when the code calls a model, runs agents, does retrieval or exposes tools or MCP servers. Otherwise mark the AI section "not applicable" and report nothing.

## Map
Untrusted content sources → prompt assembly → model → output consumers and tools → credentials and data those tools reach. Instructions in a prompt are not a security control. Check that system instructions and untrusted content are kept in separate roles or clearly delimited, as a mitigation only.

## Checks
- **Prompt injection, direct and indirect:** user text, documents, web pages, email, tool results, memory, images. Impact is what the model can then read or do.
- **Agency:** tools broader than needed (shell, arbitrary fetch, raw SQL); service credentials instead of the end user's; authorization inside the tool in code; human confirmation for irreversible or external actions, showing the real parameters.
- **Dangerous combination:** private data + untrusted content + a way to send data out (including rendered links or images).
- **Output handling:** model output into HTML, SQL, shell, file paths, URLs or eval.
- **Code execution:** sandbox isolation, network, filesystem, secrets, limits.
- **RAG and vector stores:** permissions enforced at retrieval time per user and tenant; deletion propagates; ingestion can be poisoned.
- **Memory:** scoped per user and tenant; write provenance; poisoning persists.
- **File processing:** files fed to models or agents are parsed safely (see file-storage-security).
- **Hidden context:** no secrets or authorization rules in system prompts or tool schemas; assume they are discoverable.
- **MCP:** server source and version pinned; tool descriptions treated as untrusted; per-server least privilege; authentication on remote servers; tokens not passed through to other services; local servers not exposed on the network.
- **Providers:** what sensitive data is sent, retention settings, logging of prompts; keys kept server-side.
- **Consumption:** step, recursion, time, token and spend limits; loop breakers.
- **Inter-agent:** authenticated messages, no privilege gain by delegation.

Cite OWASP LLM Top 10 2026 and Agentic Top 10 2026 (see standards).
