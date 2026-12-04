#!/usr/bin/env python3
"""
NanHai BridgeLanguage Offline Contract & Proof Card Static Validator (bridge_lint.py)

Zero external pip dependencies — pure Python 3.9+ standard library.
Implements:
  1. Strict YAML 1.2 JSON-compatible subset parser (rejects anchors, aliases, custom tags,
     non-finite floats, and duplicate keys).
  2. Draft 2020-12 JSON Schema subset validator aligned with schemas/req-card.schema.json
     and schemas/proof-card.schema.json.
  3. Deep semantic cross-reference, fail-closed gate monotonicity, G4A/G4B & G6 3x3 matrix,
     and REQ<->Proof canonical digest verification.
  4. Built-in --selftest verifying both positive PASS cases and 10 deliberate negative FAIL cases.
"""

from __future__ import annotations

import argparse
import copy
import datetime
import hashlib
import json
import math
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Canonical JCS-compatible JSON serialization & SHA-256
# ---------------------------------------------------------------------------

def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def canonical_sha256(obj: Any) -> str:
    return hashlib.sha256(canonical_json(obj).encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# Strict YAML 1.2 JSON-Compatible Subset Parser (Pure Stdlib)
# ---------------------------------------------------------------------------

class YamlParseError(ValueError):
    pass


_RFC3339_RE = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$"
)


def _strip_comment(line: str) -> str:
    in_single = False
    in_double = False
    escaped = False
    for idx, ch in enumerate(line):
        if escaped:
            escaped = False
            continue
        if in_double:
            if ch == "\\":
                escaped = True
            elif ch == '"':
                in_double = False
            continue
        if in_single:
            if ch == "'":
                in_single = False
            continue
        if ch == '"':
            in_double = True
        elif ch == "'":
            in_single = True
        elif ch == "#" and (idx == 0 or line[idx - 1].isspace()):
            return line[:idx].rstrip()
    return line.rstrip()


def _parse_scalar(raw: str, line_no: int) -> Any:
    val = raw.strip()
    if not val:
        return ""
    if val[0] in ("&", "*", "!"):
        raise YamlParseError(f"Line {line_no}: anchors/aliases/custom tags are forbidden in strict YAML subset: {val!r}")
    if val.startswith('"'):
        try:
            return json.loads(val)
        except json.JSONDecodeError as exc:
            raise YamlParseError(f"Line {line_no}: invalid double-quoted string: {exc}") from exc
    if val.startswith("'"):
        if len(val) < 2 or not val.endswith("'"):
            raise YamlParseError(f"Line {line_no}: unterminated single-quoted string")
        return val[1:-1].replace("''", "'")
    if val == "[]":
        return []
    if val == "{}":
        return {}
    if val.startswith("[") or val.startswith("{"):
        try:
            parsed = json.loads(val)
        except json.JSONDecodeError as exc:
            raise YamlParseError(f"Line {line_no}: inline flow syntax must be valid JSON: {exc}") from exc
        return parsed
    lower = val.lower()
    if lower in (".nan", "nan", ".inf", "-.inf", "+.inf", "inf", "-inf", "+inf"):
        raise YamlParseError(f"Line {line_no}: non-finite numeric literal is forbidden: {val!r}")
    if val == "null" or val == "~":
        return None
    if val == "true":
        return True
    if val == "false":
        return False
    if re.fullmatch(r"[+-]?\d+", val):
        return int(val)
    if re.fullmatch(r"[+-]?(?:\d+\.\d*|\.\d+)(?:[eE][+-]?\d+)?|[+-]?\d+[eE][+-]?\d+", val):
        num = float(val)
        if not math.isfinite(num):
            raise YamlParseError(f"Line {line_no}: non-finite float: {val!r}")
        return num
    return val


def _split_key_value(text: str, line_no: int) -> Tuple[str, str]:
    in_single = False
    in_double = False
    escaped = False
    for idx, ch in enumerate(text):
        if escaped:
            escaped = False
            continue
        if in_double:
            if ch == "\\":
                escaped = True
            elif ch == '"':
                in_double = False
            continue
        if in_single:
            if ch == "'":
                in_single = False
            continue
        if ch == '"':
            in_double = True
        elif ch == "'":
            in_single = True
        elif ch == ":" and (idx + 1 == len(text) or text[idx + 1].isspace()):
            key_raw = text[:idx].strip()
            val_raw = text[idx + 1 :].strip()
            if not key_raw:
                raise YamlParseError(f"Line {line_no}: empty mapping key")
            key = _parse_scalar(key_raw, line_no)
            if not isinstance(key, str):
                raise YamlParseError(f"Line {line_no}: mapping key must be string, got {type(key).__name__}")
            return key, val_raw
    raise YamlParseError(f"Line {line_no}: expected 'key: value' mapping entry, got {text!r}")


def parse_strict_yaml(text: str) -> Any:
    stripped_all = text.lstrip()
    if stripped_all.startswith("{") or stripped_all.startswith("["):
        return parse_strict_json(text)

    tokens: List[Tuple[int, int, str]] = []
    for line_no, raw_line in enumerate(text.splitlines(), 1):
        if "\t" in raw_line[: len(raw_line) - len(raw_line.lstrip(" \t"))]:
            raise YamlParseError(f"Line {line_no}: tab indentation is forbidden")
        cleaned = _strip_comment(raw_line)
        if not cleaned.strip():
            continue
        if cleaned.strip() in ("---", "..."):
            continue
        indent = len(cleaned) - len(cleaned.lstrip(" "))
        tokens.append((line_no, indent, cleaned[indent:]))

    if not tokens:
        raise YamlParseError("Empty YAML document")

    def parse_block(idx: int, base_indent: int) -> Tuple[Any, int]:
        line_no, indent, content = tokens[idx]
        if indent != base_indent:
            raise YamlParseError(f"Line {line_no}: unexpected indentation {indent}, expected {base_indent}")
        if content == "-" or content.startswith("- "):
            return parse_seq(idx, base_indent)
        return parse_map(idx, base_indent)

    def parse_seq(idx: int, base_indent: int) -> Tuple[List[Any], int]:
        items: List[Any] = []
        n = len(tokens)
        while idx < n:
            line_no, indent, content = tokens[idx]
            if indent < base_indent:
                break
            if indent > base_indent:
                raise YamlParseError(f"Line {line_no}: over-indented sequence entry")
            if not (content == "-" or content.startswith("- ")):
                break
            rest = content[1:].lstrip(" ")
            idx += 1
            if not rest:
                if idx >= n or tokens[idx][1] <= base_indent:
                    items.append(None)
                else:
                    child, idx = parse_block(idx, tokens[idx][1])
                    items.append(child)
            elif rest[0] in ("&", "*", "!"):
                raise YamlParseError(f"Line {line_no}: anchors/aliases/tags are forbidden: {rest!r}")
            else:
                # Check if inline mapping start inside sequence item: "- key: val"
                has_map = False
                if not (rest.startswith('"') or rest.startswith("'") or rest.startswith("[") or rest.startswith("{")):
                    try:
                        _split_key_value(rest, line_no)
                        has_map = True
                    except YamlParseError:
                        has_map = False
                if has_map:
                    key, val_raw = _split_key_value(rest, line_no)
                    item_map: Dict[str, Any] = {}
                    sub_indent = base_indent + 2
                    if val_raw:
                        item_map[key] = _parse_scalar(val_raw, line_no)
                    else:
                        if idx < n and tokens[idx][1] > sub_indent:
                            child, idx = parse_block(idx, tokens[idx][1])
                            item_map[key] = child
                        elif idx < n and tokens[idx][1] == sub_indent and (
                            tokens[idx][2] == "-" or tokens[idx][2].startswith("- ")
                        ):
                            child, idx = parse_seq(idx, sub_indent)
                            item_map[key] = child
                        else:
                            item_map[key] = None
                    # Consume subsequent keys belonging to this list-item mapping
                    while idx < n and tokens[idx][1] >= sub_indent:
                        if tokens[idx][1] != sub_indent:
                            raise YamlParseError(
                                f"Line {tokens[idx][0]}: inconsistent mapping indentation inside list item"
                            )
                        k2, v2 = _split_key_value(tokens[idx][2], tokens[idx][0])
                        if k2 in item_map:
                            raise YamlParseError(f"Line {tokens[idx][0]}: duplicate mapping key {k2!r}")
                        l2 = tokens[idx][0]
                        idx += 1
                        if v2:
                            item_map[k2] = _parse_scalar(v2, l2)
                        else:
                            if idx < n and tokens[idx][1] > sub_indent:
                                child, idx = parse_block(idx, tokens[idx][1])
                                item_map[k2] = child
                            elif idx < n and tokens[idx][1] == sub_indent and (
                                tokens[idx][2] == "-" or tokens[idx][2].startswith("- ")
                            ):
                                child, idx = parse_seq(idx, sub_indent)
                                item_map[k2] = child
                            else:
                                item_map[k2] = None
                    items.append(item_map)
                else:
                    items.append(_parse_scalar(rest, line_no))
        return items, idx

    def parse_map(idx: int, base_indent: int) -> Tuple[Dict[str, Any], int]:
        mapping: Dict[str, Any] = {}
        n = len(tokens)
        while idx < n:
            line_no, indent, content = tokens[idx]
            if indent < base_indent:
                break
            if indent > base_indent:
                raise YamlParseError(f"Line {line_no}: unexpected indentation inside mapping")
            if content == "-" or content.startswith("- "):
                break
            key, val_raw = _split_key_value(content, line_no)
            if key in mapping:
                raise YamlParseError(f"Line {line_no}: duplicate mapping key {key!r}")
            idx += 1
            if val_raw:
                mapping[key] = _parse_scalar(val_raw, line_no)
            else:
                if idx < n and tokens[idx][1] > base_indent:
                    child, idx = parse_block(idx, tokens[idx][1])
                    mapping[key] = child
                elif idx < n and tokens[idx][1] == base_indent and (
                    tokens[idx][2] == "-" or tokens[idx][2].startswith("- ")
                ):
                    child, idx = parse_seq(idx, base_indent)
                    mapping[key] = child
                else:
                    mapping[key] = None
        return mapping, idx

    result, next_idx = parse_block(0, tokens[0][1])
    if next_idx != len(tokens):
        raise YamlParseError(f"Line {tokens[next_idx][0]}: trailing unparsed content")
    return result


def parse_strict_json(text: str) -> Any:
    def reject_dups(pairs: List[Tuple[str, Any]]) -> Dict[str, Any]:
        out: Dict[str, Any] = {}
        for k, v in pairs:
            if k in out:
                raise ValueError(f"Duplicate JSON key: {k!r}")
            out[k] = v
        return out

    def reject_const(c: str) -> Any:
        raise ValueError(f"Non-finite JSON constant forbidden: {c!r}")

    return json.loads(text, object_pairs_hook=reject_dups, parse_constant=reject_const)


# ---------------------------------------------------------------------------
# Draft 2020-12 JSON Schema Subset Validator (Pure Stdlib)
# ---------------------------------------------------------------------------

def _check_type(val: Any, expected: Any) -> bool:
    types = expected if isinstance(expected, list) else [expected]
    for t in types:
        if t == "null" and val is None:
            return True
        if t == "boolean" and isinstance(val, bool):
            return True
        if t == "integer" and isinstance(val, int) and not isinstance(val, bool):
            return True
        if t == "number" and isinstance(val, (int, float)) and not isinstance(val, bool):
            return True
        if t == "string" and isinstance(val, str):
            return True
        if t == "array" and isinstance(val, list):
            return True
        if t == "object" and isinstance(val, dict):
            return True
    return False


def _resolve_ref(root_schema: Dict[str, Any], ref: str) -> Dict[str, Any]:
    if not ref.startswith("#/"):
        raise ValueError(f"Unsupported external $ref: {ref}")
    cur: Any = root_schema
    for part in ref[2:].split("/"):
        cur = cur[part]
    return cur


def validate_schema(instance: Any, schema: Dict[str, Any], root: Optional[Dict[str, Any]] = None, path: str = "$") -> List[str]:
    if root is None:
        root = schema
    errors: List[str] = []

    if "$ref" in schema:
        target = _resolve_ref(root, schema["$ref"])
        return validate_schema(instance, target, root, path)

    if "const" in schema:
        expected = schema["const"]
        if instance != expected or type(instance) is not type(expected):
            errors.append(f"{path}: expected const {expected!r}, got {instance!r}")
            return errors

    if "enum" in schema:
        if not any(instance == e and type(instance) is type(e) for e in schema["enum"]):
            errors.append(f"{path}: value {instance!r} not in enum {schema['enum']}")
            return errors

    if "type" in schema:
        if not _check_type(instance, schema["type"]):
            errors.append(f"{path}: expected type {schema['type']}, got {type(instance).__name__}")
            return errors

    if isinstance(instance, str):
        if "minLength" in schema and len(instance) < schema["minLength"]:
            errors.append(f"{path}: string length {len(instance)} < minLength {schema['minLength']}")
        if "maxLength" in schema and len(instance) > schema["maxLength"]:
            errors.append(f"{path}: string length {len(instance)} > maxLength {schema['maxLength']}")
        if "pattern" in schema and not re.search(schema["pattern"], instance):
            errors.append(f"{path}: string {instance!r} does not match pattern {schema['pattern']!r}")
        if schema.get("format") == "date-time":
            if not _RFC3339_RE.match(instance):
                errors.append(f"{path}: invalid RFC 3339 date-time {instance!r}")
            else:
                try:
                    datetime.datetime.fromisoformat(instance.replace("Z", "+00:00"))
                except ValueError:
                    errors.append(f"{path}: non-existent calendar date-time {instance!r}")

    elif isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: {instance} < minimum {schema['minimum']}")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"{path}: {instance} > maximum {schema['maximum']}")

    elif isinstance(instance, list):
        if "minItems" in schema and len(instance) < schema["minItems"]:
            errors.append(f"{path}: array length {len(instance)} < minItems {schema['minItems']}")
        if schema.get("uniqueItems"):
            seen = set()
            for item in instance:
                key = canonical_json(item)
                if key in seen:
                    errors.append(f"{path}: duplicate array item {item!r}")
                    break
                seen.add(key)
        if "items" in schema:
            for idx, item in enumerate(instance):
                errors.extend(validate_schema(item, schema["items"], root, f"{path}[{idx}]"))

    elif isinstance(instance, dict):
        props = schema.get("properties", {})
        for req_key in schema.get("required", []):
            if req_key not in instance:
                errors.append(f"{path}: missing required property {req_key!r}")
        if schema.get("additionalProperties") is False:
            for k in instance:
                if k not in props:
                    errors.append(f"{path}: unexpected additional property {k!r}")
        for k, v in instance.items():
            if k in props:
                errors.extend(validate_schema(v, props[k], root, f"{path}.{k}"))

    return errors


