#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BridgeLanguage v5.0.0 architecture-first C++17 skeleton code generator.

Consumes a REQ card (*.req.yaml) plus its paired proof card (*.proof.json) that
have ALREADY passed ``bridge_lint.py``, and emits a complete, compilable
architecture-first C++17 skeleton for the declared (X, Y, Z, T) coordinate and
TEMPLATE_A..G face.

Design contract
---------------
* Pure Python 3.9 standard library.  No third-party imports.
* ``-fno-exceptions`` is a hard invariant: generated code never throws, never
  uses try/catch, and reports failure through explicit status enums.
* The generated skeleton is a *contract scaffold*, not an implementation.  Every
  host-side effect is funnelled through a single, auditable port so that the
  HB-06 versioned C-ABI boundary and the L-1 dlopen path guard are the only
  places where the process can reach outside itself.
* The generated host test is an HB-12 *external contract oracle*: it asserts on
  observable behaviour only, never on adapter internals.

Template faces
--------------
TEMPLATE_A  (X1,Y1|Y3,Z1,T0)  pure local lookup table, no host call
TEMPLATE_B  (X1|X2,Y3,Z1|Z2,T1) stateful bridge + lease + HB-06 versioned port
TEMPLATE_C  (X2,Y1,Z1,T1|T2)  stateful projection with security-page detach
TEMPLATE_D  (X2,Y2,Z2,T1|T2)  cross-call state machine with rollback
TEMPLATE_E  (X2,Y3|Y4,Z2,T2)  host-enhancement lease with preemption
TEMPLATE_F  (X3,Y1|Y3,Z3,T0)  constitutional refusal face, ZERO host write
TEMPLATE_G  (X3,Y1|Y3,Z1|Z2,T0) platform-diff acceptance, no host write

Usage
-----
    python3 tools/bridge_codegen.py --req R.req.yaml --proof P.proof.json --out DIR
    python3 tools/bridge_codegen.py --selftest
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# Minimal strict YAML reader (mirrors bridge_lint.py's subset; kept local so
# this tool has zero import coupling to the linter and can run standalone).
# ---------------------------------------------------------------------------


class YamlParseError(ValueError):
    pass


def _strip_comment(line: str) -> str:
    out = []
    in_s = None
    for ch in line:
        if in_s:
            out.append(ch)
            if ch == in_s:
                in_s = None
            continue
        if ch in ("'", '"'):
            in_s = ch
            out.append(ch)
            continue
        if ch == "#":
            break
        out.append(ch)
    return "".join(out).rstrip()


def _parse_scalar(raw: str) -> Any:
    s = raw.strip()
    if s == "" or s == "~" or s.lower() == "null":
        return None
    if s.lower() == "true":
        return True
    if s.lower() == "false":
        return False
    if len(s) >= 2 and s[0] == s[-1] and s[0] in ("'", '"'):
        return s[1:-1]
    if re.fullmatch(r"-?\d+", s):
        return int(s)
    if re.fullmatch(r"-?\d+\.\d+", s):
        return float(s)
    if s.startswith("[") and s.endswith("]"):
        inner = s[1:-1].strip()
        if not inner:
            return []
        return [_parse_scalar(p) for p in inner.split(",")]
    return s


def _split_kv(text: str) -> Tuple[str, str]:
    in_s = None
    for i, ch in enumerate(text):
        if in_s:
            if ch == in_s:
                in_s = None
            continue
        if ch in ("'", '"'):
            in_s = ch
            continue
        if ch == ":":
            return text[:i].strip(), text[i + 1:].strip()
    raise YamlParseError(f"expected 'key: value', got {text!r}")


def parse_yaml(text: str) -> Any:
    lines: List[Tuple[int, str]] = []
    for raw in text.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        stripped = _strip_comment(raw)
        if not stripped.strip():
            continue
        indent = len(stripped) - len(stripped.lstrip(" "))
        lines.append((indent, stripped.strip()))

    pos = 0

    def parse_block(indent: int) -> Any:
        nonlocal pos
        if pos >= len(lines):
            return None
        if lines[pos][1].startswith("- "):
            return parse_list(indent)
        return parse_map(indent)

    def parse_list(indent: int) -> List[Any]:
        nonlocal pos
        out: List[Any] = []
        while pos < len(lines):
            ind, content = lines[pos]
            if ind != indent or not content.startswith("- "):
                break
            item = content[2:].strip()
            pos += 1
            if item == "":
                out.append(parse_block(indent + 2) if pos < len(lines) and lines[pos][0] > indent else None)
            elif ":" in item and not item.startswith(("'", '"')):
                k, v = _split_kv(item)
                d: Dict[str, Any] = {}
                d[k] = _parse_scalar(v) if v else None
                while pos < len(lines) and lines[pos][0] > indent:
                    sub_ind, sub = lines[pos]
                    if sub.startswith("- "):
                        break
                    sk, sv = _split_kv(sub)
                    pos += 1
                    if sv:
                        d[sk] = _parse_scalar(sv)
                    else:
                        d[sk] = parse_block(sub_ind + 2) if pos < len(lines) and lines[pos][0] > sub_ind else None
                out.append(d)
            else:
                out.append(_parse_scalar(item))
        return out

    def parse_map(indent: int) -> Dict[str, Any]:
        nonlocal pos
        out: Dict[str, Any] = {}
        while pos < len(lines):
            ind, content = lines[pos]
            if ind != indent or content.startswith("- "):
                break
            k, v = _split_kv(content)
            pos += 1
            if v:
                out[k] = _parse_scalar(v)
            else:
                if pos < len(lines) and lines[pos][0] > indent:
                    out[k] = parse_block(lines[pos][0])
                else:
                    out[k] = None
        return out

    return parse_block(lines[0][0]) if lines else {}


# ---------------------------------------------------------------------------
# Coordinate / template model
# ---------------------------------------------------------------------------

TEMPLATE_FACES = {
    "TEMPLATE_A": "pure_local_lookup",
    "TEMPLATE_B": "stateful_bridge_lease",
    "TEMPLATE_C": "stateful_projection_with_security_detach",
    "TEMPLATE_D": "cross_call_state_machine",
    "TEMPLATE_E": "host_enhancement_lease",
    "TEMPLATE_F": "constitutional_refusal",
    "TEMPLATE_G": "platform_diff_acceptance",
    # NON_TEMPLATE_LEGAL is a legal coordinate class (spec/02 §IV, 58 cells),
    # not a template.  It carries a mandatory non_template_justification and
    # must still satisfy every mechanical hard rule.  Codegen treats it as a
    # stateless projection: there is no template-specific host contract to
    # synthesise, so the generated surface is the guard + refusal skeleton.
    "NON_TEMPLATE_LEGAL": "conditional_legal_non_template",
}

# Faces that must never emit a host-write path.
NO_HOST_WRITE_FACES = {"TEMPLATE_F", "TEMPLATE_G", "NON_TEMPLATE_LEGAL"}

# Faces that need the HB-06 versioned C-ABI port.
# NON_TEMPLATE_LEGAL is deliberately absent: a non-template cell has no
# sanctioned host ABI to bind, so emitting a dlopen port for it would invent
# a contract the proof never established.
HB06_FACES = {"TEMPLATE_B", "TEMPLATE_C", "TEMPLATE_D", "TEMPLATE_E"}

