# NanHai BridgeLanguage (`v3.0.0`)

> **跨操作系统桥接（Cross-OS Bridging）的永恒理论体系、AI Agent 时代正向工程方法论与工业级形式化校验工具链**  
> **在线 / 离线 3D 绿色粉笔黑板互动教科书**：[`docs/index.html`](docs/index.html) ｜ **规范版本**：`3.0.0` ｜ **冻结原件**：[`spec/frozen/`](spec/frozen/)（逐字节只读）

---

## 一、从第一性原理出发：什么是跨操作系统桥接？

在计算机系统漫长的演进史上，任何需要**不改写应用源码、不重演整机虚拟化**而将源操作系统生态迁移至异构宿主操作系统的工程，都面临同一个不可再分的本质问题：

$$\mathcal{B} : \mathcal{X} \leadsto \mathcal{Y}$$

其中四个永恒原语完全不依赖具体操作系统版本号：
- **源系统 $\mathcal{X}$**：既有应用生态所依赖的接口语义、生命周期与权限契约；
- **宿主系统 $\mathcal{Y}$**：目标硬件上运行并握有系统主权与安全红线的底层操作系统；
- **结构性语义失配 $\mathcal{M}(\mathcal{X}, \mathcal{Y})$**：双侧在架构落点、全局权威、资源边界、状态迁移与安全主权上不可靠“同名函数”消解的本质差异；
- **有界上下文桥接转换器 $\mathcal{B} = (\tau_{\text{req}}, \rho_{\text{resp}}, \delta_{\text{fail}})$**：在锁定上下文 $C$ 内将 $\mathcal{X}$ 调用转译至 $\mathcal{Y}$ 官方原语或有界局部状态，并将不可让渡安全红线闭合于显式拒收集合 $\bot_C$。

| 技术路线 | 运行信任边界 | 宿主侵入度 | 与跨 OS 桥接（$\mathcal{B}: \mathcal{X} \leadsto \mathcal{Y}$）的本质边界 |
|---|---|---|---|
| **整机虚拟化 / 模拟器（VM）** | 完整模拟客体内核与虚拟硬件 | 隔离强，但双系统内存与调度开销巨大 | 桥接不运行客体完整内核，而是复写/转译系统服务边界至宿主原生子系统 |
| **应用源码移植（Source Porting）** | 逐个改写上层应用源码 | 宿主 0 改动，但每款应用重复付出改造成本 | 桥接面向**未改源码的二进制/标准应用生态**，在系统接口边界统一收敛差异 |
| **跨 OS 桥接（NanHai BridgeLanguage）** | 以宿主安全主权为最高边界的窄协议转换器 | 外挂 `Adaptor` 优先、原生零路径触碰 | 兼得原生性能与生态复用，同时以形式化坐标、设计模式与 7 门/8 检查点锁死安全与回归底线 |

---

## 二、全视觉教学图谱（3D 绿色粉笔黑板彩版 × 原生动态图解）

### 彩版 I · 永恒原语 $\mathcal{X} \leadsto \mathcal{Y}$ 与 1D–4D 双子塔连廊

![3D Chalkboard Plate 01: X to Y 4D Twin-Towers](docs/assets/plate-01-x-to-y-4d-towers.jpg)

![Animated 3D Chalkboard 01: X to Y 4D Twin-Towers](docs/assets/anim-01-x-to-y-4d.svg)

### 彩版 II · 当代工业实例：WMS 15 / AMS 10 / PMS 12 与 `SG-1..SG-5` 安全护栏

![3D Chalkboard Plate 02: WMS AMS PMS 3D Layers](docs/assets/plate-02-wms-ams-pms-3d.jpg)

![Animated 3D Chalkboard 02: WMS AMS PMS 3D Layers](docs/assets/anim-02-wms-ams-pms-3d.svg)

### 彩版 III · AI Agent 时代：受控 Swarm 赛马、不可变批量列车与 `[S4]` 单片二分

![3D Chalkboard Plate 03: Controlled Swarm and Immutable Batch Train](docs/assets/plate-03-swarm-and-batch-train.jpg)

![Animated 3D Chalkboard 03: Controlled Swarm, Batch Train, and S4 Single-Slice Auto-Bisect](docs/assets/anim-03-batch-train-bisect.svg)

---

## 三、五块积木掌握全局（零黑话入门主干）

任何一项跨 OS 桥接工程（无论底层是哪两个操作系统），本质上都沿着五块积木展开：
1. **划清边界（Boundary）**：区分可复用协议层与硬件敏感栈（`hardware_sensitive`），划出不可逾越的宿主安全主权红线；
2. **锁定合同（Contract / SRS）**：用五层一手真源反向抽取纯 WHAT 需求（`REQ-<ID>.yaml`），写清允许面、拒收面与独立外部判据；
3. **标定差异（Dislocation & 4D Profile）**：先用四大宏观错位定位问题，再由实现剖面派生 4D 坐标 `(X, Y, Z, T)` 与 7 套标准模板（`TEMPLATE_A..G`）；
4. **选定接法（Patterns & Cookbook）**：走**严格唯一叶 5 步决策树**，从 13 项通用设计模式（`P-01..P-13`）精准锁定 1 个主模式与 1 条工程车道；
5. **护栏与实证（7 Gates / 8 Checkpoints）**：用外部防伪验证（`G1..G3` 审图 + `G4A/G4B/G5/G6/G7` 实证）、可计算防篡改摘要与严格单调证据阶梯（`E0..E5`）锁定范围认证。

---

## 四、三编典藏教科书导航（50 年结构分离设计）

