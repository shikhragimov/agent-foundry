#!/usr/bin/env bash
# Install / verify Playwright MCP (@playwright/mcp) and Chromium Headless Shell
# for agent-foundry UX skills (/ux-test-lite, /ux-test-hard, /ui-ab-test).
#
# Default stack:
#   @playwright/mcp  +  chromium-headless-shell  (headless Chromium shell)
#
# Does not modify IDE MCP client configs — see config/playwright-mcp/ for
# ready-to-paste snippets. Reload the IDE after wiring MCP.

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DRY_RUN=0
CHECK_ONLY=0
WITH_DEPS=0
MCP_SPEC="${PLAYWRIGHT_MCP_SPEC:-@playwright/mcp@latest}"

usage() {
  cat <<'EOF'
Usage: install-playwright-mcp.sh [options]

  Install or verify @playwright/mcp and Playwright's chromium-headless-shell
  (Chrome Headless Shell). Used by UX browser skills as the default driver.

Options:
  --check          Verify Node, npx, package resolve, and headless-shell cache
                   (no install). Exit 0 if ready, 1 otherwise.
  --dry-run        Print actions without installing browsers or packages
  --with-deps      Pass --with-deps to Playwright browser install (OS libs)
  --mcp-spec SPEC  npm package spec (default: @playwright/mcp@latest)
  -h, --help       Show this help

Examples:
  ./scripts/install-playwright-mcp.sh
  ./scripts/install-playwright-mcp.sh --check
  ./scripts/install-playwright-mcp.sh --dry-run
  ./scripts/install-playwright-mcp.sh --with-deps

After install, add an MCP server entry from config/playwright-mcp/ and reload
the IDE. Skills assume Playwright MCP + Chrome Headless Shell are available.
EOF
}

log() { printf '%s\n' "$*"; }
err() { printf 'error: %s\n' "$*" >&2; }

while [[ $# -gt 0 ]]; do
  case "$1" in
    --check) CHECK_ONLY=1; shift ;;
    --dry-run) DRY_RUN=1; shift ;;
    --with-deps) WITH_DEPS=1; shift ;;
    --mcp-spec)
      [[ $# -ge 2 ]] || { err "--mcp-spec needs a value"; exit 2; }
      MCP_SPEC="$2"
      shift 2
      ;;
    -h|--help) usage; exit 0 ;;
    *) err "unknown argument: $1"; usage >&2; exit 2 ;;
  esac
done

need_cmd() {
  if ! command -v "$1" >/dev/null 2>&1; then
    err "missing required command: $1"
    return 1
  fi
}

find_headless_shell() {
  local cache="${PLAYWRIGHT_BROWSERS_PATH:-$HOME/.cache/ms-playwright}"
  if [[ ! -d "$cache" ]]; then
    return 1
  fi
  # Typical layouts: chromium_headless_shell-*/chrome-linux/headless_shell
  # or chrome-headless-shell / headless_shell under ms-playwright.
  local found
  found="$(find "$cache" -type f \( -name 'headless_shell' -o -name 'chrome-headless-shell' \) 2>/dev/null | head -n 1 || true)"
  if [[ -n "$found" && -x "$found" ]]; then
    printf '%s\n' "$found"
    return 0
  fi
  return 1
}

check_node() {
  need_cmd node || return 1
  need_cmd npx || return 1
  local major
  major="$(node -p 'process.versions.node.split(".")[0]' 2>/dev/null || echo 0)"
  if [[ "$major" -lt 18 ]]; then
    err "Node.js >= 18 required (found $(node -v 2>/dev/null || echo unknown))"
    return 1
  fi
  log "node: $(node -v)"
  log "npx:  $(npx -v)"
  return 0
}