# ---------------------------------------------------------------------------
# Semantic & Cross-Reference Validators (P0/P1 Hard Enforcement)
# ---------------------------------------------------------------------------

def _parse_iso(ts: str) -> datetime.datetime:
    return datetime.datetime.fromisoformat(ts.replace("Z", "+00:00"))


def validate_req_semantics(req: Dict[str, Any]) -> List[str]:
    errs: List[str] = []

    # 1. Owner cannot approve own REQ
    owner = req["owner"]
    if owner in req["approvers"]:
        errs.append(f"APPROVAL_CONFLICT: owner {owner!r} must not appear in approvers")
    if owner in req["change_control"]["approved_by"]:
        errs.append(f"APPROVAL_CONFLICT: owner {owner!r} must not appear in change_control.approved_by")

    # 2. Timestamps ordering
    try:
        t_upd = _parse_iso(req["change_control"]["updated_at"])
        t_app = _parse_iso(req["change_control"]["approved_at"])
        if t_app < t_upd:
            errs.append("TIMESTAMP_ORDER: change_control.approved_at must not precede updated_at")
    except Exception:
        pass

    # 3. Revision lineage
    rev = req["revision"]
    base_rev = req["change_control"]["base_revision"]
    if rev > 1:
        if base_rev != rev - 1:
            errs.append(f"REVISION_LINEAGE: revision {rev} requires base_revision == {rev - 1}")
        if not req["change_control"]["supersedes"]:
            errs.append("REVISION_LINEAGE: revision > 1 must list superseded revision in change_control.supersedes")

    # 4. API IDs uniqueness & anchor line ordering
    api_ids = set()
    for i, api in enumerate(req["apis"]):
        aid = api["api_id"]
        if aid in api_ids:
            errs.append(f"DUPLICATE_ID: apis[{i}].api_id {aid!r} is duplicated")
        api_ids.add(aid)
        for anchor_name in ("aosp_anchor", "oh_anchor"):
            anc = api[anchor_name]
            if anc["line_start"] > anc["line_end"]:
                errs.append(f"ANCHOR_RANGE: {aid}.{anchor_name} line_start ({anc['line_start']}) > line_end ({anc['line_end']})")

    # 5. Scenario api_refs integrity
    for sc in req["scenarios"]:
        for ref in sc["api_refs"]:
            if ref not in api_ids:
                errs.append(f"DANGLING_REF: scenario {sc['scenario_id']} references unknown api_id {ref!r}")

    # 6. Dependency graph nodes & edges integrity
    node_ids = set()
    for n in req["dependencies"]["nodes"]:
        if n["node_id"] in node_ids:
            errs.append(f"DUPLICATE_ID: dependencies.nodes node_id {n['node_id']!r} is duplicated")
        node_ids.add(n["node_id"])
    for e in req["dependencies"]["edges"]:
        if e["from"] not in node_ids or e["to"] not in node_ids:
            errs.append(f"DANGLING_REF: dependency edge {e['from']} -> {e['to']} references unknown node_id")

    # 7. Assertions & G7 cases referential integrity
    assertion_ids = set()
    for a in req["contract_assertions"]:
        if a["assertion_id"] in assertion_ids:
            errs.append(f"DUPLICATE_ID: contract_assertions assertion_id {a['assertion_id']!r} is duplicated")
        assertion_ids.add(a["assertion_id"])
        for ref in a["api_refs"]:
            if ref not in api_ids:
                errs.append(f"DANGLING_REF: assertion {a['assertion_id']} references unknown api_id {ref!r}")

    if set(req["verification"]["assertion_ids"]) != assertion_ids:
        errs.append("ASSERTION_MISMATCH: verification.assertion_ids must exactly equal contract_assertions IDs")

    g7_ids = set()
    for gc in req["verification"]["g7_cases"]:
        if gc["case_id"] in g7_ids:
            errs.append(f"DUPLICATE_ID: g7_cases case_id {gc['case_id']!r} is duplicated")
        g7_ids.add(gc["case_id"])
        for aid in gc["assertion_ids"]:
            if aid not in assertion_ids:
                errs.append(f"DANGLING_REF: g7_case {gc['case_id']} references unknown assertion_id {aid!r}")

    # 8. Security permissions & threats integrity
    for perm in req["security_privacy"]["permissions"]:
        if perm["revocation_assertion_id"] not in assertion_ids:
            errs.append(f"DANGLING_REF: permission revocation_assertion_id {perm['revocation_assertion_id']!r} unknown")

    threat_ids = set()
    for th in req["security_privacy"]["threats"]:
        if th["threat_id"] in threat_ids:
            errs.append(f"DUPLICATE_ID: threat_id {th['threat_id']!r} is duplicated")
        threat_ids.add(th["threat_id"])
        for aid in th["assertion_ids"]:
            if aid not in assertion_ids:
                errs.append(f"DANGLING_REF: threat {th['threat_id']} references unknown assertion_id {aid!r}")
        for cid in th["g7_case_ids"]:
            if cid not in g7_ids:
                errs.append(f"DANGLING_REF: threat {th['threat_id']} references unknown g7_case_id {cid!r}")

    # 9. Track-B policy consistency
    budget = req["ownership"]["host_patch_budget"]
    if budget["tier"] == "ZERO_PATCH" and budget["ohos_patch_files"]:
        errs.append("POLICY_DENIED: host_patch_budget.tier is ZERO_PATCH but ohos_patch_files is non-empty")
    if req["track"] == "TRACK_B":
        if budget["tier"] != "ZERO_PATCH" or req["ownership"]["protected_paths_touched"]:
            errs.append("POLICY_DENIED: TRACK_B requires ZERO_PATCH and protected_paths_touched=false")

    # 10. Deprecation / Retirement checks
    status = req["status"]
    lc = req["lifecycle"]
    if status == "DEPRECATED" and (not lc["deprecation_notice"] or not lc["migration_guide"]):
        errs.append("LIFECYCLE_VIOLATION: DEPRECATED status requires deprecation_notice and migration_guide")
    if status == "RETIRED" and lc["active_consumers"] != 0:
        errs.append("LIFECYCLE_VIOLATION: RETIRED status requires active_consumers == 0")

    return errs


CANONICAL_PATTERNS = {
    "P-01", "P-02", "P-03", "P-03.S1", "P-03.S2",
    "P-04", "P-04.S1", "P-05", "P-06", "P-07", "P-07.S1",
    "P-08", "P-09", "P-10", "P-10.S1", "P-11", "P-12", "P-13",
}

T2_SECURITY_PAGE_PATTERNS = {"P-03", "P-03.S1", "P-04.S1", "P-05", "P-12"}
AUTH_RULE5_PATTERNS = {"P-02", "P-07.S1", "P-12", "P-13"}

SERVES_MAP = {
    "HB-01": {"P-01", "P-06", "P-07", "P-10", "P-11", "P-12"},
    "HB-02": {"P-02", "P-04", "P-05", "P-06", "P-08", "P-10", "P-10.S1", "P-11", "P-12"},
    "HB-03": {"P-01", "P-03", "P-03.S1", "P-03.S2", "P-04", "P-04.S1", "P-07", "P-07.S1", "P-13"},
    "HB-04": {"P-01", "P-02", "P-04", "P-05", "P-06", "P-07", "P-07.S1", "P-11", "P-12", "P-13"},
    "HB-05": {"P-03", "P-10", "P-11", "P-12"},
    "HB-06": {"P-04", "P-04.S1", "P-06", "P-09", "P-10", "P-11", "P-12"},
    "HB-07": {"P-07.S1", "P-13"},
    "HB-08": {"P-03", "P-03.S1", "P-03.S2", "P-04", "P-04.S1", "P-07.S1"},
    "HB-09": {"P-02", "P-05", "P-09", "P-10", "P-11"},
    "HB-10": {"P-02", "P-12"},
    "HB-11": {"P-01", "P-03", "P-04", "P-05", "P-06", "P-07", "P-07.S1", "P-11", "P-12", "P-13"},
    # HB-06.S1 is the mandatory security specialisation of HB-06 (spec/03 §2.2):
    # the dlopen path-prefix allow-list + traversal guard.  It is not a new
    # architecture pattern, so it serves exactly the same pattern set as HB-06.
    "HB-06.S1": {"P-04", "P-04.S1", "P-06", "P-09", "P-10", "P-11", "P-12"},
}

TEMPLATE_RULES = {
    "TEMPLATE_A": ({"X1"}, {"Y1", "Y3"}, {"Z1"}, {"T0"}),
    "TEMPLATE_B": ({"X1", "X2"}, {"Y3"}, {"Z1", "Z2"}, {"T1"}),
    "TEMPLATE_C": ({"X2"}, {"Y1"}, {"Z1"}, {"T1", "T2"}),
    "TEMPLATE_D": ({"X2"}, {"Y2"}, {"Z2"}, {"T1", "T2"}),
    "TEMPLATE_E": ({"X2"}, {"Y3", "Y4"}, {"Z2"}, {"T2"}),
    "TEMPLATE_F": ({"X3"}, {"Y1", "Y3"}, {"Z3"}, {"T0"}),
    "TEMPLATE_G": ({"X3"}, {"Y1", "Y3"}, {"Z1", "Z2"}, {"T0"}),
}


def compute_realization_digest(proof: Dict[str, Any]) -> str:
    return canonical_sha256(proof["bridge_language"])


def compute_context_digest(proof: Dict[str, Any], realization_digest: Optional[str] = None) -> str:
    rd = realization_digest if realization_digest is not None else compute_realization_digest(proof)
    return canonical_sha256({
        "req_id": proof["req_id"],
        "req_revision": proof["req_revision"],
        "req_sha256": proof["req_sha256"],
        "realization_digest": rd,
        "scope": proof["scope"],
    })


def sync_proof_digests(proof: Dict[str, Any]) -> Dict[str, Any]:
    rd = compute_realization_digest(proof)
    proof["realization_digest"] = rd
    proof["context_digest"] = compute_context_digest(proof, rd)
    return proof