| 编次 | 章节与文件 | 核心内容 | 版本依赖性 |
|---|---|---|---|
| **第一编 · 永恒理论核心** | [卷 1 · 第一性原理与 1D–4D 透镜](spec/01-FIRST-PRINCIPLES.md) | 永恒原语 $\mathcal{X},\mathcal{Y},\mathcal{M},\mathcal{B}$、与 VM/移植边界、四公理直觉与双尺度双子塔 | **OS 版本无关** |
| **第一编 · 永恒理论核心** | [卷 2 · 桥接语言唯一规范源](spec/02-BRIDGE-LANGUAGE.md) | 唯一命名空间、九式规范算子、`(X, disposition, refusal_kind)` 状态机、108 格分区与 7 模板 | **OS 版本无关** |
| **第一编 · 永恒理论核心** | [卷 3 · 通用设计模式与唯一叶决策树](spec/03-DESIGN-PATTERNS.md) | 严格唯一叶 5 步决策树、18 项冻结模式 ID（`P-01..P-13` + 5 变体）、`P-13` 三方 UID 律、模式驱动 `T2` | **OS 版本无关** |
| **第一编 · 永恒理论核心** | [卷 4 · 形式化底座与 7 门/8 检查点认证](spec/04-FORMAL-FOUNDATIONS.md) | LTS 同步/异步迹示例、精化义务覆盖矩阵、双向 `G4`、可计算摘要、证据单调表与完整 EBNF | **OS 版本无关** |
| **第二编 · AI 时代正向方法论** | [流程卷 1 · 五层真源 SRS 抽取流水线](process/01-SRS-EXTRACTION-METHOD.md) | AOSP/CTS/参照机/宿主底座/商业生态五层抽取与 DoR 准出门 | 通用工程方法 |
| **第二编 · AI 时代正向方法论** | [流程卷 2 · 正向工程流程与受控 Swarm](process/02-FORWARD-DEV-PIPELINE.md) | Phase 0–7、受控 Swarm 赛马、不可变 Batch Train、单片 `[S4]` Auto-Bisect、退出码规范 | 通用工程方法 |
| **第二编 · 治理准则** | [仓库最高作业准则（AGENTS.md）](AGENTS.md) | 第一性原理 / 严密逻辑 / 第一性原理实验 / 受控 Swarm 四大最高准则与红线 | 通用治理 |
| **第三编 · 当代工业实例** | [卷 5 · `AOSP 17 ⇝ OH 7.0` 实例剖面](spec/05-AOSP17-OH70-PROFILE.md) | 三元边界公设、69 项分域（含 `PMS-01..12`）、`HB-01..11` Cookbook（修平 `HB-03`）、`HB-12` 与 `V-*` | 绑定当代基线 |
| **第三编 · 当代工业实例** | [WMS 15 项纯 WHAT SRS](examples/wms/WMS-SRS.md) & [SDS 设计](examples/wms/WMS-SDS.md) | 完整 15 项窗口差异需求与 0 宿主补丁设计、`SG-1..SG-5` 护栏、覆盖度实证报告 | 绑定当代基线 |
| **第三编 · 机读资产与复审** | [69 项全局差异账本](examples/differences-69.json) ｜ [S-03 正例](examples/s03-clipboard.req.yaml) ｜ [W3-05 负例](examples/w305-displayhash.req.yaml) | 69 项 4D 编目 JSON、正负双例 REQ/Proof 卡片、[Round 1 追踪](docs/REBUTTAL_R1.md) & [Round 2 追踪](docs/REBUTTAL_R2.md) | 机检闭环 |

---

## 五、离线零依赖校验工具快速开始（`tools/bridge_lint.py`）

无需安装任何第三方 Python 包（仅依赖 Python 3.9+ 标准库）：

```bash
# 1. 运行全量内置自测（48 组正/负例，含 IEEE Round 2 全部 12 组对抗反例 A01..A12）
python3 tools/bridge_lint.py --selftest

# 2. 校验正向需求卡与证明卡（剪贴板 S-03，含可计算 realization_digest 与 context_digest 防篡改核验）
python3 tools/bridge_lint.py req examples/s03-clipboard.req.yaml
python3 tools/bridge_lint.py proof examples/s03-clipboard.proof.json --req examples/s03-clipboard.req.yaml

# 3. 校验负空间主权拒收示范卡（DisplayHash W3-05，TEMPLATE_F + DESIGN_FALSIFIED）
python3 tools/bridge_lint.py req examples/w305-displayhash.req.yaml
python3 tools/bridge_lint.py proof examples/w305-displayhash.proof.json --req examples/w305-displayhash.req.yaml

# 4. 校验 69 项全局差异账本（核查 69/69 坐标、PMS-01..12 消歧、零机拼摘要与 req_refs 存在性）
python3 tools/bridge_lint.py differences examples/differences-69.json

# 5. 校验全仓完整 SHA-256 清单
shasum -a 256 -c MANIFEST.sha256
```

---

## 六、冻结原件与诚实证据声明

- `spec/frozen/{GLOSSARY,THREE_ASPECTS,NINE_OPERATIONS,VOCABULARY}.md` 逐字节冻结只读（`GLOSSARY.md` SHA-256 前缀恒为 `96e11349d40fee04`）。
- 仓库内全部架构设计、69 项账本与 `SPEC_APPROVED` / `DESIGN_FALSIFIED` 示范卡片均诚实标注 `evidence_level: source_only`、`verification_state: UNVERIFIED`；离线静态校验自测（`48/48`）与 `MANIFEST.sha256` 校验结果为可复现的确定性 `verified` 输出。
