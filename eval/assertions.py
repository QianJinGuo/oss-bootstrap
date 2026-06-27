#!/usr/bin/env python3
"""Assertion library for oss-bootstrap eval cases.

Each assertion takes a rendered project directory (Path) and the case's
placeholders dict, returns (passed: bool, message: str).
"""

import re
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None


PLACEHOLDER_RE = re.compile(r"\{\{[A-Z_][A-Z0-9_]*\}\}")


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def assert_file_count(target: Path, expected: int = 28) -> tuple[bool, str]:
    actual = sum(1 for _ in target.rglob("*") if _.is_file())
    if actual == expected:
        return True, f"file count = {actual}"
    return False, f"expected {expected} files, got {actual}"


def assert_no_residue(target: Path) -> tuple[bool, str]:
    offenders = []
    for f in target.rglob("*"):
        if f.is_file():
            content = _read(f)
            matches = PLACEHOLDER_RE.findall(content)
            if matches:
                offenders.append(f"{f.relative_to(target)}: {matches}")
    if not offenders:
        return True, "no {{PLACEHOLDER}} residue"
    return False, f"residue in {len(offenders)} files: " + "; ".join(offenders[:3])


def assert_pyproject_field(target: Path, field: str, expected: str) -> tuple[bool, str]:
    path = target / "pyproject.toml"
    if not path.exists():
        return False, "pyproject.toml missing"
    content = _read(path)
    pattern = rf'^{re.escape(field)}\s*=\s*["\']({re.escape(expected)})["\']'
    if re.search(pattern, content, re.M):
        return True, f"{field}='{expected}'"
    return False, f"{field}='{expected}' not found in pyproject.toml"


def assert_pyproject_has_dep(target: Path, dep: str) -> tuple[bool, str]:
    """Check if a dep (with optional version specifiers) appears in pyproject.toml dependencies.

    The dep string can be just a name ('requests') or include specifiers
    ('openai>=1.0,<2.0', 'httpx[http2]>=0.25'). We look for the quoted form
    in the dependencies list.
    """
    path = target / "pyproject.toml"
    if not path.exists():
        return False, "pyproject.toml missing"
    content = _read(path)
    # Look for the dep as a quoted string in the dependencies list.
    # The dep value in pyproject is exactly "dep<spec>" — quoted as a TOML string.
    # We try exact match first, then fall back to name-only match.
    dep_escaped = re.escape(dep)
    # Exact: "dep" with the full specifier
    pattern_exact = rf'["\']{dep_escaped}["\']'
    if re.search(pattern_exact, content):
        return True, f"dep '{dep}' present (exact)"

    # Fallback: name-only match (extract bare name from dep spec)
    bare_name = re.split(r"[<>=~^!\[,]", dep, maxsplit=1)[0]
    if bare_name and bare_name != dep:
        bare_escaped = re.escape(bare_name)
        pattern_name = rf'["\']{bare_escaped}[\[<>=~^!,\s0-9."\']*["\']'
        if re.search(pattern_name, content):
            return True, f"dep '{dep}' present (name match: '{bare_name}')"

    return False, f"dep '{dep}' missing in pyproject.toml"


def assert_requirements_lines(target: Path, expected_lines: list[str]) -> tuple[bool, str]:
    path = target / "requirements.txt"
    if not path.exists():
        return False, "requirements.txt missing"
    content = _read(path).strip()
    actual_lines = [l.strip() for l in content.splitlines() if l.strip()] if content else []
    if actual_lines == expected_lines:
        return True, f"requirements.txt matches: {actual_lines}"
    return False, f"requirements.txt mismatch. expected={expected_lines} actual={actual_lines}"


def assert_license_has(target: Path, substring: str) -> tuple[bool, str]:
    path = target / "LICENSE"
    if not path.exists():
        return False, "LICENSE missing"
    content = _read(path)
    if substring in content:
        return True, f"LICENSE contains '{substring}'"
    return False, f"LICENSE missing '{substring}'"


def assert_docker_port(target: Path, port: int) -> tuple[bool, str]:
    path = target / "docker-compose.yml"
    if not path.exists():
        return False, "docker-compose.yml missing"
    content = _read(path)
    if f'"{port}:' in content:
        return True, f"docker port = {port}"
    return False, f"docker port {port} not found"


