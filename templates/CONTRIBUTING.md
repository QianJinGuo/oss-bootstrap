# Contributing to {{PROJECT_NAME}}

Thanks for your interest in contributing! Here's how to get involved.

## Ways to Contribute

### 1. Report Bugs

Open an issue with:
- Expected vs actual behavior
- Minimal reproduction steps
- Environment (Python version, OS, dependencies)

### 2. Suggest Features

Open an issue with the `enhancement` label. Describe:
- The problem you're trying to solve
- The proposed solution
- Alternatives considered

### 3. Submit Code

#### Development Setup

```bash
# Clone and install
git clone https://github.com/{{GITHUB_USER}}/{{PROJECT_NAME}}.git
cd {{PROJECT_NAME}}
pip install -e ".[dev]"

# Run tests
pytest tests/ -v

# Run linter
ruff check .
ruff format --check .
```

#### Pull Request Process

1. Fork the repo
2. Create a feature branch (`git checkout -b add-feature-xyz`)
3. Make your changes
4. Run `pytest tests/ -v` — all tests must pass
5. Run `ruff check .` — no lint errors
6. Update CHANGELOG.md under `[Unreleased]`
7. Submit a PR with a clear description

### 4. Improve Documentation

Fix typos, add examples, translate to other languages — all welcome.

## Code Style

- Python 3.9+ compatible
- Type hints on public functions
- Docstrings on public modules, classes, and functions
- Tests for any new behavior
- Follow the existing code style (enforced by ruff)

## Commit Messages

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>: <description>

<optional body>
```

Types: `feat`, `fix`, `refactor`, `docs`, `test`, `chore`, `perf`, `ci`

## Release Process

Maintainers follow this process for releases:

1. Update CHANGELOG.md — move `[Unreleased]` to a new versioned section
2. Commit: `chore: release v0.X.0`
3. Tag: `git tag v0.X.0`
4. Push tags: `git push --tags`
5. GitHub Actions will create the release automatically

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
