# {{PROJECT_NAME}}

> {{DESCRIPTION}}

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![CI](https://github.com/{{GITHUB_USER}}/{{PROJECT_NAME}}/actions/workflows/ci.yml/badge.svg)](https://github.com/{{GITHUB_USER}}/{{PROJECT_NAME}}/actions)
[![Tested on GitHub Actions](https://img.shields.io/badge/tested_on-GitHub_Actions-2088FF?logo=githubactions&logoColor=white)](https://github.com/QianJinGuo/anti-ai-style-factory/blob/main/docs/DOGFOOD_EVIDENCE.md)

**{{PROJECT_NAME}}** is a {{ONE_LINE_DESCRIPTION}}.

The **{{CORE_MODULE}}** is pure Python with zero dependencies — use it standalone in CI.

---

## Quick Start

### Install

```bash
pip install -e .

# Or just the dependencies:
pip install -r requirements.txt
```

### {{PRIMARY_FEATURE}}

```bash
# Example CLI usage
{{CLI_COMMAND}} {{CLI_EXAMPLE_ARGS}}
```

Use it as a Python library:

```python
from {{PACKAGE_NAME}} import {{MAIN_FUNCTION}}

result = {{MAIN_FUNCTION}}({{EXAMPLE_INPUT}})
print(result)
```

---

## Architecture

```
{{CONFIG_FILE}}         <- {{CONFIG_DESCRIPTION}}
src/
  {{MODULE_1}}/             <- {{MODULE_1_DESCRIPTION}}
  {{MODULE_2}}/             <- {{MODULE_2_DESCRIPTION}}
  {{MODULE_3}}/             <- {{MODULE_3_DESCRIPTION}}
sample_styles/           <- Curated example outputs
scripts/                 {{SCRIPTS_DESCRIPTION}}
gallery/                 <- Web-based preview (deployed to GitHub Pages)
```

---

## Configuration

`config/{{CONFIG_FILE_NAME}}` supports multiple providers. Switch by changing `{{CONFIG_KEY}}`:

```yaml
{{CONFIG_KEY}}:
  {{CONFIG_FIELD}}: {{DEFAULT_VALUE}}
```

API key resolution: environment variable -> `.env` file in project root.

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

---

## License

[MIT](LICENSE) — {{LICENSE_DESCRIPTION}}.

---

## Related

- [Live Demo](https://{{GITHUB_USER}}.github.io/{{PROJECT_NAME}}/) — Browse online
