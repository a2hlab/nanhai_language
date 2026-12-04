#!/usr/bin/env python3
"""
NanHai Cross-OS Bridging Monograph — 3D Vintage Green Chalkboard Static Book Compiler
Zero external dependencies (pure Python 3.9+ standard library).

Reads:
  - Master outline: ../CROSS_OS_BRIDGING_MONOGRAPH_OUTLINE.md
  - Chapters:       ./chapters/ch*.md (auto-discovers ch01..ch24 as they land)
  - Appendices:     ./appendices/appendix-*.md (auto-discovers A..D as they land)
  - 16 3D Plates:   Plate 01-03 from nanhai_language/docs/assets/ + Plate 04-16 from ./plates/
  - 3 Anim SVGs:    anim-01..03 from nanhai_language/docs/assets/

Emits into ./html/:
  - index.html          (Full 5-Volume interactive bookshelf, tensor overview, search & featured plates)
  - gallery.html        (All 16 3D Green Chalkboard Plates + 3 Animated SVGs with Lightbox & filters)
  - outline.html        (Full Master Syllabus rendered on 3D Green Chalkboard)
  - ch01.html..ch24.html (Each landed chapter with top-mounted 3D Plates, sidebar TOC, offline Mermaid SVG)
  - appendix-a..d.html  (Each landed appendix)
  - assets/             (plate-01..16.jpg, anim-01..03.svg, chalkboard.css, chalkboard.js, search-index.js)

Usage:
  python3 build_chalkboard_book.py                  # Fast relative assets/ build (default)
  python3 build_chalkboard_book.py --embed-images   # Self-contained base64 image embedding mode
"""

from __future__ import annotations

import argparse
import base64
import datetime
import html as html_lib
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Paths (relative to this script — never leaked into generated HTML!)
# ---------------------------------------------------------------------------

MONOGRAPH_DIR = Path(__file__).resolve().parent
REPO_PARENT = MONOGRAPH_DIR.parent
OUTLINE_PATH = (
    MONOGRAPH_DIR / "MONOGRAPH_OUTLINE.md"
    if (MONOGRAPH_DIR / "MONOGRAPH_OUTLINE.md").exists()
    else REPO_PARENT / "CROSS_OS_BRIDGING_MONOGRAPH_OUTLINE.md"
)
CHAPTERS_DIR = MONOGRAPH_DIR / "chapters"
APPENDICES_DIR = MONOGRAPH_DIR / "appendices"
PLATES_LOCAL_DIR = MONOGRAPH_DIR / "plates"
PUB_ASSETS_DIR = (
    REPO_PARENT / "docs" / "assets"
    if (REPO_PARENT / "docs" / "assets").is_dir()
    else MONOGRAPH_DIR / "plates"
)
DEFAULT_OUT_DIR = (
    REPO_PARENT / "docs" / "monograph"
    if (REPO_PARENT / "docs").is_dir()
    else MONOGRAPH_DIR / "html"
)


# ---------------------------------------------------------------------------
# Master Monograph Syllabus Metadata (5 Volumes · 24 Chapters · 4 Appendices · 16 Plates)
# ---------------------------------------------------------------------------

VOLUMES: List[Dict[str, Any]] = [
    {
        "id": "V1",
        "num": "第一卷",
        "title": "第一性原理、形式化语言与四重完备性定理",
        "subtitle": "50 年纯理论不变量（完全独立于具体商业 OS 版本）",
        "pill_class": "pill-p1",
        "chapters": [1, 2, 3, 4],
    },
    {
        "id": "V2",
        "num": "第二卷",
        "title": "五十年历史谱系与十二大开源项目源码解剖",
        "subtitle": "经典系统史实证（1970s–2026）：六大历史范式与七大历史铁律",
        "pill_class": "pill-p2",
        "chapters": [5, 6, 7, 8, 9],
    },
    {
        "id": "V3",
        "num": "第三卷",
        "title": "横切六大正交维度专论（Q₁–Q₆）",
        "subtitle": "严格两两正交的六大横切科学维度，绝不混杂",
        "pill_class": "pill-p1",
        "chapters": [10, 11, 12, 13, 14, 15],
    },
    {
        "id": "V4",
        "num": "第四卷",
        "title": "设计模式体系与 AI Agent 时代桥接工程学",
        "subtitle": "13 模式 + 12 惯用法 + bridge_lint + Design Swarm + Batch Train + OLP v3",
        "pill_class": "pill-p2",
        "chapters": [16, 17, 18],
    },
    {
        "id": "V5",
        "num": "第五卷",
        "title": "纵切五大正交子系统端到端实证（S₁–S₅）",
        "subtitle": "Android 17.0.0_r1 ⇝ OpenHarmony 7.0.0.39（每章按 Q₁–Q₆ 六维正交检核）",
        "pill_class": "pill-p3",
        "chapters": [19, 20, 21, 22, 23, 24],
    },
]

CHAPTER_META: Dict[int, Dict[str, Any]] = {
    1:  {"title": "第 1 章　跨操作系统桥接的本体论", "en": "Ontology of Cross-OS Bridging", "vol": "V1", "plates": [1]},
    2:  {"title": "第 2 章　语义等价、双神谕裁决与三元边界公设", "en": "Equivalence & Boundary Axioms", "vol": "V1", "plates": [11, 1]},
    3:  {"title": "第 3 章　四维正交失配空间与形式化桥接语言", "en": "4D Space & Bridge Language", "vol": "V1", "plates": [4, 1]},
    4:  {"title": "第 4 章　组合代数、失败边界与四重完备性定理", "en": "Composition & Four Completeness Theorems", "vol": "V1", "plates": [4]},
    5:  {"title": "第 5 章　六大历史范式统一谱系与范式迁徙动力学", "en": "Six Historical Paradigms & Pivot Dynamics", "vol": "V2", "plates": [5]},
    6:  {"title": "第 6 章　范式 I & II 源码解剖：Linuxulator、Wine/Proton、Darling、Cygwin", "en": "Paradigms I & II Source Anatomy", "vol": "V2", "plates": [6]},
    7:  {"title": "第 7 章　范式 III & IV 源码解剖：gVisor、Anbox → Waydroid", "en": "Paradigms III & IV Source Anatomy", "vol": "V2", "plates": [7]},
    8:  {"title": "第 8 章　范式 V 源码解剖与闭源系统对照：WSLg、ARCVM、WSA、Rosetta 2", "en": "Paradigm V & Closed-Source Contrasts", "vol": "V2", "plates": [7]},
    9:  {"title": "第 9 章　十二大项目源码综合矩阵与七大历史铁律", "en": "Cross-Project Synthesis & Seven Historical Laws", "vol": "V2", "plates": [5]},
    10: {"title": "第 10 章（Q₁）　功能与语义保真维度", "en": "Q1: Functional & Semantic Fidelity", "vol": "V3", "plates": [8]},
    11: {"title": "第 11 章（Q₂）　安全主权与信任边界维度", "en": "Q2: Security & Sovereignty", "vol": "V3", "plates": [12]},
    12: {"title": "第 12 章（Q₃）　性能、资源与功耗维度", "en": "Q3: Performance, Resource & Power", "vol": "V3", "plates": [8]},
    13: {"title": "第 13 章（Q₄）　可靠性、故障隔离与恢复维度", "en": "Q4: Reliability, Fault Isolation & Recovery", "vol": "V3", "plates": [11]},
    14: {"title": "第 14 章（Q₅）　演进性、宿主侵入度与维护成本维度", "en": "Q5: Evolvability, Invasion & Maintenance", "vol": "V3", "plates": [8]},
    15: {"title": "第 15 章（Q₆）　契约泛化与硬件可移植维度", "en": "Q6: Generalization & Hardware Portability", "vol": "V3", "plates": [14]},
    16: {"title": "第 16 章　十三项架构模式与十二项工程惯用法", "en": "13 Architectural Patterns & 12 Engineering Idioms", "vol": "V4", "plates": [9]},
    17: {"title": "第 17 章　唯一叶子决策树与静态机械校验器（bridge_lint.py）", "en": "Unique-Leaf Decision Tree & Static Mechanical Validator", "vol": "V4", "plates": [10]},
    18: {"title": "第 18 章　AI Agent 时代并行赛马、批量列车与 OLP v3 治理", "en": "Design Swarm, Batch Train & OLP v3 Governance", "vol": "V4", "plates": [3, 16]},
    19: {"title": "第 19 章（S₁）　运行时底座、IPC 总线与文件系统", "en": "S1: Runtime, IPC & VFS Substrate", "vol": "V5", "plates": [13, 8, 12]},
    20: {"title": "第 20 章（S₂）　窗口管理、图形合成与输入交互（WMS 15 项）", "en": "S2: WMS, Graphics & Input", "vol": "V5", "plates": [2, 8, 12]},
    21: {"title": "第 21 章（S₃）　活动、进程与组件生命周期（AMS 10 项）", "en": "S3: AMS & Component Lifecycle", "vol": "V5", "plates": [2, 8, 12]},
    22: {"title": "第 22 章（S₄）　包管理、安装分发与组件解析（PMS 12 项）", "en": "S4: PMS Packaging & Resolution", "vol": "V5", "plates": [2, 8, 12]},
    23: {"title": "第 23 章（S₅）　水平系统服务、多媒体与设备外设", "en": "S5: System Services, Media & Peripherals", "vol": "V5", "plates": [14, 15, 8, 12]},
    24: {"title": "第 24 章　6×5 全域张量真机实验总账与未来五十年十大开放问题", "en": "6x5 Tensor Validation Matrix & Ten Open Problems", "vol": "V5", "plates": [8, 11, 15, 12]},
}

APPENDIX_META: Dict[str, Dict[str, Any]] = {
    "a": {"letter": "A", "title": "附录 A　数学符号表、公理与核心定理总索引", "en": "Notation, Axioms & Theorems Index"},
    "b": {"letter": "B", "title": "附录 B　契约 Schema、bridge_lint.py 规则与 A01–A12 对抗反例集", "en": "Schemas, Lint Rules & A01-A12 Counterexamples"},
    "c": {"letter": "C", "title": "附录 C　全书 16 幅 3D 绿色粉笔黑板教学彩版权威图录", "en": "16 3D Chalkboard Plates Catalog"},
    "d": {"letter": "D", "title": "附录 D　一手开源代码仓、证据分级清单与经典参考文献", "en": "Upstream Source Repositories & Bibliography"},
}

