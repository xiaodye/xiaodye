#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
OUT_DIR="${REPO_DIR}/assets"
PYTHON_BIN="/Library/Frameworks/Python.framework/Versions/3.14/bin/python3"

# Resolve stable PATH for non-interactive launchd runs (fnm + homebrew + system)
FNM_DEFAULT_BIN="${HOME}/.local/share/fnm/aliases/default/bin"
FNM_NODE_BIN="${HOME}/.local/share/fnm/node-versions/v24.19.0/installation/bin"
export PATH="${FNM_DEFAULT_BIN}:${FNM_NODE_BIN}:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:${PATH:-}"

TOKSCALE_BIN="$(command -v tokscale || true)"
if [[ -z "${TOKSCALE_BIN}" ]]; then
  echo "[error] tokscale binary not found in PATH=${PATH}" >&2
  exit 1
fi

if [[ ! -x "${PYTHON_BIN}" ]]; then
  PYTHON_BIN="$(command -v python3)"
fi

cd "${REPO_DIR}"

# Optionally sync running Antigravity server (non-fatal if IDE is closed)
"${TOKSCALE_BIN}" antigravity sync --no-spinner >/dev/null 2>&1 || true

# Pull latest remote changes cleanly before generating
git -c http.version=HTTP/1.1 pull --rebase --autostash origin main >/dev/null 2>&1 || true

# Regenerate light & dark SVG dashboards
"${PYTHON_BIN}" "${REPO_DIR}/scripts/generate_token_svg.py" \
  --tokscale-bin "${TOKSCALE_BIN}" \
  --out-dir "${OUT_DIR}"

# Only commit & push if SVG content actually changed
if ! git diff --quiet -- assets/ai-tokens-light.svg assets/ai-tokens-dark.svg 2>/dev/null || \
   [[ -n "$(git ls-files --others --exclude-standard assets/ai-tokens-light.svg assets/ai-tokens-dark.svg)" ]]; then
  git add assets/ai-tokens-light.svg assets/ai-tokens-dark.svg
  git commit -m "chore: update AI token usage dashboard ($(date +%Y-%m-%d))"
  git -c http.version=HTTP/1.1 push origin main
  echo "[ok] Pushed updated AI token usage SVGs to GitHub."
else
  echo "[ok] No token usage changes; skipping push."
fi
