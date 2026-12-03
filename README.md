# NanHai BridgeLanguage (`nanhai_language`)

> **版本**：`2.0.0` ｜ **规范定位**：Android-on-OpenHarmony（AonH）跨操作系统桥接形式语言、去重归一设计模式正本与工业化正向开发流程规范

**NanHai BridgeLanguage** 是一套面向异构操作系统兼容桥接工程（以 Android AOSP 17 → OpenHarmony 7.0 为参考实现，并可推广至一般跨 OS 语义桥接）的形式化规范体系。本仓库将**领域语义基础、跨边界桥接机制、真机实例证据**严格正交分离，并提供可机检的 JSON Schema、零外部依赖的静态校验器与单文件离线教科书版文档。

---

## 0. 导论：双尺度双子塔连廊统一心智模型

为在单一正交体系中同时统领跨操作系统全局架构治理与单 API 工程落地，且严禁引入冗杂的“第五维”概念污染，NanHai BridgeLanguage 确立**「双尺度双子塔连廊（Dual-Scale Twin-Towers Skybridge）」统一心智模型**：将源操作系统（Android AOSP）与宿主操作系统（OpenHarmony）视为两座并立的异构系统塔楼，跨边界桥接即在两塔之间按严格力学与安全规范架设受控连廊。

### 0.1 宏观尺度（系统与语义域层 — 统领 69 项跨系统差异与 15 项 WMS 语义差异）

1. **语义差异地形图（4 类结构错位）**：
   - **主权宪法红线**：涉及硬件信任根、静默解除锁屏、全局桌面主权等不可让渡边界，**不架连廊、显式拒收**（对应 `P-08`、`P-10.S1`）；
   - **全局权威缺位**：源侧依赖 `system_server` 跨进程全局状态而宿主无对应服务，构建**联合门卫账本 `D_B` 与安装期白名单 ACL**（对应 `P-01`、`P-02`、`P-07`）；
   - **空间与层级范式错位**（15 项 WMS 语义差异主力）：双侧窗口 Z 序、合成树与手势归属范式不同，采取**父窗渲染下沉与有界焦点租约**（对应 `P-03`、`P-04`、`P-05`）；
   - **子系统能力落点偏移**（批量开发主力）：源侧 API 在宿主同名服务中缺失但另一官方子系统已提供原生能力，架设**跨子系统官方连廊**（对应 `P-11`、`P-06`、`P-09`、`P-12`）。
2. **走廊群总规与预算守恒**：系统层 10 组合约与跨概念合约共同约束全局架构；全部复杂场景收敛至 **12 项架构模式（`P-01..P-12`）**，并在全系统层面维持**宿主补丁预算与原生零回归预算全局守恒**。
3. **全局消险战役路线**：遵循三阶段收敛律——先划定主权红线不盲目进攻 → 借 8 轴降维将高危 L4/L3 差异压缩为无补丁合法连廊 → 通过 Batch Train 批量列车高速清零能力落点偏移项。

### 0.2 微观尺度（单个 API 的 1D→4D 双子塔连廊，与视觉正本四轴 100% 对齐）

- **1D（$X$ 轴，跨界线）**：源侧 Android (`-1`) → 桥接层 (`0`) → 宿主侧 OpenHarmony (`+1`)，无状态同层直译（$S_B = \varnothing$）；
- **2D（$X \times Y$ 平面，换楼层）**：叠加 $Y$ 轴「架构层级落点 4 级」（应用内渲染/RS 子树 `-1` → 进程间协作/`D_B` `-0.33` → 跨子系统官方通道 `+0.33` → 公共系统内核 `+1`），遇同层撞墙时主动换楼层、降维破局；
- **3D（$X \times Y \times Z$ 立体，分隔离通道）**：叠加 $Z$ 轴「风险与隔离深度 3 区」（原生零触碰绿区 `-1` → 窄门受控蓝区 `0` → 不可让渡安全红区 `+1`），确保同层多条连廊在权限与故障域上互不串扰；
- **4D（$X \times Y \times Z \times T$ 时空，按时切廊）**：叠加时间与状态轴 $T$（LTS 状态迁移、支付/锁屏安全页零延迟退让、异步延迟挂载、死亡联合回收与跨版本契约演化）；
- **7-Gate 不是第 5 维**：7-Gate 范围认证公式作为每条走廊出入口的**机械验收门禁**（设计审图 3 关 + 运行实证 5 子门），绝不另造 5D。