# Faces that need a lease / state machine.
# X2 is a stateful bridge (spec/02 §IV): TEMPLATE_C carries a live layer
# registry plus a security-page detach hook, so it is stateful, not a
# stateless projection.
STATEFUL_FACES = {"TEMPLATE_B", "TEMPLATE_C", "TEMPLATE_D", "TEMPLATE_E"}


def slugify(text: str) -> str:
    s = re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_").lower()
    return s or "bridge"


def upper_ident(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_").upper()


# ---------------------------------------------------------------------------
# Code generation
# ---------------------------------------------------------------------------

PATH_GUARD_HEADER = r"""// hb06_dlopen_path_guard.h -- L-1 dlopen path prefix allow-list guard.
//
// HB-06 requires that every dynamic load goes through a versioned C-ABI table
// reached from an allow-listed absolute path.  This guard is the single place
// that decides whether a path may be handed to dlopen().
//
// Invariants enforced here:
//   1. The path must be absolute.
//   2. The path must start with one of the allow-listed prefixes.
//   3. The path must not contain a ".." traversal component.
//   4. The path must not contain a NUL byte or a doubled separator.
//
// Test builds may additionally allow ONE private temporary subdirectory, but
// ONLY when the translation unit is compiled with
// -DBRIDGE_HOST_TEST_TMP_PREFIX="<dir>/".  The prefix must end with '/' and
// must NOT be the globally writable "/tmp/" itself: allowing /tmp/ wholesale
// would let any local process plant a library the guard would accept.
#ifndef BRIDGE_HB06_DLOPEN_PATH_GUARD_H_
#define BRIDGE_HB06_DLOPEN_PATH_GUARD_H_

#include <cstddef>
#include <cstring>

namespace bridge {
namespace hb06 {

enum class PathGuardStatus {
  kAllowed = 0,
  kNotAbsolute = 1,
  kPrefixNotAllowed = 2,
  kTraversalDetected = 3,
  kMalformed = 4,
};

inline bool StartsWith(const char* s, const char* prefix) {
  const std::size_t n = std::strlen(prefix);
  return std::strncmp(s, prefix, n) == 0;
}

inline bool HasTraversal(const char* s) {
  // Reject any ".." path component, including leading and trailing forms.
  const char* p = s;
  while (*p != '\0') {
    if (p[0] == '.' && p[1] == '.' &&
        (p[2] == '\0' || p[2] == '/') &&
        (p == s || p[-1] == '/')) {
      return true;
    }
    ++p;
  }
  return false;
}

// Rejects every byte class that spec/03 HB-06.S1 clause 2 forbids:
//   * ASCII control characters (< 0x20) and DEL (0x7F)
//   * backslash (a path separator on some hosts; never valid here)
//   * doubled separator ("//"), a normalisation hazard
//   * trailing separator ("/"), i.e. a directory rather than a library file
// The previous implementation tested "*p == '\0'" inside a loop whose
// condition was already "*p != '\0'", so that branch was unreachable dead
// code and none of the classes above were actually checked.
inline bool HasMalformedByte(const char* s) {
  const std::size_t len = std::strlen(s);
  for (std::size_t i = 0; i < len; ++i) {
    const unsigned char c = static_cast<unsigned char>(s[i]);
    if (c < 0x20u || c == 0x7Fu) {
      return true;  // control character or DEL
    }
    if (c == '\\') {
      return true;  // backslash
    }
  }
  // Doubled separator is a normalisation hazard; reject it outright.
  for (std::size_t i = 0; i + 1 < len; ++i) {
    if (s[i] == '/' && s[i + 1] == '/') {
      return true;
    }
  }
  // A trailing separator names a directory, not a loadable object.
  if (len > 0 && s[len - 1] == '/') {
    return true;
  }
  return false;
}

// Returns kAllowed only when every invariant holds.
inline PathGuardStatus CheckDlopenPath(const char* path) {
  if (path == nullptr || path[0] == '\0') {
    return PathGuardStatus::kMalformed;
  }
  if (path[0] != '/') {
    return PathGuardStatus::kNotAbsolute;
  }
  if (HasMalformedByte(path)) {
    return PathGuardStatus::kMalformed;
  }
  if (HasTraversal(path)) {
    return PathGuardStatus::kTraversalDetected;
  }

  static const char* const kAllowedPrefixes[] = {
      "/system/lib64/",
      "/vendor/lib64/",
      "/odm/lib64/",
  };
  for (const char* prefix : kAllowedPrefixes) {
    if (StartsWith(path, prefix)) {
      return PathGuardStatus::kAllowed;
    }
  }

#if defined(BRIDGE_HOST_TEST_TMP_PREFIX)
  // Host-test-only escape hatch.  Never compiled into a shipping build.
  // The prefix is injected at compile time and must be a PRIVATE subdirectory
  // (trailing '/' required, and never the bare "/tmp/").
  {
    const char* const kTestPrefix = BRIDGE_HOST_TEST_TMP_PREFIX;
    const std::size_t kTestPrefixLen = std::strlen(kTestPrefix);
    const bool prefix_ok = kTestPrefixLen > 5 && kTestPrefix[kTestPrefixLen - 1] == '/' &&
                           std::strcmp(kTestPrefix, "/tmp/") != 0;
    if (prefix_ok && StartsWith(path, kTestPrefix)) {
      return PathGuardStatus::kAllowed;
    }
  }
#endif

  return PathGuardStatus::kPrefixNotAllowed;
}

inline const char* PathGuardStatusName(PathGuardStatus s) {
  switch (s) {
    case PathGuardStatus::kAllowed:
      return "ALLOWED";
    case PathGuardStatus::kNotAbsolute:
      return "NOT_ABSOLUTE";
    case PathGuardStatus::kPrefixNotAllowed:
      return "PREFIX_NOT_ALLOWED";
    case PathGuardStatus::kTraversalDetected:
      return "TRAVERSAL_DETECTED";
    case PathGuardStatus::kMalformed:
      return "MALFORMED";
  }
  return "UNKNOWN";
}

}  // namespace hb06
}  // namespace bridge

#endif  // BRIDGE_HB06_DLOPEN_PATH_GUARD_H_
"""


def gen_header(slug: str, req: Dict[str, Any], proof: Dict[str, Any]) -> str:
    bl = proof["bridge_language"]
    coords = bl["coords_4d"]
    tpl = coords["template"]
    if tpl not in TEMPLATE_FACES:
        raise SystemExit(
            f"bridge_codegen: unknown template {tpl!r}; "
            f"known: {', '.join(sorted(TEMPLATE_FACES))}"
        )
    face = TEMPLATE_FACES[tpl]
    guard = upper_ident(slug)
    req_id = req.get("req_id", "REQ-UNKNOWN")
    diff_id = req.get("diff_id", "D-UNKNOWN")
    kill_switch = bl.get("kill_switch", "")
    apis = req.get("apis") or []
    assertions = req.get("contract_assertions") or []

    lines: List[str] = []
    lines.append(f"// {slug}_bridge.h -- generated by bridge_codegen.py (BridgeLanguage v5.0.0)")
    lines.append("//")
    lines.append(f"// REQ:      {req_id}")
    lines.append(f"// DIFF:     {diff_id}")
    lines.append(f"// COORDS:   X={coords['X']} Y={coords['Y']} Z={coords['Z']} T={coords['T']}")
    lines.append(f"// TEMPLATE: {tpl} ({face})")
    lines.append(f"// DISPOSITION: {bl['disposition']} / refusal_kind={bl['refusal_kind']}")
    lines.append("//")
    lines.append("// This is a CONTRACT SCAFFOLD.  It compiles under -fno-exceptions and")
    lines.append("// declares the exact surface the adapter must implement.  It performs no")
    lines.append("// host effect of its own.")
    lines.append("")
    lines.append(f"#ifndef BRIDGE_{guard}_BRIDGE_H_")
    lines.append(f"#define BRIDGE_{guard}_BRIDGE_H_")
    lines.append("")
    lines.append("#include <cstddef>")
    lines.append("#include <cstdint>")
    lines.append("")
    lines.append("namespace bridge {")
    lines.append(f"namespace {slug} {{")
    lines.append("")
    lines.append("// Explicit status enum.  -fno-exceptions means every failure is a value.")
    lines.append("enum class Status {")
    lines.append("  kOk = 0,")
    lines.append("  kDenied = 1,")
    lines.append("  kUnavailable = 2,")
    lines.append("  kInvalidArgument = 3,")
    lines.append("  kRefused = 4,")
    lines.append("  kLeaseExpired = 5,")
    lines.append("};")
    lines.append("")
    lines.append("inline const char* StatusName(Status s) {")
    lines.append("  switch (s) {")
    lines.append("    case Status::kOk:")
    lines.append('      return "OK";')
    lines.append("    case Status::kDenied:")
    lines.append('      return "DENIED";')
    lines.append("    case Status::kUnavailable:")
    lines.append('      return "UNAVAILABLE";')
    lines.append("    case Status::kInvalidArgument:")
    lines.append('      return "INVALID_ARGUMENT";')
    lines.append("    case Status::kRefused:")
    lines.append('      return "REFUSED";')
    lines.append("    case Status::kLeaseExpired:")
    lines.append('      return "LEASE_EXPIRED";')
    lines.append("  }")
    lines.append('  return "UNKNOWN";')
    lines.append("}")
    lines.append("")

    # Kill switch accessor.
    if kill_switch:
        lines.append("// Kill-switch property name.  The adapter must consult this before")
        lines.append("// performing any host effect.")
        lines.append(f'inline const char* KillSwitchProperty() {{ return "{kill_switch}"; }}')
        lines.append("")

    # Per-API entry points.
    for api in apis:
        api_id = api.get("api_id", "API-UNKNOWN")
        fqn = api.get("fqn", "")
        sig = api.get("method_signature", "")
        lines.append(f"// {api_id}  ({fqn})")
        lines.append(f"//   source signature: {sig}")
        lines.append(f"//   facade_surface:   {api.get('facade_surface', 'unknown')}")
        lines.append(f"//   caller_privilege: {api.get('caller_privilege', 'unknown')}")
        lines.append(f"Status {upper_ident(api_id)}_Invoke(const char* payload, std::size_t payload_len,")
        lines.append("                              char* out_buf, std::size_t out_cap,")
        lines.append("                              std::size_t* out_len);")
        lines.append("")

    # Face-specific surface.
    if tpl in NO_HOST_WRITE_FACES:
        lines.append("// ---- Constitutional refusal face -------------------------------------")
        lines.append("// This face performs ZERO host writes.  Every entry point above must")
        lines.append("// return Status::kRefused and must not touch any host resource.")
        lines.append(f"inline const char* RefusalKind() {{ return \"{bl['refusal_kind']}\"; }}")
        lines.append("")
        lines.append("// Machine-readable refusal record.  Emitted instead of a host effect.")
        lines.append("struct RefusalRecord {")
        lines.append("  const char* refusal_kind;")
        lines.append("  const char* api_id;")
        lines.append("  const char* reason;")
        lines.append("};")
        lines.append("")
        lines.append("Status EmitRefusal(const char* api_id, const char* reason,")
        lines.append("                   RefusalRecord* out_record);")
        lines.append("")

    if tpl == "TEMPLATE_C":
        lines.append("// ---- Security-page detach surface (spec/02 §IV, spec/04 §1.2) --------")
        lines.append("// TEMPLATE_C is the stateless projection face: a child layer is placed")
        lines.append("// under its parent (negative z-order) and MUST be detached when the")
        lines.append("// host enters a security page.  The detach is a PREEMPTION, not a")
        lines.append("// debounced transition -- spec/04 §1.2 requires it to fire directly,")
        lines.append("// without hysteresis, and to return the GPU release fence.")
        lines.append("enum class LayerState { kActive, kDetached };")
        lines.append("")
        lines.append("// Detaches the projected layer and returns the GPU release fence.")
        lines.append("// Returns kInvalidArgument for a null fence out-param, kRefused if the")
        lines.append("// layer is already detached (idempotent, not an error to the caller).")
        lines.append("Status DetachForSecurityPage(LayerState* io_state, int* out_release_fence);")
        lines.append("")

    if tpl in HB06_FACES:
        lines.append("// ---- HB-06 versioned C-ABI port --------------------------------------")
        lines.append("// The host library is reached ONLY through this versioned table, loaded")
        lines.append("// from an allow-listed path via hb06_dlopen_path_guard.h.")
        lines.append("struct HostAbiV1 {")
        lines.append("  std::uint32_t abi_version;  // must equal kHostAbiVersion")
        lines.append("  std::uint32_t struct_size;  // must equal sizeof(HostAbiV1)")
        for api in apis:
            api_id = api.get("api_id", "API-UNKNOWN")
            lines.append(f"  Status (*{slugify(api_id)})(const char* payload, std::size_t payload_len,")
            lines.append("      char* out_buf, std::size_t out_cap, std::size_t* out_len);")
        lines.append("};")
        lines.append("")
        lines.append("constexpr std::uint32_t kHostAbiVersion = 1u;")
        lines.append("")
        lines.append("// Resolve the versioned table from an allow-listed library path.")
        lines.append("//")
        lines.append("// OBSERVABLE FAILURE SEPARATION (spec/03 HB-06.S1 clause 4):")
        lines.append("//   * path syntax / traversal / prefix violation  -> kInvalidArgument")
        lines.append("//     (rejected BEFORE the loader is touched; attacker input)")
        lines.append("//   * library absent / symbol missing / ABI mismatch -> kUnavailable")
        lines.append("//     (a legitimate candidate path that the host could not satisfy)")
        lines.append("// The two MUST NOT be merged, otherwise an attack input and an")
        lines.append("// operational fault become indistinguishable to the caller.")
        lines.append("Status ResolveHostAbi(const char* library_path, HostAbiV1* out_table,")
        lines.append("                      void** out_handle);")
        lines.append("")
        lines.append("// RAII owner for the dlopen() handle.  The table's function pointers")
        lines.append("// live inside that mapping, so the handle must outlive every use of")
        lines.append("// the table and must be dlclose()d exactly once -- including on the")
        lines.append("// Kill-Switch-off path.  Holding it in a move-only owner makes the")
        lines.append("// leak impossible to reintroduce by forgetting a manual dlclose().")
        lines.append("class HostAbiHandle {")
        lines.append(" public:")
        lines.append("  HostAbiHandle() = default;")
        lines.append("  explicit HostAbiHandle(void* h) : handle_(h) {}")
        lines.append("  ~HostAbiHandle() { UnloadHostAbi(); }")
        lines.append("  HostAbiHandle(const HostAbiHandle&) = delete;")
        lines.append("  HostAbiHandle& operator=(const HostAbiHandle&) = delete;")
        lines.append("  HostAbiHandle(HostAbiHandle&& o) noexcept : handle_(o.handle_) {")
        lines.append("    o.handle_ = nullptr;")
        lines.append("  }")
        lines.append("  HostAbiHandle& operator=(HostAbiHandle&& o) noexcept {")
        lines.append("    if (this != &o) {")
        lines.append("      UnloadHostAbi();")
        lines.append("      handle_ = o.handle_;")
        lines.append("      o.handle_ = nullptr;")
        lines.append("    }")
        lines.append("    return *this;")
        lines.append("  }")
        lines.append("  void* get() const { return handle_; }")
        lines.append("  explicit operator bool() const { return handle_ != nullptr; }")
        lines.append("  // Releases the handle now.  Idempotent; safe on a null handle.")
        lines.append("  void UnloadHostAbi();")
        lines.append(" private:")
        lines.append("  void* handle_ = nullptr;")
        lines.append("};")
        lines.append("")

    if tpl in STATEFUL_FACES:
        lines.append("// ---- Lease / state machine -------------------------------------------")
        lines.append("// Cross-call state is held in an explicit lease so that process death")
        lines.append("// and preemption are observable rather than implicit.")
        lines.append("struct Lease {")
        lines.append("  std::uint64_t lease_id;")
        lines.append("  std::uint64_t generation;")
        lines.append("  bool active;")
        lines.append("};")
        lines.append("")
        lines.append("Status AcquireLease(Lease* out_lease);")
        lines.append("Status RenewLease(Lease* lease);")
        lines.append("Status ReleaseLease(Lease* lease);")
        lines.append("// Called on PROCESS_KILL / SERVICE_RESTART observation.")
        lines.append("Status InvalidateLease(Lease* lease);")
        lines.append("")

    lines.append("}  // namespace " + slug)
    lines.append("}  // namespace bridge")
    lines.append("")
    lines.append(f"#endif  // BRIDGE_{guard}_BRIDGE_H_")
    lines.append("")
    return "\n".join(lines)


def gen_impl(slug: str, req: Dict[str, Any], proof: Dict[str, Any]) -> str:
    bl = proof["bridge_language"]
    coords = bl["coords_4d"]
    tpl = coords["template"]
    apis = req.get("apis") or []
    guard = upper_ident(slug)

    lines: List[str] = []
    lines.append(f"// {slug}_bridge.cpp -- generated by bridge_codegen.py (BridgeLanguage v5.0.0)")
    lines.append("//")
    lines.append(f"// TEMPLATE: {tpl} ({TEMPLATE_FACES[tpl]})")
    lines.append("//")
    lines.append("// Skeleton implementation.  Every entry point returns an explicit Status;")
    lines.append("// nothing here throws, allocates unboundedly, or reaches the host directly.")
    lines.append("")
    lines.append(f'#include "{slug}_bridge.h"')
    lines.append("")
    if tpl in HB06_FACES:
        lines.append('#include "hb06_dlopen_path_guard.h"')
        lines.append("")
        lines.append("#include <dlfcn.h>")
    lines.append("")
    lines.append("#include <cstring>")
    lines.append("")
    lines.append("namespace bridge {")
    lines.append(f"namespace {slug} {{")
    lines.append("")
    lines.append("namespace {")
    lines.append("// Bounded copy helper.  Never writes past out_cap.")
    lines.append("// Marked maybe_unused: the skeleton may not call it until the adapter")
    lines.append("// wires the port, and -Werror must stay clean either way.")
    lines.append("[[maybe_unused]] bool CopyOut(const char* src, std::size_t src_len, char* out_buf,")
    lines.append("              std::size_t out_cap, std::size_t* out_len) {")
    lines.append("  if (out_len == nullptr) {")
    lines.append("    return false;")
    lines.append("  }")
    lines.append("  if (src_len > out_cap) {")
    lines.append("    *out_len = src_len;")
    lines.append("    return false;")
    lines.append("  }")
    lines.append("  if (src_len > 0 && out_buf == nullptr) {")
    lines.append("    return false;")
    lines.append("  }")
    lines.append("  if (src_len > 0) {")
    lines.append("    std::memcpy(out_buf, src, src_len);")
    lines.append("  }")
    lines.append("  *out_len = src_len;")
    lines.append("  return true;")
    lines.append("}")
    lines.append("}  // namespace")
    lines.append("")

    if tpl == "TEMPLATE_C":
        lines.append("// ---- Security-page detach surface ------------------------------------")
        lines.append("Status DetachForSecurityPage(LayerState* io_state, int* out_release_fence) {")
        lines.append("  if (io_state == nullptr || out_release_fence == nullptr) {")
        lines.append("    return Status::kInvalidArgument;")
        lines.append("  }")
        lines.append("  if (*io_state == LayerState::kDetached) {")
        lines.append("    // Already detached: no second fence is produced.")
        lines.append("    return Status::kRefused;")
        lines.append("  }")
        lines.append("  // Preemption path: no hysteresis, no debounce (spec/04 §1.2).")
        lines.append("  *io_state = LayerState::kDetached;")
        lines.append("  // The fence is the host's GPU release fence for the detached layer.")
        lines.append("  // A real adapter fills this from the host; the skeleton uses a")
        lines.append("  // monotonic non-zero token so the oracle can prove it was returned.")
        lines.append("  static int next_fence = 1;")
        lines.append("  *out_release_fence = next_fence++;")
        lines.append("  return Status::kOk;")
        lines.append("}")
        lines.append("")

    if tpl in NO_HOST_WRITE_FACES:
        lines.append("// ---- Constitutional refusal face -------------------------------------")
        lines.append("// No host write path exists in this translation unit by construction.")
        lines.append("Status EmitRefusal(const char* api_id, const char* reason,")
        lines.append("                   RefusalRecord* out_record) {")
        lines.append("  if (out_record == nullptr) {")
        lines.append("    return Status::kInvalidArgument;")
        lines.append("  }")
        lines.append("  out_record->refusal_kind = RefusalKind();")
        lines.append("  out_record->api_id = api_id;")
        lines.append("  out_record->reason = reason;")
        lines.append("  return Status::kRefused;")
        lines.append("}")
        lines.append("")

    for api in apis:
        api_id = api.get("api_id", "API-UNKNOWN")
        fn = upper_ident(api_id)
        lines.append(f"Status {fn}_Invoke(const char* payload, std::size_t payload_len,")
        lines.append("                              char* out_buf, std::size_t out_cap,")
        lines.append("                              std::size_t* out_len) {")
        lines.append("  (void)payload;")
        lines.append("  (void)payload_len;")
        if tpl in NO_HOST_WRITE_FACES:
            lines.append("  // Refusal face: never performs the host effect.")
            lines.append("  if (out_len != nullptr) {")
            lines.append("    *out_len = 0;")
            lines.append("  }")
            lines.append("  (void)out_buf;")
            lines.append("  (void)out_cap;")
            lines.append("  return Status::kRefused;")
        else:
            lines.append("  // TODO(adapter): delegate to the resolved HostAbiV1 table entry.")
            lines.append("  // The skeleton returns kUnavailable until the port is wired.")
            lines.append("  if (out_len != nullptr) {")
            lines.append("    *out_len = 0;")
            lines.append("  }")
            lines.append("  (void)out_buf;")
            lines.append("  (void)out_cap;")
            lines.append("  return Status::kUnavailable;")
        lines.append("}")
        lines.append("")

    if tpl in HB06_FACES:
        lines.append("// ---- HB-06 versioned C-ABI port --------------------------------------")
        lines.append("Status ResolveHostAbi(const char* library_path, HostAbiV1* out_table,")
        lines.append("                      void** out_handle) {")
        lines.append("  if (out_table == nullptr || out_handle == nullptr) {")
        lines.append("    return Status::kInvalidArgument;")
        lines.append("  }")
        lines.append("  *out_handle = nullptr;")
        lines.append("  // L-1: the path guard is the ONLY gate before dlopen().")
        lines.append("  // A guard rejection is an INVALID ARGUMENT: the caller supplied a")
        lines.append("  // path that can never be legitimate.  It is not an availability")
        lines.append("  // problem, and must not be reported as one.")
        lines.append("  if (hb06::CheckDlopenPath(library_path) != hb06::PathGuardStatus::kAllowed) {")
        lines.append("    return Status::kInvalidArgument;")
        lines.append("  }")
        lines.append("  void* handle = ::dlopen(library_path, RTLD_NOW | RTLD_LOCAL);")
        lines.append("  if (handle == nullptr) {")
        lines.append("    return Status::kUnavailable;")
        lines.append("  }")
        lines.append("  // Versioned symbol lookup: the table name carries the ABI version.")
        lines.append('  void* sym = ::dlsym(handle, "bridge_host_abi_v1");')
        lines.append("  if (sym == nullptr) {")
        lines.append("    ::dlclose(handle);")
        lines.append("    return Status::kUnavailable;")
        lines.append("  }")
        lines.append("  const HostAbiV1* table = static_cast<const HostAbiV1*>(sym);")
        lines.append("  if (table->abi_version != kHostAbiVersion ||")
        lines.append("      table->struct_size != sizeof(HostAbiV1)) {")
        lines.append("    ::dlclose(handle);")
        lines.append("    return Status::kUnavailable;")
        lines.append("  }")
        lines.append("  *out_table = *table;")
        lines.append("  // The handle is deliberately RETAINED: the table's function")
        lines.append("  // pointers live inside that mapping, so dlclose() here would")
        lines.append("  // leave dangling pointers.  Ownership transfers to the caller,")
        lines.append("  // which must release it via ReleaseHostAbi().")
        lines.append("  *out_handle = handle;")
        lines.append("  return Status::kOk;")
        lines.append("}")
        lines.append("")
        lines.append("void HostAbiHandle::UnloadHostAbi() {")
        lines.append("  if (handle_ == nullptr) {")
        lines.append("    return;")
        lines.append("  }")
        lines.append("  // dlclose() may legitimately fail if the library is pinned; that")
        lines.append("  // is not a caller error, and the handle is dropped either way so a")
        lines.append("  // second unload cannot double-close.")
        lines.append("  ::dlclose(handle_);")
        lines.append("  handle_ = nullptr;")
        lines.append("}")
        lines.append("")

    if tpl in STATEFUL_FACES:
        lines.append("// ---- Lease / state machine -------------------------------------------")
        lines.append("namespace {")
        lines.append("std::uint64_t g_next_lease_id = 1;")
        lines.append("std::uint64_t g_generation = 0;")
        lines.append("}  // namespace")
        lines.append("")
        lines.append("Status AcquireLease(Lease* out_lease) {")
        lines.append("  if (out_lease == nullptr) {")
        lines.append("    return Status::kInvalidArgument;")
        lines.append("  }")
        lines.append("  out_lease->lease_id = g_next_lease_id++;")
        lines.append("  out_lease->generation = ++g_generation;")
        lines.append("  out_lease->active = true;")
        lines.append("  return Status::kOk;")
        lines.append("}")
        lines.append("")
        lines.append("Status RenewLease(Lease* lease) {")
        lines.append("  if (lease == nullptr || !lease->active) {")
        lines.append("    return Status::kLeaseExpired;")
        lines.append("  }")
        lines.append("  lease->generation = ++g_generation;")
        lines.append("  return Status::kOk;")
        lines.append("}")
        lines.append("")
        lines.append("Status ReleaseLease(Lease* lease) {")
        lines.append("  if (lease == nullptr) {")
        lines.append("    return Status::kInvalidArgument;")
        lines.append("  }")
        lines.append("  lease->active = false;")
        lines.append("  return Status::kOk;")
        lines.append("}")
        lines.append("")
        lines.append("Status InvalidateLease(Lease* lease) {")
        lines.append("  if (lease == nullptr) {")
        lines.append("    return Status::kInvalidArgument;")
        lines.append("  }")
        lines.append("  // PROCESS_KILL / SERVICE_RESTART: the lease is dead, not merely idle.")
        lines.append("  lease->active = false;")
        lines.append("  lease->generation = ++g_generation;")
        lines.append("  return Status::kOk;")
        lines.append("}")
        lines.append("")

    lines.append("}  // namespace " + slug)
    lines.append("}  // namespace bridge")
    lines.append("")
    return "\n".join(lines)


def gen_host_test(slug: str, req: Dict[str, Any], proof: Dict[str, Any]) -> str:
    """Generate the HB-12 external contract oracle test.

    The test asserts ONLY on observable behaviour: status codes, refusal
    records, path-guard verdicts, and lease lifecycle.  It never inspects
    adapter internals, so it stays a genuine independent oracle.
    """
    bl = proof["bridge_language"]
    coords = bl["coords_4d"]
    tpl = coords["template"]
    apis = req.get("apis") or []
    assertions = req.get("contract_assertions") or []
    g7 = proof["gates"]["G7_FaultInject"]
    fault_cases = g7.get("fault_cases") or []

    lines: List[str] = []
    lines.append(f"// {slug}_host_test.cpp -- generated by bridge_codegen.py (BridgeLanguage v5.0.0)")
    lines.append("//")
    lines.append("// HB-12 EXTERNAL CONTRACT ORACLE.")
    lines.append("//")
    lines.append("// This test observes only the public surface declared in the header:")
    lines.append("// status codes, refusal records, path-guard verdicts, and lease state.")
    lines.append("// It deliberately does NOT reach into adapter internals, so a passing run")
    lines.append("// is independent evidence rather than a mirror of the implementation.")
    lines.append("")
    lines.append(f'#include "{slug}_bridge.h"')
    lines.append('#include "hb06_dlopen_path_guard.h"')
    lines.append("")
    lines.append("#include <cstdio>")
    lines.append("#include <cstring>")
    lines.append("")
    lines.append("namespace {")
    lines.append("")
    lines.append("int g_failures = 0;")
    lines.append("int g_checks = 0;")
    lines.append("")
    lines.append("void Check(bool cond, const char* what) {")
    lines.append("  ++g_checks;")
    lines.append("  if (!cond) {")
    lines.append("    ++g_failures;")
    lines.append('    std::printf("FAIL: %s\\n", what);')
    lines.append("  }")
    lines.append("}")
    lines.append("")
    lines.append("}  // namespace")
    lines.append("")
    lines.append("int main() {")
    lines.append(f'  std::printf("== {slug} host contract oracle ==\\n");')
    lines.append("")

    # --- Path guard negative tests (always emitted: the guard is a hard invariant).
    lines.append("  // ---- L-1 dlopen path guard: negative cases -------------------------")
    lines.append("  using bridge::hb06::CheckDlopenPath;")
    lines.append("  using bridge::hb06::PathGuardStatus;")
    lines.append("")
    lines.append("  Check(CheckDlopenPath(\"/system/lib64/libohpasteboard.z.so\") ==")
    lines.append("            PathGuardStatus::kAllowed,")
    lines.append('        "allow-listed /system/lib64/ path is accepted");')
    lines.append("  Check(CheckDlopenPath(\"/vendor/lib64/libfoo.so\") ==")
    lines.append("            PathGuardStatus::kAllowed,")
    lines.append('        "allow-listed /vendor/lib64/ path is accepted");')
    lines.append("  Check(CheckDlopenPath(\"/odm/lib64/libbar.so\") ==")
    lines.append("            PathGuardStatus::kAllowed,")
    lines.append('        "allow-listed /odm/lib64/ path is accepted");')
    lines.append("")
    lines.append("  Check(CheckDlopenPath(\"libfoo.so\") == PathGuardStatus::kNotAbsolute,")
    lines.append('        "relative path is rejected");')
    lines.append("  Check(CheckDlopenPath(\"/data/local/tmp/libfoo.so\") ==")
    lines.append("            PathGuardStatus::kPrefixNotAllowed,")
    lines.append('        "non-allow-listed absolute path is rejected");')
    lines.append("  Check(CheckDlopenPath(\"/system/lib64/../../../data/libfoo.so\") ==")
    lines.append("            PathGuardStatus::kTraversalDetected,")
    lines.append('        ".. traversal is rejected");')
    lines.append("  Check(CheckDlopenPath(\"/system/lib64//libfoo.so\") ==")
    lines.append("            PathGuardStatus::kMalformed,")
    lines.append('        "doubled separator is rejected");')
    lines.append("  Check(CheckDlopenPath(nullptr) == PathGuardStatus::kMalformed,")
    lines.append('        "null path is rejected");')
    lines.append("  Check(CheckDlopenPath(\"\") == PathGuardStatus::kMalformed,")
    lines.append('        "empty path is rejected");')
    lines.append("")
    lines.append("  // The 8 red-team bypass classes from SIGNOFF_V5_IEEE V5-P0-01.")
    lines.append("  Check(CheckDlopenPath(\"/system/lib64/\") == PathGuardStatus::kMalformed,")
    lines.append('        "trailing separator (directory) is rejected");')
    lines.append("  Check(CheckDlopenPath(\"/system/lib64/foo/\") == PathGuardStatus::kMalformed,")
    lines.append('        "trailing separator (file) is rejected");')
    lines.append("  Check(CheckDlopenPath(\"/system/lib64/a\\nb.so\") == PathGuardStatus::kMalformed,")
    lines.append('        "LF control character is rejected");')
    lines.append("  Check(CheckDlopenPath(\"/system/lib64/a\\rb.so\") == PathGuardStatus::kMalformed,")
    lines.append('        "CR control character is rejected");')
    lines.append("  Check(CheckDlopenPath(\"/system/lib64/a\\tb.so\") == PathGuardStatus::kMalformed,")
    lines.append('        "TAB control character is rejected");')
    lines.append("  Check(CheckDlopenPath(\"/system/lib64/a\\x7f\" \"b.so\") ==")
    lines.append("            PathGuardStatus::kMalformed,")
    lines.append('        "DEL 0x7F is rejected");')
    lines.append("  Check(CheckDlopenPath(\"/system/lib64/a\\\\b.so\") == PathGuardStatus::kMalformed,")
    lines.append('        "backslash is rejected");')
    lines.append("  Check(CheckDlopenPath(\"/system/lib64-evil/libfoo.so\") ==")
    lines.append("            PathGuardStatus::kPrefixNotAllowed,")
    lines.append('        "prefix collision /system/lib64-evil/ is rejected");')
    lines.append("")

    # --- Per-assertion contract checks.
    lines.append("  // ---- Contract assertions (AST-*) -----------------------------------")
    for a in assertions:
        aid = a.get("assertion_id", "AST-UNKNOWN")
        kind = a.get("kind", "POSITIVE")
        desc = (a.get("description") or "").replace('"', "'")
        lines.append(f"  // {aid} [{kind}] {desc}")
        if tpl in NO_HOST_WRITE_FACES:
            lines.append(f"  // Refusal face: {aid} must observe an explicit refusal, never a host effect.")
        else:
            lines.append(f"  // TODO(oracle): bind {aid} to the external oracle signal")
            lines.append(f"  //   {a.get('oracle_signal', 'unspecified')}")
        lines.append("")

    # --- Refusal-face behaviour.
    if tpl in NO_HOST_WRITE_FACES:
        lines.append("  // ---- Constitutional refusal behaviour ------------------------------")
        lines.append(f"  Check(std::strcmp(bridge::{slug}::RefusalKind(), \"{bl['refusal_kind']}\") == 0,")
        lines.append('        "refusal_kind matches the proof card");')
        lines.append("")
        lines.append(f"  bridge::{slug}::RefusalRecord rec;")
        lines.append("  std::memset(&rec, 0, sizeof(rec));")
        lines.append(f"  bridge::{slug}::Status rs = bridge::{slug}::EmitRefusal(")
        lines.append('      "API-PROBE", "sovereignty", &rec);')
        lines.append(f"  Check(rs == bridge::{slug}::Status::kRefused,")
        lines.append('        "EmitRefusal returns kRefused");')
        lines.append("  Check(rec.refusal_kind != nullptr &&")
        lines.append(f"            std::strcmp(rec.refusal_kind, \"{bl['refusal_kind']}\") == 0,")
        lines.append('        "refusal record carries the declared refusal_kind");')
        lines.append("")
        for api in apis:
            fn = upper_ident(api.get("api_id", "API-UNKNOWN"))
            lines.append(f"  {{")
            lines.append(f"    std::size_t out_len = 12345;")
            lines.append(f"    bridge::{slug}::Status s = bridge::{slug}::{fn}_Invoke(")
            lines.append('        "x", 1, nullptr, 0, &out_len);')
            lines.append(f"    Check(s == bridge::{slug}::Status::kRefused,")
            lines.append(f'          "{fn} refuses on the constitutional face");')
            lines.append("    Check(out_len == 0, \"refusal writes no output bytes\");")
            lines.append("  }")
            lines.append("")

    # --- HB-06 port behaviour.
    if tpl in HB06_FACES:
        lines.append("  // ---- HB-06 versioned port ------------------------------------------")
        lines.append(f"  bridge::{slug}::HostAbiV1 table;")
        lines.append("  std::memset(&table, 0, sizeof(table));")
        lines.append("  // Separation law, half 1: guard rejections are kInvalidArgument.")
        lines.append("  void* handle = nullptr;")
        lines.append(f"  bridge::{slug}::Status ps = bridge::{slug}::ResolveHostAbi(")
        lines.append('      "/data/local/tmp/libevil.so", &table, &handle);')
        lines.append(f"  Check(ps == bridge::{slug}::Status::kInvalidArgument,")
        lines.append('        "non-allow-listed path -> kInvalidArgument (not kUnavailable)");')
        lines.append("")
        lines.append(f"  ps = bridge::{slug}::ResolveHostAbi(")
        lines.append('      "/system/lib64/../../../data/libevil.so", &table, &handle);')
        lines.append(f"  Check(ps == bridge::{slug}::Status::kInvalidArgument,")
        lines.append('        "traversal path -> kInvalidArgument (not kUnavailable)");')
        lines.append("")
        lines.append(f"  ps = bridge::{slug}::ResolveHostAbi(")
        lines.append('      "/system/lib64/", &table, &handle);')
        lines.append(f"  Check(ps == bridge::{slug}::Status::kInvalidArgument,")
        lines.append('        "trailing-separator path -> kInvalidArgument");')
        lines.append("")
        lines.append("  // Separation law, half 2: a LEGAL path whose library is absent is")
        lines.append("  // kUnavailable.  This is the orthogonal probe that proves the two")
        lines.append("  // failure classes are genuinely distinct rather than both mapped")
        lines.append("  // onto one code.")
        lines.append(f"  ps = bridge::{slug}::ResolveHostAbi(")
        lines.append('      "/system/lib64/nonexistent_probe.so", &table, &handle);')
        lines.append(f"  Check(ps == bridge::{slug}::Status::kUnavailable,")
        lines.append('        "allow-listed but absent library -> kUnavailable (not kInvalidArgument)");')
        lines.append("")
        lines.append("  // Handle hygiene: a failed resolve must not leak a handle.")
        lines.append("  Check(handle == nullptr,")
        lines.append('        "failed resolve leaves out_handle null (no leak)");')
        lines.append("  // RAII owner: a default-constructed handle unloads safely and")
        lines.append("  // a failed resolve leaves it empty (no leak).")
        lines.append("  {")
        lines.append(f"    bridge::{slug}::HostAbiHandle owner;")
        lines.append("    Check(!owner, \"default HostAbiHandle is empty\");")
        lines.append("    owner.UnloadHostAbi();  // idempotent on a null handle")
        lines.append("    Check(!owner, \"UnloadHostAbi on an empty handle is a safe no-op\");")
        lines.append("  }")
        lines.append("")

    # Path-guard byte-class coverage.  These are the exact classes that the
    # old dead-code HasMalformedByte failed to check; asserting them here means
    # a regression in the guard breaks the generated oracle, not just a review.
    lines.append("  // Path guard: every forbidden byte class must be rejected.")
    lines.append("  {")
    lines.append("    using bridge::hb06::CheckDlopenPath;")
    lines.append("    using bridge::hb06::PathGuardStatus;")
    lines.append("    Check(CheckDlopenPath(\"/system/lib64/libfoo.so\") ==")
    lines.append("              PathGuardStatus::kAllowed,")
    lines.append('          "clean allow-listed path is allowed");')
    lines.append("    Check(CheckDlopenPath(\"/system/lib64//libfoo.so\") ==")
    lines.append("              PathGuardStatus::kMalformed,")
    lines.append('          "doubled separator -> kMalformed");')
    lines.append("    Check(CheckDlopenPath(\"/system/lib64/lib\\\\foo.so\") ==")
    lines.append("              PathGuardStatus::kMalformed,")
    lines.append('          "backslash -> kMalformed");')
    lines.append("    Check(CheckDlopenPath(\"/system/lib64/lib\\x01\" \"foo.so\") ==")
    lines.append("              PathGuardStatus::kMalformed,")
    lines.append('          "control byte 0x01 -> kMalformed");')
    lines.append("    Check(CheckDlopenPath(\"/system/lib64/lib\\x7f\" \"foo.so\") ==")
    lines.append("              PathGuardStatus::kMalformed,")
    lines.append('          "DEL 0x7f -> kMalformed");')
    lines.append("    Check(CheckDlopenPath(\"/system/lib64/lib\\nfoo.so\") ==")
    lines.append("              PathGuardStatus::kMalformed,")
    lines.append('          "newline -> kMalformed");')
    lines.append("    Check(CheckDlopenPath(\"/system/lib64/\") ==")
    lines.append("              PathGuardStatus::kMalformed,")
    lines.append('          "trailing separator -> kMalformed");')
    lines.append("    Check(CheckDlopenPath(\"/system/lib64evil/x.so\") ==")
    lines.append("              PathGuardStatus::kPrefixNotAllowed,")
    lines.append('          "prefix lookalike -> kPrefixNotAllowed");')
    lines.append("  }")
    lines.append("")

    if tpl == "TEMPLATE_C":
        lines.append("  // Security-page detach (spec/04 §1.2): preemption, fence returned,")
        lines.append("  // and a second detach is refused rather than double-fenced.")
        lines.append(f"  bridge::{slug}::LayerState st = bridge::{slug}::LayerState::kActive;")
        lines.append("  int fence = 0;")
        lines.append(f"  Check(bridge::{slug}::DetachForSecurityPage(&st, &fence) ==")
        lines.append(f"            bridge::{slug}::Status::kOk,")
        lines.append('        "security page detach succeeds");')
        lines.append(f"  Check(st == bridge::{slug}::LayerState::kDetached,")
        lines.append('        "layer state becomes kDetached");')
        lines.append("  Check(fence != 0,")
        lines.append('        "detach returns a non-zero GPU release fence");')
        lines.append(f"  Check(bridge::{slug}::DetachForSecurityPage(&st, &fence) ==")
        lines.append(f"            bridge::{slug}::Status::kRefused,")
        lines.append('        "second detach is refused (no double fence)");')
        lines.append(f"  Check(bridge::{slug}::DetachForSecurityPage(nullptr, &fence) ==")
        lines.append(f"            bridge::{slug}::Status::kInvalidArgument,")
        lines.append('        "null state -> kInvalidArgument");')
        lines.append("")

    # --- Lease behaviour.
    if tpl in STATEFUL_FACES:
        lines.append("  // ---- Lease lifecycle -----------------------------------------------")
        lines.append(f"  bridge::{slug}::Lease lease;")
        lines.append("  std::memset(&lease, 0, sizeof(lease));")
        lines.append(f"  Check(bridge::{slug}::AcquireLease(&lease) == bridge::{slug}::Status::kOk,")
        lines.append('        "AcquireLease succeeds");')
        lines.append("  Check(lease.active, \"lease is active after acquire\");")
        lines.append(f"  Check(bridge::{slug}::RenewLease(&lease) == bridge::{slug}::Status::kOk,")
        lines.append('        "RenewLease succeeds on an active lease");')
        lines.append(f"  Check(bridge::{slug}::InvalidateLease(&lease) == bridge::{slug}::Status::kOk,")
        lines.append('        "InvalidateLease succeeds");')
        lines.append("  Check(!lease.active, \"lease is inactive after invalidation\");")
        lines.append(f"  Check(bridge::{slug}::RenewLease(&lease) ==")
        lines.append(f"            bridge::{slug}::Status::kLeaseExpired,")
        lines.append('        "RenewLease on an invalidated lease reports kLeaseExpired");')
        lines.append("")

    # --- G7 fault-injection observability.
    if fault_cases:
        lines.append("  // ---- G7 fault-injection observability ------------------------------")
        for fc in fault_cases:
            cid = fc.get("case_id", "FLT-UNKNOWN")
            ftype = fc.get("fault_type", "UNKNOWN")
            lines.append(f"  // {cid} [{ftype}] -- host-side injection point; the oracle must")
            lines.append(f"  // observe a defined status rather than a crash or silent success.")
            if tpl in STATEFUL_FACES and ftype in ("PROCESS_KILL", "SERVICE_RESTART"):
                lines.append(f"  {{")
                lines.append(f"    bridge::{slug}::Lease l2;")
                lines.append("    std::memset(&l2, 0, sizeof(l2));")
                lines.append(f"    bridge::{slug}::AcquireLease(&l2);")
                lines.append(f"    bridge::{slug}::InvalidateLease(&l2);")
                lines.append("    Check(!l2.active,")
                lines.append(f'          "{cid}: lease is reclaimed after {ftype}");')
                lines.append("  }")
            lines.append("")

    lines.append("  // ---- Summary --------------------------------------------------------")
    lines.append('  std::printf("%d checks, %d failures\\n", g_checks, g_failures);')
    lines.append("  if (g_failures != 0) {")
    lines.append('    std::printf("RESULT: FAIL\\n");')
    lines.append("    return 1;")
    lines.append("  }")
    lines.append('  std::printf("RESULT: PASS\\n");')
    lines.append("  return 0;")
    lines.append("}")
    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Driver
# ---------------------------------------------------------------------------


def load_cards(req_path: Path, proof_path: Path) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    req = parse_yaml(req_path.read_text(encoding="utf-8"))
    proof = json.loads(proof_path.read_text(encoding="utf-8"))
    if not isinstance(req, dict):
        raise ValueError(f"{req_path}: expected a mapping at top level")
    return req, proof


def generate(req: Dict[str, Any], proof: Dict[str, Any], out_dir: Path) -> List[Path]:
    slug = slugify(req.get("diff_id") or req.get("req_id") or "bridge")
    out_dir.mkdir(parents=True, exist_ok=True)
    written: List[Path] = []

    files = {
        f"{slug}_bridge.h": gen_header(slug, req, proof),
        f"{slug}_bridge.cpp": gen_impl(slug, req, proof),
        "hb06_dlopen_path_guard.h": PATH_GUARD_HEADER,
        f"{slug}_host_test.cpp": gen_host_test(slug, req, proof),
    }
    for name, content in files.items():
        p = out_dir / name
        p.write_text(content, encoding="utf-8")
        written.append(p)
    return written


def compile_and_run(out_dir: Path, slug: str, cxx: str, extra_flags: List[str]) -> Tuple[bool, str]:
    """Compile the generated skeleton + oracle with ASan/UBSan and run it."""
    binary = out_dir / f"{slug}_host_test"
    cmd = [
        cxx,
        "-std=c++17",
        "-fno-exceptions",
        "-Wall",
        "-Wextra",
        "-Werror",
        "-fsanitize=address,undefined",
        "-fno-omit-frame-pointer",
        "-g",
        f'-DBRIDGE_HOST_TEST_TMP_PREFIX="{out_dir}/"',
        f"-I{out_dir}",
        str(out_dir / f"{slug}_bridge.cpp"),
        str(out_dir / f"{slug}_host_test.cpp"),
        "-o",
        str(binary),
    ] + extra_flags
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        return False, f"COMPILE FAILED (rc={proc.returncode})\n{proc.stderr}"
    run = subprocess.run([str(binary)], capture_output=True, text=True)
    ok = run.returncode == 0
    return ok, f"rc={run.returncode}\n{run.stdout}{run.stderr}"


def find_cxx() -> Optional[str]:
    for cand in ("clang++", "g++", "c++"):
        path = shutil.which(cand)
        if path:
            return path
    return None


def run_selftest() -> int:
    root = Path(__file__).resolve().parent.parent
    examples = root / "examples"
    cases = [
        ("s03-clipboard", "TEMPLATE_B"),
        ("w305-displayhash", "TEMPLATE_F"),
    ]

    cxx = find_cxx()
    if cxx is None:
        print("SELFTEST FAILED: no C++ compiler found (clang++/g++/c++)", file=sys.stderr)
        return 1

    print(f"compiler: {cxx}")
    passed = 0
    failed = 0

    for name, expect_tpl in cases:
        req_path = examples / f"{name}.req.yaml"
        proof_path = examples / f"{name}.proof.json"
        if not req_path.exists() or not proof_path.exists():
            print(f"[FAIL] {name}: missing example cards")
            failed += 1
            continue

        req, proof = load_cards(req_path, proof_path)
        tpl = proof["bridge_language"]["coords_4d"]["template"]
        if tpl != expect_tpl:
            print(f"[FAIL] {name}: expected {expect_tpl}, card declares {tpl}")
            failed += 1
            continue

        tmp = Path(tempfile.mkdtemp(prefix=f"bridge_codegen_{name}_"))
        try:
            written = generate(req, proof, tmp)
            slug = slugify(req.get("diff_id") or req.get("req_id"))
            ok, detail = compile_and_run(tmp, slug, cxx, [])
            if ok:
                passed += 1
                print(f"[OK]   {name} ({tpl}): generated {len(written)} files, "
                      f"compiled with ASan/UBSan and ran clean")
            else:
                failed += 1
                print(f"[FAIL] {name} ({tpl}): {detail}")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    print(f"\nSELFTEST SUMMARY: {passed} passed, {failed} failed (total {passed + failed})")
    return 0 if failed == 0 else 1


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        description="BridgeLanguage v5.0.0 architecture-first C++17 skeleton generator"
    )
    ap.add_argument("--req", help="Path to a *.req.yaml card")
    ap.add_argument("--proof", help="Path to the paired *.proof.json card")
    ap.add_argument("--out", help="Output directory for generated sources")
    ap.add_argument("--selftest", action="store_true",
                    help="Generate, compile (ASan/UBSan) and run the example cards")
    args = ap.parse_args(argv)

    if args.selftest:
        return run_selftest()

    if not (args.req and args.proof and args.out):
        ap.error("--req, --proof and --out are required unless --selftest is given")

    req, proof = load_cards(Path(args.req), Path(args.proof))
    written = generate(req, proof, Path(args.out))
    for p in written:
        print(f"wrote {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
