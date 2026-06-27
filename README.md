# oss-bootstrap

> Bootstrap a GitHub-ready open-source Python project in one command.
> 28 templates. 8 eval cases. Validated on real GitHub Actions.

[![Tested on GitHub Actions](https://img.shields.io/badge/tested_on-GitHub_Actions-2088FF?logo=githubactions&logoColor=white)](https://github.com/QianJinGuo/anti-ai-style-factory/blob/main/docs/DOGFOOD_EVIDENCE.md)
[![Eval: 8/8 cases](https://img.shields.io/badge/eval-8%2F8%20cases%20%7C%2036%2F36%20expectations-brightgreen)](./eval/evals.json)
[![Cross-OS: bash 3.2 + 5](https://img.shields.io/badge/cross--OS-bash%203.2%20%2B%205%20%7C%20no%20python3-blue)](./apply.sh)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

`oss-bootstrap` is a **Claude Code skill** (also runnable as a plain bash script)
that turns 4 environment variables into a complete GitHub-ready OSS project
skeleton: README (EN + zh), LICENSE, CI workflows, Dockerfile, GitHub Action,
issue/PR templates, dependabot, CodeQL, release workflow, pre-commit, Makefile,
CODE_OF_CONDUCT, SECURITY, and dynamic `src/` + `tests/` scaffolds.

**30 seconds from `mkdir` to `git push` with green CI.**

## Quick start

```bash
# Apply to a fresh directory
PROJECT_NAME=my-tool \
DESCRIPTION="A thing that does X" \
AUTHOR=you \
GITHUB_USER=you \
DEPS="requests pyyaml" \
  bash apply.sh ./my-tool

# Init + push
cd my-tool
git init && git add -A && git commit -m "chore: initial commit"
gh repo create you/my-tool --public --source=. --remote=origin --push

# Watch CI go green (~2 min)
gh run watch -R you/my-tool
```

Or as a Claude Code skill (auto-discovered from `~/.claude/skills/oss-bootstrap/`):

```
User: "use oss-bootstrap to create a new project called my-tool"
Claude: [invokes skill, runs apply.sh, hands you a green-CI repo]
```

## What you get (31 files)

```
my-tool/
├── README.md, README_zh.md           # Bilingual readme with badges
├── LICENSE                           # MIT
├── CHANGELOG.md, CONTRIBUTING.md     # OSS essentials
├── GETTING_STARTED.md                # Detailed setup guide
├── CODE_OF_CONDUCT.md, SECURITY.md   # Community + security policy
├── Makefile                          # make test/lint/build/release
├── pyproject.toml, requirements.txt  # Package + CLI entry point
├── action.yml                        # Composite GitHub Action
├── Dockerfile                        # nginx static-site deployment
├── Dockerfile.python-app            # Multi-stage Python app (FastAPI/Flask)
├── docker-compose.yml                # Healthcheck + restart
├── .env.example, .gitignore, .dockerignore
├── .pre-commit-config.yaml           # ruff + hooks + bandit
├── src/my_tool/__init__.py           # Dynamic package scaffold + CLI main()
├── tests/test_basic.py               # Smoke tests
└── .github/
    ├── ISSUE_TEMPLATE/{bug_report,feature_request}.yml
    ├── PULL_REQUEST_TEMPLATE.md
    ├── dependabot.yml                # Auto-update pip + actions + docker
    ├── FUNDING.yml
    └── workflows/
        ├── ci.yml                    # Python 3.9-3.12 matrix + lint + self-test
        ├── release.yml               # Build + GitHub Release + PyPI on tag
        ├── codeql.yml                # Weekly security scan
        └── deploy-pages.yml          # GitHub Pages deployment
```

## Quality evidence

This skill is not "self-proclaimed working". Every claim has external proof:

| Claim | Evidence | How to verify |
|-------|----------|--------------|
| Eval suite passes | `eval/evals.json` (8 cases × 36 expectations) | `python3 eval/run_eval.py` |
| Works on macOS bash 3.2 | Eval runs on macOS | Run eval locally |
| Works on Linux bash 5 (no python3) | `apply.sh` is pure bash | `docker run --rm -v $PWD:/skill:ro bash:5 bash /skill/apply.sh /out/test` |
| Dockerfile builds | 237MB image built successfully | `docker build -f templates/Dockerfile.python-app templates/` |
| CI workflows are valid | actionlint exit 0 | `docker run --rm -v $PWD:/repo rhysd/actionlint:latest` |
| Real GitHub Actions CI passes | Run `28299254508`, 6 jobs green | [DOGFOOD_EVIDENCE.md](https://github.com/QianJinGuo/anti-ai-style-factory/blob/main/docs/DOGFOOD_EVIDENCE.md) |
| `pip install -e .` works | Tested in dogfood venv | See evidence doc |
| `pytest tests/` passes | 3/3 tests pass | See evidence doc |
| `ruff check` clean | Zero lint errors | See evidence doc |

**Last validated**: 2026-06-28 on Python 3.9, 3.10, 3.11, 3.12.

## Why this exists

Every new OSS Python project repeats the same 30 minutes of boilerplate:
README badges, MIT license, CI matrix, dependabot, issue templates, security
policy, pre-commit hooks. `cookiecutter` and `copier` solve this but:
- Require installing a tool
- Templates drift from current GitHub best practices
- Don't validate that the generated project actually works

`oss-bootstrap` ships as a **Claude Code skill** (zero install if you use Claude)
or a single bash script, and **validates its own output** with 8 eval cases +
real GitHub Actions dogfooding.

## Comparison

| Tool | Install | Templates | Self-validating | Claude Code native |
|------|---------|-----------|-----------------|-------------------|
| `cookiecutter` | `pip install cookiecutter` | Community-contributed | No | No |
| `copier` | `pip install copier` | Jinja2-based | No | No |
| `pdm new` | `pip install pdm` | Few | No | No |
| `oss-bootstrap` | `bash apply.sh` (or Skill tool) | 31 files, GitHub-current | **Yes** (8 eval cases + GitHub Actions dogfood) | **Yes** |

## Usage as a Claude Code skill

```bash
# Install (one-time)
git clone https://github.com/QianJinGuo/oss-bootstrap.git ~/.claude/skills/oss-bootstrap

# Use (in any Claude Code session)
"You: use oss-bootstrap to scaffold a project called my-tool"
"Claude: [Skill loads, runs apply.sh, project created]"
```

Or just use `apply.sh` directly — no Claude required.

## Customization

All 30+ placeholders have sensible defaults. Override via env vars or a
`.env` file (see `placeholders.env.example`):

```bash
PROJECT_NAME=my-tool \
DESCRIPTION="..." \
AUTHOR="..." \
GITHUB_USER="..." \
PORT=8080 \
DEPS="requests pyyaml click" \
CLI_COMMAND=my-tool \
CODE_OF_CONDUCT_EMAIL=conduct@example.com \
SECURITY_EMAIL=security@example.com \
  bash apply.sh ./my-tool
```

## Development

```bash
git clone https://github.com/QianJinGuo/oss-bootstrap.git
cd oss-bootstrap

# Run eval suite
python3 eval/run_eval.py

# Test cross-OS
docker run --rm -v "$PWD":/skill:ro -v /tmp:/out bash:5 bash -c '
  PROJECT_NAME=t DESCRIPTION=t AUTHOR=t GITHUB_USER=t bash /skill/apply.sh /out/t
'

# Inspect a generated project
PROJECT_NAME=dogfood DESCRIPTION=test AUTHOR=me GITHUB_USER=me \
  bash apply.sh /tmp/dogfood && ls /tmp/dogfood
```

See [CLAUDE.md](./CLAUDE.md) and [AGENTS.md](./AGENTS.md) for agent-specific
guidance.

## Honest limitations

This skill validates **structure**, not **product**:
- ✅ Generated project has correct README, CI, Dockerfile, tests
- ✅ Generated project passes CI on Python 3.9-3.12
- ❌ Does NOT validate the project solves a real user problem
- ❌ Does NOT guarantee real users will find the project usable
- ❌ Does NOT replace product validation, user testing, or market fit

A repo can pass every checklist here and still have zero users. This skill
lowers structural friction; it does not validate the idea.

## Origin

Pattern extracted from [`anti-ai-style-factory`](https://github.com/QianJinGuo/anti-ai-style-factory)
(a project whose **structure** was sound but **product premise** was not — see
its [ISSUE.md](https://github.com/QianJinGuo/anti-ai-style-factory/blob/main/ISSUE.md)).
The structure is reusable; the product lesson is documented as a cautionary note
in the skill's SKILL.md.

## License

MIT — use freely, including commercially.

## Contributing

See [templates/CONTRIBUTING.md](./templates/CONTRIBUTING.md). PRs that add eval
cases or fix dogfood-discovered bugs are especially welcome.

## Related

- [skill-creator](https://github.com/anthropics/skill-creator) — Meta-tool for building skills (oss-bootstrap was hand-written, but informed by it)
- [cookiecutter](https://github.com/cookiecutter/cookiecutter) — Alternative template approach
- [copier](https://github.com/copier-org/copier) — Jinja2-based templating

## Adversarial review

This skill was subjected to a [GAN-style self-critique](./ADVERSARIAL_REVIEW.md)
(Generator argues value, Discriminator refutes, iterate to convergence). The
honest verdict: **5/10 — engineering-solid, product-positioning-weak.** Read
the full review for where value claims hold and where they collapse, plus a
prioritized improvement roadmap (P0-P4).
