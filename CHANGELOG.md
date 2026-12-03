# Changelog — NanHai BridgeLanguage (`nanhai_language`)

本文件记录南海跨操作系统桥接形式语言（NanHai BridgeLanguage）、设计模式正本与工程开发流程规范的语义版本演进。依据版本不可变纪律，既有冻结版本（`v0.1`）原文件保持只读，后续增强均通过递增语义版本号与显式迁移说明发布。

## [2.0.0] — 2026-12-03

### Added
- **正交形式语言正本**（`spec/BRIDGE_LANGUAGE_SPEC.md`）：建立基于标号迁移系统（LTS）与有界上下文交换图的形式化定义、四条核心公理（Becker 协议与 QoS、Kell/Drawbridge 非侵入与原生非干扰、Garfinkel/Ostia 跨边界不变量与异常闭合、正交可组合批量定理）、四层合约继承体系、九式操作代数语义、EBNF/YAML 正式文法与修正后的 7-Gate 范围认证公式 `CertifiedWithinScope(a, s, E, C)`。
- **去重归一化模式正本**（`spec/BRIDGE_PATTERNS_CANONICAL.md`）：严格二分为「Part A：12 项架构模式 `P-01..P-12`（归并 6 项寒冰架构子变体 `P-03.S1..P-10.S1`）」与「Part B：12 项工程实现惯用法 `HB-01..HB-12`」；明确将物理运行载具（`oh-kit`、`gpu-mali`、`zygote-x`、`app-bridge`）划归实例证据层实现落点，彻底消除跨维度正交污染。
- **正向开发工程流程 v2.0**（`process/BRIDGE_FORWARD_DEV_PROCESS_v2.md`）：完整吸收 Kimi 流程红队评审报告（P0-01..P0-14、P1-01..P1-14）与批量化红队审查报告（P0-01..P0-10）全部核心整改条文：
  - 统一设备矩阵（锁定 Pixel 9 原生 Android 参照机 vs DAYU600 / OnePlus 6 独立 OH 目标移植变体）；
  - 拆分 G4 为 `G4A`（构建/主机/变异/签名）与 `G4B`（真机部署/前后哈希/回滚演练）；
  - 统一 G6 为「同机 A/B/C 三种系统配置 × native/apps/performance 三类测试套件 + 基线回访 A'」；
  - 废除 `PASS_WITH_OBLIGATION` 与未批准 `NA`，统一门禁裁决集合为 `{PASS, FAIL, UNKNOWN, BLOCKED}`；
  - 建立 `REQ-<ID>.yaml` 严格 Schema、外部机械门禁统一退出码（`0..127`）与签名结果信封；
  - 固化 `run_suite.py` 假绿灯防呆外部包装器规范、Batch Train + Auto-Bisect（含交互故障 ddmin）状态机；
  - 建立 `feat/bridge-forward` ↔ `origin/main` 防长期漂移单向发布/强制回流协议与紧急 Hotfix 通道。
- **机器可读 JSON Schema 与离线校验器**：新增 Draft 2020-12 规范 `schemas/req-card.schema.json`、`schemas/proof-card.schema.json`，纯 Python 3 标准库静态校验器 `tools/bridge_lint.py`（内置正反例 `--selftest`），以及 `S-03 Clipboard` 示范样例 `examples/s03-clipboard.req.yaml` 与 `examples/s03-clipboard.proof.json`。
- **单文件离线教科书版 HTML**：发布 `docs/index.html`（单文件离线教科书版，可直接启用 GitHub Pages），内嵌 4 幅矢量架构图、全文检索过滤与 7-Gate 交互自检计算器。
- **归档完整性清单**：生成 `MANIFEST.sha256`。

### Inherited (Frozen Unmodified)
- 完整只读继承上游冻结核心规范 `GLOSSARY.md`（SHA-256 前缀 `96e11349d40fee04`）与 `three-aspects.md`、`nine-operations.md`、`vocabulary.md` 至 `spec/` 目录。

### Pending Integration
- `codex-forward-process-critique.md` 于本版构建时尚未落盘，后续落盘后经独立评审按 `2.0.x` 或 `2.1.0` 增量合入其 P0/P1 条文。

## [1.0.0] — 2026-12-03 (Historical Draft Baseline)
- 形成 `api-proof-formula-and-academic-foundations.md`（v3.2）、`bridge-language-visual-v3.md`（v3.0）、`bridge-forward-dev-process-v1.md` 与 12+6+12 模式目录初稿。

## [0.1.0] — 2026-11-21 (Frozen Core Definitions)
- 冻结 `GLOSSARY.md`、`three-aspects.md`、`nine-operations.md` 与 `vocabulary.md`。