def validate_proof_semantics(proof: Dict[str, Any], req: Optional[Dict[str, Any]] = None) -> List[str]:
    errs: List[str] = []
    gates = proof["gates"]

    # 0. Computable realization_digest & context_digest anti-tamper checks (closes A09)
    expected_rd = compute_realization_digest(proof)
    if proof["realization_digest"] != expected_rd:
        errs.append(
            f"REALIZATION_DIGEST_MISMATCH: proof.realization_digest ({proof['realization_digest']}) != sha256(JCS(bridge_language)) ({expected_rd})"
        )
    expected_cd = compute_context_digest(proof, expected_rd)
    if proof["context_digest"] != expected_cd:
        errs.append(
            f"CONTEXT_DIGEST_MISMATCH: proof.context_digest ({proof['context_digest']}) != sha256(JCS(req_meta+realization_digest+scope)) ({expected_cd})"
        )

    # 1. Exit code <-> verdict consistency
    for gname, gobj in gates.items():
        v = gobj["verdict"]
        ec = gobj["exit_code"]
        if v == "PASS" and ec != 0:
            errs.append(f"GATE_ENVELOPE: {gname} verdict=PASS requires exit_code==0, got {ec}")
        if v != "PASS" and ec == 0:
            errs.append(f"GATE_ENVELOPE: {gname} verdict={v} must have non-zero exit_code, got 0")

    # 2. Bidirectional G4 aggregate derivation law (closes A06)
    g4a_v = gates["G4A_BuildHost"]["verdict"]
    g4b_v = gates["G4B_DeployRollback"]["verdict"]
    g4_v = gates["G4_Aggregate"]["verdict"]
    if g4a_v == "PASS" and g4b_v == "PASS":
        expected_g4 = "PASS"
    elif g4a_v == "FAIL" or g4b_v == "FAIL":
        expected_g4 = "FAIL"
    elif g4a_v == "BLOCKED" or g4b_v == "BLOCKED":
        expected_g4 = "BLOCKED"
    else:
        expected_g4 = "UNKNOWN"
    if g4_v != expected_g4:
        errs.append(
            f"G4_AGGREGATE_VIOLATION: bidirectional derivation requires G4_Aggregate={expected_g4} for G4A={g4a_v}, G4B={g4b_v}, got {g4_v}"
        )

    # 3. G5 completeness check
    g5 = gates["G5_DualOracle"]
    if g5["verdict"] == "PASS":
        if set(g5["required_assertion_ids"]) != set(g5["executed_assertion_ids"]):
            errs.append("G5_INCOMPLETE: G5 PASS requires executed_assertion_ids == required_assertion_ids")
        if not g5["oh_targets_tested"]:
            errs.append("G5_INCOMPLETE: G5 PASS requires non-empty oh_targets_tested")

    # 4. G6 3x3 matrix + same_serial + A' revisit check
    g6 = gates["G6_ZeroRegress3x3"]
    if g6["verdict"] == "PASS":
        if not g6["same_serial_enforced"]:
            errs.append("G6_VIOLATION: G6 PASS requires same_serial_enforced=true")
        if g6["baseline_revisit_A_prime"] != "PASS":
            errs.append("G6_VIOLATION: G6 PASS requires baseline_revisit_A_prime=PASS")
        for cfg, row in g6["matrix_3x3"].items():
            for suite_name, sv in row.items():
                if sv != "PASS":
                    errs.append(f"G6_VIOLATION: G6 PASS requires matrix_3x3.{cfg}.{suite_name}==PASS, got {sv}")

    # 5. G7 fault_observed check
    g7 = gates["G7_FaultInject"]
    if g7["verdict"] == "PASS":
        for fc in g7["fault_cases"]:
            if not fc["fault_observed"] or fc["verdict"] != "PASS":
                errs.append(f"G7_VIOLATION: G7 PASS requires fault_observed=true & verdict=PASS for {fc['case_id']}")

    # 6. Strict Evidence Monotonicity & Certification Status State Machine (closes A02, A03, A04, A05, A12)
    cert = proof["certification_status"]
    ev = proof["evidence_level"]
    vstate = proof["verification_state"]
    art_sha = proof["scope"]["artifact_sha256"]
    bl = proof["bridge_language"]
    coords = bl["coords_4d"]
    cx, cy, cz, ct, tpl = coords["X"], coords["Y"], coords["Z"], coords["T"], coords["template"]
    disp = bl["disposition"]
    refusal = bl["refusal_kind"]
    arch_pats = set(bl["arch_patterns"])
    eng_idioms = set(bl["eng_idioms"])
    roles = {s["role"] for s in proof["signatures"]}

    p1_pass = all(gates[k]["verdict"] == "PASS" for k in ("G1_T_Becker", "G2_M_KellDraw", "G3_F_Garf"))
    all_pass = all(
        gates[k]["verdict"] == "PASS"
        for k in (
            "G1_T_Becker",
            "G2_M_KellDraw",
            "G3_F_Garf",
            "G4A_BuildHost",
            "G4B_DeployRollback",
            "G4_Aggregate",
            "G5_DualOracle",
            "G6_ZeroRegress3x3",
            "G7_FaultInject",
        )
    )

    # Exact (X, disposition, refusal_kind) state machine (closes A03)
    if cx in ("X1", "X2"):
        if disp not in ("SUPPORTED", "PARTIAL_RESIDUAL"):
            errs.append(f"DISPOSITION_MISMATCH: {cx} requires disposition in (SUPPORTED, PARTIAL_RESIDUAL), got {disp}")
        if refusal != "NONE":
            errs.append(f"REFUSAL_MISMATCH: {cx} requires refusal_kind=NONE, got {refusal}")
    else:  # X3
        if disp != "REJECTED":
            errs.append(f"DISPOSITION_MISMATCH: X3 requires disposition=REJECTED, got {disp}")
        if refusal == "NONE":
            errs.append("COORDS_REFUSAL: X3 requires refusal_kind != NONE")

    is_falsification_branch = (
        cx == "X3" and disp == "REJECTED" and refusal in ("SECURITY_SOVEREIGNTY", "CAPABILITY_ABSENT")
    )

    # Base evidence_level <-> verification_state & gate prerequisites
    if ev == "source_only" and vstate != "UNVERIFIED":
        errs.append(f"EVIDENCE_MONOTONICITY: source_only must have verification_state=UNVERIFIED, got {vstate}")
    if ev == "build":
        if vstate != "PARTIALLY_VERIFIED":
            errs.append(f"EVIDENCE_MONOTONICITY: build requires verification_state=PARTIALLY_VERIFIED, got {vstate}")
        if art_sha is None:
            errs.append("SCOPE_INCOMPLETE: evidence_level=build requires non-null scope.artifact_sha256")
    if ev == "host":
        if g4a_v != "PASS":
            errs.append("EVIDENCE_MONOTONICITY: evidence_level=host requires G4A_BuildHost=PASS")
        if vstate != "PARTIALLY_VERIFIED":
            errs.append(f"EVIDENCE_MONOTONICITY: host requires verification_state=PARTIALLY_VERIFIED, got {vstate}")
        if art_sha is None:
            errs.append("SCOPE_INCOMPLETE: evidence_level=host requires non-null scope.artifact_sha256")
    if ev == "device":
        if not (g4a_v == "PASS" and g4b_v == "PASS" and g4_v == "PASS"):
            errs.append("EVIDENCE_MONOTONICITY: evidence_level=device requires G4A, G4B, and G4_Aggregate all PASS")
        if vstate != "PARTIALLY_VERIFIED":
            errs.append(f"EVIDENCE_MONOTONICITY: device requires verification_state=PARTIALLY_VERIFIED, got {vstate}")
        if art_sha is None:
            errs.append("SCOPE_INCOMPLETE: evidence_level=device requires non-null scope.artifact_sha256")
    if ev == "independent_oracle":
        if g5["verdict"] != "PASS":
            errs.append("EVIDENCE_MONOTONICITY: evidence_level=independent_oracle requires G5_DualOracle=PASS")
        if art_sha is None:
            errs.append("SCOPE_INCOMPLETE: evidence_level=independent_oracle requires non-null scope.artifact_sha256")

    # Per certification_status exact checks
    if cert == "SPEC_APPROVED":
        if not p1_pass:
            errs.append("STATUS_VIOLATION: SPEC_APPROVED requires G1, G2, G3 all PASS")
        if is_falsification_branch:
            errs.append("STATUS_VIOLATION: SECURITY_SOVEREIGNTY/CAPABILITY_ABSENT refusal must use DESIGN_FALSIFIED, not SPEC_APPROVED")
    elif cert == "DESIGN_FALSIFIED":
        if not p1_pass:
            errs.append("STATUS_VIOLATION: DESIGN_FALSIFIED requires G1, G2, G3 all PASS")
        if not is_falsification_branch:
            errs.append("STATUS_VIOLATION: DESIGN_FALSIFIED requires X=X3, disposition=REJECTED, refusal_kind in (SECURITY_SOVEREIGNTY, CAPABILITY_ABSENT)")
        if ev != "source_only" or vstate != "UNVERIFIED":
            errs.append(f"EVIDENCE_MONOTONICITY: DESIGN_FALSIFIED requires (source_only, UNVERIFIED), got ({ev}, {vstate})")
    elif cert == "BUILD_VERIFIED":
        if not p1_pass:
            errs.append("STATUS_VIOLATION: BUILD_VERIFIED requires Phase I PASS")
        if ev != "build" or vstate != "PARTIALLY_VERIFIED" or art_sha is None:
            errs.append(
                f"EVIDENCE_MONOTONICITY: BUILD_VERIFIED requires evidence_level=build, PARTIALLY_VERIFIED, and non-null artifact_sha256 (got {ev}, {vstate}, art={art_sha is not None})"
            )
    elif cert == "HOST_VERIFIED":
        if not (p1_pass and g4a_v == "PASS"):
            errs.append("STATUS_VIOLATION: HOST_VERIFIED requires Phase I PASS and G4A_BuildHost PASS")
        if ev != "host" or vstate != "PARTIALLY_VERIFIED" or art_sha is None:
            errs.append(
                f"EVIDENCE_MONOTONICITY: HOST_VERIFIED requires evidence_level=host, PARTIALLY_VERIFIED, and non-null artifact_sha256"
            )
    elif cert == "DEVICE_PARTIAL":
        if not (p1_pass and g4a_v == "PASS" and g4b_v == "PASS" and g4_v == "PASS"):
            errs.append("STATUS_VIOLATION: DEVICE_PARTIAL requires Phase I, G4A, G4B, and G4_Aggregate all PASS")
        if ev != "device" or vstate != "PARTIALLY_VERIFIED" or art_sha is None:
            errs.append(
                "EVIDENCE_MONOTONICITY: DEVICE_PARTIAL requires evidence_level=device, PARTIALLY_VERIFIED, and non-null artifact_sha256"
            )
    elif cert == "HIL_GREEN":
        if not all_pass:
            errs.append("STATUS_VIOLATION: HIL_GREEN requires all 8 execution checkpoints + G4_Aggregate PASS")
        if ev != "independent_oracle" or vstate != "PARTIALLY_VERIFIED" or art_sha is None:
            errs.append(
                "EVIDENCE_MONOTONICITY: HIL_GREEN requires evidence_level=independent_oracle, PARTIALLY_VERIFIED, and non-null artifact_sha256"
            )
        if proof["scope"]["merge_base_sha"] != proof["scope"]["main_sha"]:
            errs.append("BASE_DRIFT: HIL_GREEN requires merge_base_sha == main_sha")
    elif cert == "CERTIFIED_WITHIN_SCOPE":
        if not all_pass:
            errs.append("STATUS_VIOLATION: CERTIFIED_WITHIN_SCOPE requires all 8 execution checkpoints + G4_Aggregate PASS")
        if is_falsification_branch:
            errs.append("STATUS_VIOLATION: SECURITY_SOVEREIGNTY/CAPABILITY_ABSENT cannot claim CERTIFIED_WITHIN_SCOPE; use FALSIFIED_UNSUPPORTED")
        if ev != "independent_oracle" or vstate != "VERIFIED" or art_sha is None:
            errs.append(
                f"EVIDENCE_MONOTONICITY: CERTIFIED_WITHIN_SCOPE requires (independent_oracle, VERIFIED, non-null artifact), got ({ev}, {vstate})"
            )
        if "TRUSTED_CONTROLLER" not in roles or "OUTER_LOOP_SIGNER" not in roles:
            errs.append("SIGNATURE_MISSING: CERTIFIED_WITHIN_SCOPE requires TRUSTED_CONTROLLER and OUTER_LOOP_SIGNER signatures")
        if proof["scope"]["merge_base_sha"] != proof["scope"]["main_sha"]:
            errs.append("BASE_DRIFT: CERTIFIED_WITHIN_SCOPE requires merge_base_sha == main_sha")
    elif cert == "FALSIFIED_UNSUPPORTED":
        if not is_falsification_branch:
            errs.append(
                f"FALSIFIED_COORDS: FALSIFIED_UNSUPPORTED requires X=X3, disposition=REJECTED, refusal_kind in (SECURITY_SOVEREIGNTY, CAPABILITY_ABSENT), got ({cx}, {disp}, {refusal})"
            )
        if not (p1_pass and g4a_v == "PASS" and g4b_v == "PASS" and g4_v == "PASS" and g5["verdict"] == "PASS"):
            errs.append(
                "STATUS_VIOLATION: FALSIFIED_UNSUPPORTED requires Phase I, G4A, G4B, G4_Aggregate, and G5_DualOracle (negative probe) PASS; use DESIGN_FALSIFIED at Phase I"
            )
        if ev != "independent_oracle" or vstate != "VERIFIED" or art_sha is None:
            errs.append(
                "EVIDENCE_MONOTONICITY: FALSIFIED_UNSUPPORTED requires (independent_oracle, VERIFIED, non-null artifact_sha256)"
            )
        if "TRUSTED_CONTROLLER" not in roles:
            errs.append("SIGNATURE_MISSING: FALSIFIED_UNSUPPORTED requires TRUSTED_CONTROLLER signature")
        if proof["scope"]["merge_base_sha"] != proof["scope"]["main_sha"]:
            errs.append("BASE_DRIFT: FALSIFIED_UNSUPPORTED requires merge_base_sha == main_sha")

    # 6b. ADV-A13..A16: field-derived adversarial gates (v5.0.0)
    #     Each gate is derived from the card's OWN declared fields, so it fires
    #     on real cards and not only on hand-crafted selftest fixtures.

    # ADV-A13: hardware_sensitive=true must explicitly disclaim cross-SoC inheritance.
    #   A hardware-sensitive proof that stays silent about inheritance invites the
    #   reader to assume DAYU600 evidence transfers to any other SoC.  Require an
    #   explicit non-claim naming the boundary.
    if proof["scope"].get("hardware_sensitive") is True:
        non_claims_text = " ".join(str(x) for x in proof.get("non_claims", []))
        # The claim must be NEGATIVE: "evidence is NOT inheritable across SoC".
        # A bare keyword match is not enough -- the affirmative sentence
        # "We inherit SoC evidence" contains the same words and means the
        # opposite.  Require a negation marker adjacent to the inheritance
        # term, in either English or Chinese.
        NEG = r"(?:not|no|never|non-|cannot|must\s+not|不得|不可|不能|不|非|禁止|严禁)"
        INH = r"(?:inherit\w*|per-?soc|\bsoc\b|\bchip\b|继承|跨\s*SoC|跨芯片|芯片|SoC)"
        negated = re.search(NEG + r"[^.;。；]{0,40}?" + INH, non_claims_text, re.IGNORECASE) or re.search(
            INH + r"[^.;。；]{0,40}?" + NEG, non_claims_text, re.IGNORECASE
        )
        if not negated:
            errs.append(
                "HW_SENSITIVE_INHERITANCE_UNDECLARED: scope.hardware_sensitive=true requires non_claims to explicitly "
                "state that evidence is NOT inheritable across SoC/chip (a negation adjacent to inherit/SoC/chip, "
                "in English or Chinese; an affirmative 'we inherit SoC evidence' does not satisfy this)"
            )

    # ADV-A14: HB-06 cards must not carry an unversioned / arbitrary-path load anti-pattern.
    #   HB-06 is the versioned C-ABI dynamic loader.  A card that declares HB-06 while
    #   its own text describes loading by bare soname or by an arbitrary absolute path
    #   is describing a different (unsafe) mechanism than the one it claims.
    if "HB-06" in eng_idioms:
        hb06_text = " ".join(
            [str(x) for x in proof.get("non_claims", [])]
            + [str(gates[k].get("summary", "")) for k in gates]
        )
        # Only NON-allow-listed or traversal-bearing dlopen literals are the
        # anti-pattern.  A card that honestly writes
        # dlopen("/system/lib64/libohpasteboard.z.so") is describing exactly
        # the mechanism HB-06.S1 mandates and must NOT be rejected.
        HB06_ALLOWED_PREFIXES = ("/system/lib64/", "/vendor/lib64/", "/odm/lib64/")
        bad_load = False
        for m in re.finditer(r'dlopen\s*\(\s*"([^"]*)"', hb06_text):
            lit = m.group(1)
            if ".." in lit.split("/") or not lit.startswith(HB06_ALLOWED_PREFIXES):
                bad_load = True
                break
        if bad_load or re.search(
            r"\bunversioned\b|\bno\s+abi\s+version\b|\barbitrary\s+path\b", hb06_text, re.IGNORECASE
        ):
            errs.append(
                "HB06_LOAD_ANTIPATTERN: card declares HB-06 but its text describes an unversioned or "
                "arbitrary-path load (non-allow-listed dlopen literal / 'unversioned' / 'arbitrary path'); "
                "HB-06 requires a versioned ABI table and an allow-listed path"
            )
        # A card that declares HB-06 but never mentions the mandatory HB-06.S1
        # path guard is claiming the loader without its security specialisation.
        # The guard may be evidenced either by naming HB-06.S1 in eng_idioms or
        # by describing the allow-list / traversal guard in the card text.
        # A card that declares HB-06 but never mentions the mandatory HB-06.S1
        # path guard is claiming the loader without its security specialisation.
        # The guard may be evidenced either by naming HB-06.S1 in eng_idioms or
        # by describing the allow-list / traversal guard in the card text.
        # A card that declares HB-06 but never mentions the mandatory HB-06.S1
        # path guard is claiming the loader without its security specialisation.
        # The guard may be evidenced either by naming HB-06.S1 in eng_idioms or
        # by describing the allow-list / traversal guard in the card text.
        # A card that declares HB-06 but never mentions the mandatory HB-06.S1
        # path guard is claiming the loader without its security specialisation.
        # The guard may be evidenced either by naming HB-06.S1 in eng_idioms or
        # by describing the allow-list / traversal guard in the card text.
        # NOTE: this is a TEXT-evidence check only.  It deliberately does not
        # fire on cards that simply do not discuss the loader in prose -- the
        # mechanical obligation is carried by ADV-A14's dlopen-literal scan.
        # Only fire when the card actually discusses the loader in prose but
        # omits the guard.  A card that says nothing about dlopen is not making
        # a guard claim that could be missing.
        discusses_loader = bool(re.search(r"dlopen|dynamic\s+load|装载|动态加载", hb06_text, re.IGNORECASE))
        # A bare "dlopen" mention is not guard evidence; only the guard's own
        # vocabulary counts.  Keep the two checks independent.
        hb06_s1_declared = "HB-06.S1" in eng_idioms or bool(
            re.search(r"HB-06\.S1|path\s*guard|allow-?list|prefix|traversal|白名单|前缀|路径守卫", hb06_text, re.IGNORECASE)
        )
        if discusses_loader and not hb06_s1_declared:
            errs.append(
                "HB06_S1_GUARD_MISSING: card declares HB-06 and discusses dynamic loading but neither lists "
                "HB-06.S1 in eng_idioms nor mentions the mandatory dlopen path-prefix allow-list / traversal guard"
            )

    # ADV-A15: constitutional refusal (TEMPLATE_F / X3) must not also claim a host-write strategy.
    #   TEMPLATE_F is the zero-host-write refusal face.  A card that refuses the capability
    #   while still declaring a non-ZERO_PATCH host tier is self-contradictory: it claims
    #   both "we will not touch the host" and "we will edit the host gate".
    if tpl == "TEMPLATE_F" or cx == "X3":
        # The schema forbids extra bridge_language keys, so the conflict is read from the
        # card's own declared fields: a refusal face that still claims a host-write
        # deployment vehicle or a non-ZERO_PATCH tier is self-contradictory.
        if bl.get("host_patch_tier") not in (None, "ZERO_PATCH"):
            errs.append(
                f"CONSTITUTIONAL_WRITE_CONFLICT: {tpl}/{cx} is a zero-host-write refusal face and must not "
                f"declare host_patch_tier={bl.get('host_patch_tier')!r} (requires ZERO_PATCH)"
            )
        # The vehicles that actually write into the host boot/daemon path.
        # A refusal face that still ships through one of them is claiming a
        # host mutation it has just refused to perform.
        HOST_WRITE_VEHICLES = {"V-BRIDGE-DAEMON", "V-ZYGOTE-BOOT"}
        bad_vehicles = sorted(set(bl.get("deployment_vehicles") or []) & HOST_WRITE_VEHICLES)
        if bad_vehicles:
            errs.append(
                f"CONSTITUTIONAL_WRITE_CONFLICT: {tpl}/{cx} is a zero-host-write refusal face and must not "
                f"declare host-write deployment_vehicles {bad_vehicles} "
                f"(forbidden: V-BRIDGE-DAEMON / V-ZYGOTE-BOOT)"
            )

    # ADV-A16: source_only evidence must never carry a PASS on any hardware gate.
    #   This is the anti-forgery backstop: a card with no build, no device and no oracle
    #   cannot have observed G4A/G4B/G5/G6/G7 pass.  Any PASS there is fabricated.
    if ev == "source_only":
        forged = sorted(
            k for k in ("G4A_BuildHost", "G4B_DeployRollback", "G5_DualOracle", "G6_ZeroRegress3x3", "G7_FaultInject")
            if gates[k]["verdict"] == "PASS"
        )
        if forged:
            errs.append(
                f"SOURCE_ONLY_GATE_FORGERY: evidence_level=source_only forbids PASS on hardware gates, got PASS on {forged}"
            )

    # 7. 4D Coordinate (X, Y, Z, T), 108-cell Legality & 7 Templates (A-G) Mechanical Enforcement (v3.0)
    # Rule 1 (24 illegal cells): Z3 sovereign red-zone strictly requires X3 + SECURITY_SOVEREIGNTY
    if cz == "Z3":
        if cx != "X3":
            errs.append(f"COORDS_SECURITY: Z3 (sovereign red-zone) strictly requires X=X3 explicit refusal, got X={cx}")
        if refusal != "SECURITY_SOVEREIGNTY":
            errs.append(f"COORDS_SECURITY: Z3 requires refusal_kind=SECURITY_SOVEREIGNTY, got {refusal}")

    # Rule 1b (8 illegal cells): X2 (cross-call state) contradicts T0 (single stateless call)
    if cx == "X2" and ct == "T0":
        errs.append("COORDS_CONTRADICTION: X2 (stateful bridge S_B!=empty) contradicts T0 (single stateless call)")

    # Rule 2: Template tuple lookup conformance (A-G + NON_TEMPLATE_LEGAL)
    if tpl == "NON_TEMPLATE_LEGAL":
        if not coords.get("non_template_justification"):
            errs.append("NON_TEMPLATE_JUSTIFICATION: NON_TEMPLATE_LEGAL requires non_template_justification")
    else:
        ax, ay, az, at = TEMPLATE_RULES[tpl]
        if not (cx in ax and cy in ay and cz in az and ct in at):
            errs.append(f"TEMPLATE_MISMATCH: ({cx},{cy},{cz},{ct}) is not valid for {tpl}")

    if tpl == "TEMPLATE_G" and refusal not in ("CAPABILITY_ABSENT", "PLATFORM_DIFF_ACCEPTED"):
        errs.append(f"TEMPLATE_G_REFUSAL: TEMPLATE_G requires refusal_kind in (CAPABILITY_ABSENT, PLATFORM_DIFF_ACCEPTED), got {refusal}")

    # Rule 3: Y4 public kernel / host enhancement forbids ZERO_PATCH or TRACK_B
    if cy == "Y4":
        if bl["host_patch_tier"] == "ZERO_PATCH":
            errs.append("COORDS_POLICY: Y4 (kernel/host enhancement) contradicts host_patch_tier=ZERO_PATCH")
        if req is not None and req["track"] == "TRACK_B":
            errs.append("POLICY_DENIED: Y4 (kernel/host enhancement) is strictly forbidden in TRACK_B batch trains")

    # Extract proof-embedded G7 fault_types so Rules 4, 5, and Pattern-T2 work EVEN WITHOUT --req (closes A01!)
    proof_fault_types = {fc["fault_type"] for fc in g7["fault_cases"]}
    death_types = {"PROCESS_KILL", "SERVICE_RESTART"}
    preempt_types = {"SECURITY_PAGE_SWITCH", "PERMISSION_REVOKE", "TIMEOUT_TTL"}

    # Rule 4 (Unconditional on proof, closes A01): T1/T2 strictly require G7 death/preemption cases
    if ct == "T1" and not (proof_fault_types & death_types):
        errs.append("COORDS_G7_REQUIRED: T1 requires at least one G7 PROCESS_KILL or SERVICE_RESTART case in proof.gates.G7_FaultInject")
    if ct == "T2" and not ((proof_fault_types & death_types) and (proof_fault_types & preempt_types)):
        errs.append("COORDS_G7_REQUIRED: T2 requires G7 death/restart AND preemption/security-switch/TTL cases in proof.gates.G7_FaultInject")

    # Rule 4b (Pattern-driven minimum T2 enforcement, closes A07)
    if arch_pats & T2_SECURITY_PAGE_PATTERNS:
        if ct != "T2":
            errs.append(
                f"PATTERN_T2_REQUIRED: patterns {sorted(arch_pats & T2_SECURITY_PAGE_PATTERNS)} strictly require T=T2, got T={ct}"
            )
        if "SECURITY_PAGE_SWITCH" not in proof_fault_types:
            errs.append(
                f"PATTERN_SECURITY_PAGE_G7_REQUIRED: patterns {sorted(arch_pats & T2_SECURITY_PAGE_PATTERNS)} strictly require G7 SECURITY_PAGE_SWITCH case"
            )

    # Rule 5 (Unconditional on proof, closes A01 & W3-03 CASE-3C): Z2/Y2/auth patterns/HB-07 MUST include UNEXPECTED_UID
    if cz == "Z2" or cy == "Y2" or (arch_pats & AUTH_RULE5_PATTERNS) or ("HB-07" in eng_idioms):
        if "UNEXPECTED_UID" not in proof_fault_types:
            errs.append(
                "RULE5_CALLING_UID_AUTH: Z2/Y2/P-02/P-07.S1/P-12/P-13/HB-07 strictly requires at least one G7 UNEXPECTED_UID case"
            )

    # Rule 6: Deprecated alias P-06.S1 & unknown catalog check (closes A10, A11)
    if "P-06.S1" in arch_pats:
        errs.append("DEPRECATED_PATTERN_ALIAS: P-06.S1 is deprecated and forbidden in v3.0.0; migrate to P-13")
    unknown_pats = arch_pats - CANONICAL_PATTERNS
    if unknown_pats:
        errs.append(f"UNKNOWN_PATTERN: non-canonical arch_patterns {sorted(unknown_pats)}")

    # Rule 7: Bidirectional P <-> HB Serves coverage check (closes A08 & A11)
    # HB-06.S1 is a sub-clause of HB-06, not an independent implementation
    # idiom: it must not create a second SERVES_CLOSURE obligation.
    impl_idioms = eng_idioms - {"HB-12", "HB-06.S1"}
    if arch_pats:
        if not impl_idioms:
            errs.append("SERVES_CLOSURE: declared arch_patterns require at least one implementation idiom from HB-01..HB-11 (HB-12 alone is insufficient)")
        for hid in impl_idioms:
            allowed_p = SERVES_MAP.get(hid, set())
            if not (arch_pats & allowed_p):
                errs.append(f"SERVES_CLOSURE: idiom {hid} does not serve any declared arch_patterns {sorted(arch_pats)}")
        for pid in sorted(arch_pats):
            if not any(pid in SERVES_MAP.get(hid, set()) for hid in impl_idioms):
                errs.append(f"SERVES_UNCOVERED_PATTERN: arch_pattern {pid} is not served by any declared implementation idiom {sorted(impl_idioms)}")
    else:
        invalid_patternless = impl_idioms - {"HB-09", "HB-02"}
        if invalid_patternless:
            errs.append(f"SERVES_CLOSURE: patternless pure table only allows HB-09/HB-02 implementation idioms, got {sorted(invalid_patternless)}")

    # 8. Optional REQ cross-validation (also checks G7 fault_type & bound_apis alignment)
    if req is not None:
        if proof["scope"]["hardware_sensitive"] != req["hardware_sensitive"]:
            errs.append(
                f"CROSS_REF: proof.scope.hardware_sensitive ({proof['scope']['hardware_sensitive']}) != req.hardware_sensitive ({req['hardware_sensitive']})"
            )
        if proof["req_id"] != req["req_id"]:
            errs.append(f"CROSS_REF: proof.req_id ({proof['req_id']}) != req.req_id ({req['req_id']})")
        if proof["req_revision"] != req["revision"]:
            errs.append(f"CROSS_REF: proof.req_revision ({proof['req_revision']}) != req.revision ({req['revision']})")
        expected_sha = canonical_sha256(req)
        if proof["req_sha256"] != expected_sha:
            errs.append(f"DIGEST_MISMATCH: proof.req_sha256 ({proof['req_sha256']}) != canonical sha256(req) ({expected_sha})")
        if set(g5["required_assertion_ids"]) != set(req["verification"]["assertion_ids"]):
            errs.append("CROSS_REF: G5 required_assertion_ids != REQ verification.assertion_ids")
        req_api_ids = {a["api_id"] for a in req["apis"]}
        proof_g7_map = {c["case_id"]: c for c in g7["fault_cases"]}
        for rc in req["verification"]["g7_cases"]:
            cid = rc["case_id"]
            if cid not in proof_g7_map:
                errs.append(f"CROSS_REF: G7 fault_cases missing REQ case_id {cid}")
            elif proof_g7_map[cid]["fault_type"] != rc["fault_type"]:
                errs.append(
                    f"CROSS_REF: G7 case {cid} fault_type ({proof_g7_map[cid]['fault_type']}) != REQ fault_type ({rc['fault_type']})"
                )
        for pc in g7["fault_cases"]:
            for bid in pc["bound_apis"]:
                if bid not in req_api_ids:
                    errs.append(f"CROSS_REF: G7 case {pc['case_id']} bound_apis references unknown REQ api_id {bid}")

    return errs


