# Lab agent entry (agent-foundry)

For agents working inside the lab mesh.

| Layer | Where | Role |
|-------|--------|------|
| Service index | [../infra/registry.md](../infra/registry.md) | Graph Memory, DSM, Agent config, Atlas |
| Instruction pack | this repo’s Agent config MCP → `rules/` via `catalog.json` | memory, secrets, DSM, lab-services, **atlas-knowledge**, **skills-registry** handbook |

`get_bundle` returns that pack **plus** this repo’s [AGENTS.md](AGENTS.md). Default is **all** rules, **`mode=full`**. One rule: `get_bundle(rule="lab-services")`. Small/local models: `get_bundle(mode="compact")`. Follow the pack; do not re-fetch every turn. Local `rules/` is lab overlay (gitignored). `skills_registry.md` lives in the foundry root and is served as `agent-config://shared/skills-registry`.

## Session start (once)

1. `get_bundle(project="agent-foundry")` on Agent config (`http://127.0.0.1:8090/mcp`). Use `mode="compact"` only on small/local models.
2. Follow the pack.
3. Graph Memory (required): operational memory (`owner_id=riverlab`).
4. Atlas (wiki): `marat_agents` → `context` → `agent-foundry`.

## agent-foundry-only constants

| | |
|--|--|
| `get_bundle` `project` | `agent-foundry` |
| Graph Memory `owner_id` | `riverlab` |
| Graph Memory `metadata.project` | `agent-foundry` |
| Atlas user | `marat_agents` |
| Atlas collections | `context` → `agent-foundry` |
| DSM | pack `dsm-filing`; mirror tasks into Atlas |

If services are unavailable — continue with README + [AGENTS.md](AGENTS.md) and tell the user.
