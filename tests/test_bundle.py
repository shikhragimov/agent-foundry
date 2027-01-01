"""Agent config bundle: all rules, one rule, compact vs full, skills handbook."""

from __future__ import annotations

from agent_config_mcp.bundle import build_bundle
from agent_config_mcp.catalog import find_shared_rule, shared_docs


def test_shared_docs_include_skills_registry():
    uris = [ref.uri for ref in shared_docs()]
    assert "agent-config://shared/skills-registry" in uris
    found = find_shared_rule("skills-registry")
    assert found is not None
    assert found.rel_path == "skills_registry.md"


def test_full_bundle_returns_all_rules_by_default():
    payload = build_bundle(project="agent-foundry")
    assert payload["success"] is True
    assert payload["mode"] == "full"
    assert payload["rule"] is None
    ok = [s for s in payload["sections"] if s.get("ok")]
    assert len(ok) >= 8
    assert "Memory policy" in payload["bundle"]
    assert "Skills registry" in payload["bundle"] or "skills-registry" in payload["bundle"]
    assert any(s["uri"].endswith("/skills-registry") for s in ok)


def test_one_named_rule():
    payload = build_bundle(rule="lab-services")
    assert payload["success"] is True
    assert payload["rule"] == "lab-services"
    assert len(payload["sections"]) == 1
    assert payload["sections"][0]["uri"] == "agent-config://shared/lab-services"
    assert "8090" in payload["bundle"]
    assert "Memory policy" not in payload["bundle"]


def test_one_rule_skills_registry():
    payload = build_bundle(rule="skills_registry.md")
    assert payload["success"] is True
    assert payload["sections"][0]["path"] == "skills_registry.md"
    assert "sharpen" in payload["bundle"]


def test_unknown_rule_fails():
    payload = build_bundle(rule="does-not-exist")
    assert payload["success"] is False
    assert "unknown rule" in (payload.get("error") or "")


def test_compact_is_substantially_smaller_than_full():
    full = build_bundle(mode="full")
    compact = build_bundle(mode="compact")
    assert full["success"] and compact["success"]
    assert compact["mode"] == "compact"
    assert len(compact["bundle"]) < len(full["bundle"]) * 0.4
    assert "Instruction index (compact)" in compact["bundle"]
    assert "lab-services" in compact["bundle"]
    assert "sharpen" in compact["bundle"]
    # Compact must not dump the full memory policy body.
    assert "Never store" not in compact["bundle"]
