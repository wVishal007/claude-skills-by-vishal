# Severity scoring

## CVSS 4.0
Base metrics: AV, AC, AT, PR, UI, VC, VI, VA, SC, SI, SA. Write the vector for every finding where the metrics can be justified from evidence, for example:

`CVSS:4.0/AV:N/AC:L/AT:N/PR:L/UI:N/VC:H/VI:N/VA:N/SC:N/SI:N/SA:N`

CVSS 4.0 numbers come from a lookup procedure, so never estimate one by hand. Compute it with the `cvss` Python package if it is available or can be installed outside the target:

```bash
python3 -c 'from cvss import CVSS4; c=CVSS4("<vector>"); print(c.base_score, c.severity)'
```

If you cannot compute it, give the vector, assign severity qualitatively and write "score not computed". Base scores are CVSS-B; say if environmental or threat metrics were added.

## Severity bands
| Severity | Score | Typical meaning |
| - | - | - |
| Critical | 9.0 to 10.0 | Remote, low-effort compromise of the system or mass data |
| High | 7.0 to 8.9 | Serious compromise, often needing an account or condition |
| Medium | 4.0 to 6.9 | Limited impact or meaningful preconditions |
| Low | 0.1 to 3.9 | Minor impact or hard to use |
| Informational | none | Not a vulnerability |

If business context justifies a severity different from the score, show both and explain. Severity (how bad) and confidence (how sure) are independent: do not raise or lower severity to express doubt. Potential weaknesses are normally Low unless the impact and path justify more.
