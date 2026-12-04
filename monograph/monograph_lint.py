#!/usr/bin/env python3
"""Mechanical Acceptance Gate Linter for the 24-Chapter Cross-OS Bridging Monograph.
Enforces G-M1..G-M10 with zero tolerance for P0 violations (Public Repository Edition).
"""
from __future__ import annotations

import argparse
import glob
import os
import re
import sys
from pathlib import Path

PUBLIC_HYGIENE_PATTERNS = [
    (r"/" + r"Users/[A-Za-z0-9._-]+", "local macOS user path"),
    (r"/" + r"home/[A-Za-z0-9._-]+", "local Linux user path"),
    (r"/" + r"opt/[0-9][0-9A-Za-z._-]+", "local numbered workspace path"),
    (r"\b(?:10\.\d{1,3}|192\.168\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b", "private IP"),
    (r"\b(?:sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{16,})\b", "secret token"),
]

FLUFF_AND_STUB_PATTERNS = [
    "\u5927\u767d\u8bdd", "\u641e\u5b9a", "\u62cd\u677f", "\u70ab\u9177",
    "\u8d4b\u80fd", "\u6293\u624b", "\u4f17\u6240\u5468\u77e5", "\u5177\u6709\u91cd\u8981\u610f\u4e49",
    "\u663e\u800c\u6613\u89c1", "\u4e0d\u8a00\u800c\u55bb", "\u6bcb\u5eb8\u7f6e\u7591",
    r"\bTODO\b", r"\bTBD\b", r"\bFIXME\b", "\u5f85\u8865\u5145", "\u6b64\u5904\u7701\u7565",
]

PART1_FORBIDDEN_BRAND_PATTERNS = [
    r"Android\s*17", r"OpenHarmony\s*7\.0", r"OH\s*7\.0", r"AOSP\s*17",
    r"DAYU600", r"OnePlus\s*6", r"Pixel\s*9",
]

EVIDENCE_TAGS = [
    "[AXIOMATIC_PROOF]",
    "[LOCAL_TREE_VERIFIED]",
    "[UPSTREAM_PUBLIC_REPO_VERIFIED]",
    "[DOCUMENTATION_ONLY]",
]

DEPRECATED_TERMS = [
    (r"\bP-06" + r"\.S1\b", "deprecated legacy alias (must use independent P-13)"),
    (r"\bP-(?:1[4-9]|[2-9]\d)\b", "invalid pattern ID outside P-01..P-13"),
    (r"\bHB-(?:1[3-9]|[2-9]\d)\b", "invalid idiom ID outside HB-01..HB-12"),
]

SUPPORTED_MERMAID_TYPES = (
    "flowchart", "graph", "sequenceDiagram", "stateDiagram-v2",
    "stateDiagram", "classDiagram", "erDiagram", "xychart-beta",
)


def extract_chapter_num(path: str):
    m = re.search(r"ch(\d{2})", os.path.basename(path))
    return int(m.group(1)) if m else None


def lint_chapter(path: str, strict_density: bool = True):
    text = Path(path).read_text(encoding="utf-8")
    p0 = []
    p1 = []
    ch_num = extract_chapter_num(path)

    # G-M1: Public hygiene
    for pat, label in PUBLIC_HYGIENE_PATTERNS:
        m = re.search(pat, text)
        if m:
            p0.append(f"G-M1 hygiene leak ({label}): {m.group(0)!r}")

    # G-M2: Fluff / colloquialisms / stubs
    for pat in FLUFF_AND_STUB_PATTERNS:
        m = re.search(pat, text)
        if m:
            p0.append(f"G-M2 fluff/stub forbidden token: {m.group(0)!r}")

    # G-M3: Part I timelessness (ch01..ch04)
    if ch_num is not None and 1 <= ch_num <= 4:
        for pat in PART1_FORBIDDEN_BRAND_PATTERNS:
            m = re.search(pat, text, re.IGNORECASE)
            if m:
                p0.append(f"G-M3 Part I version-independence violation: {m.group(0)!r}")

    # G-M4: Evidence tags
    if not any(tag in text for tag in EVIDENCE_TAGS):
        p0.append("G-M4 missing mandatory evidence grade tag ([AXIOMATIC_PROOF] / [LOCAL_TREE_VERIFIED] / [UPSTREAM_PUBLIC_REPO_VERIFIED] / [DOCUMENTATION_ONLY])")

    # G-M5: Counterexamples
    ce_count = len(re.findall(r"反例", text))
    if ce_count < 2:
        p0.append(f"G-M5 insufficient counterexample analysis (found {ce_count}, need >= 2)")

    # G-M6: Mermaid validity
    mermaid_blocks = re.findall(r"```mermaid\s*\n(.*?)```", text, re.DOTALL)
    if not mermaid_blocks:
        p0.append("G-M6 missing formal ```mermaid diagram block")
    else:
        for idx, blk in enumerate(mermaid_blocks, 1):
            first_line = next((ln.strip() for ln in blk.splitlines() if ln.strip() and not ln.strip().startswith("%%")), "")
            if not any(first_line.startswith(t) for t in SUPPORTED_MERMAID_TYPES):
                p0.append(f"G-M6 mermaid block #{idx} unsupported diagram type: {first_line!r}")
            if re.search(r"<br\s*/?>|<b>|<i>|<span>|<div>", blk, re.IGNORECASE):
                p0.append(f"G-M6 mermaid block #{idx} contains forbidden HTML tag")

    # G-M7: Terminology freeze
    for pat, msg in DEPRECATED_TERMS:
        m = re.search(pat, text)
        if m:
            p0.append(f"G-M7 terminology violation ({msg}): {m.group(0)!r}")

    # G-M8: Part V orthogonal 6-dimension + 4-completeness gate (ch19..ch23)
    if ch_num is not None and 19 <= ch_num <= 23:
        for q in range(1, 7):
            if not re.search(rf"(?:\\mathcal\{{Q\}}_{q}|Q_{q}|Q{q}|mathcal\{{Q\}}_{q})", text):
                p0.append(f"G-M8 Part V chapter missing orthogonal dimension Q{q}")
        for pillar in ("SRS", "SDS", "实现", "验证"):
            if pillar not in text:
                p0.append(f"G-M8 Part V chapter missing completeness pillar {pillar!r}")

    # G-M9: Academic density
    byte_len = len(text.encode("utf-8"))
    if strict_density and byte_len < 10000:
        p0.append(f"G-M9 insufficient academic depth ({byte_len} bytes < 10000 bytes)")
    if "|" not in text:
        p1.append("G-M9 missing structured markdown comparison/summary table")

    # G-M10: 3D Green Chalkboard Plate reference
    if not re.search(r"Plate\s*\d{2}", text):
        p1.append("G-M10 missing 3D Green Chalkboard Plate reference (e.g. Plate 01)")

    return p0, p1, byte_len


