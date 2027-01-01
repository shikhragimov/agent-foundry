"""Assemble get_bundle payloads in full or compact mode."""

from __future__ import annotations

import os
import re
from typing import Any

from agent_config_mcp.catalog import (
    DocRef,
    find_shared_rule,
    projects_root,
    read_doc,
    resolve_agent_instructions,
    resolve_project_agents,
    shared_docs,
)

_MODES = {"full", "compact"}
_TABLE_ROW = re.compile(r"^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|")


def default_mode() -> str:
    raw = (os.environ.get("AGENT_CONFIG_DEFAULT_MODE") or "full").strip().lower()
    return raw if raw in _MODES else "full"


def normalize_mode(mode: str | None) -> str:
    raw = (mode or default_mode()).strip().lower()
    if raw not in _MODES:
        raise ValueError(f"mode must be 'full' or 'compact', got {mode!r}")
    return raw


def _first_prose(text: str, limit: int = 180) -> str:
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or stripped.startswith("|") or stripped.startswith("```"):
            continue
        if stripped.startswith("<!--"):
            continue
        if len(stripped) > limit:
            return stripped[: limit - 1].rstrip() + "…"
        return stripped
    return ""


def compact_skills_index(text: str) -> str:
    """Skill names + one-liners from the registry table."""
    lines = ["# Skills registry (compact)", ""]
    in_table = False
    for line in text.splitlines():
        if line.startswith("| Skill |"):
            in_table = True
            continue
        if in_table:
            if not line.startswith("|"):
                break
            if re.match(r"^\|\s*-+", line):
                continue
            match = _TABLE_ROW.match(line)
            if not match:
                continue
            name, slash, _binding = match.group(1).strip(), match.group(2).strip(), match.group(3)
            # Columns: Skill | Slash | Binding | What it does | ...
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            what = cells[3] if len(cells) > 3 else ""
            label = slash if slash and slash != "—" else name
            lines.append(f"- `{name}` ({label}): {what}")
    if len(lines) == 2:
        summary = _first_prose(text)
        if summary:
            lines.append(summary)
    return "\n".join(lines).rstrip() + "\n"


def compact_rule_index(title: str, uri: str, text: str) -> str:
    slug = uri.rsplit("/", 1)[-1]
    summary = _first_prose(text)
    if summary:
        return f"- **{title}** (`{slug}`): {summary}"
    return f"- **{title}** (`{slug}`)"


def _collect_refs(
    *,
    project: str | None,
    agent: str | None,
    rule: str | None,
    root,
) -> tuple[list[DocRef], str | None]:
    if rule:
        found = find_shared_rule(rule)
        if found is None:
            # Allow fetching project AGENTS.md / agent overlay by those names too.
            if project and rule.strip().lower() in {project.lower(), "agents", "agents.md"}:
                pref = resolve_project_agents(project, root)
                return ([pref] if pref else []), None
            if agent and rule.strip().lower() in {agent.lower(), "overlay"}:
                aref = resolve_agent_instructions(agent)
                return ([aref] if aref else []), None
            known = ", ".join(ref.uri.rsplit("/", 1)[-1] for ref in shared_docs())
            return [], f"unknown rule {rule!r}; known: {known}"
        return [found], None

    refs: list[DocRef] = list(shared_docs())
    if project:
        pref = resolve_project_agents(project, root)
        if pref:
            refs.append(pref)
    if agent:
        aref = resolve_agent_instructions(agent)
        if aref:
            refs.append(aref)
    return refs, None


def build_bundle(
    project: str | None = None,
    agent: str | None = None,
    rule: str | None = None,
    mode: str | None = None,
) -> dict[str, Any]:
    resolved_mode = normalize_mode(mode)
    root = projects_root()
    refs, rule_error = _collect_refs(project=project, agent=agent, rule=rule, root=root)
    if rule_error:
        return {
            "success": False,
            "catalog": "rules/catalog.json",
            "project": project,
            "agent": agent,
            "rule": rule,
            "mode": resolved_mode,
            "sections": [],
            "missing": [rule_error],
            "bundle": "",
            "error": rule_error,
        }

    sections: list[dict[str, Any]] = []
    missing: list[str] = []
    parts: list[str] = []

    if resolved_mode == "compact" and not rule:
        parts.append(
            "# Instruction index (compact)\n\n"
            "Default `get_bundle` is `mode=full` (complete texts). "
            "This compact index lists rule names and one-liners. "
            "Fetch one rule with `get_bundle(rule=\"<slug>\")` "
            "or the full pack with `get_bundle(mode=\"full\")`.\n"
        )

    for ref in refs:
        display = ref.rel_path or ref.path.name
        text, err = read_doc(ref)
        if err:
            missing.append(err)
            sections.append(
                {
                    "uri": ref.uri,
                    "title": ref.title,
                    "ok": False,
                    "error": err,
                    "path": display,
                }
            )
            continue
        if text is None:
            missing.append(f"optional missing: {display}")
            sections.append(
                {
                    "uri": ref.uri,
                    "title": ref.title,
                    "ok": False,
                    "error": "optional missing",
                    "path": display,
                }
            )
            continue

        section: dict[str, Any] = {
            "uri": ref.uri,
            "title": ref.title,
            "ok": True,
            "path": display,
            "chars": len(text),
        }
        if resolved_mode == "compact":
            if (ref.rel_path or "") == "skills_registry.md":
                compact_text = compact_skills_index(text)
            else:
                compact_text = compact_rule_index(ref.title, ref.uri, text)
            section["summary"] = compact_text.lstrip("- ").strip()
            section["chars_compact"] = len(compact_text)
            parts.append(compact_text.rstrip() + "\n")
        else:
            parts.append(f"<!-- {ref.uri} | {ref.title} -->\n\n{text.rstrip()}\n")
        sections.append(section)

    bundle = "\n".join(parts) if resolved_mode == "compact" else "\n---\n\n".join(parts)
    return {
        "success": True,
        "catalog": "rules/catalog.json",
        "project": project,
        "agent": agent,
        "rule": rule,
        "mode": resolved_mode,
        "sections": sections,
        "missing": missing,
        "bundle": bundle,
    }