PLATES_META: List[Dict[str, Any]] = [
    {"num": 1,  "file": "plate-01-x-to-y-4d-towers.jpg",             "vol": "V1", "chapters": [1, 2],                         "title": "Plate 01 · 双子塔本体论、四原语与 1D–4D 渐进连廊全景图", "caption": "左右双子塔立面刻画源系统 𝒳 与宿主系统 𝒴，中间以四级渐进空中连廊具象 1D(X)、2D(Y)、3D(Z 绿蓝红隔离) 与 4D(T 时序回收)，出入口张贴 7-Gate 门禁封条。"},
    {"num": 2,  "file": "plate-02-wms-ams-pms-3d.jpg",               "vol": "V5", "chapters": [20, 21, 22],                   "title": "Plate 02 · 范式 VI 单栈原生共存：PMS → AMS → WMS 三域立体协同剖面", "caption": "等轴测三层立体架构呈现 PMS 包解析与签名链、AMS 生命周期与 HB-04 死亡回收、WMS 原生共享 Surface 消除双合成器税的权威启动与零补丁协同拓扑。"},
    {"num": 3,  "file": "plate-03-swarm-and-batch-train.jpg",        "vol": "V4", "chapters": [18],                           "title": "Plate 03 · AI Agent 时代 Design Swarm 赛马与 Batch Train [S1..S7] 切片列车轨图", "caption": "隔离 worktree 多路架构 PoC 并行赛马择优，下半部绘制 [S1..S7] 批量切片列车（切片成员编号）、单切片隔离验真门及异常触发的 Bisect 二分故障侧线。"},
    {"num": 4,  "file": "plate-04-four-completeness-and-108-cube.jpg","vol": "V1", "chapters": [3, 4, 2],                      "title": "Plate 04 · 108 格全分区立方体与四重完备性总锁链（R ∧ D ∧ I ∧ V）", "caption": "3×4×3×3 立体粉笔魔方精确分区（24 主权红区非法格 + 8 状态矛盾格 + 18 标准模板 A–G + 58 条件合法格），右侧串联 R/D/I/V 四重锁链与双神谕交换图。"},
    {"num": 5,  "file": "plate-05-six-historical-paradigms.jpg",     "vol": "V2", "chapters": [5, 9],                         "title": "Plate 05 · 五十年六大历史范式切面谱系、五次大迁徙与七大历史铁律相图", "caption": "沿 L₁→L₅ 切面深度纵轴并列展示范式 I–VI 堆叠剖面，串联五次历史大迁徙（WSL1→WSL2、Darling、Anbox→Waydroid、ARC++→ARCVM、WSA→范式 VI）及帕累托前沿。"},
    {"num": 6,  "file": "plate-06-paradigms-1-2-anatomy.jpg",        "vol": "V2", "chapters": [6],                            "title": "Plate 06 · 范式 I & II 源码解剖：Linuxulator、Wine/ntsync、Darling 与 Cygwin", "caption": "四象限源码剖面对比 FreeBSD linux_sysvec.c 树内直调、Wine /dev/ntsync 热路径旁路、Darling libdarlingserver_duct_tape.a 微线程核与 Cygwin fork.cc 复制税。"},
    {"num": 7,  "file": "plate-07-paradigms-3-5-anatomy.jpg",        "vol": "V2", "chapters": [7, 8],                         "title": "Plate 07 · 范式 III–V 源码剖析：gVisor 纵深沙箱、Waydroid 零拷贝与虚拟化壳", "caption": "并列刻画 gVisor Sentry+Gofer 9P 权限剥离双进程、Anbox emugl vs Waydroid wayland-hwc.cpp 零拷贝 DMA-BUF 分水岭，以及范式 V（WSLg/ARCVM）半虚拟化显示管线。"},
    {"num": 8,  "file": "plate-08-6d-5s-orthogonal-tensor.jpg",      "vol": "V3", "chapters": [10, 12, 14, 19, 20, 21, 22, 23, 24], "title": "Plate 08 · Q₆ ⊗ S₅ 30 格正交张量魔方（6D × 5S Orthogonal Tensor）", "caption": "3D 六行五列立体正交张量魔方展开横轴五大纵切子系统（S1 IPC / S2 WMS / S3 AMS / S4 PMS / S5 Svc）与纵轴六大横切正交维度（Q1–Q6）的 30 格直积结构，构成第三卷与第五卷总锚点。"},
    {"num": 9,  "file": "plate-09-patterns-and-idioms.jpg",          "vol": "V4", "chapters": [16],                           "title": "Plate 09 · 十三项架构模式权威四簇图谱（P-01–P-13）× 十二项工程惯用法（HB-01–HB-12）", "caption": "按权威冻结真源（spec/03 v3.0.0）四簇排布十三项主架构模式：Translate (P-01, P-02, P-11)、Surface & Lease (P-03..P-06)、Sync & Gate (P-07, P-09, P-10, P-12, P-13) 与珊瑚红 Refuse (P-08)，底栏并列 HB-01..HB-12。"},
    {"num": 10, "file": "plate-10-decision-tree-and-lint.jpg",       "vol": "V4", "chapters": [17],                           "title": "Plate 10 · 唯一叶五步模式选型决策树与 bridge_lint.py 12 类对抗拦截闸门", "caption": "自顶向下绘制严格唯一叶五步判定树，底部以机械齿轮闸门呈现 bridge_lint.py 对 A01–A12 对抗绕过与 Rule 5 UNEXPECTED_UID 的硬拦截。"},
    {"num": 11, "file": "plate-11-dual-oracle-and-control.jpg",      "vol": "V3", "chapters": [2, 13, 24],                    "title": "Plate 11 · 双神谕裁决台、同机 3×3 零回归矩阵与 G3↔G7 故障注入实验台", "caption": "活体原生源神谕 × 宿主独立纯源侧探针天平比对、同序列号 A/B/C/A' 三组回访零回归棋盘与 SIGKILL/安全页抢占/越权 UID 故障注入波形。"},
    {"num": 12, "file": "plate-12-security-sovereignty.jpg",         "vol": "V3", "chapters": [11, 19, 20, 21, 22, 23, 24],   "title": "Plate 12 · 安全主权红线（Z3 Refuse）与 AccessToken / UID Check 窄门防线", "caption": "左侧 Guest X、右侧 Host Root Y：珊瑚红反弹箭刻画 Z3 Refuse 宪法级主权拒收、铁栏守护 TEE / MDM / Multi-User 不可让渡核，中置 AccessToken 与 UID Check 盾牌窄门。"},
    {"num": 13, "file": "plate-13-runtime-ipc-vfs.jpg",              "vol": "V5", "chapters": [19],                           "title": "Plate 13 · S₁ 执行底座剖面：双 ABI 运行时隔离、Binder↔OH IPC 与 VFS 沙箱", "caption": "立体剖开 ART/Bionic vs musl/ArkRuntime 符号隔离舱，呈现 Binder Parcel/fd/Ashmem 到 OH IPC/SAMGR 的零拷贝凭证单调传递链路与跨沙箱路径防穿越护栏。"},
    {"num": 14, "file": "plate-14-batch-and-hw-split.jpg",           "vol": "V5", "chapters": [15, 23],                       "title": "Plate 14 · 水平服务批产与硬件剥离分流（Batch & HW Split）", "caption": "铁路道岔分流：上轨 HW-Agnostic (85% 示意，differences-69.json 精确全集 58/69=84.1%、S₅ 中 25/32=78.1%) 承载 N-01/N-05/S-03 批量快车道；下轨 HW-Sensitive (11/69=15.9%) 指向 GPU/Codec 逐芯独立实证舱。"},
    {"num": 15, "file": "plate-15-69-gap-terrain-map.jpg",           "vol": "V5", "chapters": [23, 24],                       "title": "Plate 15 · 69 项跨系统差异全域地形图（69-Gap Terrain Map）", "caption": "五座等轴测立体金字塔全景呈现 differences-69.json 全局 69 项差异五域数量分布：WMS 15、AMS 10、PMS 12、Sys 20（微件/剪贴板 10 + 通知/调度 10）与 Media 12。"},
    {"num": 16, "file": "plate-16-outer-inner-loop.jpg",             "vol": "V4", "chapters": [18],                           "title": "Plate 16 · OLP v3 外内环对抗治理双环架构与代推权分离闭环", "caption": "上环描绘强模型外环（读板→原子派单→隔离 worktree 独立防赝品复验→署名采认与代推权），下环描绘高吞吐内环只 commit 不 push 契约与黑板双哨监控。"},
    {"num": 17, "file": "plate-17-bridge-codegen-compiler.jpg",      "vol": "V4", "chapters": [16, 17],                       "title": "Plate 17 · BridgeLanguage v5.0 编译器与代码生成流水线（Codegen Pipeline）", "caption": "五级 3D 工业流水线呈现 req.yaml+proof.json 经 bridge_lint(61/61) 与 bridge_codegen.py 编译生成 -fno-exceptions C++17 桥、HB-06.S1 dlopen 路径守卫（拒绝 '..' 与控制字节）与 HB-12 契约预言机单测，再过 G4A 静态构建闭包门禁（非真机 HIL）。"},
    {"num": 18, "file": "plate-18-bounded-pull-factory.jpg",         "vol": "V4", "chapters": [18],                           "title": "Plate 18 · 有界拉取式软件工厂与五词 Fail-Closed 熔断机制", "caption": "顶层外环控制面签发 ≤48h 且钉死 SHA-256 的 GO-<epoch>.json，经 lockctl Spawn-Gate 放行批量队列与 C522 独立双审（图中具体模型名与 CANDIDATES.tsv 属当代工程实例示意），右侧五词 fail-closed 熔断器遇连败或 R1 红灯自动熔断上浮专项 Swarm。"},
    {"num": 19, "file": "plate-19-zero-system-server-manifesto.jpg", "vol": "V1", "chapters": [1, 5, 11],                     "title": "Plate 19 · 零 Android system_server 第一性原理对比宣言（范式 VI）", "caption": "左侧双脑容器/微虚机（保留第二套 system_server + SurfaceFlinger）承受双合成延迟、常驻内存税与双 TCB 攻击面；右侧零系统服务单主权架构通过有界契约桥直通鸿蒙单一真源控制面与 Rosen 单合成器。"},
]

ANIM_SVGS: List[Dict[str, str]] = [
    {"id": "anim-01", "file": "anim-01-x-to-y-4d.svg",         "title": "动态演示 01 · 永恒原语 𝒳 ⇝ 𝒴 与 1D–4D 双子塔连廊动画", "desc": "纯 CSS SVG 演示请求穿越 1D–4D 连廊及触发 Z3 主权红线短路拒收。"},
    {"id": "anim-02", "file": "anim-02-wms-ams-pms-3d.svg",    "title": "动态演示 02 · WMS 15 / AMS 10 / PMS 12 三维协同与 SG-1..5 护栏", "desc": "纯 CSS SVG 演示父窗负 z-order 挖洞、D_B 死亡清理与安装期 ACL 门控。"},
    {"id": "anim-03", "file": "anim-03-batch-train-bisect.svg","title": "动态演示 03 · 受控 Swarm 赛马、Batch Train 与 [S4] 单片复现二分", "desc": "纯 CSS SVG 演示受控对照赛马、不可变列车与 [S4] 单片复现 Auto-Bisect。"},
]


# ---------------------------------------------------------------------------
# Offline Unicode Mathematical Chalk Typesetter (Zero MathJax CDN required!)
# ---------------------------------------------------------------------------

CAL_MAP = {
    "A": "𝒜", "B": "ℬ", "C": "𝒞", "D": "𝒟", "E": "ℰ", "F": "ℱ", "G": "𝒢",
    "H": "ℋ", "I": "ℐ", "J": "𝒥", "K": "𝒦", "L": "ℒ", "M": "ℳ", "N": "𝒩",
    "O": "𝒪", "P": "𝒫", "Q": "𝒬", "R": "ℛ", "S": "𝒮", "T": "𝒯", "U": "𝒰",
    "V": "𝒱", "W": "𝒲", "X": "𝒳", "Y": "𝒴", "Z": "𝒵",
}
BB_MAP = {"N": "ℕ", "Z": "ℤ", "Q": "ℚ", "R": "ℝ", "C": "ℂ", "P": "ℙ", "E": "𝔼"}

LATEX_TOKENS: List[Tuple[str, str]] = [
    (r"\\Longleftrightarrow", "⟺"), (r"\\Longrightarrow", "⟹"), (r"\\Longleftarrow", "⟸"),
    (r"\\Leftrightarrow", "⇔"), (r"\\Rightarrow", "⇒"), (r"\\Leftarrow", "⇐"),
    (r"\\longrightarrow", "⟶"), (r"\\longleftarrow", "⟵"), (r"\\leftrightarrow", "↔"),
    (r"\\rightharpoonup", "⇀"), (r"\\hookrightarrow", "↪"), (r"\\not\\hookrightarrow", "⊄"),
    (r"\\leadsto", "⇝"), (r"\\mapsto", "↦"), (r"\\xrightarrow\{[^}]*\}", "→"),
    (r"\\to\b", "→"), (r"\\rightarrow", "→"), (r"\\leftarrow", "←"),
    (r"\\iff\b", "⟺"), (r"\\implies\b", "⟹"),
    (r"\\bigsqcup", "⨆"), (r"\\sqcup", "⊔"), (r"\\bigcup", "⋃"), (r"\\bigcap", "⋂"),
    (r"\\subseteq", "⊆"), (r"\\subset", "⊂"), (r"\\supseteq", "⊇"), (r"\\supset", "⊃"),
    (r"\\notin", "∉"), (r"\\in\b", "∈"), (r"\\emptyset", "∅"), (r"\\varnothing", "∅"),
    (r"\\forall", "∀"), (r"\\exists", "∃"), (r"\\neg\b", "¬"), (r"\\land\b", "∧"), (r"\\lor\b", "∨"),
    (r"\\otimes", "⊗"), (r"\\oplus", "⊕"), (r"\\times", "×"), (r"\\cdot", "·"), (r"\\circ", "∘"),
    (r"\\parallel", "∥"), (r"\\perp", "⊥"), (r"\\bot\b", "⊥"), (r"\\top\b", "⊤"),
    (r"\\preceq", "⪯"), (r"\\succeq", "⪰"), (r"\\approx", "≈"), (r"\\equiv", "≡"),
    (r"\\neq\b", "≠"), (r"\\ne\b", "≠"), (r"\\leq\b", "≤"), (r"\\le\b", "≤"),
    (r"\\geq\b", "≥"), (r"\\ge\b", "≥"), (r"\\ll\b", "≪"), (r"\\gg\b", "≫"),
    (r"\\infty", "∞"), (r"\\pm\b", "±"), (r"\\cup\b", "∪"), (r"\\cap\b", "∩"), (r"\\setminus", "∖"),
    (r"\\dots", "…"), (r"\\ldots", "…"), (r"\\cdots", "⋯"), (r"\\blacksquare", "■"),
    (r"\\langle", "⟨"), (r"\\rangle", "⟩"), (r"\\lceil", "⌈"), (r"\\rceil", "⌉"),
    (r"\\lfloor", "⌊"), (r"\\rfloor", "⌋"),
    (r"\\alpha\b", "α"), (r"\\beta\b", "β"), (r"\\gamma\b", "γ"), (r"\\delta\b", "δ"),
    (r"\\epsilon\b", "ε"), (r"\\varepsilon\b", "ε"), (r"\\zeta\b", "ζ"), (r"\\eta\b", "η"),
    (r"\\theta\b", "θ"), (r"\\lambda\b", "λ"), (r"\\mu\b", "μ"), (r"\\nu\b", "ν"),
    (r"\\xi\b", "ξ"), (r"\\pi\b", "π"), (r"\\rho\b", "ρ"), (r"\\sigma\b", "σ"),
    (r"\\tau\b", "τ"), (r"\\phi\b", "φ"), (r"\\varphi\b", "φ"), (r"\\psi\b", "ψ"), (r"\\omega\b", "ω"),
    (r"\\Gamma\b", "Γ"), (r"\\Delta\b", "Δ"), (r"\\Theta\b", "Θ"), (r"\\Lambda\b", "Λ"),
    (r"\\Pi\b", "Π"), (r"\\Sigma\b", "Σ"), (r"\\Phi\b", "Φ"), (r"\\Psi\b", "Ψ"), (r"\\Omega\b", "Ω"),
    (r"\\sum\b", "∑"), (r"\\prod\b", "∏"), (r"\\partial\b", "∂"), (r"\\nabla\b", "∇"),
    (r"\\sim\b", "∼"), (r"\\simeq", "≃"), (r"\\cong", "≅"), (r"\\models", "⊨"), (r"\\vdash", "⊢"),
    (r"\\;", " "), (r"\\,", " "), (r"\\:", " "), (r"\\quad", "  "), (r"\\qquad", "    "),
    (r"\\!", ""), (r"\\left\s*", ""), (r"\\right\s*", ""),
    (r"\\big\s*", ""), (r"\\Big\s*", ""), (r"\\bigg\s*", ""), (r"\\Bigg\s*", ""),
    (r"\\\{", "{"), (r"\\\}", "}"), (r"\\_", "_"), (r"\\%", "%"),
]