---

## 1. 第一性原理与数学交换图

跨操作系统桥接的本质问题，是在源系统标号迁移系统 $\mathcal{L}_A = (S_A, \Sigma_A, \to_A, s_{A,0})$ 与宿主系统标号迁移系统 $\mathcal{L}_H = (S_H, \Sigma_H, \to_H, s_{H,0})$ 之间，构造一组**有界上下文 $C$ 下的可观测精化映射（Observational Refinement Bridge）** $\mathcal{B} = (\alpha, \tau, \rho)$：

```text
          a ∈ Σ_A（源侧契约调用与可观测事件）
    S_A ───────────────────────────────────────► S'_A
     │                                             ▲
  τ  │ 桥接降维/适配算子（九式操作组合）              │ ρ 读投影 / 异常闭合
     ▼                                             │
    S_H ───────────────────────────────────────► S'_H
          h ∈ Σ_H（宿主官方原语或窄门禁受控路径）
```

在显式声明的验证上下文 $C = (\text{REQ}_{\text{rev}}, \text{SrcLock}, \text{Tree}, \text{Artifact}, \text{DeviceProfile}, \text{Suite}, \text{Policy})$ 内，桥接实现 $s$ 对源侧 API $a$ 满足**范围认证条件**：

$$\text{CertifiedWithinScope}(a, s, E, C) \iff \bigwedge_{g \in \{G_1, G_2, G_3, G_{4A}, G_{4B}, G_5, G_6, G_7\}} \text{Pass}(g, E, C) \;\land\; \text{EvidenceFresh}(E, C) \;\land\; \text{ContextMatch}(E, C) \;\land\; \text{SigValid}(E)$$

本公式严格区分**设计期必要条件（Phase I：$G_1 \land G_2 \land G_3$，可前置证伪但不可独立证实）**与**运行期受控实证条件（Phase II：$G_{4A} \land G_{4B} \land G_5 \land G_6 \land G_7$）**；任何结论不得外推至上下文 $C$ 之外的未测形态、未测版本或未测组合。

---

## 2. 严格三正交维度总览

本规范以**严格正交与零重复**为最高组织原则，明确区分三个独立维度，严禁跨维混写：

| 维度 | 核心问题 | 规范载体 | 严禁混淆事项 |
|---|---|---|---|
| **维度 I：语义基础（Semantic Foundation）** | 源系统承诺了什么？对象的身份、权威、状态机与失败边界是什么？ | `spec/GLOSSARY.md`、`spec/VOCABULARY.md`、`spec/THREE_ASPECTS.md` §1、`schemas/req-card.schema.json` | 不得将源码类名、Binder 注册名或临时实现路径等同于领域概念或权威来源 |
| **维度 II：桥接机制（Bridge Mechanism）** | 源侧与宿主存在失配时，如何通过最小代数操作与可复用结构处理边界差异？ | `spec/NINE_OPERATIONS.md`、`spec/BRIDGE_LANGUAGE_SPEC.md`、`spec/BRIDGE_PATTERNS_CANONICAL.md`（Part A 架构模式 `P-01..P-12` ⊥ Part B 工程惯用法 `HB-01..HB-12`） | 不得将「存在调用路径」等同于「语义等价」；不得将架构模式与源码惯用法混编，更不得将物理运行载具混入模式分类 |
| **维度 III：实例证据（Instance Evidence）** | 在具体版本、物理载具、设备序列号与外部判据下，该判断是否成立？证据达到何种强度？ | `spec/THREE_ASPECTS.md` §3、`schemas/proof-card.schema.json`、`process/BRIDGE_FORWARD_DEV_PROCESS_v2.md` | 物理运行载具（`oh-kit`、`gpu-mali`、`zygote-x`、`app-bridge`、L0–L6 栈位）归属**实例证据层实现落点**；静态证据不得越级宣称为真机实证 |

