# AGENTS.md — Guide for AI agents (Codex, Cursor, etc.)

> This file tells any AI coding agent how to work on this repo safely.
> It is the agent-equivalent of CLAUDE.md. Read it before modifying anything.

## TL;DR

`oss-bootstrap` is a Claude Code skill that bootstraps GitHub-ready OSS Python
project structure. It is **not** a Python package — it is a bash script
(`apply.sh`) + 28 template files + an eval suite.

**Golden rule**: After any change, run `python3 eval/run_eval.py`. If it's not
100% green, the change is incomplete.

## What an agent can do here

### Safe operations

- **Read** any file in `templates/`, `eval/`, root docs
- **Run** `python3 eval/run_eval.py` to validate
- **Run** `bash apply.sh /tmp/test-output` with placeholder env vars
- **Modify** templates (then re-run eval)
- **Add** eval cases to `eval/evals.json` (then add assertions to `assertions.py`)

### Risky operations (ask first)

- Modifying `apply.sh` — affects all generated projects
- Changing `pyproject.toml` template — affects `pip install` of generated projects
- Changing CI workflow templates — affects generated projects' CI

### Do not

- Do not commit `eval/results/` (gitignored, history only)
- Do not add python3 dependency to `apply.sh`
- Do not remove `PROJECT_NAME` validation in `apply.sh`
- Do not push to GitHub without running eval

## How to validate a change

```bash
# 1. Run eval suite (must be 8/8, 36/36)
python3 eval/run_eval.py

# 2. Cross-OS check (Linux bash 5, no python3)
docker run --rm -v "$PWD":/skill:ro -v /tmp:/out bash:5 bash -c '
  PROJECT_NAME=linux-test DESCRIPTION=test AUTHOR=t GITHUB_USER=t \
    bash /skill/apply.sh /out/oss-test && \
  grep -rn "{{[A-Z_]" /out/oss-test && echo "RESIDUE FOUND" || echo "clean"
'

# 3. Generate a dogfood project and verify it installs
TEST_DIR=$(mktemp -d)
PROJECT_NAME=my-tool DESCRIPTION="test" AUTHOR=me GITHUB_USER=me \
  DEPS="requests" bash apply.sh "$TEST_DIR"
cd "$TEST_DIR" && python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]" && pytest tests/ -v && ruff check .
```

## File responsibilities

| File | Purpose | When to modify |
|------|---------|----------------|
| `SKILL.md` | Skill entry for Claude Code | When usage instructions change |
| `apply.sh` | Renderer script | When rendering logic changes |
| `templates/*` | Project skeleton templates | When adding/removing OSS files |
| `eval/evals.json` | Test case definitions | When adding test scenarios |
| `eval/assertions.py` | Assertion dispatch | When adding expectation types |
| `eval/run_eval.py` | Runner | Rarely |
| `CLAUDE.md` | Claude Code guide | When workflow changes |
| `AGENTS.md` | This file | When agent workflow changes |
| `README.md` | GitHub homepage | When promoting / evidence updates |

## Quality bar

This skill makes strong claims about quality (see README "Quality evidence").
To preserve those claims:

1. **Never** commit with eval red
2. **Never** claim "validated on GitHub Actions" without a fresh CI run link
3. **Always** update the dogfood evidence doc when re-validating
4. **Always** note in commit message if a change affects generated project behavior

## Getting help

- Read `CLAUDE.md` for Claude Code-specific guidance
- Read `README.md` for project overview and evidence
- Read `eval/evals.json` to understand what's tested
