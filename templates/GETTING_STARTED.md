# Getting Started with {{PROJECT_NAME}}

This guide walks you through installation, configuration, and your first run.

## Prerequisites

- Python 3.9 or higher
- pip (comes with Python)
- (Optional) Docker for containerized deployment
- (Optional) An LLM API key if the project uses LLM features

## Step 1: Installation

```bash
# Clone the repository
git clone https://github.com/{{GITHUB_USER}}/{{PROJECT_NAME}}.git
cd {{PROJECT_NAME}}

# Install in development mode
pip install -e ".[dev]"

# Or install as a regular package
pip install -e .
```

## Step 2: Configuration

### Environment Variables

Copy the example env file:

```bash
cp .env.example .env
```

Edit `.env` and fill in your keys:

```env
# Required
{{API_KEY_ENV}}=your-key-here

# Optional (with defaults)
{{CONFIG_ENV_1}}=value
{{CONFIG_ENV_2}}=value
```

### Config File

Edit `config/{{CONFIG_FILE_NAME}}` to adjust:

- {{CONFIG_OPTION_1}}
- {{CONFIG_OPTION_2}}

## Step 3: Verify Installation

```bash
# Run tests
pytest tests/ -v

# Try the CLI
{{CLI_COMMAND}} --help

# Try a basic example
{{CLI_COMMAND}} {{CLI_EXAMPLE_ARGS}}
```

## Step 4: Docker Deployment (Optional)

```bash
# Build and run
docker compose up -d

# Check health
curl http://localhost:{{PORT}}/health

# View logs
docker compose logs -f
```

## Step 5: CI Integration (Optional)

Use the GitHub Action in your CI:

```yaml
# .github/workflows/check.yml
name: Check
on: [push, pull_request]
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: {{GITHUB_USER}}/{{PROJECT_NAME}}@v0.1.0
        with:
          files: "dist/**/*.html"
```

## Troubleshooting

### Problem: API key not found

**Solution:** Ensure the env var is set, or the `.env` file exists in the project root.

### Problem: Tests fail

**Solution:** Check Python version (3.9+), reinstall deps: `pip install -e ".[dev]"`.

### Problem: Docker build fails

**Solution:** Ensure Docker is running, and check `.dockerignore` excludes necessary files.

## Next Steps

- Read the [README](README.md) for full API documentation
- Read [CONTRIBUTING.md](CONTRIBUTING.md) to contribute back
- Browse the [examples](examples/) directory
- Visit the [live demo](https://{{GITHUB_USER}}.github.io/{{PROJECT_NAME}}/)
