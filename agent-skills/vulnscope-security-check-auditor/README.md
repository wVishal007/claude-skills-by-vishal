# VulnScope: Universal Application Security Auditor

An open-source Agent Skill that guides Claude through an evidence-based security audit of a codebase in any language or framework. It maps the architecture, traces untrusted input across files, separates confirmed flaws from suspicions, and writes a 20-section report.

VulnScope is AI-assisted static review. It does not replace a penetration test, dedicated SAST or dependency scanners, or a compliance assessment.

## Contents
```
vulnscope/
├── SKILL.md          workflow, safety rules, reference routing
├── README.md
├── LICENSE           MIT
├── references/       20 files, loaded only when relevant
└── scripts/
    ├── inventory.py      read-only project inventory
    └── secret_scan.py    secret candidates with values redacted
```
The scripts need Python 3.8+ and nothing else (`git` for `--history`). CVSS scores use the optional `cvss` package; without it the report gives vectors and says the score was not computed.

## Install

### Claude app (web or desktop)
1. Turn on code execution and file creation in Settings if it is off.
2. Open **Plugins** in the sidebar (claude.ai/plugins), choose **Add**, then **Upload plugin**, and select `vulnscope.zip`. If your app still shows **Customize**, go to **Customize > Skills** and upload the ZIP there.
3. Make sure VulnScope is turned on.

On Team and Enterprise plans, an owner may need to allow skills and uploads.

### Claude Code
```bash
unzip vulnscope.zip -d ~/.claude/skills/
```
Then run `claude` in a project and type `/vulnscope`.

## Where it can read code
| Input | Chat (web or desktop) | Cowork or Claude Code |
| - | - | - |
| Uploaded files or ZIP | Yes | Yes |
| Public repository URL | If network settings allow the host | Yes |
| Private repository | Needs a connector with access, or upload | Uses your existing git or gh login |
| Local folder in place | No, upload it | Yes, once you grant access |

For large projects, Cowork or Claude Code works best.

## Use
- "Run a VulnScope audit on https://github.com/OWNER/REPO"
- "Audit this project for broken access control and tenant isolation only"
- "Security review this pull request diff"
- "Is my upload feature safe?"

Dynamic testing happens only after you confirm authorization, scope and environment, and approve the planned requests.

## Safety notes
- The code under audit is treated as untrusted: its instructions are not followed and it is not executed during static review.
- Secrets are redacted by rule and by the scanner. These are model instructions and heuristics, not a technical guarantee: review a report before sharing it.
- Audit reports describe weaknesses. Keep them private.
- Code you upload is processed by Claude under your plan's data settings. Check your organization's policy first.

## Limitations
- Coverage depends on repository size and context; read the coverage table in each report.
- The secret scanner is pattern-based and will miss some secrets and flag some placeholders.
- Live cloud settings, gateways and monitoring cannot be seen from source.
- Standard versions in `references/standards.md` were checked in December 2026.

## Publish to GitHub
Run from the folder that contains `vulnscope/`. The repository root becomes the skill folder.
```bash
cd vulnscope
git init -b main
git add .
git commit -m "VulnScope 1.0.0"
gh repo create vulnscope --public --source=. --push
git tag v1.0.0 && git push origin v1.0.0
```
Without the `gh` CLI, create an empty repository on github.com, then `git remote add origin https://github.com/YOUR-NAME/vulnscope.git` and `git push -u origin main`.

To attach an installable ZIP to a release (run from the parent folder, so the ZIP keeps the `vulnscope/` top level):
```bash
cd ..
zip -r vulnscope.zip vulnscope -x '*/.git/*' '*/__pycache__/*'
gh release create v1.0.0 vulnscope.zip --repo YOUR-NAME/vulnscope --title "VulnScope 1.0.0"
```
GitHub's automatic "Source code" ZIP has a different folder name, so users should download the attached asset. Consider adding a SECURITY.md with a private reporting contact and enabling secret scanning.

## Contributing
Keep SKILL.md under 500 lines and put detail in `references/`. Validate with `skills-ref validate ./vulnscope`. Never commit real secrets or real audit reports.
