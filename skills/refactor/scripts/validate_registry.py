#!/usr/bin/env python3
"""Validate a refactor registry. Python stdlib only.

Accepts the YAML subset documented in references/registry.md, or JSON when
the path ends in .json.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

KINDS = {"dead", "duplicate", "simplify", "artifact"}
ACTIONS = {"delete", "extract", "dedupe", "rewrite"}
DECISIONS = {"apply", "skip", "hold"}
RISKS = {"low", "medium", "high"}
CONFIDENCE = {"high", "medium", "low"}
STATUSES = {"proposed", "applying", "applied", "blocked"}
MODES = {"auto", "guided"}
RESULTS = {"applied", "skipped", "held", "failed"}

TOP_KEYS = {"status", "mode", "scope", "base", "items"}
ITEM_KEYS = {
    "id",
    "kind",
    "action",
    "decision",
    "risk",
    "confidence",
    "evidence",
    "change",
    "verify",
    "result",
    "note",
}
EVIDENCE_KEYS = {"path", "symbol", "lines", "note"}
KEY_RE = re.compile(r"^([A-Za-z][A-Za-z0-9_]*)\s*:\s*(.*)$")
ID_RE = re.compile(r"^R\d{3,}$")


class RegistryError(ValueError):
    pass


def strip_comment(text: str) -> str:
    out: list[str] = []
    quote = ""
    i = 0
    while i < len(text):
        char = text[i]
        if quote:
            out.append(char)
            if char == "\\" and quote == '"':
                if i + 1 < len(text):
                    out.append(text[i + 1])
                    i += 2
                    continue
            elif char == quote:
                quote = ""
            i += 1
            continue
        if char in "'\"":
            quote = char
            out.append(char)
            i += 1
            continue
        if char == "#" and (i == 0 or text[i - 1] == " "):
            break
        out.append(char)
        i += 1
    return "".join(out).rstrip()


def parse_scalar(text: str):
    text = text.strip()
    if text == "[]":
        return []
    if text == "{}":
        return {}
    if text in {"null", "~"}:
        return None
    if text in {"true", "True"}:
        return True
    if text in {"false", "False"}:
        return False
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "'\"":
        body = text[1:-1]
        if text[0] == "'":
            return body.replace("''", "'")
        return (
            body.replace(r"\n", "\n")
            .replace(r"\t", "\t")
            .replace(r"\"", '"')
            .replace(r"\\", "\\")
        )
    if re.fullmatch(r"-?\d+", text):
        return int(text)
    return text


def split_entry(text: str) -> tuple[str, object, bool]:
    match = KEY_RE.match(text)
    if not match:
        raise RegistryError(f"expected key: value, got {text!r}")
    key, raw = match.group(1), match.group(2).strip()
    if raw == "":
        return key, None, True
    return key, parse_scalar(raw), False


def loads(text: str):
    rows: list[tuple[int, int, str]] = []
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indent = len(line) - len(line.lstrip(" "))
        if "\t" in line[:indent]:
            raise RegistryError(f"line {number}: tabs are not allowed")
        if indent % 2:
            raise RegistryError(f"line {number}: indent must be a multiple of 2")
        rows.append((number, indent, strip_comment(line.strip())))

    if not rows:
        raise RegistryError("empty registry")

    value, index = parse_block(rows, 0, 0)
    if index != len(rows):
        raise RegistryError(f"line {rows[index][0]}: unexpected content")
    return value


def parse_block(rows, index: int, indent: int):
    if index >= len(rows):
        raise RegistryError("unexpected end of registry")
    number, got, content = rows[index]
    if got != indent:
        raise RegistryError(f"line {number}: expected indent {indent}, got {got}")
    if content.startswith("-"):
        return parse_list(rows, index, indent)
    return parse_map(rows, index, indent)


def parse_map(rows, index: int, indent: int):
    mapping: dict = {}
    while index < len(rows):
        number, got, content = rows[index]
        if got < indent:
            break
        if got > indent:
            raise RegistryError(f"line {number}: unexpected indent")
        if content.startswith("-"):
            raise RegistryError(f"line {number}: expected a key")
        try:
            key, value, nested = split_entry(content)
        except RegistryError as exc:
            raise RegistryError(f"line {number}: {exc}") from exc
        if key in mapping:
            raise RegistryError(f"line {number}: duplicate key {key}")
        index += 1
        if nested:
            if index >= len(rows) or rows[index][1] < indent + 2:
                mapping[key] = None
            else:
                mapping[key], index = parse_block(rows, index, indent + 2)
        else:
            mapping[key] = value
    if not mapping:
        raise RegistryError("empty mapping")
    return mapping, index


def parse_list(rows, index: int, indent: int):
    items: list = []
    while index < len(rows):
        number, got, content = rows[index]
        if got < indent:
            break
        if got != indent or not content.startswith("-"):
            break
        rest = content[1:].strip()
        if rest == "" or not KEY_RE.match(rest):
            raise RegistryError(
                f"line {number}: list items must start with a key and a value"
            )
        try:
            key, value, nested = split_entry(rest)
        except RegistryError as exc:
            raise RegistryError(f"line {number}: {exc}") from exc
        if nested:
            raise RegistryError(
                f"line {number}: first key on a list item must be a scalar "
                "(put id or path first)"
            )
        item: dict = {key: value}
        index += 1
        while index < len(rows):
            next_number, next_indent, next_content = rows[index]
            if next_indent != indent + 2 or next_content.startswith("-"):
                break
            try:
                child_key, child_value, child_nested = split_entry(next_content)
            except RegistryError as exc:
                raise RegistryError(f"line {next_number}: {exc}") from exc
            if child_key in item:
                raise RegistryError(f"line {next_number}: duplicate key {child_key}")
            index += 1
            if child_nested:
                if index >= len(rows) or rows[index][1] < indent + 4:
                    item[child_key] = None
                else:
                    item[child_key], index = parse_block(rows, index, indent + 4)
            else:
                item[child_key] = child_value
        items.append(item)
    return items, index


def _require_keys(label: str, mapping: dict, required: set[str], errors: list[str]) -> None:
    missing = sorted(required - mapping.keys())
    if missing:
        errors.append(f"{label}: missing {', '.join(missing)}")


def _unknown(label: str, mapping: dict, allowed: set[str], errors: list[str]) -> None:
    extra = sorted(set(mapping) - allowed)
    if extra:
        errors.append(f"{label}: unknown key {', '.join(extra)}")


def validate(doc, gate: str | None = None) -> list[str]:
    errors: list[str] = []
    if not isinstance(doc, dict):
        return ["registry root must be a mapping"]

    _unknown("root", doc, TOP_KEYS, errors)
    _require_keys("root", doc, {"status", "mode", "scope", "items"}, errors)

    if "status" in doc and doc["status"] not in STATUSES:
        errors.append(f"status: expected one of {sorted(STATUSES)}")
    if "mode" in doc and doc["mode"] not in MODES:
        errors.append("mode: expected auto or guided")
    if "scope" in doc and (not isinstance(doc["scope"], str) or not doc["scope"].strip()):
        errors.append("scope: expected a non-empty string")
    if "base" in doc and not isinstance(doc["base"], str):
        errors.append("base: expected a string")

    items = doc.get("items")
    if items is None:
        return errors
    if not isinstance(items, list):
        errors.append("items: expected a list")
        return errors

    seen: set[str] = set()
    for index, item in enumerate(items, 1):
        label = f"items[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{label}: expected a mapping")
            continue
        item_id = item.get("id")
        if isinstance(item_id, str):
            label = item_id
            if not ID_RE.match(item_id):
                errors.append(f"{label}: id must look like R001")
            elif item_id in seen:
                errors.append(f"{label}: duplicate id")
            else:
                seen.add(item_id)
        _unknown(label, item, ITEM_KEYS, errors)
        _require_keys(
            label,
            item,
            {"id", "kind", "action", "decision", "risk", "confidence", "evidence", "change"},
            errors,
        )
        if item.get("kind") not in KINDS and "kind" in item:
            errors.append(f"{label}: kind must be one of {sorted(KINDS)}")
        if item.get("action") not in ACTIONS and "action" in item:
            errors.append(f"{label}: action must be one of {sorted(ACTIONS)}")
        if item.get("decision") not in DECISIONS and "decision" in item:
            errors.append(f"{label}: decision must be apply, skip, or hold")
        if item.get("risk") not in RISKS and "risk" in item:
            errors.append(f"{label}: risk must be low, medium, or high")
        if item.get("confidence") not in CONFIDENCE and "confidence" in item:
            errors.append(f"{label}: confidence must be high, medium, or low")
        if "change" in item and (not isinstance(item["change"], str) or not item["change"].strip()):
            errors.append(f"{label}: change must be a non-empty string")
        if "verify" in item and not isinstance(item["verify"], str):
            errors.append(f"{label}: verify must be a string")
        if "result" in item and item["result"] not in RESULTS:
            errors.append(f"{label}: result must be one of {sorted(RESULTS)}")
        if "note" in item and not isinstance(item["note"], str):
            errors.append(f"{label}: note must be a string")

        evidence = item.get("evidence")
        if isinstance(evidence, list):
            if not evidence:
                errors.append(f"{label}: evidence is empty")
            for ev_index, entry in enumerate(evidence, 1):
                ev_label = f"{label}.evidence[{ev_index}]"
                if not isinstance(entry, dict):
                    errors.append(f"{ev_label}: expected a mapping")
                    continue
                _unknown(ev_label, entry, EVIDENCE_KEYS, errors)
                _require_keys(ev_label, entry, {"path", "note"}, errors)
                if "path" in entry and (not isinstance(entry["path"], str) or not entry["path"].strip()):
                    errors.append(f"{ev_label}: path must be a non-empty string")
                if "note" in entry and (not isinstance(entry["note"], str) or not entry["note"].strip()):
                    errors.append(f"{ev_label}: note must be a non-empty string")
        elif "evidence" in item:
            errors.append(f"{label}: evidence must be a list")

        if (
            gate == "auto"
            and item.get("decision") == "apply"
            and (item.get("risk") != "low" or item.get("confidence") != "high")
        ):
            errors.append(f"{label}: auto gate requires risk low and confidence high")

    return errors


def load_path(path: Path):
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".json":
        try:
            return json.loads(text)
        except json.JSONDecodeError as exc:
            raise RegistryError(f"invalid JSON: {exc}") from exc
    return loads(text)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Validate a refactor registry")
    parser.add_argument("registry", nargs="?", help="path to the registry")
    parser.add_argument(
        "--gate",
        choices=("auto",),
        help="extra check: apply items must be low risk and high confidence",
    )
    parser.add_argument("--self-test", action="store_true", help="run built-in checks")
    args = parser.parse_args(argv)

    if args.self_test:
        self_test()
        print("ok: self-test")
        return 0

    if not args.registry:
        parser.error("registry path is required")

    path = Path(args.registry)
    if not path.is_file():
        print(f"error: file not found: {path}", file=sys.stderr)
        return 2

    try:
        doc = load_path(path)
    except RegistryError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    errors = validate(doc, gate=args.gate)
    if errors:
        for error in errors:
            print(f"error: {error}", file=sys.stderr)
        return 1

    items = doc.get("items") or []
    counts = {name: 0 for name in ("apply", "skip", "hold")}
    for item in items:
        decision = item.get("decision")
        if decision in counts:
            counts[decision] += 1
    print(
        f"ok: {len(items)} items, apply={counts['apply']} "
        f"skip={counts['skip']} hold={counts['hold']}"
    )
    return 0


SAMPLE = """
status: proposed
mode: guided
scope: src/app
base: abc1234
items:
  - id: R001
    kind: dead
    action: delete
    decision: apply
    risk: low
    confidence: high
    evidence:
      - path: src/app/util.py
        symbol: unused_helper
        lines: "40-58"
        note: the name appears only here
    change: Delete unused_helper.
    verify: pytest tests/test_util.py
  - id: R002
    kind: duplicate
    action: extract
    decision: hold
    risk: medium
    confidence: medium
    evidence:
      - path: src/app/a.py
        symbol: parse_id
        lines: "10-28"
        note: same checks as b.py
    change: "Keep one helper: parse_id."
"""


def self_test() -> None:
    doc = loads(SAMPLE)
    errors = validate(doc)
    if errors:
        raise SystemExit("sample should be valid: " + "; ".join(errors))
    if validate(doc, gate="auto"):
        raise SystemExit("auto gate should reject R002 only when it is apply")

    doc["items"][1]["decision"] = "apply"
    gated = validate(doc, gate="auto")
    if not any("R002" in error and "auto gate" in error for error in gated):
        raise SystemExit(f"auto gate missed medium item: {gated}")

    doc["items"][1]["decision"] = "hold"
    doc["items"].append({"id": "R001", "kind": "dead"})
    dup = validate(doc)
    if not any("duplicate id" in error for error in dup):
        raise SystemExit(f"duplicate id not caught: {dup}")

    try:
        loads("items:\n - id: R001\n\tkind: dead\n")
    except RegistryError:
        pass
    else:
        raise SystemExit("tabs should fail")

    json_doc = json.loads(json.dumps(loads(SAMPLE)))
    if validate(json_doc):
        raise SystemExit("JSON round-trip should stay valid")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