def _extract_braced(s: str, start: int) -> Tuple[str, int]:
    """Extract balanced {...} starting at s[start] == '{'."""
    depth = 0
    i = start
    n = len(s)
    while i < n:
        ch = s[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return s[start + 1 : i], i + 1
        i += 1
    return s[start + 1 :], n


def _replace_cmd_1arg(s: str, cmd: str, fn) -> str:
    out = []
    i = 0
    needle = "\\" + cmd + "{"
    n = len(s)
    while i < n:
        idx = s.find(needle, i)
        if idx == -1:
            out.append(s[i:])
            break
        out.append(s[i:idx])
        inner, nxt = _extract_braced(s, idx + len(cmd) + 1)
        out.append(fn(inner))
        i = nxt
    return "".join(out)


def _replace_underbrace(s: str) -> str:
    out = []
    i = 0
    needle = "\\underbrace{"
    n = len(s)
    while i < n:
        idx = s.find(needle, i)
        if idx == -1:
            out.append(s[i:])
            break
        out.append(s[i:idx])
        body, nxt = _extract_braced(s, idx + len("\\underbrace"))
        label = ""
        if nxt < n and s[nxt] == "_":
            if nxt + 1 < n and s[nxt + 1] == "{":
                label, nxt = _extract_braced(s, nxt + 1)
            elif nxt + 1 < n:
                label = s[nxt + 1]
                nxt += 2
        body_r = render_math_expr(body, escape=False)
        lbl_r = render_math_expr(label, escape=False) if label else ""
        if lbl_r:
            out.append(f'<span class="math-ub"><span class="math-ub-top">{body_r}</span><span class="math-ub-lbl">{lbl_r}</span></span>')
        else:
            out.append(body_r)
        i = nxt
    return "".join(out)


def _replace_frac(s: str) -> str:
    out = []
    i = 0
    needle = "\\frac{"
    n = len(s)
    while i < n:
        idx = s.find(needle, i)
        if idx == -1:
            out.append(s[i:])
            break
        out.append(s[i:idx])
        num, nxt = _extract_braced(s, idx + len("\\frac"))
        if nxt < n and s[nxt] == "{":
            den, nxt = _extract_braced(s, nxt)
            out.append(f'<span class="math-frac"><span>{render_math_expr(num, escape=False)}</span><span class="math-frac-den">{render_math_expr(den, escape=False)}</span></span>')
        else:
            out.append(render_math_expr(num, escape=False))
        i = nxt
    return "".join(out)


def render_math_expr(expr: str, escape: bool = True) -> str:
    s = expr.strip()
    if escape:
        s = html_lib.escape(s)

    # Structural macros first
    if "\\underbrace{" in s:
        s = _replace_underbrace(s)
    if "\\frac{" in s:
        s = _replace_frac(s)

    # Font macros
    s = _replace_cmd_1arg(s, "mathcal", lambda x: "".join(CAL_MAP.get(c, c) for c in x))
    s = _replace_cmd_1arg(s, "mathbb", lambda x: "".join(BB_MAP.get(c, c) for c in x))
    s = _replace_cmd_1arg(s, "mathbf", lambda x: f"<strong>{x}</strong>")
    s = _replace_cmd_1arg(s, "boldsymbol", lambda x: f"<strong>{x}</strong>")
    s = _replace_cmd_1arg(s, "mathrm", lambda x: f'<span class="math-rm">{x}</span>')
    s = _replace_cmd_1arg(s, "text", lambda x: f'<span class="math-rm">{x}</span>')
    s = _replace_cmd_1arg(s, "operatorname", lambda x: f'<span class="math-rm">{x}</span>')
    s = _replace_cmd_1arg(s, "hat", lambda x: f"{x}\u0302")
    s = _replace_cmd_1arg(s, "bar", lambda x: f"{x}\u0304")
    s = _replace_cmd_1arg(s, "tilde", lambda x: f"{x}\u0303")
    s = _replace_cmd_1arg(s, "vec", lambda x: f"{x}\u20d7")

    # Replace LaTeX operator/symbol tokens
    for pat, repl in LATEX_TOKENS:
        s = re.sub(pat, repl, s)

    # Subscripts & superscripts (balanced braces first, then single char)
    def _sub_sup(txt: str) -> str:
        res = []
        i = 0
        n = len(txt)
        while i < n:
            ch = txt[i]
            if ch in ("_", "^") and i + 1 < n:
                tag = "sub" if ch == "_" else "sup"
                if txt[i + 1] == "{":
                    inner, nxt = _extract_braced(txt, i + 1)
                    res.append(f"<{tag}>{_sub_sup(inner)}</{tag}>")
                    i = nxt
                    continue
                elif re.match(r"[A-Za-z0-9*+'′\-]", txt[i + 1]):
                    res.append(f"<{tag}>{txt[i + 1]}</{tag}>")
                    i += 2
                    continue
            res.append(ch)
            i += 1
        return "".join(res)

    s = _sub_sup(s)
    # Clean any stray unmatched braces around simple groups while keeping HTML tags intact
    s = re.sub(r"\\([a-zA-Z]+)", r"\1", s)
    return s


# ---------------------------------------------------------------------------
# Pure-Stdlib Academic Markdown -> 3D Chalkboard HTML Converter
# ---------------------------------------------------------------------------

EVIDENCE_BADGES = {
    "[AXIOMATIC_PROOF]": '<span class="ev-tag ev-demo">AXIOMATIC_PROOF</span>',
    "[LOCAL_TREE_VERIFIED]": '<span class="ev-tag ev-lint">LOCAL_TREE_VERIFIED</span>',
    "[UPSTREAM_PUBLIC_REPO_VERIFIED]": '<span class="ev-tag ev-src">UPSTREAM_PUBLIC_REPO_VERIFIED</span>',
    "[DOCUMENTATION_ONLY]": '<span class="ev-tag ev-coral">DOCUMENTATION_ONLY</span>',
}


def render_inline(text: str) -> str:
    """Render inline markdown: code spans, inline math $...$, bold, italic, links, evidence badges."""
    placeholders: List[str] = []

    def stash(html_frag: str) -> str:
        key = f"\x00PH{len(placeholders)}\x00"
        placeholders.append(html_frag)
        return key

    # 1. Inline code spans (`...`)
    def repl_code(m: re.Match) -> str:
        raw = m.group(1)
        if raw in EVIDENCE_BADGES:
            return stash(EVIDENCE_BADGES[raw])
        return stash(f"<code>{html_lib.escape(raw)}</code>")

    s = re.sub(r"`([^`]+)`", repl_code, text)

    # 2. Inline math ($...$) — avoid currency like $5 or $100 followed by space/digit only
    def repl_math(m: re.Match) -> str:
        inner = m.group(1)
        return stash(f'<span class="math-inline">{render_math_expr(inner)}</span>')

    s = re.sub(r"(?<!\\)\$(?!\s)([^$\n]+?)(?<!\s)\$", repl_math, s)

    # 3. Markdown images ![alt](url) and links [text](url)
    def repl_img(m: re.Match) -> str:
        alt = html_lib.escape(m.group(1))
        src = html_lib.escape(m.group(2))
        return stash(f'<img src="{src}" alt="{alt}" class="inline-plate">')

    def repl_link(m: re.Match) -> str:
        lbl = render_inline(m.group(1))
        href = html_lib.escape(m.group(2))
        return stash(f'<a href="{href}">{lbl}</a>')

    s = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", repl_img, s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, s)

    # Escape remaining HTML
    s = html_lib.escape(s)

    # 4. Bare evidence badges in prose
    for token, badge in EVIDENCE_BADGES.items():
        esc_tok = html_lib.escape(token)
        if esc_tok in s:
            s = s.replace(esc_tok, stash(badge))

    # 5. Bold + Italic, Bold, Italic
    s = re.sub(r"\*\*\*([^*]+)\*\*\*", r"<strong><em>\1</em></strong>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", s)

    # Restore stashed HTML fragments
    for idx, frag in enumerate(placeholders):
        s = s.replace(f"\x00PH{idx}\x00", frag)
    return s


def _slugify(text: str, seen: Dict[str, int]) -> str:
    clean = re.sub(r"[^\w\u4e00-\u9fff]+", "-", text.lower()).strip("-")
    if not clean:
        clean = "sec"
    cnt = seen.get(clean, 0)
    seen[clean] = cnt + 1
    return clean if cnt == 0 else f"{clean}-{cnt}"


def render_markdown(md: str) -> Tuple[str, List[Dict[str, str]], List[int]]:
    """
    Convert Markdown to 3D chalkboard HTML.
    Returns (html_body, toc_entries[{id, level, text}], detected_plate_numbers).
    """
    lines = md.splitlines()
    n = len(lines)
    i = 0
    out: List[str] = []
    toc: List[Dict[str, str]] = []
    seen_slugs: Dict[str, int] = {}
    plate_nums: List[int] = []

    # Scan top 25 lines for anchored Plate XX references
    for head_line in lines[:25]:
        for pm in re.finditer(r"Plate\s+0?(\d{1,2})\b", head_line):
            pnum = int(pm.group(1))
            if 1 <= pnum <= 16 and pnum not in plate_nums:
                plate_nums.append(pnum)

    mermaid_counter = 0

    while i < n:
        line = lines[i]
        stripped = line.strip()

        # Blank line
        if not stripped:
            i += 1
            continue

        # Horizontal rule
        if re.fullmatch(r"(-{3,}|\*{3,}|_{3,})", stripped):
            out.append('<hr class="chalk-hr">')
            i += 1
            continue

        # Display math block $$ ... $$
        if stripped.startswith("$$"):
            if stripped.endswith("$$") and len(stripped) > 4:
                expr = stripped[2:-2]
                i += 1
            else:
                buf = [stripped[2:]]
                i += 1
                while i < n and not lines[i].strip().endswith("$$"):
                    buf.append(lines[i])
                    i += 1
                if i < n:
                    buf.append(lines[i].strip()[:-2])
                    i += 1
                expr = "\n".join(buf)
            out.append(f'<div class="formula-box">{render_math_expr(expr)}</div>')
            continue

        # Fenced code block (``` or ````)
        fm = re.match(r"^(`{3,})(\S*)", stripped)
        if fm:
            fence = fm.group(1)
            lang = fm.group(2).lower()
            i += 1
            buf = []
            while i < n and not lines[i].strip().startswith(fence):
                buf.append(lines[i])
                i += 1
            if i < n:
                i += 1
            code_txt = "\n".join(buf)
            if lang == "mermaid":
                mermaid_counter += 1
                mid = f"mmd-{mermaid_counter}"
                esc_code = html_lib.escape(code_txt)
                out.append(
                    f'<div class="mermaid-chalk-wrap" data-mermaid-id="{mid}">'
                    f'<div class="mermaid-bar">'
                    f'<span class="ev-tag ev-src">3D 粉笔拓扑图（离线内置 SVG 渲染）</span>'
                    f'<button type="button" class="btn btn-sm mmd-toggle-btn" data-target="{mid}">查看 Mermaid 源码</button>'
                    f'</div>'
                    f'<div class="mermaid-svg-host" id="{mid}-svg"></div>'
                    f'<pre class="mermaid-src" id="{mid}-src" style="display:none">{esc_code}</pre>'
                    f'</div>'
                )
            else:
                lang_badge = f'<div class="code-lang">{html_lib.escape(lang)}</div>' if lang else ""
                out.append(f'<div class="code-wrap">{lang_badge}<pre><code>{html_lib.escape(code_txt)}</code></pre></div>')
            continue

        # Headings (# .. ####)
        hm = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if hm:
            lvl = len(hm.group(1))
            raw_title = hm.group(2).strip()
            clean_math_title = re.sub(r"\$([^$\n]+)\$", lambda m: re.sub(r"<[^>]+>", "", render_math_expr(m.group(1), escape=False)), raw_title)
            plain_title = re.sub(r"`[^`]+`|\[[A-Z_]+\]|\*", "", clean_math_title).strip()
            slug = _slugify(plain_title, seen_slugs)
            out.append(f'<h{lvl} id="{slug}">{render_inline(raw_title)}</h{lvl}>')
            if lvl in (2, 3):
                toc.append({"id": slug, "level": str(lvl), "text": plain_title})
            i += 1
            continue

        # Blockquote (> ...)
        if stripped.startswith(">"):
            bq_lines = []
            while i < n and lines[i].strip().startswith(">"):
                bq_lines.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            inner_html = "<br>".join(render_inline(x) for x in bq_lines if x.strip())
            out.append(f'<blockquote class="chalk-quote">{inner_html}</blockquote>')
            continue

        # GFM Table (| ... | followed by | --- |)
        if "|" in stripped and i + 1 < n and re.match(r"^\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)+\|?$", lines[i + 1].strip()):
            def split_row(r: str) -> List[str]:
                r = r.strip()
                if r.startswith("|"):
                    r = r[1:]
                if r.endswith("|"):
                    r = r[:-1]
                # Split on unescaped pipe outside inline code
                cells, cur, in_code = [], [], False
                for idx_c, ch in enumerate(r):
                    if ch == "`":
                        in_code = not in_code
                    if ch == "|" and not in_code and (idx_c == 0 or r[idx_c - 1] != "\\"):
                        cells.append("".join(cur).strip())
                        cur = []
                    else:
                        cur.append(ch)
                cells.append("".join(cur).strip())
                return cells

            headers = split_row(lines[i])
            i += 2  # skip header + separator
            rows = []
            while i < n and "|" in lines[i].strip() and lines[i].strip():
                rows.append(split_row(lines[i]))
                i += 1
            th_html = "".join(f"<th>{render_inline(c)}</th>" for c in headers)
            tr_html = "".join(
                "<tr>" + "".join(f"<td>{render_inline(c)}</td>" for c in row) + "</tr>"
                for row in rows
            )
            out.append(f'<div class="table-wrap"><table><thead><tr>{th_html}</tr></thead><tbody>{tr_html}</tbody></table></div>')
            continue

        # Unordered list (- / * ) or Ordered list (1. )
        ul_m = re.match(r"^(\s*)([-*])\s+(.*)$", line)
        ol_m = re.match(r"^(\s*)(\d+)\.\s+(.*)$", line)
        if ul_m or ol_m:
            is_ol = ol_m is not None
            tag = "ol" if is_ol else "ul"
            items_html: List[str] = []
            while i < n:
                cur_line = lines[i]
                if not cur_line.strip():
                    break
                m_item = re.match(r"^\s*\d+\.\s+(.*)$", cur_line) if is_ol else re.match(r"^\s*[-*]\s+(.*)$", cur_line)
                if m_item:
                    items_html.append(render_inline(m_item.group(1)))
                    i += 1
                elif cur_line.startswith("  ") and items_html:
                    # Continuation or sub-bullet
                    sub_txt = cur_line.strip()
                    if sub_txt.startswith("- ") or sub_txt.startswith("* "):
                        items_html[-1] += f'<div class="sub-item">• {render_inline(sub_txt[2:])}</div>'
                    else:
                        items_html[-1] += " " + render_inline(sub_txt)
                    i += 1
                else:
                    break
            lis = "".join(f"<li>{it}</li>" for it in items_html)
            out.append(f"<{tag} class=\"chalk-list\">{lis}</{tag}>")
            continue

        # Paragraph (collect consecutive text lines)
        para_lines = [stripped]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith("#")
                or nxt.startswith(">")
                or nxt.startswith("$$")
                or nxt.startswith("```")
                or re.fullmatch(r"(-{3,}|\*{3,}|_{3,})", nxt)
                or re.match(r"^([-*]|\d+\.)\s+", nxt)
                or ("|" in nxt and i + 1 < n and re.match(r"^\|?\s*:?-{2,}:?\s*\|", lines[i + 1].strip()))
            ):
                break
            para_lines.append(nxt)
            i += 1
        out.append(f"<p>{render_inline(' '.join(para_lines))}</p>")

    return "\n".join(out), toc, plate_nums


