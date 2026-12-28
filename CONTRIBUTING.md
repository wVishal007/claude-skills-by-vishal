# Contributing to Claude Skills

First of all, thanks for your interest in contributing!

Claude Skills is an open collection of practical, reusable skills designed to improve how developers use AI for software engineering, security, research, automation, and productivity.

Contributions of all kinds are welcome.

## What Can You Contribute?

- New Claude Skills.
- Improvements to existing skills.
- Better instructions and workflows.
- Bug fixes and corrections.
- Documentation and installation guides.
- Real-world examples and use cases.
- Testing and validation improvements.

## Repository Structure

Each skill should be maintained independently.

```text
claude-skills/
├── README.md
├── LICENSE
├── CONTRIBUTING.md
│
├── security/
│   └── skill-name/
│       ├── SKILL.md
│       ├── README.md
│       ├── references/
│       └── scripts/
│
├── development/
├── ai-engineering/
├── research/
└── productivity/
```

## Guidelines for New Skills

Every contributed skill should:

1. Have a clear and descriptive name.
2. Include a valid `SKILL.md` with appropriate YAML frontmatter.
3. Explain what the skill does and when Claude should use it.
4. Provide structured, actionable instructions.
5. Avoid unnecessary complexity and generic instructions.
6. Include supporting reference files when necessary.
7. Include installation instructions.
8. Be tested before submission.
9. Respect privacy, security, and responsible AI practices.
10. Avoid hardcoded secrets, credentials, or private information.

## Improving Existing Skills

When modifying an existing skill:

- Preserve its original purpose.
- Improve accuracy and usability.
- Avoid introducing conflicting instructions.
- Update documentation when necessary.
- Test the changes before submitting.

## How to Contribute

### 1. Fork the repository

Fork this repository to your GitHub account.

### 2. Clone your fork

```bash
git clone https://github.com/YOUR_USERNAME/claude-skills.git
cd claude-skills
```

### 3. Create a branch

```bash
git checkout -b feature/your-skill-name
```

### 4. Make your changes

Create a new skill or improve an existing one.

Follow the repository structure and guidelines.

### 5. Commit your changes

```bash
git add .
git commit -m "Add: your skill name"
```

### 6. Push your branch

```bash
git push origin feature/your-skill-name
```

### 7. Open a Pull Request

Submit a pull request explaining:

- What you added or changed.
- Why the contribution is useful.
- How you tested it.
- Any dependencies or limitations.

## Reporting Issues

Found a bug or have an idea?

Open a GitHub Issue and include:

- A clear description.
- Steps to reproduce, if applicable.
- Expected behavior.
- Actual behavior.
- Relevant examples or screenshots.

## Code of Conduct

Be respectful, constructive, and welcoming.

Discussions should focus on improving the project and helping the community.

Do not submit malicious instructions, credential-stealing workflows, destructive scripts, or skills designed to facilitate unauthorized access.

## License

By contributing, you agree that your contributions will be distributed under the repository's MIT License, unless explicitly stated otherwise.

## Thank You!

Every useful contribution helps make this collection better for developers and the wider AI community.

**Build useful things. Share what you learn. Help others build better.**

— Vishal Singh