def validate_differences_ledger(data: Dict[str, Any], repo_root: Optional[Path] = None) -> List[str]:
    errs: List[str] = []
    if data.get("schema") != "bridge-differences-ledger/v3.0":
        errs.append(f"SCHEMA_VIOLATION: expected bridge-differences-ledger/v3.0, got {data.get('schema')!r}")
    items = data.get("items")
    if not isinstance(items, list) or len(items) != 69:
        errs.append(f"LEDGER_COUNT: expected exactly 69 differences, got {len(items) if isinstance(items, list) else type(items).__name__}")
        return errs

    seen_ids = set()
    wms_count = 0
    for idx, it in enumerate(items):
        did = it.get("diff_id", "")
        if did in seen_ids:
            errs.append(f"DUPLICATE_DIFF_ID: {did!r}")
        seen_ids.add(did)
        if re.fullmatch(r"P-\d{2}", did):
            errs.append(f"NAMESPACE_COLLISION: diff_id {did!r} collides with arch pattern P-01..P-13 (must use PMS-*)")
        if it.get("wms_subset"):
            wms_count += 1
        pat = it.get("primary_pattern")
        if pat not in CANONICAL_PATTERNS:
            errs.append(f"INVALID_PATTERN: items[{idx}] ({did}) primary_pattern {pat!r} not in canonical set")
        coords = it.get("coords_4d")
        if not isinstance(coords, dict):
            errs.append(f"MISSING_COORDS: items[{idx}] ({did}) missing coords_4d")
        else:
            cx, cy, cz, ct, tpl = coords.get("X"), coords.get("Y"), coords.get("Z"), coords.get("T"), coords.get("template")
            if cz == "Z3" and cx != "X3":
                errs.append(f"COORDS_SECURITY: items[{idx}] ({did}) Z3 requires X3")
            if cx == "X2" and ct == "T0":
                errs.append(f"COORDS_CONTRADICTION: items[{idx}] ({did}) X2 contradicts T0")
            if tpl in TEMPLATE_RULES:
                ax, ay, az, at = TEMPLATE_RULES[tpl]
                if not (cx in ax and cy in ay and cz in az and ct in at):
                    errs.append(f"TEMPLATE_MISMATCH: items[{idx}] ({did}) ({cx},{cy},{cz},{ct}) invalid for {tpl}")
            elif tpl != "NON_TEMPLATE_LEGAL":
                errs.append(f"INVALID_TEMPLATE: items[{idx}] ({did}) template={tpl!r}")
        if not it.get("macro_views") or not isinstance(it["macro_views"], list):
            errs.append(f"MISSING_MACRO_VIEWS: items[{idx}] ({did}) requires non-empty macro_views[]")
        if not it.get("source_api_set") or not isinstance(it["source_api_set"], list):
            errs.append(f"MISSING_API_SET: items[{idx}] ({did}) requires non-empty source_api_set[]")
        if "req_refs" not in it or not isinstance(it["req_refs"], list):
            errs.append(f"MISSING_REQ_REFS: items[{idx}] ({did}) requires req_refs[]")
        elif repo_root is not None:
            for ref in it["req_refs"]:
                if not (repo_root / ref).exists():
                    errs.append(f"DANGLING_REQ_REF: items[{idx}] ({did}) req_ref {ref!r} does not exist")
        if not it.get("realization_status"):
            errs.append(f"MISSING_REALIZATION_STATUS: items[{idx}] ({did}) missing realization_status")
        summary = it.get("summary", "")
        if "finding：" in summary or "recommended_pattern" in summary:
            errs.append(f"RAW_SUMMARY: items[{idx}] ({did}) contains unedited machine-stitched finding string")
        if re.search(r"\bL[0-4]\b", summary) or "公共 Z 序" in summary or "负 Z" in summary:
            errs.append(f"LEGACY_SYMBOL: items[{idx}] ({did}) summary contains legacy L0..L4 or Z-order notation")

    if wms_count != 15:
        errs.append(f"WMS_SUBSET_COUNT: expected W15=15 items, got {wms_count}")
    return errs