# ---------------------------------------------------------------------------
# Shared Vintage 3D Green Chalkboard CSS & Offline JS (Mermaid SVG + Lightbox + Search)
# ---------------------------------------------------------------------------

CHALKBOARD_CSS = r""":root {
  --board-top: #184233;
  --board-mid: #143529;
  --board-deep: #0c231b;
  --board-card: rgba(11, 32, 24, 0.82);
  --board-panel: rgba(16, 44, 34, 0.88);
  --chalk-white: #f6f7f2;
  --chalk-soft: #d7e4dd;
  --chalk-muted: #9ab5a8;
  --chalk-yellow: #fde047;
  --chalk-blue: #7dd3fc;
  --chalk-mint: #86efac;
  --chalk-coral: #fca5a5;
  --wood-1: #8b5a2b;
  --wood-2: #5c3818;
  --wood-3: #38200b;
  --border-chalk: rgba(246, 247, 242, 0.24);
  --font-chalk: "Chalkboard SE", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", system-ui, sans-serif;
  --font-mono: ui-monospace, "SFMono-Regular", "Menlo", "Consolas", monospace;
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  color: var(--chalk-white);
  font-family: var(--font-chalk);
  line-height: 1.72;
  background:
    radial-gradient(ellipse at 18% 12%, rgba(255,255,255,0.045), transparent 46%),
    radial-gradient(ellipse at 85% 32%, rgba(125,211,252,0.038), transparent 52%),
    linear-gradient(180deg, var(--board-top) 0%, var(--board-mid) 46%, var(--board-deep) 100%);
  background-attachment: fixed;
  min-height: 100vh;
}
body::before {
  content: "";
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 0;
  background-image:
    linear-gradient(rgba(255,255,255,0.026) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255,255,255,0.026) 1px, transparent 1px);
  background-size: 44px 44px;
}

/* Sticky Topbar */
.topbar {
  position: sticky;
  top: 0;
  z-index: 60;
  background: rgba(10, 30, 22, 0.95);
  backdrop-filter: blur(8px);
  border-bottom: 5px solid var(--wood-2);
  box-shadow: 0 4px 18px rgba(0,0,0,0.48);
}
.topbar-inner {
  max-width: 1460px;
  margin: 0 auto;
  padding: 9px 18px;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px 14px;
}
.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  text-decoration: none;
  color: var(--chalk-white);
  font-weight: 800;
  font-size: 15.5px;
}
.brand-badge {
  background: rgba(253, 224, 71, 0.16);
  color: var(--chalk-yellow);
  border: 1.5px dashed var(--chalk-yellow);
  padding: 2px 8px;
  border-radius: 6px;
  font-size: 11.5px;
  font-family: var(--font-mono);
}
.top-nav {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  align-items: center;
}
.top-nav a {
  color: var(--chalk-soft);
  text-decoration: none;
  font-size: 13px;
  padding: 4px 9px;
  border-radius: 6px;
  border: 1px solid transparent;
}
.top-nav a:hover, .top-nav a.active {
  background: rgba(125,211,252,0.14);
  border-color: rgba(125,211,252,0.48);
  color: var(--chalk-white);
}
.search-box {
  position: relative;
  flex: 0 1 280px;
}
.search-box input {
  width: 100%;
  background: rgba(8, 22, 16, 0.92);
  color: var(--chalk-white);
  border: 1.5px solid var(--border-chalk);
  border-radius: 8px;
  padding: 6px 10px;
  font-size: 13px;
  font-family: var(--font-chalk);
}
.search-box input:focus {
  outline: none;
  border-color: var(--chalk-yellow);
  box-shadow: 0 0 0 2px rgba(253,224,71,0.22);
}
.search-results {
  display: none;
  position: absolute;
  top: 108%;
  right: 0;
  width: min(460px, 92vw);
  max-height: 70vh;
  overflow-y: auto;
  background: rgba(9, 26, 20, 0.98);
  border: 2px solid var(--chalk-yellow);
  border-radius: 10px;
  padding: 8px;
  box-shadow: 0 16px 36px rgba(0,0,0,0.65);
  z-index: 90;
}
.search-results.open { display: block; }
.sr-item {
  display: block;
  padding: 8px 10px;
  border-radius: 7px;
  text-decoration: none;
  color: var(--chalk-white);
  border-bottom: 1px dashed rgba(246,247,242,0.12);
}
.sr-item:hover { background: rgba(253,224,71,0.12); }
.sr-item small { display: block; color: var(--chalk-muted); font-size: 12px; margin-top: 2px; }

/* Two-Column Book Shell */
.book-shell {
  position: relative;
  z-index: 1;
  max-width: 1460px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: 295px minmax(0, 1fr);
  gap: 20px;
  padding: 20px 18px 64px;
  align-items: start;
}
.book-shell.wide-mode {
  grid-template-columns: minmax(0, 1fr);
}
.sidebar {
  position: sticky;
  top: 70px;
  max-height: calc(100vh - 88px);
  overflow-y: auto;
  background: var(--board-card);
  border: 1.5px dashed rgba(246, 247, 242, 0.25);
  border-radius: 12px;
  padding: 14px 12px 18px;
  box-shadow: 0 10px 26px rgba(0,0,0,0.34);
}
.sb-vol {
  margin-top: 12px;
  margin-bottom: 4px;
  font-size: 12px;
  font-weight: 800;
  color: var(--chalk-yellow);
  padding: 3px 6px;
  border-left: 3px solid var(--chalk-yellow);
}
.sb-link {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 6px;
  padding: 4px 8px;
  border-radius: 6px;
  font-size: 12.5px;
  color: var(--chalk-soft);
  text-decoration: none;
  line-height: 1.45;
}
.sb-link:hover { background: rgba(125,211,252,0.12); color: var(--chalk-white); }
.sb-link.current {
  background: rgba(253,224,71,0.18);
  color: var(--chalk-yellow);
  font-weight: 700;
  border: 1px solid rgba(253,224,71,0.45);
}
.sb-link.pending {
  color: var(--chalk-muted);
  opacity: 0.6;
  cursor: default;
}
.sb-dot {
  font-family: var(--font-mono);
  font-size: 10px;
  flex-shrink: 0;
}

/* Chalkboard Content Panel */
.board-panel {
  background: var(--board-panel);
  border: 2px dashed rgba(246, 247, 242, 0.28);
  border-radius: 14px;
  padding: 26px 28px 34px;
  margin-bottom: 24px;
  box-shadow: 0 12px 30px rgba(0,0,0,0.38), inset 0 0 42px rgba(0,0,0,0.24);
  position: relative;
  overflow: hidden;
}
.board-panel::after {
  content: "";
  position: absolute;
  left: 0; right: 0; bottom: 0;
  height: 11px;
  background: linear-gradient(180deg, var(--wood-1) 0%, var(--wood-2) 60%, var(--wood-3) 100%);
}

/* Typography */
h1 { font-size: clamp(23px, 3vw, 33px); margin: 8px 0 10px; line-height: 1.3; color: var(--chalk-white); }
h2 { font-size: clamp(19px, 2.2vw, 24px); margin: 26px 0 10px; color: var(--chalk-yellow); border-bottom: 1.5px dashed rgba(253,224,71,0.35); padding-bottom: 4px; }
h3 { font-size: 17px; margin: 20px 0 8px; color: var(--chalk-blue); }
h4 { font-size: 15px; margin: 16px 0 6px; color: var(--chalk-mint); }
p { margin: 10px 0; color: var(--chalk-soft); }
a { color: var(--chalk-blue); }
strong { color: var(--chalk-white); }
.chalk-hr { border: none; border-top: 1.5px dashed rgba(246,247,242,0.24); margin: 20px 0; }
.chalk-quote {
  margin: 14px 0;
  padding: 12px 16px;
  background: rgba(9, 27, 20, 0.82);
  border-left: 4px solid var(--chalk-yellow);
  border-radius: 0 8px 8px 0;
  color: var(--chalk-soft);
  font-size: 14px;
}
.chalk-list { margin: 10px 0 12px; padding-left: 22px; color: var(--chalk-soft); }
.chalk-list li { margin: 5px 0; }
.sub-item { margin-left: 14px; font-size: 13.5px; color: var(--chalk-muted); }

/* Pills & Badges */
.part-pill {
  display: inline-block;
  font-family: var(--font-mono);
  font-size: 12px;
  font-weight: 700;
  padding: 3px 10px;
  border-radius: 999px;
  border: 1.5px solid;
  margin-bottom: 6px;
}
.pill-p1 { color: var(--chalk-blue); border-color: var(--chalk-blue); background: rgba(125,211,252,0.12); }
.pill-p2 { color: var(--chalk-yellow); border-color: var(--chalk-yellow); background: rgba(253,224,71,0.12); }
.pill-p3 { color: var(--chalk-mint); border-color: var(--chalk-mint); background: rgba(134,239,172,0.12); }
.ev-tag {
  display: inline-block;
  font-family: var(--font-mono);
  font-size: 11px;
  font-weight: 700;
  padding: 1px 7px;
  border-radius: 5px;
  border: 1px solid;
  vertical-align: middle;
}
.ev-demo { color: var(--chalk-yellow); border-color: rgba(253,224,71,0.6); background: rgba(253,224,71,0.1); }
.ev-lint { color: var(--chalk-mint); border-color: rgba(134,239,172,0.6); background: rgba(134,239,172,0.1); }
.ev-src  { color: var(--chalk-blue); border-color: rgba(125,211,252,0.6); background: rgba(125,211,252,0.1); }
.ev-coral{ color: var(--chalk-coral); border-color: rgba(252,165,165,0.65); background: rgba(252,165,165,0.12); }

/* Math Formatting */
.formula-box {
  background: rgba(8, 24, 18, 0.9);
  border: 2px dashed rgba(253,224,71,0.65);
  border-radius: 10px;
  padding: 14px 18px;
  margin: 14px 0;
  text-align: center;
  font-family: Georgia, "Times New Roman", var(--font-mono), serif;
  font-size: 15.5px;
  color: var(--chalk-yellow);
  overflow-x: auto;
}
.math-inline {
  font-family: Georgia, "Times New Roman", serif;
  color: var(--chalk-yellow);
  padding: 0 2px;
}
.math-rm { font-family: var(--font-chalk); font-style: normal; }
.math-ub { display: inline-flex; flex-direction: column; align-items: center; vertical-align: middle; margin: 0 4px; }
.math-ub-top { border-bottom: 1.5px solid var(--chalk-blue); padding-bottom: 2px; }
.math-ub-lbl { font-size: 11.5px; color: var(--chalk-blue); margin-top: 2px; }
.math-frac { display: inline-flex; flex-direction: column; align-items: center; vertical-align: middle; font-size: 0.9em; margin: 0 3px; }
.math-frac-den { border-top: 1px solid var(--chalk-yellow); padding-top: 1px; }

/* Code & Tables */
code {
  font-family: var(--font-mono);
  font-size: 12.5px;
  background: rgba(7, 20, 15, 0.88);
  color: var(--chalk-yellow);
  padding: 1px 6px;
  border-radius: 4px;
  border: 1px solid rgba(253,224,71,0.22);
}
.code-wrap { position: relative; margin: 14px 0; }
.code-lang {
  position: absolute; top: 6px; right: 10px;
  font-family: var(--font-mono); font-size: 11px; color: var(--chalk-muted);
}
pre {
  background: rgba(6, 19, 14, 0.94);
  color: var(--chalk-white);
  padding: 13px 15px;
  border-radius: 9px;
  border: 1.5px dashed rgba(125,211,252,0.35);
  overflow-x: auto;
  font-family: var(--font-mono);
  font-size: 12.5px;
  line-height: 1.55;
}
pre code { background: none; border: none; padding: 0; color: inherit; }
.table-wrap { overflow-x: auto; margin: 14px 0; }
table { width: 100%; border-collapse: collapse; font-size: 13px; }
th, td { border: 1px solid rgba(246, 247, 242, 0.22); padding: 8px 10px; text-align: left; vertical-align: top; }
th { background: rgba(7, 22, 16, 0.92); color: var(--chalk-yellow); font-weight: 700; }
tr:nth-child(even) td { background: rgba(255,255,255,0.025); }

/* 3D Chalkboard Plates & Gallery Cards */
.plate-banner-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 14px;
  margin: 14px 0 20px;
}
.plate-card {
  background: rgba(9, 25, 19, 0.92);
  border: 2px solid rgba(246, 247, 242, 0.26);
  border-radius: 12px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  transition: transform 0.16s, border-color 0.16s;
}
.plate-card:hover { transform: translateY(-2px); border-color: var(--chalk-yellow); }
.plate-thumb-wrap {
  position: relative;
  cursor: zoom-in;
  background: #0b2219;
  overflow: hidden;
}
.plate-thumb-wrap img {
  width: 100%;
  height: auto;
  display: block;
}
.plate-zoom-hint {
  position: absolute;
  bottom: 8px;
  right: 10px;
  background: rgba(8, 24, 18, 0.84);
  color: var(--chalk-yellow);
  border: 1px solid rgba(253,224,71,0.5);
  border-radius: 6px;
  padding: 2px 8px;
  font-size: 11px;
  font-family: var(--font-mono);
}
.plate-meta { padding: 10px 13px 12px; }
.plate-meta strong { display: block; font-size: 14px; color: var(--chalk-yellow); margin-bottom: 4px; }
.plate-meta p { margin: 4px 0; font-size: 12.5px; color: var(--chalk-soft); line-height: 1.5; }
.plate-links { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; }
.plate-links a {
  font-family: var(--font-mono);
  font-size: 11px;
  padding: 2px 7px;
  border-radius: 5px;
  border: 1px solid rgba(125,211,252,0.5);
  text-decoration: none;
  color: var(--chalk-blue);
}
.plate-links a:hover { background: rgba(125,211,252,0.16); }

/* Offline 3D Chalkboard Mermaid Container */
.mermaid-chalk-wrap {
  margin: 16px 0;
  background: radial-gradient(ellipse at 50% 45%, #184233 0%, #102d22 70%, #0a1f17 100%);
  border: 2px dashed rgba(125,211,252,0.48);
  border-radius: 12px;
  padding: 12px;
}
.mermaid-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
  flex-wrap: wrap;
}
.mermaid-svg-host {
  overflow-x: auto;
  text-align: center;
}
.mermaid-svg-host svg { max-width: 100%; height: auto; display: block; margin: 0 auto; }

/* Buttons & Cards */
.btn {
  background: rgba(13, 38, 28, 0.94);
  color: var(--chalk-white);
  border: 1.5px solid rgba(246, 247, 242, 0.36);
  border-radius: 8px;
  padding: 6px 12px;
  font-size: 13px;
  font-family: var(--font-chalk);
  font-weight: 700;
  cursor: pointer;
  text-decoration: none;
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
.btn-sm { padding: 3px 9px; font-size: 12px; }
.btn:hover, .btn.active { border-color: var(--chalk-yellow); background: rgba(253,224,71,0.18); color: var(--chalk-yellow); }
.ctrl-bar { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin: 12px 0; }
.grid-2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 14px; }
.grid-3 { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 14px; }
.chalk-card {
  background: var(--board-card);
  border: 1.5px solid rgba(246,247,242,0.22);
  border-radius: 10px;
  padding: 14px 16px;
}
.ch-toc {
  background: rgba(8, 24, 18, 0.78);
  border: 1.5px dashed rgba(134,239,172,0.42);
  border-radius: 10px;
  padding: 10px 14px;
  margin: 12px 0 18px;
}
.ch-toc summary { cursor: pointer; font-weight: 700; color: var(--chalk-mint); font-size: 13.5px; }
.ch-toc ul { margin: 8px 0 0; padding-left: 18px; columns: 2 260px; font-size: 13px; }
.ch-toc li { margin: 3px 0; }
.pager {
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 26px;
  padding-top: 16px;
  border-top: 1.5px dashed rgba(246,247,242,0.24);
}

/* Fullscreen Lightbox */
.lightbox {
  display: none;
  position: fixed;
  inset: 0;
  z-index: 200;
  background: rgba(5, 14, 10, 0.94);
  backdrop-filter: blur(6px);
  padding: 20px;
  align-items: center;
  justify-content: center;
  flex-direction: column;
}
.lightbox.open { display: flex; }
.lightbox img {
  max-width: min(1280px, 95vw);
  max-height: 78vh;
  border: 3px solid var(--wood-1);
  border-radius: 10px;
  box-shadow: 0 20px 60px rgba(0,0,0,0.8);
}
.lightbox-bar {
  margin-top: 12px;
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
  justify-content: center;
  max-width: 960px;
  text-align: center;
}
.lightbox-title { color: var(--chalk-yellow); font-weight: 700; font-size: 15px; }
.lightbox-cap { color: var(--chalk-soft); font-size: 13px; width: 100%; }

@media (max-width: 980px) {
  .book-shell { grid-template-columns: minmax(0, 1fr); }
  .sidebar { position: static; max-height: 300px; }
  .board-panel { padding: 18px 16px 26px; }
}
@media (prefers-reduced-motion: reduce) {
  html { scroll-behavior: auto; }
  .plate-card { transition: none !important; }
}
"""

