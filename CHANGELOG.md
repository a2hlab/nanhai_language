# Changelog — NanHai BridgeLanguage (`nanhai_language`)

本文件记录南海跨操作系统桥接形式语言（NanHai BridgeLanguage）、设计模式正本与工程开发流程规范的语义版本演进。既有冻结核心原件（`spec/frozen/`）保持逐字节只读。

## [3.0.0] — 2026-12-03

### Major Release — 50-Year Classic Textbook Trilogy, Full 3D Vintage Chalkboard Visuals & Round 2 P0 Zero-Out
- **传习 50 年经典教科书三部曲重构（从永恒原始概念 $\mathcal{X} \leadsto \mathcal{Y}$ 起手）**：
  - **Part I · 永恒理论核（完全脱离具体 OS 版本号）**：新增 `spec/01-FIRST-PRINCIPLES.md` 严格定义四个永恒原始概念——源系统 $\mathcal{X}$、宿主系统 $\mathcal{Y}$、系统失配 $\mathcal{M}(\mathcal{X},\mathcal{Y})$、跨系统桥接 $\mathcal{B}: \mathcal{X} \leadsto \mathcal{Y}$，一刀划清桥接与虚拟机/模拟器、源码移植的本质界碑；重构 `spec/02-BRIDGE-LANGUAGE.md`、`spec/03-DESIGN-PATTERNS.md`、`spec/04-FORMAL-FOUNDATIONS.md`。
  - **Part II · AI Agent 时代正向工程方法论**：完善 `process/01-SRS-EXTRACTION-METHOD.md`（5 层一手真源 SRS 抽取）与 `process/02-FORWARD-DEV-PIPELINE.md`（补全 Design/Architecture Swarm 受控比较协议与 candidate-set-relative 界定、强制单片复现的 Auto-Bisect、Batch Train 准入规则）。
  - **Part III · 当代工业级全栈实证篇（`AOSP 17.0.0_r1 ⇝ OpenHarmony 7.0.0.39`）**：新增 `spec/05-AOSP17-OH70-PROFILE.md` 独立承载三元边界公设、`HB-01..HB-11` Cookbook（含明确复合包标识与 `HB-03` 反例修复）、`HB-12` 独立验证床与 `V-*` 物理部署落点；升级 `examples/differences-69.json`、`examples/s03-clipboard.*`、`examples/w305-displayhash.*` 与 `examples/wms/WMS-{SRS,SDS}.md`。