---

## 3. 仓库结构与导航

```text
nanhai_language/
├── VERSION                                  # 语义版本号（2.0.0）
├── CHANGELOG.md                             # 版本演进与变更日志
├── MANIFEST.sha256                          # 归档完整性 SHA-256 清单
├── README.md                                # 本文档：项目总纲与快速开始
├── spec/
│   ├── GLOSSARY.md                          # [冻结继承] 统计口径与核心系统服务词汇表（sha256: 96e11349d40fee04）
│   ├── THREE_ASPECTS.md                     # [冻结继承] 语义基础 / 桥接机制 / 实例证据三方面定义
│   ├── NINE_OPERATIONS.md                   # [冻结继承] 九式最小桥接操作 v0.1
│   ├── VOCABULARY.md                        # [冻结继承] 形式语言核心对象与关系约束 v0.1
│   ├── BRIDGE_LANGUAGE_SPEC.md              # 桥接形式语言完整规范（LTS、四公理、四层合约、九式代数、文法、7-Gate）
│   └── BRIDGE_PATTERNS_CANONICAL.md         # 唯一去重归一化模式正本（Part A 12 架构模式+6 变体 / Part B 12 工程惯用法）
├── process/
│   └── BRIDGE_FORWARD_DEV_PROCESS_v2.md     # 吸收红队评审 P0/P1 整改条文的 Phase 0–7 正向开发流程 v2.0
├── schemas/
│   ├── req-card.schema.json                 # REQ-<ID>.yaml 严格 JSON Schema（Draft 2020-12）
│   └── proof-card.schema.json               # bridge-proof-card/v2 严格 JSON Schema（Draft 2020-12）
├── tools/
│   └── bridge_lint.py                       # 纯 Python 3 标准库离线校验器（含正/负例 --selftest）
├── examples/
│   ├── s03-clipboard.req.yaml               # S-03 剪贴板桥接规范 REQ 卡片正例
│   └── s03-clipboard.proof.json             # S-03 剪贴板桥接证明卡正例（诚实 L1 状态）
└── docs/
    └── index.html                           # 单文件离线教科书版 HTML（适配 GitHub Pages）
```

---

## 4. `bridge_lint.py` 快速开始

`tools/bridge_lint.py` 仅依赖 Python 3.9+ 标准库（零第三方 `pip` 包依赖），支持对需求规格卡（`.req.yaml`）与证明卡（`.proof.json`）执行 Schema 结构校验、跨字段语义引用检查、Fail-Closed 门禁单调性验证及防伪负例自检。

```bash
# 1. 运行内置正例与故意篡改负例全量自测
python3 tools/bridge_lint.py --selftest

# 2. 校验单个需求规格卡（YAML 1.2 JSON 兼容子集）
python3 tools/bridge_lint.py req examples/s03-clipboard.req.yaml

# 3. 校验单个证明卡，并与对应 REQ 卡片联合交叉核验
python3 tools/bridge_lint.py proof examples/s03-clipboard.proof.json --req examples/s03-clipboard.req.yaml

# 4. 校验归档完整性清单
shasum -a 256 -c MANIFEST.sha256
```

---

## 5. 文档阅读路径

- **查阅单文件离线教科书**：直接用浏览器打开 `docs/index.html`（内置 4 幅矢量架构图、交互模式检索与 7-Gate 范围认证计算器）。
- **理解理论与文法**：先读 `spec/THREE_ASPECTS.md` → `spec/NINE_OPERATIONS.md` → `spec/BRIDGE_LANGUAGE_SPEC.md`。
- **进行架构选型与源码落位**：查阅 `spec/BRIDGE_PATTERNS_CANONICAL.md`（Part A 选架构模式，Part B 选工程惯用法，Part C 核对物理载具正交落点）。
- **执行日常工程交付与门禁验收**：遵循 `process/BRIDGE_FORWARD_DEV_PROCESS_v2.md` 并接入 `schemas/` 与 `tools/bridge_lint.py`。