CHALKBOARD_JS = r"""(function () {
  "use strict";

  /* ---------------- 1. Full-Book Instant Search ---------------- */
  var searchInput = document.getElementById("bookSearchInput");
  var searchDrop = document.getElementById("bookSearchResults");
  var SEARCH_INDEX = window.MONOGRAPH_SEARCH_INDEX || [];

  function escapeHtml(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  if (searchInput && searchDrop) {
    searchInput.addEventListener("input", function () {
      var q = searchInput.value.trim().toLowerCase();
      if (!q) {
        searchDrop.classList.remove("open");
        searchDrop.innerHTML = "";
        return;
      }
      var hits = [];
      for (var i = 0; i < SEARCH_INDEX.length; i++) {
        var it = SEARCH_INDEX[i];
        var hay = (it.title + " " + it.sub + " " + it.keywords).toLowerCase();
        var pos = hay.indexOf(q);
        if (pos !== -1) {
          hits.push({ item: it, score: it.title.toLowerCase().indexOf(q) !== -1 ? 0 : 1 });
        }
      }
      hits.sort(function (a, b) { return a.score - b.score; });
      hits = hits.slice(0, 14);
      if (!hits.length) {
        searchDrop.innerHTML = '<div class="sr-item"><strong>未找到匹配项</strong><small>尝试检索：本体论、108格、Waydroid、WMS、PMS、Plate 04、A01</small></div>';
      } else {
        searchDrop.innerHTML = hits.map(function (h) {
          var it = h.item;
          return '<a class="sr-item" href="' + escapeHtml(it.href) + '">' +
            '<strong>' + escapeHtml(it.title) + '</strong>' +
            '<small>' + escapeHtml(it.sub) + '</small></a>';
        }).join("");
      }
      searchDrop.classList.add("open");
    });
    document.addEventListener("click", function (ev) {
      if (!searchDrop.contains(ev.target) && ev.target !== searchInput) {
        searchDrop.classList.remove("open");
      }
    });
  }

  /* ---------------- 2. 3D Chalkboard Lightbox (with Keyboard Nav) ---------------- */
  var lb = document.getElementById("plateLightbox");
  var lbImg = document.getElementById("lbImg");
  var lbTitle = document.getElementById("lbTitle");
  var lbCap = document.getElementById("lbCap");
  var lbCards = Array.prototype.slice.call(document.querySelectorAll("[data-lightbox-src]"));
  var lbIdx = -1;

  function openLightbox(idx) {
    if (!lb || idx < 0 || idx >= lbCards.length) return;
    lbIdx = idx;
    var el = lbCards[idx];
    lbImg.src = el.getAttribute("data-lightbox-src");
    lbImg.alt = el.getAttribute("data-lightbox-title") || "";
    lbTitle.textContent = el.getAttribute("data-lightbox-title") || "";
    lbCap.textContent = el.getAttribute("data-lightbox-cap") || "";
    lb.classList.add("open");
  }
  function closeLightbox() {
    if (lb) lb.classList.remove("open");
  }
  lbCards.forEach(function (el, idx) {
    el.addEventListener("click", function () { openLightbox(idx); });
  });
  var lbClose = document.getElementById("lbCloseBtn");
  var lbPrev = document.getElementById("lbPrevBtn");
  var lbNext = document.getElementById("lbNextBtn");
  if (lbClose) lbClose.addEventListener("click", closeLightbox);
  if (lbPrev) lbPrev.addEventListener("click", function () { openLightbox((lbIdx + lbCards.length - 1) % lbCards.length); });
  if (lbNext) lbNext.addEventListener("click", function () { openLightbox((lbIdx + 1) % lbCards.length); });
  if (lb) {
    lb.addEventListener("click", function (ev) { if (ev.target === lb) closeLightbox(); });
    document.addEventListener("keydown", function (ev) {
      if (!lb.classList.contains("open")) return;
      if (ev.key === "Escape") closeLightbox();
      if (ev.key === "ArrowLeft") openLightbox((lbIdx + lbCards.length - 1) % lbCards.length);
      if (ev.key === "ArrowRight") openLightbox((lbIdx + 1) % lbCards.length);
    });
  }

  /* ---------------- 3. Gallery Volume Filters ---------------- */
  var filterBtns = document.querySelectorAll("[data-gal-filter]");
  if (filterBtns.length) {
    filterBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var f = btn.getAttribute("data-gal-filter");
        filterBtns.forEach(function (b) { b.classList.toggle("active", b === btn); });
        document.querySelectorAll("[data-plate-vol]").forEach(function (card) {
          var v = card.getAttribute("data-plate-vol");
          card.style.display = (f === "ALL" || v === f) ? "" : "none";
        });
      });
    });
  }

  /* ---------------- 4. Offline Zero-Dependency 3D Chalkboard Mermaid SVG Renderer ---------------- */
  function svgEsc(t) {
    return String(t).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  function wrapLines(label, maxChars) {
    var clean = String(label || "").replace(/<br\s*\/?>/gi, "\n").replace(/"/g, "").trim();
    var rawLines = clean.split(/\n/);
    var out = [];
    rawLines.forEach(function (rl) {
      var cur = "";
      for (var i = 0; i < rl.length; i++) {
        cur += rl[i];
        if (cur.length >= maxChars) {
          out.push(cur);
          cur = "";
        }
      }
      if (cur) out.push(cur);
    });
    return out.slice(0, 4);
  }

  function parseMermaidFlow(src) {
    var lines = src.split(/\r?\n/);
    var dir = "LR";
    var nodes = {};
    var nodeOrder = [];
    var edges = [];

    function addNode(id, lbl) {
      id = id.trim();
      if (!id) return;
      if (!nodes[id]) {
        nodes[id] = { id: id, label: lbl ? lbl.trim() : id };
        nodeOrder.push(id);
      } else if (lbl && nodes[id].label === id) {
        nodes[id].label = lbl.trim();
      }
    }

    function parseEndpoint(raw) {
      raw = raw.trim();
      var m = raw.match(/^([A-Za-z0-9_.-]+)\s*(?:\[\s*"?([^"\]]+)"?\s*\]|\(\s*"?([^"\)]+)"?\s*\)|\{\s*"?([^"\}]+)"?\s*\})?/);
      if (!m) return null;
      var id = m[1];
      var lbl = m[2] || m[3] || m[4] || id;
      addNode(id, lbl);
      return id;
    }

    lines.forEach(function (ln) {
      var s = ln.trim();
      if (!s || s.indexOf("%%") === 0) return;
      var hm = s.match(/^(?:flowchart|graph)\s+(LR|RL|TD|TB|BT)/i);
      if (hm) { dir = hm[1].toUpperCase(); return; }
      if (/^(?:subgraph|end|style|classDef|class|linkStyle)\b/i.test(s)) return;
      // Match edge: A -->|label| B  or A --> B or A -.-> B
      var em = s.match(/^(.+?)\s*(?:--+>|-\.+->|==+>|---)\s*(?:\|([^|]+)\|)?\s*(.+)$/);
      if (em) {
        var u = parseEndpoint(em[1]);
        var v = parseEndpoint(em[3]);
        if (u && v) edges.push({ from: u, to: v, label: (em[2] || "").replace(/"/g, "").trim() });
        return;
      }
      // Standalone node declaration
      parseEndpoint(s);
    });
    return { dir: dir, nodes: nodes, order: nodeOrder, edges: edges };
  }

  function renderFlowSvg(parsed, uid) {
    var order = parsed.order;
    var edges = parsed.edges;
    if (!order.length) return null;

    // Assign topological layers via BFS relaxation
    var layer = {};
    var indeg = {};
    order.forEach(function (id) { layer[id] = 0; indeg[id] = 0; });
    edges.forEach(function (e) { indeg[e.to] = (indeg[e.to] || 0) + 1; });
    for (var pass = 0; pass < order.length; pass++) {
      edges.forEach(function (e) {
        if (layer[e.to] <= layer[e.from] && e.from !== e.to) {
          layer[e.to] = Math.min(layer[e.from] + 1, 6);
        }
      });
    }
    var groups = {};
    var maxLayer = 0;
    order.forEach(function (id) {
      var l = layer[id];
      if (l > maxLayer) maxLayer = l;
      if (!groups[l]) groups[l] = [];
      groups[l].push(id);
    });

    var horizontal = (parsed.dir === "LR" || parsed.dir === "RL");
    var boxW = 196;
    var boxH = 66;
    var gapX = horizontal ? 76 : 36;
    var gapY = horizontal ? 34 : 68;
    var pad = 34;

    var maxPerLayer = 1;
    Object.keys(groups).forEach(function (k) {
      if (groups[k].length > maxPerLayer) maxPerLayer = groups[k].length;
    });

    var width = horizontal
      ? pad * 2 + (maxLayer + 1) * boxW + maxLayer * gapX
      : Math.max(760, pad * 2 + maxPerLayer * boxW + (maxPerLayer - 1) * gapX);
    var height = horizontal
      ? Math.max(240, pad * 2 + maxPerLayer * boxH + (maxPerLayer - 1) * gapY)
      : pad * 2 + (maxLayer + 1) * boxH + maxLayer * gapY;

    var pos = {};
    Object.keys(groups).forEach(function (lk) {
      var l = Number(lk);
      var arr = groups[l];
      arr.forEach(function (id, idx) {
        if (horizontal) {
          var colH = arr.length * boxH + (arr.length - 1) * gapY;
          var startY = (height - colH) / 2;
          pos[id] = { x: pad + l * (boxW + gapX), y: startY + idx * (boxH + gapY) };
        } else {
          var rowW = arr.length * boxW + (arr.length - 1) * gapX;
          var startX = (width - rowW) / 2;
          pos[id] = { x: startX + idx * (boxW + gapX), y: pad + l * (boxH + gapY) };
        }
      });
    });

    var palette = ["#7dd3fc", "#fde047", "#86efac", "#fca5a5", "#f6f7f2"];
    var parts = [];
    parts.push('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + width + ' ' + height + '" width="' + width + '" height="' + height + '">');
    parts.push('<defs>');
    parts.push('<filter id="cf-' + uid + '"><feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="1.1"/></filter>');
    parts.push('<marker id="arr-' + uid + '" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#fde047"/></marker>');
    parts.push('</defs>');

    // Draw edges
    edges.forEach(function (e, ei) {
      var a = pos[e.from];
      var b = pos[e.to];
      if (!a || !b) return;
      var x1, y1, x2, y2;
      if (horizontal) {
        x1 = a.x + boxW; y1 = a.y + boxH / 2;
        x2 = b.x;        y2 = b.y + boxH / 2;
        if (b.x <= a.x) { x1 = a.x + boxW / 2; y1 = a.y + boxH; x2 = b.x + boxW / 2; y2 = b.y + boxH; }
      } else {
        x1 = a.x + boxW / 2; y1 = a.y + boxH;
        x2 = b.x + boxW / 2; y2 = b.y;
      }
      var mx = (x1 + x2) / 2;
      var my = (y1 + y2) / 2;
      var bend = (b.x <= a.x && horizontal) ? 28 : 0;
      var pathD = bend
        ? "M " + x1 + " " + y1 + " Q " + mx + " " + (Math.max(y1, y2) + bend) + " " + x2 + " " + y2
        : "M " + x1 + " " + y1 + " C " + (horizontal ? mx : x1) + " " + (horizontal ? y1 : my) + ", " + (horizontal ? mx : x2) + " " + (horizontal ? y2 : my) + ", " + x2 + " " + y2;
      var col = (e.label.toLowerCase().indexOf("refus") !== -1 || e.label.indexOf("拒") !== -1 || e.label.indexOf("bot") !== -1) ? "#fca5a5" : "#fde047";
      parts.push('<path d="' + pathD + '" fill="none" stroke="' + col + '" stroke-width="2" stroke-dasharray="7 4" marker-end="url(#arr-' + uid + ')" filter="url(#cf-' + uid + ')"/>');
      if (e.label) {
        var shortLbl = e.label.length > 26 ? e.label.slice(0, 25) + "…" : e.label;
        parts.push('<rect x="' + (mx - 68) + '" y="' + (my - 11 + bend / 2) + '" width="136" height="18" rx="4" fill="#0c231b" stroke="' + col + '" stroke-opacity="0.5"/>');
        parts.push('<text x="' + mx + '" y="' + (my + 2 + bend / 2) + '" text-anchor="middle" fill="' + col + '" font-size="10.5" font-family="Menlo, sans-serif">' + svgEsc(shortLbl) + '</text>');
      }
    });

    // Draw isometric-accented chalk nodes
    order.forEach(function (id, ni) {
      var p = pos[id];
      var col = palette[layer[id] % palette.length];
      var lines = wrapLines(parsed.nodes[id].label, 20);
      parts.push('<g filter="url(#cf-' + uid + ')">');
      // 3D depth shadow
      parts.push('<rect x="' + (p.x + 5) + '" y="' + (p.y + 5) + '" width="' + boxW + '" height="' + boxH + '" rx="8" fill="#071610" stroke="' + col + '" stroke-opacity="0.3"/>');
      parts.push('<rect x="' + p.x + '" y="' + p.y + '" width="' + boxW + '" height="' + boxH + '" rx="8" fill="#133428" stroke="' + col + '" stroke-width="2"/>');
      var baseY = p.y + boxH / 2 - ((lines.length - 1) * 7.5) + 4;
      lines.forEach(function (ln, li) {
        parts.push('<text x="' + (p.x + boxW / 2) + '" y="' + (baseY + li * 15) + '" text-anchor="middle" fill="' + (li === 0 ? col : "#f6f7f2") + '" font-size="11.5" font-weight="' + (li === 0 ? "700" : "500") + '" font-family="PingFang SC, Menlo, sans-serif">' + svgEsc(ln) + '</text>');
      });
      parts.push('</g>');
    });
    parts.push('</svg>');
    return parts.join("");
  }

  function renderSequenceSvg(src, uid) {
    var lines = src.split(/\r?\n/);
    var actors = [];
    var msgs = [];
    function ensureActor(a) {
      a = a.trim();
      if (a && actors.indexOf(a) === -1) actors.push(a);
    }
    lines.forEach(function (ln) {
      var s = ln.trim();
      var pm = s.match(/^participant\s+([A-Za-z0-9_.-]+)(?:\s+as\s+(.+))?$/i);
      if (pm) { ensureActor(pm[1]); return; }
      var mm = s.match(/^([A-Za-z0-9_.-]+)\s*(->>|-->>|->|-->|-x|--x)\s*([A-Za-z0-9_.-]+)\s*:\s*(.+)$/);
      if (mm) {
        ensureActor(mm[1]); ensureActor(mm[3]);
        msgs.push({ from: mm[1], to: mm[3], dashed: mm[2].indexOf("--") === 0, label: mm[4].trim() });
      }
    });
    if (!actors.length || !msgs.length) return null;
    var colW = 190;
    var width = Math.max(680, 80 + actors.length * colW);
    var height = 100 + msgs.length * 46;
    var ax = {};
    actors.forEach(function (a, i) { ax[a] = 40 + colW / 2 + i * colW; });

    var parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + width + ' ' + height + '" width="' + width + '" height="' + height + '">'];
    parts.push('<defs><marker id="sarr-' + uid + '" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#7dd3fc"/></marker></defs>');
    actors.forEach(function (a) {
      var x = ax[a];
      parts.push('<rect x="' + (x - 68) + '" y="16" width="136" height="34" rx="6" fill="#133428" stroke="#86efac" stroke-width="2"/>');
      parts.push('<text x="' + x + '" y="38" text-anchor="middle" fill="#86efac" font-size="12" font-weight="700">' + svgEsc(a) + '</text>');
      parts.push('<line x1="' + x + '" y1="50" x2="' + x + '" y2="' + (height - 16) + '" stroke="#9ab5a8" stroke-dasharray="5 5" stroke-opacity="0.5"/>');
    });
    msgs.forEach(function (m, i) {
      var y = 78 + i * 44;
      var x1 = ax[m.from], x2 = ax[m.to];
      parts.push('<line x1="' + x1 + '" y1="' + y + '" x2="' + x2 + '" y2="' + y + '" stroke="#7dd3fc" stroke-width="2" ' + (m.dashed ? 'stroke-dasharray="6 4"' : '') + ' marker-end="url(#sarr-' + uid + ')"/>');
      var lbl = m.label.length > 42 ? m.label.slice(0, 41) + "…" : m.label;
      parts.push('<text x="' + ((x1 + x2) / 2) + '" y="' + (y - 6) + '" text-anchor="middle" fill="#fde047" font-size="11">' + svgEsc(lbl) + '</text>');
    });
    parts.push('</svg>');
    return parts.join("");
  }

  document.querySelectorAll(".mermaid-chalk-wrap").forEach(function (wrap) {
    var mid = wrap.getAttribute("data-mermaid-id");
    var srcEl = document.getElementById(mid + "-src");
    var hostEl = document.getElementById(mid + "-svg");
    if (!srcEl || !hostEl) return;
    var raw = srcEl.textContent || "";
    var svgHtml = null;
    if (/^\s*sequenceDiagram/i.test(raw)) {
      svgHtml = renderSequenceSvg(raw, mid);
    } else {
      svgHtml = renderFlowSvg(parseMermaidFlow(raw), mid);
    }
    if (svgHtml) {
      hostEl.innerHTML = svgHtml;
    } else {
      srcEl.style.display = "block";
      hostEl.innerHTML = '<div style="font-size:12px;color:#fde047;padding:6px">（复杂语法图：已自动展开下方粉笔源码视图）</div>';
    }
  });

  document.querySelectorAll(".mmd-toggle-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var target = btn.getAttribute("data-target");
      var srcEl = document.getElementById(target + "-src");
      if (!srcEl) return;
      var showing = srcEl.style.display !== "none";
      srcEl.style.display = showing ? "none" : "block";
      btn.textContent = showing ? "查看 Mermaid 源码" : "隐藏 Mermaid 源码";
    });
  });
})();
"""


