# Data security and privacy

## Data inventory first
| Data element | Class (PII, financial, health, credential, secret, other) | Collected at | Processed by | Stored in | Sent to | Retention and deletion | Protection seen |
| - | - | - | - | - | - | - | - |

Then walk the lifecycle for each sensitive element.

| Stage | Questions |
| - | - |
| Collection | Is it needed? Is consent or notice recorded where the product relies on it? Are extra fields accepted? |
| Processing | Does it reach third parties, model providers or lower environments? |
| Transit | TLS on every hop including internal, database, cache and mail? Certificate checks on? Secrets in URLs? |
| Storage | Encryption at rest (disk vs field level: disk encryption does not stop a SQL injection)? Keys separate from data, rotated, access limited? |
| Access | Least privilege, audited staff access, no cross-user or cross-tenant leakage through responses, caches or shared state? |
| Caching | `Cache-Control` on private responses; cache keys include identity and tenant; no private data in CDN or service worker caches? |
| Logging and telemetry | Bodies, headers, tokens or PII in logs, error trackers, analytics, session replay or traces? |
| Errors | Internal records, queries or other users' data in error responses? |
| Backups and copies | Encrypted, access controlled, not public; no production dumps or real data in the repo? |
| Export | Authorized, scoped, expiring links, CSV formula injection handled? |
| Retention and deletion | Defined period; deletion reaches replicas, files, indexes, vectors and vendors; soft delete is not presented as erasure? |

## Secrets and special data
- Hardcoded passwords, keys, tokens and encryption keys, including test fixtures, client bundles, images and CI files. Check history with `scripts/secret_scan.py <target> --history` when a full clone is available. A committed secret needs rotation; deleting the line is not enough.
- Card data: prefer provider tokenization; storing CVV after authorization is prohibited by PCI DSS. Health data: access and audit expectations are higher.

## Regulations
Name a law or standard (GDPR, CCPA/CPRA, India DPDP Act, HIPAA, PCI DSS) only when the data and users suggest it may apply. Describe technical gaps and say that legal applicability needs qualified advice. A code audit cannot certify compliance.

CWE: 200, 311, 312, 319, 359, 524, 532, 798, 209.