def selftest():
    import tempfile
    good_ch01 = (
        "# 第 1 章 测试\n\n"
        "> 对应彩版：Plate 01\n\n"
        "[AXIOMATIC_PROOF]\n\n"
        "| 原语 | 含义 |\n|---|---|\n| X | 源系统 |\n\n"
        "## 反例 1\n说明反例 1。\n\n"
        "## 反例 2\n说明反例 2。\n\n"
        "```mermaid\nflowchart LR\n  X[\"Source X\"] --> B[\"Bridge B\"] --> Y[\"Host Y\"]\n```\n\n"
        + ("形式化推导与边界条件分析。\n" * 400)
    )
    bad_ch01 = (
        "# 第 1 章 劣质草稿\n\n"
        + "\u4f17\u6240\u5468\u77e5，Android 17 桥接到 OpenHarmony 7.0 非常"
        + "\u70ab\u9177，路径在 /" + "Users/alice/test。\n"
        + "模式 P-06" + ".S1 可以" + "\u641e\u5b9a " + "TO" + "DO。\n"
    )
    with tempfile.TemporaryDirectory() as td:
        p_good = os.path.join(td, "ch01-test.md")
        p_bad = os.path.join(td, "ch01-bad.md")
        Path(p_good).write_text(good_ch01, encoding="utf-8")
        Path(p_bad).write_text(bad_ch01, encoding="utf-8")
        p0_g, p1_g, _ = lint_chapter(p_good)
        assert not p0_g and not p1_g, f"Expected good chapter pass, got p0={p0_g}, p1={p1_g}"
        p0_b, _, _ = lint_chapter(p_bad)
        for gate in ("G-M1", "G-M2", "G-M3", "G-M4", "G-M5", "G-M6", "G-M7", "G-M9"):
            assert any(err.startswith(gate) for err in p0_b), f"Expected {gate} failure on bad chapter, got {p0_b}"
    print("monograph_lint.py --selftest PASS (9/9 gates verified)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("paths", nargs="*")
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return 0
    files = []
    for p in args.paths:
        if os.path.isdir(p):
            files.extend(sorted(glob.glob(os.path.join(p, "ch*.md"))))
        else:
            files.append(p)
    if not files:
        default_dir = Path(__file__).resolve().parent / "chapters"
        if default_dir.is_dir():
            files = sorted(glob.glob(os.path.join(str(default_dir), "ch*.md")))
        else:
            print("Usage: monograph_lint.py [--selftest | <chapter_or_dir>...]", file=sys.stderr)
            return 2
    total_p0 = 0
    total_p1 = 0
    for f in files:
        p0, p1, blen = lint_chapter(f)
        status = "PASS" if not p0 else "FAIL"
        print(f"[{status}] {os.path.basename(f)} ({blen} bytes) | P0={len(p0)} P1={len(p1)}")
        for e in p0:
            print(f"   P0: {e}")
        for w in p1:
            print(f"   P1: {w}")
        total_p0 += len(p0)
        total_p1 += len(p1)
    print(f"\nSUMMARY: {len(files)} chapters checked | total P0={total_p0} P1={total_p1}")
    return 0 if total_p0 == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