# ---------------------------------------------------------------------------
# Discovery & HTML Page Generators
# ---------------------------------------------------------------------------

def discover_chapters() -> Dict[int, Path]:
    found: Dict[int, Path] = {}
    if not CHAPTERS_DIR.exists():
        return found
    for p in sorted(CHAPTERS_DIR.glob("ch*.md")):
        m = re.match(r"^ch(\d{2})", p.name)
        if m:
            found[int(m.group(1))] = p
    return found


def discover_appendices() -> Dict[str, Path]:
    found: Dict[str, Path] = {}
    if not APPENDICES_DIR.exists():
        return found
    for p in sorted(APPENDICES_DIR.glob("appendix-*.md")):
        m = re.match(r"^appendix-([a-d])", p.name.lower())
        if m:
            found[m.group(1)] = p
    return found


def resolve_plate_source(filename: str) -> Optional[Path]:
    p_local = PLATES_LOCAL_DIR / filename
    if p_local.exists():
        return p_local
    p_pub = PUB_ASSETS_DIR / filename
    if p_pub.exists():
        return p_pub
    return None


def image_src_for(filename: str, source_path: Path, embed: bool, prefix: str = "assets") -> str:
    if not embed:
        return f"{prefix}/{filename}"
    ext = source_path.suffix.lower().lstrip(".")
    mime = "image/svg+xml" if ext == "svg" else ("image/jpeg" if ext in ("jpg", "jpeg") else "image/png")
    b64 = base64.b64encode(source_path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def build_sidebar_html(active_page: str, landed_chapters: Dict[int, Path], landed_appendices: Dict[str, Path]) -> str:
    parts = [
        '<aside class="sidebar" aria-label="全书五卷目录">',
        '<div style="font-weight:800;font-size:14px;color:var(--chalk-white);padding:2px 6px 8px;border-bottom:1px dashed var(--border-chalk)">全书目录 · 5 卷 24 章 16 彩版</div>',
        f'<a class="sb-link{" current" if active_page == "index.html" else ""}" href="index.html"><span>🏛 专著总览与张量导读</span><span class="sb-dot">首页</span></a>',
        f'<a class="sb-link{" current" if active_page == "gallery.html" else ""}" href="gallery.html"><span>🎨 16 幅 3D 绿黑板立体画廊</span><span class="sb-dot">16+3</span></a>',
        f'<a class="sb-link{" current" if active_page == "outline.html" else ""}" href="outline.html"><span>📜 终极正交大纲（Syllabus）</span><span class="sb-dot">总纲</span></a>',
    ]
    for vol in VOLUMES:
        short_vol = vol["title"].split("（")[0]
        parts.append(f'<div class="sb-vol">{vol["num"]} · {html_lib.escape(short_vol)}</div>')
        for ch_num in vol["chapters"]:
            meta = CHAPTER_META[ch_num]
            fname = f"ch{ch_num:02d}.html"
            short_title = meta["title"].replace("　", " ")
            if ch_num in landed_chapters:
                cls = "sb-link current" if active_page == fname else "sb-link"
                parts.append(f'<a class="{cls}" href="{fname}"><span>{html_lib.escape(short_title)}</span><span class="sb-dot" style="color:var(--chalk-mint)">●</span></a>')
            else:
                parts.append(f'<span class="sb-link pending" title="待落盘，重跑构建器后自动吸收"><span>{html_lib.escape(short_title)}</span><span class="sb-dot">待入</span></span>')

    parts.append('<div class="sb-vol">形式化附录（A–D）</div>')
    for key in ("a", "b", "c", "d"):
        meta = APPENDIX_META[key]
        fname = f"appendix-{key}.html"
        if key in landed_appendices:
            cls = "sb-link current" if active_page == fname else "sb-link"
            parts.append(f'<a class="{cls}" href="{fname}"><span>{html_lib.escape(meta["title"])}</span><span class="sb-dot" style="color:var(--chalk-mint)">●</span></a>')
        else:
            parts.append(f'<span class="sb-link pending"><span>{html_lib.escape(meta["title"])}</span><span class="sb-dot">待入</span></span>')

    parts.append("</aside>")
    return "\n".join(parts)


def build_page_shell(
    title: str,
    active_page: str,
    main_html: str,
    sidebar_html: str,
    css_inline: Optional[str],
    js_inline: Optional[str],
    search_inline_json: Optional[str],
    wide: bool = False,
) -> str:
    head_css = f"<style>\n{css_inline}\n</style>" if css_inline else '<link rel="stylesheet" href="assets/chalkboard.css">'
    tail_scripts = (
        f'<script>window.MONOGRAPH_SEARCH_INDEX = {search_inline_json};</script>\n<script>\n{js_inline}\n</script>'
        if js_inline
        else '<script src="assets/search-index.js"></script>\n<script src="assets/chalkboard.js"></script>'
    )
    shell_cls = "book-shell wide-mode" if wide else "book-shell"
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html_lib.escape(title)} · 跨操作系统桥接原理、正交维度与工程学</title>
{head_css}
</head>
<body>
<header class="topbar">
  <div class="topbar-inner">
    <a class="brand" href="index.html">
      <span>《跨操作系统桥接原理、正交维度与工程学》</span>
      <span class="brand-badge">3D 绿色粉笔黑板典藏版</span>
    </a>
    <nav class="top-nav" aria-label="顶栏导航">
      <a href="index.html" class="{'active' if active_page == 'index.html' else ''}">总览首页</a>
      <a href="gallery.html" class="{'active' if active_page == 'gallery.html' else ''}">16 幅立体彩版</a>
      <a href="outline.html" class="{'active' if active_page == 'outline.html' else ''}">全书总纲</a>
      <a href="ch01.html" class="{'active' if active_page == 'ch01.html' else ''}">从第 1 章读起</a>
      <a href="ch24.html" class="{'active' if active_page == 'ch24.html' else ''}">6×5 张量总账</a>
      <a href="../index.html">← 规范互动手册</a>
    </nav>
    <div class="search-box">
      <input id="bookSearchInput" type="search" placeholder="全书即时检索（章节 / 维度 / 彩版 / 术语）…" aria-label="全书检索">
      <div id="bookSearchResults" class="search-results"></div>
    </div>
  </div>
