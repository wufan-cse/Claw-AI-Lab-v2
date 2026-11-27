#!/usr/bin/env bash
set -euo pipefail

# =========================
# Research Project GPU Server Setup
# =========================

PROJECT_ROOT="${PROJECT_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}"
PROJECT_BRANCH="${PROJECT_BRANCH:-preview-v1.0.0}"
# Optional repository URL for cloning into a new PROJECT_ROOT.
GITHUB_REPO="${GITHUB_REPO:-}"
GITHUB_TOKEN="${GITHUB_TOKEN:-}"

echo "==> 1. Install / load nvm"

if [ ! -d "$HOME/.nvm" ]; then
  curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.4/install.sh | bash
fi

export NVM_DIR="$HOME/.nvm"

if [ -s "$NVM_DIR/nvm.sh" ]; then
  . "$NVM_DIR/nvm.sh"
else
  echo "ERROR: nvm.sh not found at $NVM_DIR/nvm.sh"
  exit 1
fi

echo "==> 2. Install / use Node.js v24.16.0"

nvm install 24.16.0
nvm use 24.16.0
npm i -g @openai/codex

echo "Node version:"
node -v

echo "==> 3. Prepare project"

if [ -d "$PROJECT_ROOT/.git" ]; then
  echo "Project already exists at $PROJECT_ROOT"
  cd "$PROJECT_ROOT"
  git fetch origin
  git checkout "$PROJECT_BRANCH"
  git pull origin "$PROJECT_BRANCH"
elif [ -d "$PROJECT_ROOT/skills" ]; then
  echo "Using local project at $PROJECT_ROOT"
else
  if [ -z "$GITHUB_REPO" ]; then
    echo "ERROR: Set GITHUB_REPO to the repository URL before cloning."
    exit 1
  fi

  mkdir -p "$(dirname "$PROJECT_ROOT")"
  REPO_URL="$GITHUB_REPO"
  case "$REPO_URL" in
    github.com/*) REPO_URL="https://$REPO_URL" ;;
  esac
  if [ -n "$GITHUB_TOKEN" ] && [[ "$REPO_URL" == https://* ]]; then
    REPO_URL="https://x-access-token:${GITHUB_TOKEN}@${REPO_URL#https://}"
  fi

  git clone -b "$PROJECT_BRANCH" "$REPO_URL" "$PROJECT_ROOT"
fi

mkdir -p "$PROJECT_ROOT"/{datasets,pretrained_weights}

echo "==> 4. Check project required paths"

if [ ! -d "$PROJECT_ROOT" ]; then
  echo "ERROR: Project directory not found: $PROJECT_ROOT"
  exit 1
fi

if [ ! -d "$PROJECT_ROOT/skills" ]; then
  echo "ERROR: skills not found: $PROJECT_ROOT/skills"
  exit 1
fi

if [ ! -f "$PROJECT_ROOT/.env" ]; then
  echo "WARNING: .env not found at $PROJECT_ROOT/.env"
  echo "Research run usually expects this file on the GPU server."
fi

echo "==> 5. Check Codex CLI"

if ! command -v codex >/dev/null 2>&1; then
  echo "ERROR: codex command not found."
  echo "Please install Codex CLI manually and make sure 'codex --version' works."
  exit 1
fi

codex --version

echo "==> 6. Check Codex authentication"

set +e
codex exec "echo codex_auth_ok" >/tmp/codex_check.log 2>&1
CODEX_STATUS=$?
set -e

if [ "$CODEX_STATUS" -ne 0 ]; then
  echo "ERROR: Codex CLI is installed but not authenticated or cannot run non-interactively."
  echo "Please login/authenticate Codex on this GPU server first."
  echo "Debug output:"
  cat /tmp/codex_check.log
  exit 1
fi

cat /tmp/codex_check.log

echo "==> 7. Check Python environment"

if [ -x "/root/miniconda3/bin/python" ]; then
  PYTHON_BIN="/root/miniconda3/bin/python"
elif command -v python3 >/dev/null 2>&1; then
  PYTHON_BIN="$(command -v python3)"
elif command -v python >/dev/null 2>&1; then
  PYTHON_BIN="$(command -v python)"
else
  echo "ERROR: No usable Python found."
  exit 1
fi

echo "Python binary: $PYTHON_BIN"
"$PYTHON_BIN" --version

echo "==> 8. Optional: check sshpass"

if command -v sshpass >/dev/null 2>&1; then
  echo "sshpass found: $(command -v sshpass)"
else
  echo "WARNING: sshpass not found."
  echo "If ResearchHub uses password SSH from the Web service machine, install sshpass there."
fi

echo ""
echo "=================================="
echo "Project GPU server check complete"
echo "=================================="
echo "Project path: $PROJECT_ROOT"
echo "skills: $PROJECT_ROOT/skills"
echo "env file: $PROJECT_ROOT/.env"
echo "python: $PYTHON_BIN"
echo "node: $(node -v)"
echo "codex: $(codex --version)"