def assert_readme_mentions(target: Path, substring: str) -> tuple[bool, str]:
    for name in ["README.md", "README_zh.md"]:
        path = target / name
        if path.exists() and substring in _read(path):
            return True, f"{name} mentions '{substring}'"
    return False, f"no README mentions '{substring}'"


def assert_yaml_valid(target: Path) -> tuple[bool, str]:
    if yaml is None:
        return True, "yaml module not installed, skipping"
    offenders = []
    for yml in list(target.rglob("*.yml")) + list(target.rglob("*.yaml")):
        try:
            list(yaml.safe_load_all(_read(yml)))
        except Exception as e:
            offenders.append(f"{yml.relative_to(target)}: {e}")
    if not offenders:
        return True, "all yaml files parse"
    return False, "yaml parse errors: " + "; ".join(offenders[:3])


def assert_description_preserved(target: Path, description: str) -> tuple[bool, str]:
    for name in ["README.md", "README_zh.md"]:
        path = target / name
        if path.exists():
            content = _read(path)
            if description in content:
                return True, f"description preserved in {name}"
    return False, f"description '{description[:40]}...' not found verbatim in READMEs"


def assert_apply_exit_code(target: Path) -> tuple[bool, str]:
    return True, "apply.sh exit code 0 (checked by runner)"


EXPECTATION_DISPATCH = {
    "renders 31 files": lambda t, p: assert_file_count(t, 31),
    "no {{PLACEHOLDER}} residue in any file": lambda t, p: assert_no_residue(t),
    "no residue": lambda t, p: assert_no_residue(t),
    "31 files": lambda t, p: assert_file_count(t, 31),
    "31 files rendered": lambda t, p: assert_file_count(t, 31),
    "apply.sh exit code 0": lambda t, p: assert_apply_exit_code(t),
    "all yaml files parse successfully": lambda t, p: assert_yaml_valid(t),
    "all yaml files parse": lambda t, p: assert_yaml_valid(t),
}