</header>

<div class="{shell_cls}">
  {'' if wide else sidebar_html}
  <main>
    {main_html}
  </main>
</div>

<div id="plateLightbox" class="lightbox" role="dialog" aria-modal="true" aria-label="3D 彩版放大预览">
  <img id="lbImg" src="" alt="">
  <div class="lightbox-bar">
    <button type="button" class="btn btn-sm" id="lbPrevBtn">◀ 上一幅</button>
    <span id="lbTitle" class="lightbox-title"></span>
    <button type="button" class="btn btn-sm" id="lbNextBtn">下一幅 ▶</button>
    <button type="button" class="btn btn-sm" id="lbCloseBtn">✕ 关闭 (Esc)</button>
    <div id="lbCap" class="lightbox-cap"></div>
  </div>
</div>

{tail_scripts}
</body>
</html>
"""


def render_plate_card(plate: Dict[str, Any], img_src: str, landed_chapters: Dict[int, Path]) -> str:
    links = []
    for ch in plate["chapters"]:
        if ch in landed_chapters:
            links.append(f'<a href="ch{ch:02d}.html">第 {ch} 章</a>')
        else:
            links.append(f'<span class="ev-tag ev-src" style="opacity:0.6">第 {ch} 章(待入)</span>')
    t_esc = html_lib.escape(plate["title"])
    c_esc = html_lib.escape(plate["caption"])
    return (
        f'<article class="plate-card" data-plate-vol="{plate["vol"]}">'
        f'<div class="plate-thumb-wrap" data-lightbox-src="{img_src}" data-lightbox-title="{t_esc}" data-lightbox-cap="{c_esc}">'
        f'<img src="{img_src}" alt="{t_esc}" loading="lazy">'
        f'<span class="plate-zoom-hint">🔍 点击放大 3D 黑板</span>'
        f'</div>'
        f'<div class="plate-meta">'
        f'<strong>{t_esc}</strong>'
        f'<p>{c_esc}</p>'
        f'<div class="plate-links">{"".join(links)}</div>'
        f'</div>'
        f'</article>'
    )


def build_monograph(out_dir: Path, embed_images: bool = False, shared_assets_prefix: Optional[str] = None) -> Dict[str, Any]:
    assets_dir = out_dir / "assets"
    out_dir.mkdir(parents=True, exist_ok=True)
    assets_dir.mkdir(parents=True, exist_ok=True)

    landed_chapters = discover_chapters()
    landed_appendices = discover_appendices()

    # Copy/prepare all 16 plates + 3 anim SVGs
    plate_srcs: Dict[int, str] = {}
    plates_found = 0
    for pl in PLATES_META:
        src_p = resolve_plate_source(pl["file"])
        if src_p is None:
            print(f"[WARN] Missing plate {pl['file']}", file=sys.stderr)
            continue
        plates_found += 1
        if not embed_images and not shared_assets_prefix:
            shutil.copy2(src_p, assets_dir / pl["file"])
        plate_srcs[pl["num"]] = image_src_for(pl["file"], src_p, embed_images, shared_assets_prefix or "assets")

    anim_srcs: Dict[str, str] = {}
    for an in ANIM_SVGS:
        src_p = PUB_ASSETS_DIR / an["file"]
        if src_p.exists():
            if not embed_images and not shared_assets_prefix:
                shutil.copy2(src_p, assets_dir / an["file"])
            anim_srcs[an["id"]] = image_src_for(an["file"], src_p, embed_images, shared_assets_prefix or "assets")

    # First pass: render all landed chapters & appendices and accumulate search index
    search_index: List[Dict[str, str]] = []
    rendered_chapters: Dict[int, Dict[str, Any]] = {}
    rendered_appendices: Dict[str, Dict[str, Any]] = {}

    # Add 16 plates into search index
    for pl in PLATES_META:
        if pl["num"] in plate_srcs:
            search_index.append({
                "title": pl["title"],
                "sub": f"3D 绿色粉笔黑板彩版 · 关联第 {', '.join(str(c) for c in pl['chapters'])} 章",
                "href": "gallery.html",
                "keywords": f"plate {pl['num']:02d} {pl['vol']} {pl['caption']}",
            })

    for ch_num, md_path in sorted(landed_chapters.items()):
        raw_md = md_path.read_text(encoding="utf-8")
        body_html, toc, detected_plates = render_markdown(raw_md)
        meta = CHAPTER_META.get(ch_num, {"title": f"第 {ch_num} 章", "en": "", "vol": "V1", "plates": []})
        # Merge detected Plate anchors + syllabus default plates (preserve order, deduplicate)
        ch_plates = []
        for pn in detected_plates + meta.get("plates", []):
            if pn in plate_srcs and pn not in ch_plates:
                ch_plates.append(pn)
        rendered_chapters[ch_num] = {
            "meta": meta,
            "body_html": body_html,
            "toc": toc,
            "plates": ch_plates,
            "char_count": len(raw_md),
        }
        toc_kw = " ".join(t["text"] for t in toc[:24])
        plain_excerpt = re.sub(r"[#*`$|>\-\[\]()]", " ", raw_md[:1200])
        search_index.append({
            "title": meta["title"],
            "sub": f"{meta['en']} · {len(toc)} 小节 · 彩版 {', '.join(f'Plate {p:02d}' for p in ch_plates)}",
            "href": f"ch{ch_num:02d}.html",
            "keywords": f"ch{ch_num:02d} {meta['vol']} {toc_kw} {plain_excerpt[:400]}",
        })

    for app_key, md_path in sorted(landed_appendices.items()):
        raw_md = md_path.read_text(encoding="utf-8")
        body_html, toc, _ = render_markdown(raw_md)
        meta = APPENDIX_META[app_key]
        rendered_appendices[app_key] = {"meta": meta, "body_html": body_html, "toc": toc, "char_count": len(raw_md)}
        search_index.append({
            "title": meta["title"],
            "sub": f"{meta['en']} · {len(toc)} 小节",
            "href": f"appendix-{app_key}.html",
            "keywords": " ".join(t["text"] for t in toc[:20]) + " " + raw_md[:400],
        })

    search_json = json.dumps(search_index, ensure_ascii=False)

    # Write shared assets if not embedding
    if not embed_images:
        (assets_dir / "chalkboard.css").write_text(CHALKBOARD_CSS, encoding="utf-8")
        (assets_dir / "chalkboard.js").write_text(CHALKBOARD_JS, encoding="utf-8")
        (assets_dir / "search-index.js").write_text(
            f"window.MONOGRAPH_SEARCH_INDEX = {search_json};\n", encoding="utf-8"
        )

    css_in = CHALKBOARD_CSS if embed_images else None
    js_in = CHALKBOARD_JS if embed_images else None
    sr_in = search_json if embed_images else None

    # Build ordered reading sequence for Prev/Next pager
    reading_order: List[Tuple[str, str]] = [("outline.html", "全书总纲")]
    for ch_num in sorted(rendered_chapters.keys()):
        reading_order.append((f"ch{ch_num:02d}.html", rendered_chapters[ch_num]["meta"]["title"]))
    for ak in sorted(rendered_appendices.keys()):
        reading_order.append((f"appendix-{ak}.html", rendered_appendices[ak]["meta"]["title"]))
    reading_order.append(("gallery.html", "16 幅 3D 绿黑板立体画廊"))

    def make_pager(cur_file: str) -> str:
        idx = next((k for k, pair in enumerate(reading_order) if pair[0] == cur_file), -1)
        prev_btn = f'<a class="btn" href="{reading_order[idx - 1][0]}">◀ 上一节：{html_lib.escape(reading_order[idx - 1][1][:26])}</a>' if idx > 0 else '<span></span>'
        next_btn = f'<a class="btn" href="{reading_order[idx + 1][0]}">下一节：{html_lib.escape(reading_order[idx + 1][1][:26])} ▶</a>' if 0 <= idx < len(reading_order) - 1 else '<span></span>'
        return f'<nav class="pager" aria-label="章节翻页">{prev_btn}{next_btn}</nav>'

    # 1. Emit Chapter Pages (ch01.html .. ch24.html)
    for ch_num, cdata in rendered_chapters.items():
        fname = f"ch{ch_num:02d}.html"
        meta = cdata["meta"]
        vol_obj = next(v for v in VOLUMES if v["id"] == meta["vol"])
        plate_cards = "".join(
            render_plate_card(PLATES_META[p - 1], plate_srcs[p], landed_chapters)
            for p in cdata["plates"]
            if p in plate_srcs
        )
        toc_items = "".join(
            f'<li style="margin-left:{0 if t["level"] == "2" else 14}px"><a href="#{t["id"]}">{html_lib.escape(t["text"])}</a></li>'
            for t in cdata["toc"]
        )
        toc_box = f'<details class="ch-toc" open><summary>📑 本章小节目录（共 {len(cdata["toc"])} 节，点击直达）</summary><ul>{toc_items}</ul></details>' if cdata["toc"] else ""
        plate_section = (
            f'<div style="margin:12px 0 6px"><span class="ev-tag ev-demo">🎨 本章绑定 3D 绿色粉笔黑板教学彩版（点击可全屏放大）</span></div>'
            f'<div class="plate-banner-grid">{plate_cards}</div>'
        ) if plate_cards else ""

        main_html = (
            f'<article class="board-panel">'
            f'<span class="part-pill {vol_obj["pill_class"]}">{vol_obj["num"]} · {html_lib.escape(vol_obj["title"])}</span>'
            f'{plate_section}'
            f'{toc_box}'
            f'{cdata["body_html"]}'
            f'{make_pager(fname)}'
            f'</article>'
        )
        sb = build_sidebar_html(fname, landed_chapters, landed_appendices)
        page_html = build_page_shell(meta["title"], fname, main_html, sb, css_in, js_in, sr_in)
        (out_dir / fname).write_text(page_html, encoding="utf-8")

    # 2. Emit Appendix Pages
    for ak, adata in rendered_appendices.items():
        fname = f"appendix-{ak}.html"
        meta = adata["meta"]
        toc_items = "".join(
            f'<li><a href="#{t["id"]}">{html_lib.escape(t["text"])}</a></li>' for t in adata["toc"]
        )
        toc_box = f'<details class="ch-toc" open><summary>📑 附录目录（{len(adata["toc"])} 节）</summary><ul>{toc_items}</ul></details>' if adata["toc"] else ""
        main_html = (
            f'<article class="board-panel">'
            f'<span class="part-pill pill-p2">形式化附录 · Appendix {meta["letter"]}</span>'
            f'{toc_box}'
            f'{adata["body_html"]}'
            f'{make_pager(fname)}'
            f'</article>'
        )
        sb = build_sidebar_html(fname, landed_chapters, landed_appendices)
        page_html = build_page_shell(meta["title"], fname, main_html, sb, css_in, js_in, sr_in)
        (out_dir / fname).write_text(page_html, encoding="utf-8")

    # 3. Emit Outline Page (outline.html)
    outline_md = OUTLINE_PATH.read_text(encoding="utf-8") if OUTLINE_PATH.exists() else "# 总纲缺失"
    outline_body, outline_toc, _ = render_markdown(outline_md)
    outline_main = (
        f'<article class="board-panel">'
        f'<span class="part-pill pill-p1">全书终极正交大纲 · Master Syllabus</span>'
        f'{outline_body}'
        f'{make_pager("outline.html")}'
        f'</article>'
    )
    (out_dir / "outline.html").write_text(
        build_page_shell("全书终极正交大纲", "outline.html", outline_main, build_sidebar_html("outline.html", landed_chapters, landed_appendices), css_in, js_in, sr_in),
        encoding="utf-8",
    )

    # 4. Emit Dedicated 16-Plate 3D Gallery Page (gallery.html)
    all_plate_cards = "".join(
        render_plate_card(pl, plate_srcs[pl["num"]], landed_chapters)
        for pl in PLATES_META
        if pl["num"] in plate_srcs
    )
    anim_cards = "".join(
        f'<article class="plate-card" data-plate-vol="ANIM">'
        f'<div class="plate-thumb-wrap" data-lightbox-src="{anim_srcs[an["id"]]}" data-lightbox-title="{html_lib.escape(an["title"])}" data-lightbox-cap="{html_lib.escape(an["desc"])}">'
        f'<img src="{anim_srcs[an["id"]]}" alt="{html_lib.escape(an["title"])}">'
        f'<span class="plate-zoom-hint">▶ 放大 SVG 动图</span>'
        f'</div>'
        f'<div class="plate-meta"><strong>{html_lib.escape(an["title"])}</strong><p>{html_lib.escape(an["desc"])}</p></div>'
        f'</article>'
        for an in ANIM_SVGS
        if an["id"] in anim_srcs
    )
    gallery_main = f"""
    <section class="board-panel">
      <span class="part-pill pill-p2">3D 绿色粉笔黑板教学彩版馆 · 16 幅立体彩版 + 3 幅矢量动图</span>
      <h1>全书 16 幅 3D 绿色粉笔黑板立体教学彩版画廊</h1>
      <p>单画师统一视觉规范：深苔藓绿哑光黑板（<code>#143529</code>）、等轴测 3D 粉笔透视、木质画框边际与五色语义粉笔（暖白/鹅黄/天蓝/翠绿/珊瑚红）。点击任意彩版即可打开全屏放大灯箱（支持键盘 <code>←</code> / <code>→</code> / <code>Esc</code> 切换）。</p>
      <div class="ctrl-bar">
        <button type="button" class="btn active" data-gal-filter="ALL">全部展示 ({plates_found} 彩版 + {len(anim_srcs)} 动图)</button>
        <button type="button" class="btn" data-gal-filter="V1">第一卷 · 永恒理论</button>
        <button type="button" class="btn" data-gal-filter="V2">第二卷 · 五十年史</button>
        <button type="button" class="btn" data-gal-filter="V3">第三卷 · 六大正交维</button>
        <button type="button" class="btn" data-gal-filter="V4">第四卷 · 模式与工程</button>
        <button type="button" class="btn" data-gal-filter="V5">第五卷 · 五大子系统</button>
        <button type="button" class="btn" data-gal-filter="ANIM">动态 SVG 演示 ({len(anim_srcs)})</button>
      </div>
      <h2>静态 3D 绿色粉笔黑板彩版（Plate 01 – Plate 16）</h2>
      <div class="plate-banner-grid">{all_plate_cards}</div>
      <h2>配套原生 CSS 动画矢量演示（Anim 01 – Anim 03）</h2>
      <div class="plate-banner-grid">{anim_cards}</div>
    </section>
    """
    (out_dir / "gallery.html").write_text(
        build_page_shell("16 幅 3D 绿黑板立体画廊", "gallery.html", gallery_main, build_sidebar_html("gallery.html", landed_chapters, landed_appendices), css_in, js_in, sr_in, wide=True),
        encoding="utf-8",
    )

    # 5. Emit Grand Book Home Page (index.html)
    vol_cards_html = []
    for vol in VOLUMES:
        ch_rows = []
        done_cnt = 0
        for ch_num in vol["chapters"]:
            meta = CHAPTER_META[ch_num]
            if ch_num in landed_chapters:
                done_cnt += 1
                ch_rows.append(
                    f'<li><a href="ch{ch_num:02d}.html"><strong>{html_lib.escape(meta["title"])}</strong></a> '
                    f'<span class="ev-tag ev-lint">已入编</span></li>'
                )
            else:
                ch_rows.append(
                    f'<li style="opacity:0.62">{html_lib.escape(meta["title"])} '
                    f'<span class="ev-tag ev-src">撰写中·重跑自动吸收</span></li>'
                )
        vol_cards_html.append(
            f'<div class="chalk-card">'
            f'<span class="part-pill {vol["pill_class"]}">{vol["num"]} · 已入编 {done_cnt}/{len(vol["chapters"])} 章</span>'
            f'<h3 style="margin-top:4px">{html_lib.escape(vol["title"])}</h3>'
            f'<p style="font-size:13px">{html_lib.escape(vol["subtitle"])}</p>'
            f'<ul class="chalk-list" style="font-size:13px">{"".join(ch_rows)}</ul>'
            f'</div>'
        )

    featured_nums = [1, 4, 5, 8, 9, 12, 2, 3]
    featured_cards = "".join(
        render_plate_card(PLATES_META[p - 1], plate_srcs[p], landed_chapters)
        for p in featured_nums
        if p in plate_srcs
    )

    total_chars = sum(c["char_count"] for c in rendered_chapters.values()) + sum(a["char_count"] for a in rendered_appendices.values())
    index_main = f"""
    <section class="board-panel">
      <span class="part-pill pill-p1">传习五十年的领域奠基专著 · 3D 绿色粉笔黑板交互阅读器</span>
      <h1>《跨操作系统桥接原理、正交维度与工程学》</h1>
      <p style="font-size:15px"><em>Principles, Orthogonal Dimensions, Historical Lineage, and Formal Engineering of Cross-OS Bridging</em></p>
      <div class="formula-box">
        𝒰<sub>Bridge</sub> = <span class="math-ub"><span class="math-ub-top">(𝒬<sub>1</sub> ⊥ 𝒬<sub>2</sub> ⊥ 𝒬<sub>3</sub> ⊥ 𝒬<sub>4</sub> ⊥ 𝒬<sub>5</sub> ⊥ 𝒬<sub>6</sub>)</span><span class="math-ub-lbl">横切六大正交维度（第三卷独立六章）</span></span>
        ⊗
        <span class="math-ub"><span class="math-ub-top">(𝒮<sub>1</sub> ⊥ 𝒮<sub>2</sub> ⊥ 𝒮<sub>3</sub> ⊥ 𝒮<sub>4</sub> ⊥ 𝒮<sub>5</sub>)</span><span class="math-ub-lbl">纵切五大正交子系统（第五卷独立五章）</span></span>
      </div>
      <div class="ctrl-bar">
        <span class="ev-tag ev-lint">已编译章节：{len(rendered_chapters)} / 24 章</span>
        <span class="ev-tag ev-src">已编译附录：{len(rendered_appendices)} / 4 附录</span>
        <span class="ev-tag ev-demo">3D 绿黑板立体彩版：{plates_found} / 16 幅 + {len(anim_srcs)} 动图</span>
        <span class="ev-tag ev-coral">正文体量：约 {total_chars // 1000} KB 学术 Markdown</span>
      </div>
      <div class="ctrl-bar">
        <a class="btn active" href="ch01.html">📖 从第 1 章（本体论）开始阅读</a>
        <a class="btn" href="gallery.html">🎨 浏览全部 16 幅 3D 绿黑板立体画廊</a>
        <a class="btn" href="outline.html">📜 查阅 5 卷 24 章终极正交大纲</a>
        {'<a class="btn" href="appendix-c.html">🖼 查阅附录 C 彩版视觉规范</a>' if 'c' in rendered_appendices else ''}
      </div>
    </section>

    <section class="board-panel">
      <span class="part-pill pill-p2">五卷全景书架 · Five-Volume Architecture</span>
      <h2>五卷 24 章互动导读（支持增量自动吸收新章节）</h2>
      <div class="grid-2">{"".join(vol_cards_html)}</div>
    </section>

    <section class="board-panel">
      <span class="part-pill pill-p3">精选 3D 绿色粉笔黑板立体图解 · Featured 3D Chalkboard Plates</span>
      <h2>核心 3D 绿黑板彩版精选（点击任意彩版全屏放大，或进入画廊看全 16 幅）</h2>
      <div class="plate-banner-grid">{featured_cards}</div>
      <div style="text-align:center;margin-top:16px">
        <a class="btn active" href="gallery.html">打开完整 16 幅 3D 绿黑板立体画廊 + 3 幅动态 SVG ▶</a>
      </div>
    </section>
    """
    (out_dir / "index.html").write_text(
        build_page_shell("专著总览首页", "index.html", index_main, build_sidebar_html("index.html", landed_chapters, landed_appendices), css_in, js_in, sr_in),
        encoding="utf-8",
    )

    # Hygiene self-check: ensure ZERO local user or workspace absolute paths leaked into generated HTML/JS/CSS
    leaks = []
    for gen_file in sorted(out_dir.rglob("*")):
        if gen_file.is_file() and gen_file.suffix in (".html", ".js", ".css"):
            txt = gen_file.read_text(encoding="utf-8")
            if re.search(r"(/" + r"Users/|/" + r"opt/[0-9]+)", txt):
                leaks.append(gen_file.name)

    stats = {
        "chapters_compiled": len(rendered_chapters),
        "chapters_list": sorted(rendered_chapters.keys()),
        "appendices_compiled": len(rendered_appendices),
        "appendices_list": sorted(rendered_appendices.keys()),
        "plates_copied": plates_found,
        "anim_svgs_copied": len(anim_srcs),
        "search_entries": len(search_index),
        "embed_images": embed_images,
        "hygiene_leaks": leaks,
        "output_dir": str(out_dir),
    }
    return stats


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Build 3D Green Chalkboard HTML Monograph")
    parser.add_argument("--out", default=str(DEFAULT_OUT_DIR), help="Output directory (default: monograph/html)")
    parser.add_argument("--embed-images", action="store_true", help="Base64-embed images & CSS/JS for standalone files")
    parser.add_argument("--shared-assets-prefix", default=None, help="Reuse shared image dir relative path (e.g. ../assets)")
    args = parser.parse_args(argv)

    stats = build_monograph(Path(args.out), embed_images=args.embed_images, shared_assets_prefix=args.shared_assets_prefix)
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    if stats["hygiene_leaks"]:
        print(f"ERROR: Local path leak detected in: {stats['hygiene_leaks']}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