resolve_mcp() {
  log "resolving: $MCP_SPEC"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    log "  would run: npx -y $MCP_SPEC --help"
    return 0
  fi
  if ! npx -y "$MCP_SPEC" --help >/tmp/playwright-mcp-help.txt 2>&1; then
    err "failed to resolve $MCP_SPEC via npx"
    [[ -f /tmp/playwright-mcp-help.txt ]] && head -n 20 /tmp/playwright-mcp-help.txt >&2
    return 1
  fi
  if ! head -n 8 /tmp/playwright-mcp-help.txt | grep -qiE 'playwright|mcp|usage|option|browser'; then
    log "  note: help output looked unusual; continuing"
  fi
  log "  ok: $MCP_SPEC resolves"
  return 0
}

install_shell() {
  # Prefer MCP-aligned installer so the headless-shell revision matches the
  # MCP package's playwright-core pin. Fall back to playwright CLI --only-shell.
  log "installing chromium-headless-shell (Chrome Headless Shell)"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    log "  would try: npx -y $MCP_SPEC install-browser chromium"
    if [[ "$WITH_DEPS" -eq 1 ]]; then
      log "  would try: npx -y playwright install --with-deps --only-shell"
    else
      log "  would try: npx -y playwright install --only-shell"
    fi
    return 0
  fi

  if npx -y "$MCP_SPEC" install-browser chromium \
      >/tmp/playwright-shell-install.txt 2>&1; then
    log "  ok: MCP install-browser chromium"
    return 0
  fi

  local args=(install --only-shell)
  if [[ "$WITH_DEPS" -eq 1 ]]; then
    args=(install --with-deps --only-shell)
  fi
  log "  MCP install-browser unavailable; falling back to: npx -y playwright ${args[*]}"
  if npx -y playwright "${args[@]}" >>/tmp/playwright-shell-install.txt 2>&1; then
    log "  ok: playwright ${args[*]}"
    return 0
  fi

  err "chromium-headless-shell install failed"
  tail -n 40 /tmp/playwright-shell-install.txt >&2 || true
  return 1
}

print_config_hint() {
  log ""
  log "Next steps:"
  log "  1. Wire MCP client config — see $REPO_ROOT/config/playwright-mcp/"
  log "  2. Prefer headless Chromium shell:"
  log "       npx @playwright/mcp@latest --headless --isolated --caps=vision,devtools,testing,storage"
  log "     or --config $REPO_ROOT/config/playwright-mcp/mcp.chromium-headless.json"
  log "  3. Reload Cursor / Codex / Claude Code / Antigravity so the server appears."
  log "  4. UX skills: /ux-test-lite, /ux-test-hard, /ui-ab-test"
}

# --- main ---

log "repo: $REPO_ROOT"
log "mcp:  $MCP_SPEC"
[[ "$DRY_RUN" -eq 1 ]] && log "mode: dry-run"
[[ "$CHECK_ONLY" -eq 1 ]] && log "mode: check"

if ! check_node; then
  exit 1
fi

shell_path=""
if shell_path="$(find_headless_shell)"; then
  log "headless-shell: found $shell_path"
else
  log "headless-shell: not found under ${PLAYWRIGHT_BROWSERS_PATH:-$HOME/.cache/ms-playwright}"
fi

if [[ "$CHECK_ONLY" -eq 1 ]]; then
  ok=1
  if ! resolve_mcp; then ok=0; fi
  if [[ -z "$shell_path" ]]; then
    err "chromium-headless-shell missing — run: ./scripts/install-playwright-mcp.sh"
    ok=0
  fi
  if [[ "$ok" -eq 1 ]]; then
    log ""
    log "check: ready (Playwright MCP + Chrome Headless Shell)"
    print_config_hint
    exit 0
  fi
  log ""
  log "check: not ready"
  exit 1
fi

resolve_mcp
install_shell

if [[ "$DRY_RUN" -eq 0 ]]; then
  if shell_path="$(find_headless_shell)"; then
    log "headless-shell: $shell_path"
  else
    err "install reported success but headless_shell binary was not found"
    err "set PLAYWRIGHT_BROWSERS_PATH if you use a custom cache"
    exit 1
  fi
fi

log ""
log "done."
print_config_hint
