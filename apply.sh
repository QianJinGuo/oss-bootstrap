#!/usr/bin/env bash
# oss-bootstrap — apply templates to a new project directory
#
# Usage:
#   bash apply.sh <target_dir> [placeholders.env]
#
# Placeholders can be provided via:
#   1. Environment variables (export PROJECT_NAME=... before running)
#   2. A .env-style file passed as the second argument
#
# Required placeholders:
#   PROJECT_NAME   - kebab-case repo name (e.g. my-cool-tool)
#   DESCRIPTION   - one-line English description
#   AUTHOR        - your name
#   GITHUB_USER   - your GitHub username
#
# Optional placeholders (have sensible defaults):
#   CLI_COMMAND, PACKAGE_NAME, MAIN_FUNCTION, PORT, STATIC_DIR, etc.
#   See placeholders.env.example for the full list.

set -euo pipefail

# --- Locate script dir (handles symlinks) ---
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TEMPLATES_DIR="$SCRIPT_DIR/templates"

# --- Args ---
TARGET_DIR="${1:-}"
PLACEHOLDERS_FILE="${2:-}"

if [[ -z "$TARGET_DIR" ]]; then
    echo "Usage: bash apply.sh <target_dir> [placeholders.env]"
    echo ""
    echo "Required placeholders (set via env or placeholders file):"
    echo "  PROJECT_NAME, DESCRIPTION, AUTHOR, GITHUB_USER"
    echo ""
    echo "Example:"
    echo "  PROJECT_NAME=my-tool DESCRIPTION='Does X' AUTHOR=joe GITHUB_USER=joe \\"
    echo "    bash apply.sh ./my-tool"
    exit 1
fi

# --- Load placeholders file if provided ---
if [[ -n "$PLACEHOLDERS_FILE" && -f "$PLACEHOLDERS_FILE" ]]; then
    set -a
    # shellcheck disable=SC1090
    source "$PLACEHOLDERS_FILE"
    set +a
fi

# --- Validate required placeholders ---
REQUIRED=(PROJECT_NAME DESCRIPTION AUTHOR GITHUB_USER)
MISSING=()
for var in "${REQUIRED[@]}"; do
    if [[ -z "${!var:-}" ]]; then
        MISSING+=("$var")
    fi
