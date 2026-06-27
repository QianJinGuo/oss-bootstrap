# CLAUDE.md — Guide for Claude Code working on this repo

> This file tells Claude Code how to navigate, modify, and validate this
> skill. Read it before making any change to `apply.sh`, `templates/`, or `eval/`.

## What this project is

`oss-bootstrap` is a **Claude Code skill** that bootstraps a GitHub-ready
open-source Python project structure (README, LICENSE, CI workflows, Dockerfile,
GitHub Action, issue/PR templates, etc.) from a set of `{{PLACEHOLDER}}`
templates.

It is **not** a Python package you install — it is a skill you invoke via the
Skill tool, or a shell script (`apply.sh`) you run directly.

## Repository layout

```
oss-bootstrap/
├── SKILL.md                  # Skill entry point (loaded by Claude Code)
├── apply.sh                  # CLI: renders templates with placeholders
├── placeholders.env.example  # Template for placeholders input
├── templates/                # 28 files with {{PLACEHOLDER}} syntax
│   ├── README.md, LICENSE, Dockerfile, ...
│   └── .github/workflows/{ci,release,codeql,deploy-pages}.yml
├── eval/                     # Eval suite (8 cases, 36 expectations)
│   ├── evals.json            # Case definitions
│   ├── assertions.py         # Assertion library
│   └── run_eval.py           # Runner
├── CLAUDE.md                 # This file
├── AGENTS.md                 # Guide for Codex / generic agents
└── README.md                 # Project homepage (GitHub)
```

## How to make changes

### Modifying templates

Templates live in `templates/` and use `{{PLACEHOLDER}}` syntax. After any
change:

```bash
python3 eval/run_eval.py
```

All 8 cases × 36 expectations must pass. If you add a new template file, the
file count expectation in `evals.json` may need updating (currently 31 files
after `src/` and `tests/` scaffolds are generated).

### Modifying apply.sh

`apply.sh` is pure bash (no python3 dependency — important for Linux musl
containers). It:
1. Loads placeholders from env vars or a `.env` file
2. Validates `PROJECT_NAME` is a legal Python package name
3. Builds a sed script to replace `{{KEY}}` → value
4. Copies each template, applies sed
5. Renders `{{#DEPS}}...{{DEP}}...{{/DEPS}}` blocks via `render_deps_block`
6. Dynamically generates `src/<PACKAGE_NAME>/__init__.py` and `tests/test_basic.py`

Test any change with:
```bash
# Eval suite
python3 eval/run_eval.py

# Cross-OS (Linux bash 5, no python3)
docker run --rm -v "$PWD":/skill:ro -v /tmp:/out bash:5 bash -c '
  PROJECT_NAME=linux-test DESCRIPTION=test AUTHOR=t GITHUB_USER=t \
    bash /skill/apply.sh /out/oss-test
'
```

### Modifying the eval suite

- Add cases to `eval/evals.json` (each has `id`, `name`, `placeholders`, `expectations`)
- Add assertion logic to `eval/assertions.py` (dispatch by expectation string)
- Run `python3 eval/run_eval.py` to verify

## Validation baseline

As of 2026-06-28, the skill passes:
- **Eval**: 8/8 cases, 36/36 expectations (100%)
- **Cross-OS**: macOS bash 3.2 + Linux bash 5 (no python3)
- **Docker build**: Dockerfile.python-app builds (237MB image)
- **actionlint**: all 4 CI workflows syntactically valid
- **Real GitHub Actions**: 6 jobs green on Python 3.9-3.12 + lint + self-test
  (CI run `28299254508`, evidence at
  https://github.com/QianJinGuo/anti-ai-style-factory/blob/main/docs/DOGFOOD_EVIDENCE.md)

See `README.md` "Quality evidence" section for the full evidence chain.

## Anti-patterns to avoid

- Do **not** add python3 dependency to `apply.sh` (Linux musl containers lack it)
- Do **not** skip `PROJECT_NAME` package-name validation (dots/spaces break src/ path)
- Do **not** commit `eval/results/` (history, not source — gitignored)
- Do **not** generate `src/` or `tests/` as static templates (package dir name depends on `PACKAGE_NAME`)
- Do **not** claim the skill is "production-ready" without re-running eval

## Commit conventions

Follow Conventional Commits:
- `feat:` new template / feature
- `fix:` bug fix (esp. eval-discovered bugs)
- `docs:` README / CLAUDE.md / AGENTS.md
- `test:` eval case additions
- `chore:` tooling, dependabot config

## When in doubt

Run `python3 eval/run_eval.py`. If it's green, you haven't broken anything
the eval suite covers. If it's red, fix before commit.
