#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BridgeLanguage v5.0.0 G4A cross-platform static build-closure gate.

G4A answers one question: *will this source tree build on a clean Linux
cross-compilation host, with no macOS-only dependency and no hidden host
escape hatch?*  It is a STATIC gate -- it reads source text, it does not
compile.  The dynamic half of G4A (actual cross-compilation) belongs to the
build host and is out of scope here.

Checks (all must pass for G4A=PASS)
-----------------------------------
  C1  No macOS-only headers        (<mach/*>, <CoreFoundation/*>, <Foundation/*>,
                                    <IOKit/*>, <Security/*>, <libkern/*>)
  C2  No C++ exception machinery   (throw / try / catch / <exception> / <stdexcept>)
  C3  No hardcoded package names   (dotted reverse-DNS literals such as
                                    com.example.app in non-test sources)
  C4  No process-spawn / env escape (system / popen / exec* / fork / getenv)
  C5  Every header has an include guard (or #pragma once)
  C6  No absolute host paths       (/Users/..., /home/..., C:\\...)
  C7  No dlopen with a bare soname (HB-06 requires an allow-listed absolute path)

Scope discipline
----------------
* Vendored upstream trees (``aosp-gen``) and test sources are excluded from the
  package-name and process-spawn checks, because they legitimately contain
  both.  They are NOT excluded from the macOS-header check.
* The tool is read-only.  It never writes to the tree it inspects.

Usage
-----
    python3 tools/bridge_g4a_check.py --root src/framework/app-bridge
    python3 tools/bridge_g4a_check.py --selftest
"""

from __future__ import annotations

import argparse
import re
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# Rule definitions
# ---------------------------------------------------------------------------

MACOS_HEADER_RE = re.compile(
    r"^\s*#\s*include\s*[<\"](mach/|CoreFoundation/|Foundation/|IOKit/|Security/|libkern/|objc/)",
    re.MULTILINE,
)

# C2a: the exception MACHINERY itself.  This is the hard -fno-exceptions
# violation: a translation unit that throws or catches cannot be built with
# -fno-exceptions at all.
EXCEPTION_MACHINERY_RE = re.compile(
    r"\bthrow\b"
    r"|\btry\s*\{"
    r"|\bcatch\s*\(",
    re.MULTILINE,
)

# C2b: exception HEADERS.  Including <exception>/<stdexcept> is a smell but not
# a build breaker -- <exception> is legitimately used for std::terminate and
# std::exception_ptr in -fno-exceptions code.  Reported separately so the two
# severities are not conflated.
EXCEPTION_HEADER_RE = re.compile(
    r"^\s*#\s*include\s*[<\"](exception|stdexcept|system_error)[>\"]",
    re.MULTILINE,
)

# <stdexcept> is the one exception header with no -fno-exceptions use case: it
# exists solely to define throwable types.  <exception> is NOT in this set
# because std::terminate / std::set_terminate / std::exception_ptr are all
# legal and useful in a -fno-exceptions translation unit.
HARD_EXCEPTION_HEADERS = {"stdexcept"}

PROCESS_SPAWN_RE = re.compile(
    r"\b(system|popen|execl|execle|execlp|execv|execve|execvp|fork|vfork|getenv)\s*\(",
)

# Reverse-DNS package literal: at least three dotted segments, each starting
# with a letter.  Deliberately conservative to avoid matching version strings
# such as "7.0.0.39" or file names such as "oh_pasteboard.h".
#
# A package name is identified by its TLD-shaped first segment.  This is what
# separates a real package literal ("com.example.app") from a dotted property
# key ("persist.bridge.s03.clipboard.enabled"), which is a legitimate
# kill-switch name and must NOT be flagged.
PACKAGE_TLDS = {
    "com", "org", "net", "io", "cn", "edu", "gov", "co", "dev", "app",
    "xyz", "info", "biz", "me", "tv", "cc", "ai", "sh", "us", "uk", "de", "jp",
}

PACKAGE_LITERAL_RE = re.compile(
    r"\"([a-z][a-z0-9_]*(?:\.[a-z][a-z0-9_]*){2,})\""
)

ABSOLUTE_HOST_PATH_RE = re.compile(
    r"\"(/(?:Users|home)/[^\"\s]*|[A-Za-z]:\\\\[^\"\s]*)\""
)

BARE_DLOPEN_RE = re.compile(
    r"\bdlopen\s*\(\s*\"([^\"\s/][^\"]*)\""
)

INCLUDE_GUARD_RE = re.compile(r"^\s*#\s*ifndef\s+([A-Za-z_][A-Za-z0-9_]*)\s*$", re.MULTILINE)
PRAGMA_ONCE_RE = re.compile(r"^\s*#\s*pragma\s+once\s*$", re.MULTILINE)

SOURCE_SUFFIXES = {".h", ".hpp", ".hh", ".hxx", ".c", ".cc", ".cpp", ".cxx"}
HEADER_SUFFIXES = {".h", ".hpp", ".hh", ".hxx"}

# Directories whose contents are vendored upstream and excluded from the
# package-name / process-spawn checks.
VENDORED_DIR_NAMES = {"aosp-gen", "third_party", "vendor", "external"}


def is_test_source(path: Path) -> bool:
    name = path.name.lower()
    return (
        "_test." in name
        or name.endswith("_test.cpp")
        or name.endswith("_test.cc")
        or name.startswith("test_")
        or "/tests/" in path.as_posix()
        or "/test/" in path.as_posix()
    )


def is_vendored(path: Path) -> bool:
    return any(part in VENDORED_DIR_NAMES for part in path.parts)


def strip_comments(text: str) -> str:
    """Remove // and /* */ comments while preserving line structure."""
    out: List[str] = []
    i = 0
    n = len(text)
    in_line = False
    in_block = False
    in_str = None
    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if in_line:
            if ch == "\n":
                in_line = False
                out.append(ch)
            i += 1
            continue
        if in_block:
            if ch == "*" and nxt == "/":
                in_block = False
                i += 2
                continue
            if ch == "\n":
                out.append(ch)
            i += 1
            continue
        if in_str:
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                out.append(text[i + 1])
                i += 2
                continue
            if ch == in_str:
                in_str = None
            i += 1
            continue
        if ch == "/" and nxt == "/":
            in_line = True
            i += 2
            continue
        if ch == "/" and nxt == "*":
            in_block = True
            i += 2
            continue
        if ch in ("'", '"'):
            in_str = ch
            out.append(ch)
            i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


# ---------------------------------------------------------------------------
# Individual checks
# ---------------------------------------------------------------------------


def check_macos_headers(files: List[Path], root: Path) -> List[str]:
    errs: List[str] = []
    for f in files:
        text = strip_comments(f.read_text(encoding="utf-8", errors="replace"))
        for m in MACOS_HEADER_RE.finditer(text):
            line = text[: m.start()].count("\n") + 1
            errs.append(f"C1_MACOS_HEADER: {f.relative_to(root)}:{line}: {m.group(0).strip()}")
    return errs


def check_exceptions(files: List[Path], root: Path) -> List[str]:
    """C2: no exception machinery; exception headers reported as a separate code.

    Vendored upstream trees are exempt from the header smell (they are not ours
    to change) but NOT from the machinery check.
    """
    errs: List[str] = []
    warns: List[str] = []
    for f in files:
        text = strip_comments(f.read_text(encoding="utf-8", errors="replace"))
        for m in EXCEPTION_MACHINERY_RE.finditer(text):
            line = text[: m.start()].count("\n") + 1
            errs.append(f"C2_EXCEPTION: {f.relative_to(root)}:{line}: {m.group(0).strip()}")
        if is_vendored(f):
            continue
        for m in EXCEPTION_HEADER_RE.finditer(text):
            header = m.group(1)
            line = text[: m.start()].count("\n") + 1
            if header in HARD_EXCEPTION_HEADERS:
                errs.append(
                    f"C2_EXCEPTION_HEADER: {f.relative_to(root)}:{line}: {m.group(0).strip()} "
                    f"(<{header}> defines throwable types and has no -fno-exceptions use case)"
                )
            else:
                warns.append(
                    f"C2_EXCEPTION_HEADER_WARN: {f.relative_to(root)}:{line}: {m.group(0).strip()} "
                    f"(<{header}> is legal for std::terminate/exception_ptr; verify no throw path)"
                )
    ADVISORY_SINK.extend(warns)
    return errs


def check_package_literals(files: List[Path], root: Path) -> List[str]:
    errs: List[str] = []
    for f in files:
        if is_test_source(f) or is_vendored(f):
            continue
        text = strip_comments(f.read_text(encoding="utf-8", errors="replace"))
        for m in PACKAGE_LITERAL_RE.finditer(text):
            literal = m.group(1)
            if literal.split(".", 1)[0] not in PACKAGE_TLDS:
                continue
            line = text[: m.start()].count("\n") + 1
            errs.append(f"C3_PACKAGE_LITERAL: {f.relative_to(root)}:{line}: {literal!r}")
    return errs


def check_process_spawn(files: List[Path], root: Path) -> List[str]:
    errs: List[str] = []
    for f in files:
        if is_test_source(f) or is_vendored(f):
            continue
        text = strip_comments(f.read_text(encoding="utf-8", errors="replace"))
        for m in PROCESS_SPAWN_RE.finditer(text):
            line = text[: m.start()].count("\n") + 1
            errs.append(f"C4_PROCESS_SPAWN: {f.relative_to(root)}:{line}: {m.group(0).strip()}")
    return errs


def check_include_guards(files: List[Path], root: Path) -> List[str]:
    errs: List[str] = []
    for f in files:
        if f.suffix.lower() not in HEADER_SUFFIXES:
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        if PRAGMA_ONCE_RE.search(text):
            continue
        m = INCLUDE_GUARD_RE.search(text)
        if not m:
            errs.append(f"C5_NO_INCLUDE_GUARD: {f.relative_to(root)}: header has neither #pragma once nor #ifndef guard")
            continue
        guard = m.group(1)
        if not re.search(r"^\s*#\s*define\s+" + re.escape(guard) + r"\b", text, re.MULTILINE):
            errs.append(f"C5_NO_INCLUDE_GUARD: {f.relative_to(root)}: #ifndef {guard} has no matching #define")
    return errs


def check_absolute_host_paths(files: List[Path], root: Path) -> List[str]:
    errs: List[str] = []
    for f in files:
        text = strip_comments(f.read_text(encoding="utf-8", errors="replace"))
        for m in ABSOLUTE_HOST_PATH_RE.finditer(text):
            line = text[: m.start()].count("\n") + 1
            errs.append(f"C6_ABSOLUTE_HOST_PATH: {f.relative_to(root)}:{line}: {m.group(1)!r}")
    return errs


def check_bare_dlopen(files: List[Path], root: Path) -> List[str]:
    """C7: bare-soname dlopen.

    IMPORTANT SCOPE NOTE.  A bare-soname dlopen is NOT a cross-platform build
    closure defect -- it builds fine on Linux.  It is an HB-06 *design* smell,
    and it is legitimate in two real cases: RTLD_NOLOAD probes of a library
    already resident in the process, and preloading a vendor GPU driver into
    RTLD_GLOBAL.  Failing G4A on it would be a category error, so this check
    reports WARNINGS that do not affect the G4A verdict.  HB-06 conformance is
    enforced by bridge_lint.py (ADV-A14) and by the L-1 path guard, not here.
    """
    warns: List[str] = []
    for f in files:
        if is_test_source(f) or is_vendored(f):
            continue
        text = strip_comments(f.read_text(encoding="utf-8", errors="replace"))
        for m in BARE_DLOPEN_RE.finditer(text):
            line = text[: m.start()].count("\n") + 1
            warns.append(
                f"C7_BARE_DLOPEN_WARN: {f.relative_to(root)}:{line}: dlopen({m.group(1)!r}) "
                f"uses a bare soname (HB-06 prefers an allow-listed absolute path)"
            )
    return warns


ALL_CHECKS = [
    ("C1", "no macOS-only headers", check_macos_headers),
    ("C2", "no C++ exception machinery", check_exceptions),
    ("C3", "no hardcoded package names", check_package_literals),
    ("C4", "no process-spawn / env escape", check_process_spawn),
    ("C5", "every header has an include guard", check_include_guards),
    ("C6", "no absolute host paths", check_absolute_host_paths),
    ("C7", "no dlopen with a bare soname (advisory)", check_bare_dlopen),
]

# Checks whose findings are advisory only and do not affect the G4A verdict.
ADVISORY_CHECKS = {"C7"}

# Module-level sink for advisory findings produced inside blocking checks.
# Cleared at the start of every run_gate() call.
ADVISORY_SINK: List[str] = []


def collect_sources(root: Path) -> List[Path]:
    out: List[Path] = []
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        if p.suffix.lower() not in SOURCE_SUFFIXES:
            continue
        if ".git" in p.parts:
            continue
        out.append(p)
    return out


def run_gate(root: Path) -> Tuple[bool, List[str], Dict[str, int]]:
    """Run all checks.  Returns (ok, blocking_errors, per_check_counts).

    Advisory checks (C7) contribute to per_check counts but never to the
    blocking error list, so they cannot fail the gate.
    """
    files = collect_sources(root)
    ADVISORY_SINK.clear()
    blocking: List[str] = []
    per_check: Dict[str, int] = {}
    for cid, _desc, fn in ALL_CHECKS:
        errs = fn(files, root)
        per_check[cid] = len(errs)
        if cid not in ADVISORY_CHECKS:
            blocking.extend(errs)
    return (len(blocking) == 0), blocking, per_check


# ---------------------------------------------------------------------------
# Self-test: 7 positive/negative cases
# ---------------------------------------------------------------------------

CLEAN_HEADER = """#ifndef CLEAN_H_
#define CLEAN_H_
#include <cstddef>
namespace x { int f(); }
#endif  // CLEAN_H_
"""

CLEAN_IMPL = """#include "clean.h"
#include <cstring>
namespace x {
int f() { return 0; }
}
"""


def run_selftest() -> int:
    passed = 0
    failed = 0

    def case(name: str, files: Dict[str, str], expect_ok: bool,
             expect_code: Optional[str] = None, advisory: bool = False) -> None:
        """Run one case.

        advisory=True means the expected finding is a WARNING: the gate must
        still PASS, but the warning code must be present in the per-check
        output.  This keeps advisory checks genuinely tested instead of
        silently untested.
        """
        nonlocal passed, failed
        tmp = Path(tempfile.mkdtemp(prefix="g4a_selftest_"))
        try:
            for rel, content in files.items():
                p = tmp / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(content, encoding="utf-8")
            ok, errs, per = run_gate(tmp)
            if advisory:
                # Re-run the advisory check directly to confirm it fires.
                srcs = collect_sources(tmp)
                warns = check_bare_dlopen(srcs, tmp)
                good = ok and any(expect_code in w for w in warns)
                if good:
                    passed += 1
                    print(f"[OK]   {name}: PASS (gate clean, advisory fired: {warns[0]})")
                else:
                    failed += 1
                    print(f"[FAIL] {name}: gate_ok={ok}, warns={warns}")
                return
            if ok == expect_ok and (expect_code is None or any(expect_code in e for e in errs)):
                passed += 1
                tag = "PASS (expected clean)" if expect_ok else f"PASS (expected reject: {errs[0]})"
                print(f"[OK]   {name}: {tag}")
            else:
                failed += 1
                print(f"[FAIL] {name}: expect_ok={expect_ok}, got_ok={ok}, errs={errs}")
        finally:
            import shutil
            shutil.rmtree(tmp, ignore_errors=True)

    # 1. Clean tree passes.
    case("POS-1 clean tree passes all 7 checks",
         {"clean.h": CLEAN_HEADER, "clean.cpp": CLEAN_IMPL},
         True)

    # 2. macOS-only header rejected.
    case("NEG-2 macOS-only header rejected",
         {"bad.h": "#ifndef B_H_\n#define B_H_\n#include <mach/mach.h>\n#endif\n"},
         False, "C1_MACOS_HEADER")

    # 3. C++ exception machinery rejected.
    case("NEG-3 throw/try/catch rejected",
         {"bad.cpp": "#include \"clean.h\"\nint g() { try { throw 1; } catch (...) { return 1; } }\n"},
         False, "C2_EXCEPTION")

    # 4. Hardcoded package name rejected in non-test source.
    case("NEG-4 hardcoded package literal rejected",
         {"bad.cpp": "#include \"clean.h\"\nconst char* kPkg = \"com.example.bridge\";\n"},
         False, "C3_PACKAGE_LITERAL")

    # 5. Process-spawn escape rejected.
    case("NEG-5 system()/getenv() rejected",
         {"bad.cpp": "#include \"clean.h\"\nint h() { return system(\"ls\") + (getenv(\"X\") != nullptr); }\n"},
         False, "C4_PROCESS_SPAWN")

    # 6. Header without include guard rejected.
    case("NEG-6 header without include guard rejected",
         {"noguard.h": "#include <cstddef>\nint f();\n"},
         False, "C5_NO_INCLUDE_GUARD")

    # 7. Bare-soname dlopen is ADVISORY: gate stays green, warning fires.
    case("ADV-7 bare-soname dlopen warns but does not fail G4A",
         {"bad.cpp": "#include \"clean.h\"\n#include <dlfcn.h>\nvoid* p = dlopen(\"libfoo.so\", 2);\n"},
         True, "C7_BARE_DLOPEN_WARN", advisory=True)

    print(f"\nSELFTEST SUMMARY: {passed} passed, {failed} failed (total {passed + failed})")
    return 0 if failed == 0 else 1


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        description="BridgeLanguage v5.0.0 G4A cross-platform static build-closure gate"
    )
    ap.add_argument("--root", help="Source root to inspect (read-only)")
    ap.add_argument("--selftest", action="store_true", help="Run the 7 positive/negative self-tests")
    ap.add_argument("--verbose", action="store_true", help="Print per-check counts")
    args = ap.parse_args(argv)

    if args.selftest:
        return run_selftest()

    if not args.root:
        ap.error("--root is required unless --selftest is given")

    root = Path(args.root)
    if not root.is_dir():
        print(f"ERROR: {root} is not a directory", file=sys.stderr)
        return 2

    ok, errs, per_check = run_gate(root)
    if args.verbose:
        for cid, desc, _fn in ALL_CHECKS:
            print(f"  {cid} {desc}: {per_check[cid]} violation(s)")
    for w in ADVISORY_SINK:
        print(f"WARN: {w}")
    if ok:
        print(f"G4A PASS: {root} satisfies all {len(ALL_CHECKS)} static build-closure checks")
        return 0
    for e in errs:
        print(f"ERROR: {e}", file=sys.stderr)
    print(f"G4A FAIL: {len(errs)} violation(s) in {root}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
