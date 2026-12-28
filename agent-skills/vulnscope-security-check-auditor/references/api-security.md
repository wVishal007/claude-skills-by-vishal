# API and input handling security

## Injection and unsafe interpretation
| Class | Look for | Usually safe when |
| - | - | - |
| SQL | string building or raw ORM calls with input | bound parameters; identifiers and sort order from an allowlist |
| NoSQL | request objects passed as filters, operator keys, server-side JavaScript | types enforced, operators stripped |
| Command | shell invocation with input; argument injection via leading `-` | argument arrays without shell, `--`, allowlist |
| Template, expression, LDAP, XPath, header, CSV | input compiled or concatenated | context-specific escaping; no user templates |
| SSRF | server fetches user-influenced URL, webhooks, previews, PDF or image renderers | scheme and host allowlist; resolved IP checked against private, loopback, link-local and metadata ranges on every redirect, with no rebinding gap |
| XXE | XML parsers, SVG, office files | DTDs and external entities disabled for that library and version |
| Deserialization | native object formats, polymorphic type fields, unsafe YAML loaders | data-only formats with fixed schema |
| XSS | see frontend-security | contextual output encoding |
| Prototype pollution | recursive merge of input objects | keys filtered or null-prototype objects |

## Request and protocol handling
- Schema validation on type, length, range and unknown fields, on every transport.
- Mass assignment: request body bound straight to a model.
- Parameter pollution: duplicate keys parsed differently by proxy and app.
- Excessive data exposure: whole records serialized; hidden fields returned.
- CSRF: needed where browsers attach credentials automatically (cookies, Basic). Check SameSite, tokens, Origin, and state changes on GET. Bearer headers set by script are not CSRF-prone.
- CORS: reflected origin or weak regex with credentials; `null` allowed. CORS is not authorization.
- Methods: unguarded verbs, method override headers.
- GraphQL: authorization per resolver and field; depth, complexity, alias and batch limits; introspection in production is exposure, rarely a vulnerability by itself.
- WebSocket: authentication at handshake, Origin check, authorization per message and subscription, revocation.
- gRPC: interceptors on all services, reflection exposure, message size limits, mTLS or token between services.
- Microservices: internal calls authenticate the caller; user context cannot be forged.
- Request smuggling and cache poisoning: only with evidence from proxy configuration and versions.

Uploads are covered in file-storage-security. CWE: 20, 89, 943, 78, 88, 94, 918, 611, 502, 352, 942, 915, 1321, 235.
