# agent-foundry

Portable agent skills + example project bindings (Cursor + Antigravity), plus a thin **agent-config MCP** that serves instruction markdown over Streamable HTTP.

```text
.agent/project.yaml          # example — copy into your repo as needed
skills/                      # source of truth (role skills, etc.)
skills/_portable/BINDING.md
scripts/install-skills.sh    # install into IDE discovery paths
scripts/install-playwright-mcp.sh  # UX browser stack (@playwright/mcp + headless shell)
config/playwright-mcp/       # MCP client snippets for UX skills
agent_config_mcp/            # Streamable HTTP MCP (get_bundle + resources)
rules/                       # local served markdown + catalog.json (uri → path; gitignored)
stash/                       # upstream refresh hints (gitignored)
config/agents/               # optional per-agent overlays
```

## Skills install

```bash
./scripts/install-skills.sh
```

Targets:

- `~/.cursor/skills/<name>` — Cursor
- `~/.gemini/config/skills/<name>` — Antigravity / Gemini (all workspaces)
- `~/.agents/skills/<name>` — Codex and other runtimes that scan this path

Never touches `~/.cursor/skills-cursor`. After install, reload the IDE.

Cursor also discovers `~/.agents/skills`, so the default install may list a
skill twice in Cursor. Pass `--no-agents` to skip that target, or
`--agents-only` / `--cursor-only` / `--gemini-only` to install just one.

Options: `--dry-run`, `--cursor-only`, `--gemini-only`, `--agents-only`, `--no-agents`.  
Legacy alias: `./scripts/link-to-cursor.sh`.

## Playwright MCP (UX browser skills)

Default driver for `/ux-test-lite`, `/ux-test-hard`, and `/ui-ab-test`:

```bash
./scripts/install-playwright-mcp.sh
./scripts/install-playwright-mcp.sh --check
```

Wire the IDE MCP client with snippets under `config/playwright-mcp/`
(Cursor, Codex, Claude Code, Antigravity, generic), then reload.

## Agent config MCP

Thin read-only Streamable HTTP MCP: serves instruction markdown. URI map is local `rules/catalog.json` (not in git).

```bash
uv sync
uv run agent-config-mcp --host 127.0.0.1 --port 8090
# http://127.0.0.1:8090/mcp
```

Session start: `get_bundle(project="<folder>")` once. Optional `agent=<id>` adds `config/agents/<id>.md`.