# ---------------------------------------------------------------------------
# High-level Lint Runners & Built-in Self-Test (v3.0.0 + A01..A16)
# ---------------------------------------------------------------------------

def _repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def load_schema(name: str) -> Dict[str, Any]:
    path = _repo_root() / "schemas" / name
    return parse_strict_json(path.read_text(encoding="utf-8"))


def lint_req_data(req: Dict[str, Any], schema: Dict[str, Any]) -> List[str]:
    errs = validate_schema(req, schema)
    if not errs:
        errs.extend(validate_req_semantics(req))
    return errs


def lint_proof_data(proof: Dict[str, Any], schema: Dict[str, Any], req: Optional[Dict[str, Any]] = None) -> List[str]:
    errs = validate_schema(proof, schema)
    # Emit explicit DEPRECATED_PATTERN_ALIAS diagnostic even when schema enum rejects P-06.S1 (A10)
    bl = proof.get("bridge_language") if isinstance(proof, dict) else None
    if isinstance(bl, dict) and isinstance(bl.get("arch_patterns"), list) and "P-06.S1" in bl["arch_patterns"]:
        errs.insert(0, "DEPRECATED_PATTERN_ALIAS: P-06.S1 is deprecated and forbidden in v3.0.0; migrate to P-13")
    if not errs:
        errs.extend(validate_proof_semantics(proof, req))
    return errs


