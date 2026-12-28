# Report template

Keep all 20 sections and their order. Where one does not apply, write one line saying why. Findings appear once, in sections 6 to 10; domain sections (11 to 16) summarize and cite finding IDs.

IDs: `VS-<AREA>-<NNN>` with AREA one of AUTHN, AUTHZ, DATA, API, RATE, DB, INFRA, FE, MOB, FILE, DEP, CRYPTO, LOG, LOGIC, AI, MEM.

---

# VulnScope Security Audit: <application>

Target, commit or snapshot, date, mode, auditor (AI-assisted static review).

## Summary
| Severity | Confirmed | Strongly suspected | Potential | Total |
| - | - | - | - | - |
| Critical | | | | |
| High | | | | |
| Medium | | | | |
| Low | | | | |
| Informational | - | - | - | |

**Areas not inspected:** <list, or "none" only if true>
**Dynamic tests performed:** <exact list, or "None">

## 1. Executive summary
Plain language: the most important risks, their business effect, what to do first.
## 2. Application architecture overview
Components, actors, trust boundaries, key flows.
## 3. Technology stack
## 4. Attack surface inventory
## 5. Security audit coverage
| Domain | Status (Inspected, Partial, Not inspected, Not applicable) | What was examined | Gaps |
## 6. Critical vulnerabilities
## 7. High vulnerabilities
## 8. Medium vulnerabilities
## 9. Low vulnerabilities
## 10. Informational observations
## 11. Data protection and privacy assessment
Include the data inventory.
## 12. Authentication and authorization assessment
## 13. API security assessment
## 14. Infrastructure assessment
## 15. Dependency assessment
State the advisory source and date, or that advisories were not checked.
## 16. AI security assessment
## 17. Positive security controls
Only controls you saw, with file paths.
## 18. Prioritized remediation roadmap
| Priority | Finding IDs | Action | Effort (S, M, L) | How to verify the fix |
Order: now, before next release, planned.
## 19. Testing limitations
## 20. Overall security posture
One rating (Critical risk, High risk, Moderate, Reasonable, Insufficient evidence) with its reasons and what would change it. "No findings" never means "secure".

---

## Finding format

### VS-<AREA>-<NNN>: <name>
| Field | Value |
| - | - |
| Severity | |
| CVSS 4.0 | score and vector, or "score not computed" with vector |
| Confidence | High, Medium, Low |
| Status | Confirmed (static or dynamic), Strongly suspected, Potential weakness, Informational |
| Component | |
| Location | `path:line-line` (all locations) |
| Function or endpoint | |

**Evidence:** the smallest relevant excerpt, secrets redacted.
**Explanation:** the path from input to effect.
**Controls checked:** where you looked for a mitigation.
**Preconditions:**
**Attack scenario:** realistic and tied to this application.
**Business impact:**
**Reproduction:** safe steps for an authorized local or staging test, labelled "not executed" unless it was.
**Remediation:** specific to this stack, with a short code example where useful.
**References:** CWE and relevant standard items.

## Example of calibrated wording
Good: "`getInvoice` loads by ID with no owner filter (`src/invoices.ts:41`). No policy or database rule restricting it was found. Confirmed by static review; not tested against a running system."
Bad: "An attacker can steal all invoices."