- **Round 2 IEEE（6 P0 + 7 P1 + 1 P2）与 12 组对抗反例（`A01..A12`）全部硬拦截清零**：
  - **`A01`（Rule 5 无 `--req` 旁路）**：`G7_FaultInject.fault_cases[]` 纳入自包含 `fault_type` 与 `bound_apis`，`bridge_lint.py` 无条件检查 Rule 4/Rule 5，省略 `--req` 亦直接硬拦截；
  - **`A02 / A03`（`FALSIFIED_UNSUPPORTED` 无证据授予与处置冲突）**：拆分设计期 `DESIGN_FALSIFIED`（`E1/UNVERIFIED`）与运行期负例已证 `FALSIFIED_UNSUPPORTED`（强制要求 `G5_DualOracle == PASS` + `E5/VERIFIED` + 控制器签名），并实施 `(X, disposition, refusal_kind, certification_status)` 完整互斥状态机；
  - **`A04 / A05 / A06 / A12`（证据单调越级与 `G4` 单向检查）**：为 `BUILD_VERIFIED`、`HOST_VERIFIED`、`DEVICE_PARTIAL`、`HIL_GREEN`、`CERTIFIED_WITHIN_SCOPE`、`FALSIFIED_UNSUPPORTED` 实施全量必要条件强检，补齐 `G4_Aggregate ⇔ G4A ∧ G4B` 双向传播，并增设 `EVIDENCE_STALE` 状态；
  - **`A07`（模式安全义务规避）**：由 `P-03 / P-03.S1 / P-04.S1 / P-05 / P-12` 反推强制 `T == T2` 与 `SECURITY_PAGE_SWITCH` G7 用例；消除 `T2` 中跨版本演进定义漂移；
  - **`A08 / A10 / A11`（双向 `P↔HB` 覆盖、弃用别名与成员资格）**：实施双向 `Serves` 闭包（每项声明 `P` 须有非 `HB-12` 源码惯用法覆盖），Schema 精确枚举合法模式 ID，硬拒绝弃用别名 `P-06.S1` 与目录外 `P-01.S1`；
  - **`A09`（部署变更不失效摘要）**：新增可重算 `realization_digest` 与绑定 `scope + realization_digest + req_sha256` 的 `context_digest`，删除任一部署载具立即报 `CONTEXT_DRIFT`；
  - **`P-13` 统一三方鉴权律（`K-R2-06`）**：在 `spec/03` 与 `WMS-SDS.md` 统一 `owningUid / expectedHostUid / callingUid / userId / generation` 允许关系；
  - **69 项外键与命名空间净化（`K-R2-01 / K-R2-13`）**：将 PMS 差异 ID 更名为 **`PMS-01..PMS-12`**（消除与架构模式 `P-01..P-12` 碰撞），清除全部残余旧 `L` 编号与窗口 `负 Z` 表述，重写 22 条机读摘要为可读中文，新增 `bridge_lint.py differences` 校验命令与 `REQ.diff_id` 必填外键，并新增 `examples/w305-displayhash.{req.yaml,proof.json}` 真实负例卡片与完整 `W3-06-deny` 回归。
- **Round 2 Student（3 P0 + 10 P1 + 2 P2）全部清零**：
  - **修复 `HB-03` 语义反转（P0）**：明确裸整型魔数哨兵 `UNSET = -1` 混淆合法零值是**严禁反例**，标准做法必须使用显式状态枚举或 `std::optional<T>`；
  - **修复舞台 5 Batch Train 二分动画（P0）**：严格增加 **`[S4]` 独立单片复现 + `[S5]` 对照验证** 帧后方判定 `SINGLE_CAUSE(S4)`，未复现子集不染成 `CLEAN/CERTIFIED`；
  - **修复舞台 3 决策树唯一叶子（P0）**：补充二级判别问题使每条叶子路径收敛至**唯一 1 个首选模式 + 唯一 1 个模板 + 唯一主车道**，并将备选组合折叠在进阶说明中；
  - **消除 `G5` 双义碰撞（P1）**：WMS 安全护栏统一更名为 `SG-1..SG-5`，`G1..G7` 仅指 7 道顶层验证门禁；修复网页全局搜索计数、增加暂停/上一步/下一步控件与移动端响应式及 `prefers-reduced-motion` 支持。
- **3D 复古教学绿黑板粉笔美学全面升级**：
  - `docs/index.html`（及逐字节同步的离线单文件教科书副本）全面重绘为经典复古教室绿黑板（`#143529` → `#0e271e` + 粉笔笔触 SVG 滤镜 + 3D 等轴测粉笔图 + 5 大交互动画舞台）；
  - `README.md` 首页内嵌 3 幅 3D 绿黑板高清插图（`docs/assets/plate-01..03.jpg`）与 3 幅 GitHub 原生可播 CSS 动画 3D 绿黑板 SVG（`docs/assets/anim-01..03.svg`）。

## [2.1.0] — 2026-12-03
- 完成三层递进目录重构、三元边界公设、108 格分区、`P-13` 独立升格、`TEMPLATE_G`、`Rule 5`、5 舞台离线交互教材与 `AGENTS.md`。

## [2.0.0] — 2026-12-03
- 发布首版形式规范、去重模式目录、正向开发流程 v2.0、Draft 2020-12 Schema 与离线校验器。

## [0.1.0] — 2026-11-21
- 冻结核心原件：`GLOSSARY.md`、`THREE_ASPECTS.md`、`NINE_OPERATIONS.md`、`VOCABULARY.md`。
