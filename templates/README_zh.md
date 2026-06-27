# {{PROJECT_NAME}}

> {{DESCRIPTION_ZH}}

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![CI](https://github.com/{{GITHUB_USER}}/{{PROJECT_NAME}}/actions/workflows/ci.yml/badge.svg)](https://github.com/{{GITHUB_USER}}/{{PROJECT_NAME}}/actions)

**{{PROJECT_NAME}}** 是一个 {{ONE_LINE_DESCRIPTION_ZH}}。

**{{CORE_MODULE}}** 是纯 Python、零依赖的——可在 CI 中独立使用。

---

## 快速开始

### 安装

```bash
pip install -e .

# 或者只安装依赖：
pip install -r requirements.txt
```

### {{PRIMARY_FEATURE_ZH}}

```bash
# CLI 使用示例
{{CLI_COMMAND}} {{CLI_EXAMPLE_ARGS}}
```

作为 Python 库使用：

```python
from {{PACKAGE_NAME}} import {{MAIN_FUNCTION}}

result = {{MAIN_FUNCTION}}({{EXAMPLE_INPUT}})
print(result)
```

---

## 架构

```
{{CONFIG_FILE}}         <- {{CONFIG_DESCRIPTION_ZH}}
src/
  {{MODULE_1}}/             <- {{MODULE_1_DESCRIPTION_ZH}}
  {{MODULE_2}}/             <- {{MODULE_2_DESCRIPTION_ZH}}
  {{MODULE_3}}/             <- {{MODULE_3_DESCRIPTION_ZH}}
```

---

## 配置

`config/{{CONFIG_FILE_NAME}}` 支持多个 provider。修改 `{{CONFIG_KEY}}` 即可切换：

```yaml
{{CONFIG_KEY}}:
  {{CONFIG_FIELD}}: {{DEFAULT_VALUE}}
```

API key 解析顺序：环境变量 -> 项目根目录 `.env` 文件。

---

## 贡献

参见 [CONTRIBUTING.md](CONTRIBUTING.md)。

---

## 许可证

[MIT](LICENSE) — {{LICENSE_DESCRIPTION_ZH}}。

---

## 相关

- [在线 Demo](https://{{GITHUB_USER}}.github.io/{{PROJECT_NAME}}/) — 浏览在线版本