def run_selftest() -> int:
    root = _repo_root()
    req_schema = load_schema("req-card.schema.json")
    proof_schema = load_schema("proof-card.schema.json")

    req_path = root / "examples" / "s03-clipboard.req.yaml"
    proof_path = root / "examples" / "s03-clipboard.proof.json"
    w305_req_path = root / "examples" / "w305-displayhash.req.yaml"
    w305_proof_path = root / "examples" / "w305-displayhash.proof.json"
    diff69_path = root / "examples" / "differences-69.json"

    req_obj = parse_strict_yaml(req_path.read_text(encoding="utf-8"))
    proof_obj = parse_strict_json(proof_path.read_text(encoding="utf-8"))
    w305_req_obj = parse_strict_yaml(w305_req_path.read_text(encoding="utf-8"))
    w305_proof_obj = parse_strict_json(w305_proof_path.read_text(encoding="utf-8"))
    diff69_obj = parse_strict_json(diff69_path.read_text(encoding="utf-8"))

    passed = 0
    failed = 0

    def check(name: str, expect_ok: bool, errs: List[str]) -> None:
        nonlocal passed, failed
        ok = len(errs) == 0
        if ok == expect_ok:
            passed += 1
            tag = "PASS (expected valid)" if expect_ok else f"PASS (expected reject: {errs[0]})"
            print(f"[OK]   {name}: {tag}")
        else:
            failed += 1
            print(f"[FAIL] {name}: expect_ok={expect_ok}, got_ok={ok}, errs={errs}")

    # ---------------- Positive tests ----------------
    check("POS-01 valid examples/s03-clipboard.req.yaml", True, lint_req_data(req_obj, req_schema))
    check("POS-02 valid examples/s03-clipboard.proof.json + REQ cross-check", True, lint_proof_data(proof_obj, proof_schema, req_obj))

    # POS-03: full CERTIFIED_WITHIN_SCOPE card
    cert_proof = copy.deepcopy(proof_obj)
    cert_proof["scope"]["artifact_sha256"] = "3333333333333333333333333333333333333333333333333333333333333333"
    sync_proof_digests(cert_proof)
    for g in ("G4A_BuildHost", "G4B_DeployRollback", "G4_Aggregate", "G5_DualOracle", "G6_ZeroRegress3x3", "G7_FaultInject"):
        cert_proof["gates"][g]["verdict"] = "PASS"
        cert_proof["gates"][g]["exit_code"] = 0
        cert_proof["gates"][g]["reason_code"] = "PASS"
    cert_proof["gates"]["G5_DualOracle"]["oh_targets_tested"] = ["DAYU600-OH7.0.0.39-arm64"]
    cert_proof["gates"]["G5_DualOracle"]["executed_assertion_ids"] = list(cert_proof["gates"]["G5_DualOracle"]["required_assertion_ids"])
    cert_proof["gates"]["G6_ZeroRegress3x3"]["same_serial_enforced"] = True
    cert_proof["gates"]["G6_ZeroRegress3x3"]["baseline_revisit_A_prime"] = "PASS"
    for cfg in ("A_BASELINE", "B_DISABLED", "C_ENABLED"):
        for suite in ("native", "apps", "performance"):
            cert_proof["gates"]["G6_ZeroRegress3x3"]["matrix_3x3"][cfg][suite] = "PASS"
    for fc in cert_proof["gates"]["G7_FaultInject"]["fault_cases"]:
        fc["fault_observed"] = True
        fc["verdict"] = "PASS"
    cert_proof["evidence_level"] = "independent_oracle"
    cert_proof["verification_state"] = "VERIFIED"
    cert_proof["certification_status"] = "CERTIFIED_WITHIN_SCOPE"
    cert_proof["signatures"].extend([
        {
            "role": "TRUSTED_CONTROLLER",
            "signer_id": "controller-key-v3",
            "signed_at": "2026-12-03T13:00:00Z",
            "signature_ref": "sig:ed25519:aaaaaaaaaaaaaaaa",
        },
        {
            "role": "OUTER_LOOP_SIGNER",
            "signer_id": "outer-architect-01",
            "signed_at": "2026-12-03T13:05:00Z",
            "signature_ref": "sig:ed25519:bbbbbbbbbbbbbbbb",
        },
    ])
    check("POS-03 valid full CERTIFIED_WITHIN_SCOPE proof card", True, lint_proof_data(cert_proof, proof_schema, req_obj))

    # POS-04: TEMPLATE_G non-security platform diff acceptance (WMS W3-02: X3,Y1,Z1,T0)
    p_tpl_g = copy.deepcopy(proof_obj)
    p_tpl_g["bridge_language"]["coords_4d"] = {"X": "X3", "Y": "Y1", "Z": "Z1", "T": "T0", "template": "TEMPLATE_G"}
    p_tpl_g["bridge_language"]["disposition"] = "REJECTED"
    p_tpl_g["bridge_language"]["refusal_kind"] = "PLATFORM_DIFF_ACCEPTED"
    p_tpl_g["bridge_language"]["arch_patterns"] = ["P-06", "P-10.S1"]
    p_tpl_g["bridge_language"]["eng_idioms"] = ["HB-02", "HB-12"]
    sync_proof_digests(p_tpl_g)
    check("POS-04 TEMPLATE_G non-security platform diff acceptance (W3-02)", True, lint_proof_data(p_tpl_g, proof_schema, req_obj))

    # POS-05: TEMPLATE_C with T2 security-page detach (WMS W4-03: X2,Y1,Z1,T2)
    req_t2 = copy.deepcopy(req_obj)
    req_t2["verification"]["g7_cases"][0]["fault_type"] = "SECURITY_PAGE_SWITCH"
    p_tpl_c_t2 = copy.deepcopy(proof_obj)
    p_tpl_c_t2["req_sha256"] = canonical_sha256(req_t2)
    p_tpl_c_t2["gates"]["G7_FaultInject"]["fault_cases"][0]["fault_type"] = "SECURITY_PAGE_SWITCH"
    p_tpl_c_t2["bridge_language"]["coords_4d"] = {"X": "X2", "Y": "Y1", "Z": "Z1", "T": "T2", "template": "TEMPLATE_C"}
    p_tpl_c_t2["bridge_language"]["arch_patterns"] = ["P-03", "P-03.S1"]
    p_tpl_c_t2["bridge_language"]["eng_idioms"] = ["HB-03", "HB-08", "HB-12"]
    sync_proof_digests(p_tpl_c_t2)
    check("POS-05 TEMPLATE_C with T2 security-page detach (W4-03)", True, lint_proof_data(p_tpl_c_t2, proof_schema, req_t2))

    # POS-06: TEMPLATE_A with Y1 pure local lookup table (X1,Y1,Z1,T0)
    p_tpl_a_y1 = copy.deepcopy(proof_obj)
    p_tpl_a_y1["bridge_language"]["coords_4d"] = {"X": "X1", "Y": "Y1", "Z": "Z1", "T": "T0", "template": "TEMPLATE_A"}
    p_tpl_a_y1["bridge_language"]["arch_patterns"] = []
    p_tpl_a_y1["bridge_language"]["eng_idioms"] = ["HB-09", "HB-12"]
    sync_proof_digests(p_tpl_a_y1)
    check("POS-06 TEMPLATE_A with Y1 pure local table (X1,Y1,Z1,T0)", True, lint_proof_data(p_tpl_a_y1, proof_schema, req_obj))

    # POS-07: NON_TEMPLATE_LEGAL valid coordinates: (X1,Y3,Z2,T0), (X2,Y2,Z1,T1), and TEMPLATE_G (X3,Y3,Z1,T0)
    p_non_tpl = copy.deepcopy(proof_obj)
    p_non_tpl["bridge_language"]["coords_4d"] = {
        "X": "X1", "Y": "Y3", "Z": "Z2", "T": "T0",
        "template": "NON_TEMPLATE_LEGAL",
        "non_template_justification": "Synchronous stateless official SA query gated by install-time ACL."
    }
    p_non_tpl["bridge_language"]["arch_patterns"] = ["P-02", "P-11"]
    p_non_tpl["bridge_language"]["eng_idioms"] = ["HB-02", "HB-06", "HB-06.S1", "HB-12"]
    sync_proof_digests(p_non_tpl)
    check("POS-07a NON_TEMPLATE_LEGAL valid coordinate (X1,Y3,Z2,T0)", True, lint_proof_data(p_non_tpl, proof_schema, req_obj))

    p_non_tpl2 = copy.deepcopy(proof_obj)
    p_non_tpl2["bridge_language"]["coords_4d"] = {
        "X": "X2", "Y": "Y2", "Z": "Z1", "T": "T1",
        "template": "NON_TEMPLATE_LEGAL",
        "non_template_justification": "Same-UID cross-process private helper link without host ACL escalation, retaining UNEXPECTED_UID check."
    }
    p_non_tpl2["bridge_language"]["arch_patterns"] = ["P-07.S1"]
    p_non_tpl2["bridge_language"]["eng_idioms"] = ["HB-03", "HB-07", "HB-12"]
    sync_proof_digests(p_non_tpl2)
    check("POS-07b NON_TEMPLATE_LEGAL valid coordinate (X2,Y2,Z1,T1)", True, lint_proof_data(p_non_tpl2, proof_schema, req_obj))

    p_tpl_g_y3 = copy.deepcopy(proof_obj)
    p_tpl_g_y3["bridge_language"]["coords_4d"] = {"X": "X3", "Y": "Y3", "Z": "Z1", "T": "T0", "template": "TEMPLATE_G"}
    p_tpl_g_y3["bridge_language"]["disposition"] = "REJECTED"
    p_tpl_g_y3["bridge_language"]["refusal_kind"] = "CAPABILITY_ABSENT"
    p_tpl_g_y3["bridge_language"]["arch_patterns"] = ["P-10"]
    p_tpl_g_y3["bridge_language"]["eng_idioms"] = ["HB-02", "HB-12"]
    p_tpl_g_y3["certification_status"] = "DESIGN_FALSIFIED"
    sync_proof_digests(p_tpl_g_y3)
    check("POS-07c TEMPLATE_G valid coordinate (X3,Y3,Z1,T0) DESIGN_FALSIFIED", True, lint_proof_data(p_tpl_g_y3, proof_schema, req_obj))

    # POS-08: WMS-15 full 15/15 items (20 slices incl. W3-06-deny) under v3.0.0
    wms15_specs = [
        ("W4-01a", "X2", "Y3", "Z2", "T2", "TEMPLATE_E", "SUPPORTED", "NONE", "SPEC_APPROVED", ["P-12", "P-02"], ["HB-01", "HB-02", "HB-12"]),
        ("W4-01b-allow", "X2", "Y3", "Z2", "T2", "TEMPLATE_E", "PARTIAL_RESIDUAL", "NONE", "SPEC_APPROVED", ["P-11", "P-06"], ["HB-02", "HB-12"]),
        ("W4-01b-deny", "X3", "Y1", "Z3", "T0", "TEMPLATE_F", "REJECTED", "SECURITY_SOVEREIGNTY", "DESIGN_FALSIFIED", ["P-08", "P-10.S1"], ["HB-02", "HB-12"]),
        ("W4-02-allow", "X2", "Y3", "Z2", "T2", "TEMPLATE_E", "PARTIAL_RESIDUAL", "NONE", "SPEC_APPROVED", ["P-12", "P-04"], ["HB-02", "HB-12"]),
        ("W4-02-deny", "X3", "Y1", "Z3", "T0", "TEMPLATE_F", "REJECTED", "SECURITY_SOVEREIGNTY", "DESIGN_FALSIFIED", ["P-08", "P-10.S1"], ["HB-02", "HB-12"]),
        ("W4-03", "X2", "Y1", "Z1", "T2", "TEMPLATE_C", "SUPPORTED", "NONE", "SPEC_APPROVED", ["P-03", "P-03.S1"], ["HB-03", "HB-08", "HB-12"]),
        ("W4-04", "X2", "Y3", "Z2", "T2", "TEMPLATE_E", "PARTIAL_RESIDUAL", "NONE", "SPEC_APPROVED", ["P-12", "P-04.S1"], ["HB-04", "HB-08", "HB-12"]),
        ("W3-01", "X2", "Y3", "Z2", "T2", "TEMPLATE_E", "PARTIAL_RESIDUAL", "NONE", "SPEC_APPROVED", ["P-06", "P-11"], ["HB-02", "HB-06", "HB-06.S1", "HB-12"]),
        ("W3-02", "X3", "Y1", "Z1", "T0", "TEMPLATE_G", "REJECTED", "PLATFORM_DIFF_ACCEPTED", "SPEC_APPROVED", ["P-06", "P-10.S1"], ["HB-02", "HB-12"]),
        ("W3-03", "X2", "Y2", "Z2", "T2", "TEMPLATE_D", "PARTIAL_RESIDUAL", "NONE", "SPEC_APPROVED", ["P-07.S1", "P-13"], ["HB-03", "HB-07", "HB-11", "HB-12"]),
        ("W3-04-deny", "X3", "Y1", "Z3", "T0", "TEMPLATE_F", "REJECTED", "SECURITY_SOVEREIGNTY", "DESIGN_FALSIFIED", ["P-08", "P-10.S1"], ["HB-02", "HB-12"]),
        ("W3-05", "X3", "Y1", "Z3", "T0", "TEMPLATE_F", "REJECTED", "SECURITY_SOVEREIGNTY", "DESIGN_FALSIFIED", ["P-08", "P-10.S1"], ["HB-02", "HB-12"]),
        ("W3-06-allow", "X2", "Y3", "Z2", "T2", "TEMPLATE_E", "SUPPORTED", "NONE", "SPEC_APPROVED", ["P-11", "P-05"], ["HB-02", "HB-06", "HB-06.S1", "HB-12"]),
        ("W3-06-deny", "X3", "Y1", "Z3", "T0", "TEMPLATE_F", "REJECTED", "SECURITY_SOVEREIGNTY", "DESIGN_FALSIFIED", ["P-08", "P-10.S1"], ["HB-02", "HB-12"]),
        ("W3-07", "X2", "Y3", "Z2", "T2", "TEMPLATE_E", "PARTIAL_RESIDUAL", "NONE", "SPEC_APPROVED", ["P-12", "P-04"], ["HB-02", "HB-04", "HB-12"]),
        ("W3-08-deny", "X3", "Y1", "Z1", "T0", "TEMPLATE_G", "REJECTED", "CAPABILITY_ABSENT", "DESIGN_FALSIFIED", ["P-10.S1"], ["HB-02", "HB-12"]),
        ("W3-09-allow", "X2", "Y1", "Z1", "T2", "TEMPLATE_C", "PARTIAL_RESIDUAL", "NONE", "SPEC_APPROVED", ["P-03"], ["HB-08", "HB-11", "HB-12"]),
        ("W3-09-deny", "X3", "Y1", "Z1", "T0", "TEMPLATE_G", "REJECTED", "PLATFORM_DIFF_ACCEPTED", "SPEC_APPROVED", ["P-10.S1"], ["HB-02", "HB-12"]),
        ("W3-10-allow", "X1", "Y1", "Z1", "T0", "TEMPLATE_A", "SUPPORTED", "NONE", "SPEC_APPROVED", [], ["HB-09", "HB-12"]),
        ("W3-10-deny", "X3", "Y1", "Z3", "T0", "TEMPLATE_F", "REJECTED", "SECURITY_SOVEREIGNTY", "DESIGN_FALSIFIED", ["P-08", "P-10.S1"], ["HB-02", "HB-12"]),
    ]
    req_full_g7 = copy.deepcopy(req_obj)
    req_full_g7["verification"]["g7_cases"].append({
        "case_id": "FLT-SECPAGE-TEST",
        "fault_type": "SECURITY_PAGE_SWITCH",
        "observation_proof": "Verify immediate hide and detach on secure page entry.",
        "assertion_ids": ["AST-CLIP-BG-DENY"],
    })
    req_full_g7_sha = canonical_sha256(req_full_g7)
    wms_errs = []
    for wid, wx, wy, wz, wt, wtpl, wdisp, wref, wcert, wpats, whbs in wms15_specs:
        wp = copy.deepcopy(proof_obj)
        wp["req_sha256"] = req_full_g7_sha
        wp["gates"]["G7_FaultInject"]["fault_cases"].append({
            "case_id": "FLT-SECPAGE-TEST",
            "fault_type": "SECURITY_PAGE_SWITCH",
            "bound_apis": ["API-CLIP-GET"],
            "fault_observed": False,
            "verdict": "UNKNOWN",
        })
        wp["bridge_language"]["coords_4d"] = {"X": wx, "Y": wy, "Z": wz, "T": wt, "template": wtpl}
        wp["bridge_language"]["disposition"] = wdisp
        wp["bridge_language"]["refusal_kind"] = wref
        wp["bridge_language"]["arch_patterns"] = wpats
        wp["bridge_language"]["eng_idioms"] = whbs
        wp["certification_status"] = wcert
        sync_proof_digests(wp)
        e = lint_proof_data(wp, proof_schema, req_full_g7)
        if e:
            wms_errs.append(f"{wid}: {e[0]}")
    check("POS-08 WMS-15 all 15/15 items (20 slices incl. W3-06-deny) FULL_FIT under v3.0.0", True, wms_errs)

    # POS-09 / POS-10: Real negative refusal example W3-05 (DESIGN_FALSIFIED + runtime FALSIFIED_UNSUPPORTED)
    check("POS-09 valid examples/w305-displayhash.req.yaml", True, lint_req_data(w305_req_obj, req_schema))
    check("POS-10a valid examples/w305-displayhash.proof.json (DESIGN_FALSIFIED)", True, lint_proof_data(w305_proof_obj, proof_schema, w305_req_obj))

    w305_verified = copy.deepcopy(w305_proof_obj)
    w305_verified["scope"]["artifact_sha256"] = "5555555555555555555555555555555555555555555555555555555555555555"
    sync_proof_digests(w305_verified)
    for g in ("G4A_BuildHost", "G4B_DeployRollback", "G4_Aggregate", "G5_DualOracle"):
        w305_verified["gates"][g]["verdict"] = "PASS"
        w305_verified["gates"][g]["exit_code"] = 0
        w305_verified["gates"][g]["reason_code"] = "PASS"
    w305_verified["gates"]["G5_DualOracle"]["oh_targets_tested"] = ["DAYU600-OH7.0.0.39-arm64"]
    w305_verified["gates"]["G5_DualOracle"]["executed_assertion_ids"] = list(w305_verified["gates"]["G5_DualOracle"]["required_assertion_ids"])
    w305_verified["evidence_level"] = "independent_oracle"
    w305_verified["verification_state"] = "VERIFIED"
    w305_verified["certification_status"] = "FALSIFIED_UNSUPPORTED"
    w305_verified["signatures"].append({
        "role": "TRUSTED_CONTROLLER",
        "signer_id": "controller-key-v3",
        "signed_at": "2026-12-03T13:15:00Z",
        "signature_ref": "sig:ed25519:cccccccccccccccc",
    })
    check("POS-10b verified W3-05 FALSIFIED_UNSUPPORTED with G5 negative probe", True, lint_proof_data(w305_verified, proof_schema, w305_req_obj))

    # POS-11: 69-difference ledger validation
    check("POS-11 valid examples/differences-69.json ledger", True, validate_differences_ledger(diff69_obj, root))

    # ---------------- Core Negative Tests (NEG-01..NEG-22) ----------------
    m1 = copy.deepcopy(req_obj)
    m1["rogue_field"] = "forbidden"
    check("NEG-01 REQ unknown additionalProperty", False, lint_req_data(m1, req_schema))

    m2 = copy.deepcopy(req_obj)
    m2["approvers"] = [m2["owner"], "security-reviewer-b"]
    check("NEG-02 REQ owner in approvers", False, lint_req_data(m2, req_schema))

    m3 = copy.deepcopy(req_obj)
    m3["nfr"]["observability"]["bridge_log_only_allowed"] = True
    check("NEG-03 REQ bridge_log_only_allowed=true", False, lint_req_data(m3, req_schema))

    m4 = copy.deepcopy(req_obj)
    m4["apis"][0]["aosp_anchor"]["line_start"] = 100
    m4["apis"][0]["aosp_anchor"]["line_end"] = 50
    check("NEG-04 REQ anchor line_start > line_end", False, lint_req_data(m4, req_schema))

    m5 = copy.deepcopy(req_obj)
    m5["verification"]["g7_cases"][0]["assertion_ids"] = ["AST-DOES-NOT-EXIST"]
    check("NEG-05 REQ dangling G7 assertion_id", False, lint_req_data(m5, req_schema))

    m6 = copy.deepcopy(proof_obj)
    m6["gates"]["G3_F_Garf"]["verdict"] = "PASS_WITH_OBLIGATION"
    check("NEG-06 Proof PASS_WITH_OBLIGATION rejected", False, lint_proof_data(m6, proof_schema, req_obj))

    m7 = copy.deepcopy(proof_obj)
    m7["gates"]["G4A_BuildHost"].update({"verdict": "PASS", "exit_code": 0, "reason_code": "PASS"})
    m7["gates"]["G4_Aggregate"].update({"verdict": "PASS", "exit_code": 0, "reason_code": "PASS"})
    check("NEG-07 Proof G4=PASS without G4B=PASS", False, lint_proof_data(m7, proof_schema, req_obj))

    m8 = copy.deepcopy(cert_proof)
    m8["gates"]["G6_ZeroRegress3x3"]["baseline_revisit_A_prime"] = "UNKNOWN"
    check("NEG-08 Proof G6 PASS without A' revisit", False, lint_proof_data(m8, proof_schema, req_obj))

    m9 = copy.deepcopy(cert_proof)
    m9["gates"]["G7_FaultInject"]["fault_cases"][0]["fault_observed"] = False
    check("NEG-09 Proof G7 PASS with fault_observed=false", False, lint_proof_data(m9, proof_schema, req_obj))

    m10 = copy.deepcopy(proof_obj)
    m10["evidence_level"] = "independent_oracle"
    check("NEG-10 Proof inflated evidence_level", False, lint_proof_data(m10, proof_schema, req_obj))

    yaml_err_anchor = []
    try:
        parse_strict_yaml("a: &anc 1\nb: *anc\n")
    except YamlParseError as exc:
        yaml_err_anchor.append(str(exc))
    check("NEG-11 Strict YAML rejects anchor/alias", False, yaml_err_anchor)

    yaml_err_dup = []
    try:
        parse_strict_yaml("a: 1\na: 2\n")
    except YamlParseError as exc:
        yaml_err_dup.append(str(exc))
    check("NEG-12 Strict YAML rejects duplicate keys", False, yaml_err_dup)

    m13 = copy.deepcopy(proof_obj)
    m13["bridge_language"]["host_patch_tier"] = "NARROW_GATE_EDIT"
    m13["bridge_language"]["coords_4d"] = {"X": "X2", "Y": "Y4", "Z": "Z2", "T": "T2", "template": "TEMPLATE_E"}
    sync_proof_digests(m13)
    check("NEG-13 Coords Y4 forbidden in TRACK_B", False, lint_proof_data(m13, proof_schema, req_obj))

    m14 = copy.deepcopy(proof_obj)
    m14["bridge_language"]["coords_4d"] = {"X": "X2", "Y": "Y1", "Z": "Z3", "T": "T0", "template": "TEMPLATE_F"}
    sync_proof_digests(m14)
    check("NEG-14 Coords Z3 requires X3 refusal", False, lint_proof_data(m14, proof_schema, req_obj))

    m15 = copy.deepcopy(proof_obj)
    for fc in m15["gates"]["G7_FaultInject"]["fault_cases"]:
        fc["fault_type"] = "UNEXPECTED_UID"
    check("NEG-15 Coords T1 without G7 death-reclamation case", False, lint_proof_data(m15, proof_schema))

    m16 = copy.deepcopy(proof_obj)
    m16["bridge_language"]["coords_4d"] = {"X": "X2", "Y": "Y3", "Z": "Z2", "T": "T1", "template": "TEMPLATE_A"}
    sync_proof_digests(m16)
    check("NEG-16 Coords template tuple mismatch", False, lint_proof_data(m16, proof_schema, req_obj))

    m17 = copy.deepcopy(proof_obj)
    m17["gates"]["G7_FaultInject"]["fault_cases"][0]["fault_type"] = "TIMEOUT_TTL"
    m17["bridge_language"]["coords_4d"] = {"X": "X2", "Y": "Y2", "Z": "Z2", "T": "T2", "template": "TEMPLATE_D"}
    m17["bridge_language"]["arch_patterns"] = ["P-07.S1", "P-13"]
    m17["bridge_language"]["eng_idioms"] = ["HB-03", "HB-07", "HB-12"]
    sync_proof_digests(m17)
    check("NEG-17 Rule 5 rejects Z2/Y2/HB-07 missing UNEXPECTED_UID (W3-03 CASE-3C)", False, lint_proof_data(m17, proof_schema))

    m18 = copy.deepcopy(proof_obj)
    m18["bridge_language"]["coords_4d"] = {
        "X": "X2", "Y": "Y1", "Z": "Z1", "T": "T0",
        "template": "NON_TEMPLATE_LEGAL",
        "non_template_justification": "Attempting illegal stateful single-shot combination."
    }
    sync_proof_digests(m18)
    check("NEG-18 X2+T0 state-time contradiction rejected", False, lint_proof_data(m18, proof_schema, req_obj))

    m19 = copy.deepcopy(p_tpl_g)
    m19["bridge_language"]["refusal_kind"] = "SECURITY_SOVEREIGNTY"
    m19["certification_status"] = "DESIGN_FALSIFIED"
    sync_proof_digests(m19)
    check("NEG-19 TEMPLATE_G rejects SECURITY_SOVEREIGNTY", False, lint_proof_data(m19, proof_schema, req_obj))

    m20 = copy.deepcopy(proof_obj)
    m20["certification_status"] = "FALSIFIED_UNSUPPORTED"
    check("NEG-20 FALSIFIED_UNSUPPORTED requires X=X3", False, lint_proof_data(m20, proof_schema, req_obj))

    m21 = copy.deepcopy(proof_obj)
    m21["scope"]["artifact_sha256"] = "3333333333333333333333333333333333333333333333333333333333333333"
    sync_proof_digests(m21)
    m21["gates"]["G4A_BuildHost"].update({"verdict": "PASS", "exit_code": 0, "reason_code": "PASS"})
    m21["evidence_level"] = "build"
    m21["verification_state"] = "PARTIALLY_VERIFIED"
    m21["certification_status"] = "HOST_VERIFIED"
    check("NEG-21 evidence_level=build cannot claim HOST_VERIFIED", False, lint_proof_data(m21, proof_schema, req_obj))

    m22 = copy.deepcopy(p_tpl_c_t2)
    m22["bridge_language"]["eng_idioms"] = ["HB-10", "HB-12"]
    sync_proof_digests(m22)
    check("NEG-22 Serves closure rejects HB-10 paired with P-03", False, lint_proof_data(m22, proof_schema, req_t2))

    # ---------------- IEEE Round 2 Adversarial Counterexamples (A01..A12) ----------------
    # A01: Rule 5 / T2 bypass with --req omitted
    a01 = copy.deepcopy(proof_obj)
    a01["bridge_language"]["coords_4d"] = {"X": "X2", "Y": "Y2", "Z": "Z2", "T": "T2", "template": "TEMPLATE_D"}
    a01["bridge_language"]["arch_patterns"] = ["P-07.S1", "P-13"]
    a01["bridge_language"]["eng_idioms"] = ["HB-03", "HB-07", "HB-12"]
    a01["gates"]["G7_FaultInject"]["fault_cases"] = [
        {"case_id": "FLT-ONLY-KILL", "fault_type": "PROCESS_KILL", "bound_apis": ["API-CLIP-GET"], "fault_observed": False, "verdict": "UNKNOWN"}
    ]
    sync_proof_digests(a01)
    check("ADV-A01 Rule 5 & T2 enforced even without --req", False, lint_proof_data(a01, proof_schema, req=None))

    # A02: FALSIFIED_UNSUPPORTED with all runtime gates UNKNOWN & E1/UNVERIFIED
    a02 = copy.deepcopy(w305_proof_obj)
    a02["certification_status"] = "FALSIFIED_UNSUPPORTED"
    check("ADV-A02 FALSIFIED_UNSUPPORTED rejected at E1/UNVERIFIED without G5 PASS", False, lint_proof_data(a02, proof_schema, w305_req_obj))

    # A03: FALSIFIED_UNSUPPORTED + SUPPORTED + PLATFORM_DIFF_ACCEPTED
    a03 = copy.deepcopy(proof_obj)
    a03["bridge_language"]["coords_4d"] = {"X": "X3", "Y": "Y1", "Z": "Z1", "T": "T0", "template": "TEMPLATE_G"}
    a03["bridge_language"]["disposition"] = "SUPPORTED"
    a03["bridge_language"]["refusal_kind"] = "PLATFORM_DIFF_ACCEPTED"
    a03["bridge_language"]["arch_patterns"] = ["P-10.S1"]
    a03["bridge_language"]["eng_idioms"] = ["HB-02", "HB-12"]
    a03["certification_status"] = "FALSIFIED_UNSUPPORTED"
    sync_proof_digests(a03)
    check("ADV-A03 FALSIFIED_UNSUPPORTED + SUPPORTED + PLATFORM_DIFF_ACCEPTED rejected", False, lint_proof_data(a03, proof_schema, req_obj))

    # A04: BUILD_VERIFIED with E1/UNVERIFIED & null artifact
    a04 = copy.deepcopy(proof_obj)
    a04["certification_status"] = "BUILD_VERIFIED"
    check("ADV-A04 BUILD_VERIFIED rejected with source_only/UNVERIFIED and null artifact", False, lint_proof_data(a04, proof_schema, req_obj))

    # A05: DEVICE_PARTIAL without G4A / HOST_VERIFIED
    a05 = copy.deepcopy(proof_obj)
    a05["scope"]["artifact_sha256"] = "3333333333333333333333333333333333333333333333333333333333333333"
    sync_proof_digests(a05)
    a05["gates"]["G4B_DeployRollback"].update({"verdict": "PASS", "exit_code": 0, "reason_code": "PASS"})
    a05["evidence_level"] = "device"
    a05["verification_state"] = "PARTIALLY_VERIFIED"
    a05["certification_status"] = "DEVICE_PARTIAL"
    check("ADV-A05 DEVICE_PARTIAL rejected without G4A=PASS", False, lint_proof_data(a05, proof_schema, req_obj))

    # A06: G4A=PASS, G4B=PASS while G4_Aggregate=UNKNOWN
    a06 = copy.deepcopy(proof_obj)
    a06["gates"]["G4A_BuildHost"].update({"verdict": "PASS", "exit_code": 0, "reason_code": "PASS"})
    a06["gates"]["G4B_DeployRollback"].update({"verdict": "PASS", "exit_code": 0, "reason_code": "PASS"})
    check("ADV-A06 Bidirectional G4 rejects G4A=PASS,G4B=PASS with G4_Aggregate=UNKNOWN", False, lint_proof_data(a06, proof_schema, req_obj))

    # A07: P-03/P-03.S1 coded as T1 to evade security-page G7 test
    a07 = copy.deepcopy(proof_obj)
    a07["bridge_language"]["coords_4d"] = {"X": "X2", "Y": "Y1", "Z": "Z1", "T": "T1", "template": "TEMPLATE_C"}
    a07["bridge_language"]["arch_patterns"] = ["P-03", "P-03.S1"]
    a07["bridge_language"]["eng_idioms"] = ["HB-03", "HB-08", "HB-12"]
    sync_proof_digests(a07)
    check("ADV-A07 Pattern-driven T2 rejects P-03/P-03.S1 downgraded to T1", False, lint_proof_data(a07, proof_schema, req_obj))

    # A08: P-03 + P-04 with only HB-06 serving P-04 (P-03 uncovered)
    a08 = copy.deepcopy(p_tpl_c_t2)
    a08["bridge_language"]["arch_patterns"] = ["P-03", "P-04"]
    a08["bridge_language"]["eng_idioms"] = ["HB-06", "HB-12"]
    sync_proof_digests(a08)
    check("ADV-A08 Bidirectional P<->HB coverage rejects uncovered P-03", False, lint_proof_data(a08, proof_schema, req_t2))

    # A09: Deleting V-OH-KIT while keeping context_digest / realization_digest unchanged
    a09 = copy.deepcopy(proof_obj)
    a09["bridge_language"]["deployment_vehicles"] = ["V-APP-BRIDGE"]
    check("ADV-A09 Tampering deployment_vehicles caught by realization_digest/context_digest", False, lint_proof_data(a09, proof_schema, req_obj))

    # A10: Deprecated alias P-06.S1 rejected with DEPRECATED_PATTERN_ALIAS
    a10 = copy.deepcopy(proof_obj)
    a10["bridge_language"]["coords_4d"] = {"X": "X2", "Y": "Y2", "Z": "Z2", "T": "T2", "template": "TEMPLATE_D"}
    a10["bridge_language"]["arch_patterns"] = ["P-06.S1"]
    a10["bridge_language"]["eng_idioms"] = ["HB-07", "HB-12"]
    sync_proof_digests(a10)
    a10_errs = lint_proof_data(a10, proof_schema)
    check("ADV-A10 Deprecated alias P-06.S1 explicitly rejected", False, a10_errs if any("DEPRECATED_PATTERN_ALIAS" in e for e in a10_errs) else [])

    # A11: Non-existent catalog member P-01.S1 with only HB-12
    a11 = copy.deepcopy(proof_obj)
    a11["bridge_language"]["arch_patterns"] = ["P-01.S1"]
    a11["bridge_language"]["eng_idioms"] = ["HB-12"]
    sync_proof_digests(a11)
    check("ADV-A11 Non-existent P-01.S1 with only HB-12 rejected", False, lint_proof_data(a11, proof_schema))

    # A12: HIL_GREEN with E1/UNVERIFIED & artifact=null
    a12 = copy.deepcopy(cert_proof)
    a12["scope"]["artifact_sha256"] = None
    sync_proof_digests(a12)
    a12["evidence_level"] = "source_only"
    a12["verification_state"] = "UNVERIFIED"
    a12["certification_status"] = "HIL_GREEN"
    check("ADV-A12 HIL_GREEN rejected with source_only/UNVERIFIED and null artifact", False, lint_proof_data(a12, proof_schema, req_obj))

    # A13: hardware_sensitive=true with no inheritance disclaimer
    a13 = copy.deepcopy(proof_obj)
    a13["scope"]["hardware_sensitive"] = True
    a13["non_claims"] = ["Does not claim hardware-attested support on this platform build."]
    sync_proof_digests(a13)
    a13_errs = lint_proof_data(a13, proof_schema, req_obj)
    check("ADV-A13 hardware_sensitive without SoC-inheritance non-claim rejected", False,
          a13_errs if any("HW_SENSITIVE_INHERITANCE_UNDECLARED" in e for e in a13_errs) else [])

    # A13b: an AFFIRMATIVE inheritance sentence must not satisfy the gate.
    a13b = copy.deepcopy(proof_obj)
    a13b["scope"]["hardware_sensitive"] = True
    a13b["non_claims"] = ["We inherit SoC evidence from the DAYU600 reference run."]
    sync_proof_digests(a13b)
    a13b_errs = lint_proof_data(a13b, proof_schema, req_obj)
    check("ADV-A13b affirmative 'we inherit SoC evidence' rejected", False,
          a13b_errs if any("HW_SENSITIVE_INHERITANCE_UNDECLARED" in e for e in a13b_errs) else [])

    # A13c: a Chinese negative non-claim must be accepted.
    a13c = copy.deepcopy(proof_obj)
    a13c["scope"]["hardware_sensitive"] = True
    a13c["non_claims"] = ["本证据不可跨 SoC 继承，仅对 DAYU600 有效。"]
    sync_proof_digests(a13c)
    a13c_errs = lint_proof_data(a13c, proof_schema, req_obj)
    check("ADV-A13c Chinese negative non-claim accepted", True,
          a13c_errs if any("HW_SENSITIVE_INHERITANCE_UNDECLARED" in e for e in a13c_errs) else [])

    # A13d: a Chinese AFFIRMATIVE sentence must be rejected.
    a13d = copy.deepcopy(proof_obj)
    a13d["scope"]["hardware_sensitive"] = True
    a13d["non_claims"] = ["本证据可跨 SoC 继承至其他芯片。"]
    sync_proof_digests(a13d)
    a13d_errs = lint_proof_data(a13d, proof_schema, req_obj)
    check("ADV-A13d Chinese affirmative inheritance rejected", False,
          a13d_errs if any("HW_SENSITIVE_INHERITANCE_UNDECLARED" in e for e in a13d_errs) else [])

    # A14: HB-06 declared while the card text describes an unversioned load
    a14 = copy.deepcopy(proof_obj)
    a14["bridge_language"]["eng_idioms"] = ["HB-06", "HB-12"]
    a14["non_claims"] = ["Does not claim ABI stability; the loader uses an unversioned bare soname."]
    sync_proof_digests(a14)
    a14_errs = lint_proof_data(a14, proof_schema, req_obj)
    check("ADV-A14 HB-06 with unversioned-load text rejected", False,
          a14_errs if any("HB06_LOAD_ANTIPATTERN" in e for e in a14_errs) else [])

    # A14b: an allow-listed absolute dlopen literal must NOT be false-killed.
    a14b = copy.deepcopy(proof_obj)
    a14b["bridge_language"]["eng_idioms"] = ["HB-06", "HB-12"]
    a14b["non_claims"] = [
        "Loads only via dlopen(\"/system/lib64/libohpasteboard.z.so\") behind the HB-06.S1 path guard."
    ]
    sync_proof_digests(a14b)
    a14b_errs = lint_proof_data(a14b, proof_schema, req_obj)
    check("ADV-A14b allow-listed dlopen literal is NOT rejected", True,
          a14b_errs if any("HB06_LOAD_ANTIPATTERN" in e for e in a14b_errs) else [])

    # A14c: a non-allow-listed dlopen literal must be rejected.
    a14c = copy.deepcopy(proof_obj)
    a14c["bridge_language"]["eng_idioms"] = ["HB-06", "HB-12"]
    a14c["non_claims"] = ["Loads via dlopen(\"/data/local/tmp/libevil.so\") with the HB-06.S1 guard."]
    sync_proof_digests(a14c)
    a14c_errs = lint_proof_data(a14c, proof_schema, req_obj)
    check("ADV-A14c non-allow-listed dlopen literal rejected", False,
          a14c_errs if any("HB06_LOAD_ANTIPATTERN" in e for e in a14c_errs) else [])

    # A14d: HB-06 declared with no HB-06.S1 guard evidence at all.
    a14d = copy.deepcopy(proof_obj)
    a14d["bridge_language"]["eng_idioms"] = ["HB-06", "HB-12"]
    # Isolate the "discusses the loader but never the guard" case: the only
    # text is a dlopen mention with no allow-list / prefix / guard wording.
    a14d["non_claims"] = [
        "Does not claim ABI stability across releases; the adapter uses dlopen to reach the host."
    ]
    # The base card's gate summaries also mention the guard; neutralise them.
    for _gk in a14d.get("gates", {}):
        a14d["gates"][_gk]["summary"] = "Pending execution."
    # And the base card's arch_patterns / other prose may carry it too.
    a14d["bridge_language"]["eng_idioms"] = ["HB-06", "HB-12"]
    # The base card's own non_claims mention the guard; keep only the dlopen line.
    a14d["non_claims"] = [
        "Does not claim ABI stability across releases; the adapter uses dlopen to reach the host."
    ]
    # Strip any gate summary that would otherwise mention the guard.
    for _gk in a14d.get("gates", {}):
        a14d["gates"][_gk]["summary"] = "Pending execution."
    sync_proof_digests(a14d)
    a14d_errs = lint_proof_data(a14d, proof_schema, req_obj)
    check("ADV-A14d HB-06 without HB-06.S1 guard evidence rejected", False,
          a14d_errs if any("HB06_S1_GUARD_MISSING" in e for e in a14d_errs) else [])

    # A15: constitutional refusal face (TEMPLATE_F/X3) also declaring a host-write template
    a15 = copy.deepcopy(proof_obj)
    a15["bridge_language"]["coords_4d"] = {"X": "X3", "Y": "Y1", "Z": "Z3", "T": "T0", "template": "TEMPLATE_F"}
    a15["bridge_language"]["disposition"] = "REJECTED"
    a15["bridge_language"]["refusal_kind"] = "SECURITY_SOVEREIGNTY"
    a15["bridge_language"]["host_patch_tier"] = "NARROW_GATE_EDIT"
    a15["certification_status"] = "DESIGN_FALSIFIED"
    a15["evidence_level"] = "source_only"
    a15["verification_state"] = "UNVERIFIED"
    a15["scope"]["artifact_sha256"] = None
    sync_proof_digests(a15)
    a15_errs = lint_proof_data(a15, proof_schema, req_obj)
    check("ADV-A15 TEMPLATE_F refusal face declaring host-write template rejected", False,
          a15_errs if any("CONSTITUTIONAL_WRITE_CONFLICT" in e for e in a15_errs) else [])

    # A15b: refusal face shipping through a host-write deployment vehicle.
    a15b = copy.deepcopy(a15)
    a15b["bridge_language"]["host_patch_tier"] = "ZERO_PATCH"
    a15b["bridge_language"]["deployment_vehicles"] = ["V-BRIDGE-DAEMON"]
    sync_proof_digests(a15b)
    a15b_errs = lint_proof_data(a15b, proof_schema, req_obj)
    check("ADV-A15b TEMPLATE_F refusal face with V-BRIDGE-DAEMON rejected", False,
          a15b_errs if any("CONSTITUTIONAL_WRITE_CONFLICT" in e for e in a15b_errs) else [])

    # A15c: refusal face shipping through V-ZYGOTE-BOOT.
    a15c = copy.deepcopy(a15)
    a15c["bridge_language"]["host_patch_tier"] = "ZERO_PATCH"
    a15c["bridge_language"]["deployment_vehicles"] = ["V-ZYGOTE-BOOT"]
    sync_proof_digests(a15c)
    a15c_errs = lint_proof_data(a15c, proof_schema, req_obj)
    check("ADV-A15c TEMPLATE_F refusal face with V-ZYGOTE-BOOT rejected", False,
          a15c_errs if any("CONSTITUTIONAL_WRITE_CONFLICT" in e for e in a15c_errs) else [])

    # A15d: refusal face on a non-host-write vehicle must still pass.
    a15d = copy.deepcopy(a15)
    a15d["bridge_language"]["host_patch_tier"] = "ZERO_PATCH"
    a15d["bridge_language"]["deployment_vehicles"] = ["V-APP-BRIDGE"]
    sync_proof_digests(a15d)
    a15d_errs = lint_proof_data(a15d, proof_schema, req_obj)
    check("ADV-A15d TEMPLATE_F refusal face on V-APP-BRIDGE is NOT rejected", True,
          a15d_errs if any("CONSTITUTIONAL_WRITE_CONFLICT" in e for e in a15d_errs) else [])

    # A16: source_only evidence carrying a PASS on a hardware gate
    a16 = copy.deepcopy(proof_obj)
    a16["evidence_level"] = "source_only"
    a16["verification_state"] = "UNVERIFIED"
    a16["certification_status"] = "DRAFT"
    a16["scope"]["artifact_sha256"] = None
    a16["gates"]["G5_DualOracle"]["verdict"] = "PASS"
    a16["gates"]["G5_DualOracle"]["exit_code"] = 0
    a16["gates"]["G5_DualOracle"]["executed_assertion_ids"] = list(
        a16["gates"]["G5_DualOracle"]["required_assertion_ids"]
    )
    a16["gates"]["G5_DualOracle"]["oh_targets_tested"] = ["DAYU600-OH7.0.0.39-arm64"]
    sync_proof_digests(a16)
    a16_errs = lint_proof_data(a16, proof_schema, req_obj)
    check("ADV-A16 source_only evidence with forged hardware-gate PASS rejected", False,
          a16_errs if any("SOURCE_ONLY_GATE_FORGERY" in e for e in a16_errs) else [])

    print(f"\nSELFTEST SUMMARY: {passed} passed, {failed} failed (total {passed + failed})")
    return 0 if failed == 0 else 1


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="NanHai BridgeLanguage static contract & proof validator (v3.0.0)")
    parser.add_argument("--selftest", action="store_true", help="Run built-in positive, negative, and A01..A12 adversarial tests")
    sub = parser.add_subparsers(dest="cmd")

    p_req = sub.add_parser("req", help="Validate a REQ-<ID>.yaml card")
    p_req.add_argument("file", help="Path to REQ YAML/JSON file")
    p_req.add_argument("--print-digest", action="store_true", help="Print canonical SHA-256 digest on PASS")

    p_proof = sub.add_parser("proof", help="Validate a proof-card JSON file")
    p_proof.add_argument("file", help="Path to proof card JSON file")
    p_proof.add_argument("--req", help="Optional path to paired REQ YAML/JSON file for cross-verification")

    p_diff = sub.add_parser("differences", help="Validate the 69-difference ledger JSON file")
    p_diff.add_argument("file", help="Path to differences-69.json ledger")

    args = parser.parse_args(argv)

    if args.selftest:
        return run_selftest()

    if args.cmd == "req":
        req_schema = load_schema("req-card.schema.json")
        try:
            req_obj = parse_strict_yaml(Path(args.file).read_text(encoding="utf-8"))
        except Exception as exc:
            print(f"ERROR [31 SCHEMA_VIOLATION]: failed to parse {args.file}: {exc}", file=sys.stderr)
            return 31
        errs = lint_req_data(req_obj, req_schema)
        if errs:
            for e in errs:
                print(f"ERROR [31 SCHEMA_VIOLATION]: {e}", file=sys.stderr)
            return 31
        digest = canonical_sha256(req_obj)
        if args.print_digest:
            print(digest)
        else:
            print(f"PASS req_id={req_obj['req_id']} diff_id={req_obj['diff_id']} rev={req_obj['revision']} sha256={digest}")
        return 0

    if args.cmd == "proof":
        proof_schema = load_schema("proof-card.schema.json")
        try:
            proof_obj = parse_strict_json(Path(args.file).read_text(encoding="utf-8"))
        except Exception as exc:
            print(f"ERROR [31 SCHEMA_VIOLATION]: failed to parse {args.file}: {exc}", file=sys.stderr)
            return 31
        req_obj = None
        if args.req:
            req_schema = load_schema("req-card.schema.json")
            req_obj = parse_strict_yaml(Path(args.req).read_text(encoding="utf-8"))
            req_errs = lint_req_data(req_obj, req_schema)
            if req_errs:
                for e in req_errs:
                    print(f"ERROR [31 SCHEMA_VIOLATION] (REQ): {e}", file=sys.stderr)
                return 31
        errs = lint_proof_data(proof_obj, proof_schema, req_obj)
        if errs:
            for e in errs:
                print(f"ERROR [31 SCHEMA_VIOLATION]: {e}", file=sys.stderr)
            return 31
        print(
            f"PASS req_id={proof_obj['req_id']} status={proof_obj['certification_status']} "
            f"evidence={proof_obj['evidence_level']}"
        )
        return 0

    if args.cmd == "differences":
        try:
            diff_obj = parse_strict_json(Path(args.file).read_text(encoding="utf-8"))
        except Exception as exc:
            print(f"ERROR [31 SCHEMA_VIOLATION]: failed to parse {args.file}: {exc}", file=sys.stderr)
            return 31
        errs = validate_differences_ledger(diff_obj, _repo_root())
        if errs:
            for e in errs:
                print(f"ERROR [31 SCHEMA_VIOLATION]: {e}", file=sys.stderr)
            return 31
        print(f"PASS differences_ledger count={len(diff_obj['items'])} schema={diff_obj['schema']}")
        return 0

    parser.print_help()
    return 30


if __name__ == "__main__":
    sys.exit(main())