done
if [[ ${#MISSING[@]} -gt 0 ]]; then
    echo "ERROR: Missing required placeholders: ${MISSING[*]}"
    echo "Set them via environment variables or pass a placeholders file."
    exit 1
fi

# --- Validate PROJECT_NAME is a legal Python package name ---
# Package names: letters, digits, underscores, hyphens (hyphens -> underscores).
# Reject dots, spaces, leading digits, or non-ASCII (would break src/<pkg>/ path).
PKG_CHECK="${PROJECT_NAME//-/_}"
if [[ ! "$PKG_CHECK" =~ ^[A-Za-z_][A-Za-z0-9_]*$ ]]; then
    echo "ERROR: PROJECT_NAME '$PROJECT_NAME' is not a legal Python package name."
    echo "Allowed: letters, digits, hyphens, underscores (must start with letter or underscore)."
    echo "Rejected characters: dots, spaces, leading digits, special chars."
    echo "Example: my-cool-tool (valid), my.tool (invalid: contains dot)"
    exit 1
fi

# --- Set defaults for optional placeholders ---
: "${CLI_COMMAND:=${PROJECT_NAME//-/_}}"
: "${PACKAGE_NAME:=$(echo "$PROJECT_NAME" | tr '-' '_')}"
: "${PACKAGE_PATH:=src.$(echo "$PROJECT_NAME" | tr '-' '_')}"
: "${MAIN_FUNCTION:=main}"
: "${PORT:=8000}"
: "${STATIC_DIR:=gallery}"
: "${GENERATED_DIR:=output}"
: "${SERVICE_NAME:=${PROJECT_NAME//-/_}}"
: "${API_KEY_ENV:=$(echo "$PROJECT_NAME" | tr '[:lower:]' '[:upper:]' | tr '-' '_')_API_KEY}"
: "${CONFIG_ENV_1:=DEBUG}"
: "${CONFIG_ENV_2:=LOG_LEVEL}"
: "${CONFIG_FILE:=config/pipeline.yaml}"
: "${CONFIG_FILE_NAME:=pipeline.yaml}"
: "${CONFIG_KEY:=llm}"
: "${CONFIG_FIELD:=provider}"
: "${DEFAULT_VALUE:=openai}"
: "${CONFIG_OPTION_1:=provider choice}"
: "${CONFIG_OPTION_2:=model name}"
: "${SAMPLE_DIR:=sample_styles}"
: "${SAMPLE_FILE:=reference.html}"
: "${KEYWORDS:=\"${PROJECT_NAME}\", \"tool\", \"cli\"}"
: "${LICENSE_DESCRIPTION:=use it freely}"
: "${LICENSE_DESCRIPTION_ZH:=可自由使用}"
: "${ONE_LINE_DESCRIPTION:=$DESCRIPTION}"
: "${ONE_LINE_DESCRIPTION_ZH:=$DESCRIPTION}"
: "${DESCRIPTION_ZH:=$DESCRIPTION}"
: "${PRIMARY_FEATURE:=Quick Start}"
: "${PRIMARY_FEATURE_ZH:=快速开始}"
: "${CORE_MODULE:=core module}"
: "${CORE_FEATURE:=core functionality}"
: "${CONFIG_DESCRIPTION:=configuration}"
: "${CONFIG_DESCRIPTION_ZH:=配置}"
: "${SCRIPTS_DESCRIPTION:=build/utility scripts}"
: "${MODULE_1:=core}"
: "${MODULE_2:=cli}"
: "${MODULE_3:=utils}"
: "${MODULE_1_DESCRIPTION:=core logic}"
: "${MODULE_1_DESCRIPTION_ZH:=核心逻辑}"
: "${MODULE_2_DESCRIPTION:=CLI entry}"
: "${MODULE_2_DESCRIPTION_ZH:=CLI 入口}"
: "${MODULE_3_DESCRIPTION:=utilities}"
: "${MODULE_3_DESCRIPTION_ZH:=工具函数}"
: "${EXAMPLE_INPUT:=input_data}"
: "${CLI_EXAMPLE_ARGS:=--help}"
: "${ACTION_NAME:=$(echo "$PROJECT_NAME" | sed 's/.*/\u&/') Action}"
: "${ACTION_DESCRIPTION:=Run ${PROJECT_NAME} in CI}"
: "${ACTION_INPUT_DESCRIPTION:=Files to process (glob)}"
: "${ACTION_THRESHOLD_DESCRIPTION:=Threshold (default 4)}"
: "${ACTION_THRESHOLD_DEFAULT:=4}"
: "${ACTION_OUTPUT_SCORE_DESCRIPTION:=Best score}"
: "${ACTION_OUTPUT_PASSED_DESCRIPTION:=Whether all passed}"
: "${CODE_OF_CONDUCT_EMAIL:=conduct@${GITHUB_USER}.example}"
: "${SECURITY_EMAIL:=security@${GITHUB_USER}.example}"

# Date defaults
: "${YEAR:=$(date +%Y)}"
: "${MONTH:=$(date +%m)}"
: "${DAY:=$(date +%d)}"

# DEPS handling — newline-separated string -> quoted list for pyproject
if [[ -z "${DEPS:-}" ]]; then
    DEPS="openai>=1.0"
    DEPS_PYPROJECT="\"openai>=1.0\""
    DEPS_REQS="openai>=1.0"
else
    DEPS_PYPROJECT=""
    for dep in $DEPS; do
        DEPS_PYPROJECT+="\"$dep\", "
    done
    DEPS_PYPROJECT="${DEPS_PYPROJECT%, }"
    DEPS_REQS="$(echo "$DEPS" | tr ' ' '\n')"
fi
export DEPS_PYPROJECT DEPS_REQS

# --- Prepare target directory ---
if [[ -e "$TARGET_DIR" && "$(ls -A "$TARGET_DIR" 2>/dev/null)" ]]; then
    echo "ERROR: Target directory '$TARGET_DIR' exists and is not empty."
    echo "Refusing to overwrite. Use an empty or non-existent directory."
    exit 1
fi
mkdir -p "$TARGET_DIR"

# --- Build sed replacement expression ---
TMP_SED="$(mktemp)"
trap 'rm -f "$TMP_SED"' EXIT

add_sed() {
    local key="$1"
    local val="$2"
    local escaped
    escaped="${val//\\/\\\\}"
    escaped="${escaped//|/\\|}"
    escaped="${escaped//&/\\&}"
    printf 's|{{%s}}|%s|g\n' "$key" "$escaped" >> "$TMP_SED"
}

PLACEHOLDER_KEYS=(
    PROJECT_NAME DESCRIPTION DESCRIPTION_ZH AUTHOR GITHUB_USER
    CLI_COMMAND PACKAGE_NAME PACKAGE_PATH MAIN_FUNCTION
    PORT STATIC_DIR GENERATED_DIR SERVICE_NAME
    API_KEY_ENV CONFIG_ENV_1 CONFIG_ENV_2
    CONFIG_FILE CONFIG_FILE_NAME CONFIG_KEY CONFIG_FIELD DEFAULT_VALUE
    CONFIG_OPTION_1 CONFIG_OPTION_2
    SAMPLE_DIR SAMPLE_FILE KEYWORDS
    LICENSE_DESCRIPTION LICENSE_DESCRIPTION_ZH
    ONE_LINE_DESCRIPTION ONE_LINE_DESCRIPTION_ZH
    PRIMARY_FEATURE PRIMARY_FEATURE_ZH
    CORE_MODULE CORE_FEATURE
    CONFIG_DESCRIPTION CONFIG_DESCRIPTION_ZH SCRIPTS_DESCRIPTION
    MODULE_1 MODULE_2 MODULE_3
    MODULE_1_DESCRIPTION MODULE_1_DESCRIPTION_ZH
    MODULE_2_DESCRIPTION MODULE_2_DESCRIPTION_ZH
    MODULE_3_DESCRIPTION MODULE_3_DESCRIPTION_ZH
    EXAMPLE_INPUT CLI_EXAMPLE_ARGS
    ACTION_NAME ACTION_DESCRIPTION
    ACTION_INPUT_DESCRIPTION ACTION_THRESHOLD_DESCRIPTION ACTION_THRESHOLD_DEFAULT
    ACTION_OUTPUT_SCORE_DESCRIPTION ACTION_OUTPUT_PASSED_DESCRIPTION
    CODE_OF_CONDUCT_EMAIL SECURITY_EMAIL
    YEAR MONTH DAY
    DEPS_PYPROJECT
)

for key in "${PLACEHOLDER_KEYS[@]}"; do
    val="${!key:-}"
    add_sed "$key" "$val"
done

# Render {{#DEPS}}...{{DEP}}...{{/DEPS}} blocks using pure bash.
# Avoids python3 dependency (Linux musl containers may lack python3 by default).
# Each block is replaced by repeating its inner template once per dep,
# with {{DEP}} substituted. Preserves indentation from the template's inner block.
render_deps_block() {
    local file="$1"
    local deps="$2"
    local content

    content=$(cat "$file")

    if [[ "$content" =~ ^(.*)\{\{#DEPS\}\}(.*)\{\{/DEPS\}\}(.*)$ ]]; then
        local before="${BASH_REMATCH[1]}"
        local inner="${BASH_REMATCH[2]}"
        local after="${BASH_REMATCH[3]}"

        # Determine indent: leading whitespace on the line containing {{#DEPS}}
        local indent=""
        local line_before="${before##*$'\n'}"
        if [[ "$line_before" =~ ^([[:space:]]*)$ ]]; then
            indent="$line_before"
        fi

        local rendered=""
        local dep
        for dep in $deps; do
            local line="${inner//\{\{DEP\}\}/$dep}"
            # If inner doesn't start with whitespace, prepend the block's indent
            if [[ -n "$indent" && "$line" != [[:space:]]* ]]; then
                line="${indent}${line}"
            fi
            rendered+="${line}"
        done

        printf '%s%s%s' "$before" "$rendered" "$after" > "$file"
    fi
}

# --- Copy and replace ---
echo "Applying templates to: $TARGET_DIR"
FILE_COUNT=0

while IFS= read -r -d '' src_path; do
    rel="${src_path#$TEMPLATES_DIR/}"
    dst_path="$TARGET_DIR/$rel"
    mkdir -p "$(dirname "$dst_path")"

    case "$rel" in
        placeholders.env.example) continue ;;
    esac

    sed -f "$TMP_SED" "$src_path" > "$dst_path"

    case "$rel" in
        requirements.txt|pyproject.toml)
            render_deps_block "$dst_path" "$DEPS"
            ;;
    esac

    FILE_COUNT=$((FILE_COUNT + 1))
    echo "  + $rel"
done < <(find "$TEMPLATES_DIR" -type f -print0)

# --- Generate dynamic src/ and tests/ scaffolds ---
# These aren't in templates/ because the package dir name depends on PACKAGE_NAME.

PKG_DIR="$TARGET_DIR/src/$PACKAGE_NAME"
mkdir -p "$PKG_DIR" "$TARGET_DIR/tests"

cat > "$PKG_DIR/__init__.py" <<EOF
"""${PACKAGE_NAME} — ${DESCRIPTION}

Generated by oss-bootstrap. Replace this placeholder with real implementation.
"""

__version__ = "0.1.0"


def main() -> int:
    """CLI entry point. Returns exit code (0 = success)."""
    print("${PROJECT_NAME} — placeholder.")
    print("Edit src/${PACKAGE_NAME}/__init__.py to implement.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
EOF
FILE_COUNT=$((FILE_COUNT + 1))
echo "  + src/$PACKAGE_NAME/__init__.py"

cat > "$TARGET_DIR/tests/__init__.py" <<'EOF'
EOF
FILE_COUNT=$((FILE_COUNT + 1))
echo "  + tests/__init__.py"

cat > "$TARGET_DIR/tests/test_basic.py" <<EOF
"""Smoke tests for ${PACKAGE_NAME}.

Verify the package imports and the main entry point is callable.
Replace with real tests as the project grows.
"""

from ${PACKAGE_NAME} import main


def test_main_returns_int():
    result = main()
    assert isinstance(result, int)


def test_main_succeeds(capsys):
    result = main()
    captured = capsys.readouterr()
    assert result == 0
    assert len(captured.out) > 0


def test_package_importable():
    import ${PACKAGE_NAME}

    assert hasattr(${PACKAGE_NAME}, "main")
EOF
FILE_COUNT=$((FILE_COUNT + 1))
echo "  + tests/test_basic.py"

echo ""
echo "Done: $FILE_COUNT files written to $TARGET_DIR"
echo ""
echo "Next steps:"
echo "  1. cd $TARGET_DIR"
echo "  2. Search for any remaining {{...}} placeholders and fix manually"
echo "  3. git init && git add -A && git commit -m 'chore: initial commit'"
echo "  4. Push to GitHub and enable Settings -> Pages -> Source: GitHub Actions"
echo "  5. gh release create v0.1.0 --generate-notes"