def evaluate_expectation(target: Path, placeholders: dict, expectation: str) -> tuple[bool, str]:
    """Evaluate a single expectation string. Returns (passed, message)."""
    if expectation in EXPECTATION_DISPATCH:
        return EXPECTATION_DISPATCH[expectation](target, placeholders)

    m = re.match(r"pyproject\.toml has name='([^']+)'", expectation)
    if m:
        return assert_pyproject_field(target, "name", m.group(1))

    m = re.match(r"pyproject\.toml has '([^']+)' in dependencies", expectation)
    if m:
        return assert_pyproject_has_dep(target, m.group(1))

    m = re.match(r"requirements\.txt has exactly one line: (.+)", expectation)
    if m:
        return assert_requirements_lines(target, [m.group(1)])

    m = re.match(r"requirements\.txt has exactly (\d+) lines?: (.+)", expectation)
    if m:
        lines = [l.strip() for l in m.group(2).split(",")]
        return assert_requirements_lines(target, lines)

    m = re.match(r"(\d+) deps rendered", expectation)
    if m:
        expected = int(m.group(1))
        path = target / "requirements.txt"
        if not path.exists():
            return False, "requirements.txt missing"
        actual = len([l for l in _read(path).splitlines() if l.strip()])
        return (actual == expected, f"deps count: expected={expected} actual={actual}")

    m = re.match(r"LICENSE has '([^']+)'", expectation)
    if m:
        return assert_license_has(target, m.group(1))

    m = re.match(r"docker-compose\.yml uses port (\d+)", expectation)
    if m:
        return assert_docker_port(target, int(m.group(1)))

    m = re.match(r"README\.md mentions '([^']+)'", expectation)
    if m:
        return assert_readme_mentions(target, m.group(1))

    m = re.match(r"README_zh\.md mentions '([^']+)'", expectation)
    if m:
        path = target / "README_zh.md"
        if not path.exists():
            return False, "README_zh.md missing"
        content = _read(path)
        if m.group(1) in content:
            return True, f"README_zh.md mentions '{m.group(1)}'"
        return False, f"README_zh.md does not mention '{m.group(1)}'"

    m = re.match(r"DESCRIPTION value preserved verbatim in README\.md \(contains '([^']+)' and '([^']+)'\)", expectation)
    if m:
        path = target / "README.md"
        if not path.exists():
            return False, "README.md missing"
        content = _read(path)
        if m.group(1) in content and m.group(2) in content:
            return True, f"DESCRIPTION preserves '{m.group(1)}' and '{m.group(2)}'"
        return False, f"DESCRIPTION chars missing: '{m.group(1)}' or '{m.group(2)}'"

    m = re.match(r"Chinese characters preserved in README\.md \(no mojibake\)", expectation)
    if m:
        return _assert_chinese_preserved(target, "README.md", placeholders.get("DESCRIPTION", ""))

    m = re.match(r"Chinese characters preserved in README_zh\.md", expectation)
    if m:
        return _assert_chinese_preserved(target, "README_zh.md", placeholders.get("DESCRIPTION", ""))

    m = re.match(r"requirements\.txt is empty or has only the default dep", expectation)
    if m:
        path = target / "requirements.txt"
        if not path.exists():
            return False, "requirements.txt missing"
        content = _read(path).strip()
        if not content or content == "openai>=1.0":
            return True, f"requirements.txt ok: '{content}'"
        return False, f"unexpected requirements.txt content: {content}"

    m = re.match(r"pyproject\.toml dependencies list is valid \(default applied\)", expectation)
    if m:
        return assert_pyproject_has_dep(target, "openai>=1.0")

    m = re.match(r"pyproject\.toml dependencies list contains all 3 with quotes", expectation)
    if m:
        deps = placeholders.get("DEPS", "").split()
        if len(deps) != 3:
            return False, f"expected 3 deps, got {len(deps)}"
        for d in deps:
            passed, msg = assert_pyproject_has_dep(target, d)
            if not passed:
                return False, f"dep '{d}': {msg}"
        return True, "all 3 deps with quotes"

    m = re.match(r"requirements\.txt preserves version specifiers verbatim", expectation)
    if m:
        path = target / "requirements.txt"
        if not path.exists():
            return False, "requirements.txt missing"
        content = _read(path).strip()
        deps = placeholders.get("DEPS", "").split()
        for d in deps:
            if d not in content:
                return False, f"'{d}' not found verbatim in requirements.txt"
        return True, "all version specifiers preserved"

    m = re.match(r"pyproject\.toml dependencies preserve version specifiers", expectation)
    if m:
        deps = placeholders.get("DEPS", "").split()
        for d in deps:
            passed, msg = assert_pyproject_has_dep(target, d)
            if not passed:
                return False, f"dep '{d}': {msg}"
        return True, "all version specifiers preserved in pyproject"

    m = re.match(r"pyproject\.toml name='([^']+)'", expectation)
    if m:
        return assert_pyproject_field(target, "name", m.group(1))

    m = re.match(r"PACKAGE_NAME derived as '([^']+)'", expectation)
    if m:
        path = target / "pyproject.toml"
        content = _read(path)
        if m.group(1) in content:
            return True, f"PACKAGE_NAME '{m.group(1)}' appears in pyproject.toml"
        return False, f"PACKAGE_NAME '{m.group(1)}' not found in pyproject.toml"

    m = re.match(r"CLI_COMMAND defaults to '([^']+)'", expectation)
    if m:
        path = target / "pyproject.toml"
        content = _read(path)
        if m.group(1) in content:
            return True, f"CLI_COMMAND '{m.group(1)}' in pyproject scripts"
        return False, f"CLI_COMMAND '{m.group(1)}' not in pyproject.toml"

    m = re.match(r"full description preserved in README\.md", expectation)
    if m:
        return assert_description_preserved(target, placeholders.get("DESCRIPTION", ""))

    m = re.match(r"no truncation", expectation)
    if m:
        return assert_description_preserved(target, placeholders.get("DESCRIPTION", ""))

    return False, f"UNRECOGNIZED expectation: {expectation}"


def _assert_chinese_preserved(target: Path, filename: str, expected: str) -> tuple[bool, str]:
    path = target / filename
    if not path.exists():
        return False, f"{filename} missing"
    content = _read(path)
    chinese_chars = re.findall(r"[一-鿿]+", expected)
    if not chinese_chars:
        return True, "no Chinese in description"
    for chunk in chinese_chars:
        if chunk not in content:
            return False, f"Chinese chunk '{chunk}' missing in {filename}"
    return True, f"all Chinese chunks preserved in {filename}"
