# 第 2 章　语义等价、双神谕裁决与三元边界公设
## Semantic Equivalence, Dual-Oracle Epistemology, and Ternary Boundary Axioms

> **教学彩版锚点**：本章主锚定 3D 绿色粉笔黑板教学彩版 **`Plate 11`**（《双神谕裁决台、同机 3×3 零回归矩阵与 `G3↔G7` 故障注入实验台》），并前承 **`Plate 01`**（《双子塔本体论、四原语与 1D–4D 渐进连廊全景图》）、后启 **`Plate 04`**（《108 格全分区立方体与四重完备性总锁链》）。
> **理论定位**：本章隶属第一卷（50 年纯理论不变量），严格独立于具体商业操作系统版本与硬件机型，全部推导遵循 **`[AXIOMATIC_PROOF]`** 标准，解决跨操作系统桥接的三大认识论基石问题：**语义等价的形式定义、真值裁决的双神谕机制、以及工程声明可证伪的三元边界公设与主权定理**。

---

## 2.0 核心命题与边界声明 `[AXIOMATIC_PROOF]`

第 1 章已证明，在异构操作系统 $\mathcal{X}$ 与 $\mathcal{Y}$ 之间不存在零残差、零拒收的全域同构。这一结论直接引出跨系统工程最核心的认识论困境：如果桥接系统 $\mathcal{B} \parallel \mathcal{Y}$ 与原生源系统 $\mathcal{X}$ 在底层实现、内部迁移步数、错误细节乃至硬件能力上均不可能逐比特相同，那么**究竟在何种严格数学意义下，才可宣称 $\mathcal{B}$ “语义正确”地桥接了 $\mathcal{X}$？**

若等价标准定得过强（要求强双模拟或内部状态同构），则任何现实桥接在数学上皆不可实现；若等价标准定得过弱（仅凭开发者主观目测或单一自写测试桩通过即宣称兼容），则系统必然沦为充满隐藏黑洞与安全漏洞的伪实现。

**本章核心命题（Proposition 2.0）** `[AXIOMATIC_PROOF]`：跨操作系统桥接的正确性必须同时锚定三个正交支柱：
1. **数学语义支柱**：以复合标记迁移系统（LTS）上的**有界上下文弱双模拟与可观测精化（$\mathcal{L}_{\mathcal{B}\parallel\mathcal{Y}} \preceq_{C,\Delta_C} \mathcal{L}_{\mathcal{X}}$）**取代空泛的“兼容”口号，并将正确性分解为正向精化（$\text{Obl}_1$）、负空间安全闭合（$\text{Obl}_2$）与原生非干扰（$\text{Obl}_3$）三项正交义务；
2. **经验认识论支柱**：以**双神谕裁决机制**（活体原生源神谕 $\mathcal{O}_{\mathcal{X}}^{\text{native}}$ $\times$ 同机三组宿主零回归神谕 $\mathcal{O}_{\mathcal{Y}}^{\text{native}}$）与**证据单调性铁律**彻底切断“自写替身自证”的循环论证；
3. **边界与主权公设支柱**：以**三元边界公设 $\Omega = \langle (\mathcal{X}_v, \mathcal{Y}_w), \mathcal{C}_{\mathrm{contract}}, \mathcal{H}_{\mathrm{wire}} \rangle$** 界定声明的精确有效域，并以**安全主权不可让渡定理**确立不可逾越的宪法级红线。

---

## 2.1 标记迁移系统（LTS）与弱双模拟交换图 `[AXIOMATIC_PROOF]`

### 2.1.1 复合迁移系统定义

沿用第 1 章对源系统 $\mathcal{L}_{\mathcal{X}}$ 与宿主系统 $\mathcal{L}_{\mathcal{Y}}$ 的 LTS 定义，将桥接转换器 $\mathcal{B} = (\tau_{\text{req}}, \rho_{\text{resp}}, \delta_{\text{fail}}; S_{\mathcal{B}}, \Delta_C, \bot_C)$ 与宿主系统 $\mathcal{L}_{\mathcal{Y}}$ 同步并行组合，定义**复合迁移系统（Composite LTS）**：

$$\mathcal{L}_{\mathcal{B} \parallel \mathcal{Y}} \;=\; \Big(S_{\mathcal{B}} \times S_{\mathcal{Y}},\; \Sigma_{\mathcal{X}}^{\text{in}} \cup \Sigma_{\mathcal{X}}^{\text{out}} \cup \{\tau\},\; \to_{\mathcal{B} \parallel \mathcal{Y}},\; (s_{\mathcal{B},0}, s_{\mathcal{Y},0}),\; \mathrm{Obs}_{\mathcal{Y}}\Big)$$

其中全局静音动作 $\tau$ 吸收桥接内部状态维护（$\tau_{\mathcal{B}}$）与宿主内部调度迁移（$\tau_{\mathcal{Y}}$）。复合迁移关系 $\to_{\mathcal{B} \parallel \mathcal{Y}}$ 由四条结构操作语义（SOS）规则精确定义：

1. **正向转译迁移（Forward Translation Rule）**：对于源侧合法输入 $a \in \Sigma_{\mathcal{X}}^{\text{in}}$（显式附带不可伪造调用者身份 $u$），若 $\tau_{\text{req}}(a, s_{\mathcal{B}}) = (y^*, s'_{\mathcal{B}})$ 且宿主存在有限迁移序列 $s_{\mathcal{Y}} \xrightarrow{y^*}_{\mathcal{Y}} s'_{\mathcal{Y}}$ 伴随宿主输出 $r^*$，则：
   $$(s_{\mathcal{B}}, s_{\mathcal{Y}}) \;\xrightarrow{a}\; \xrightarrow{\tau^*}\; \xrightarrow{\rho_{\text{resp}}(r^*, s'_{\mathcal{B}})}\; (s'_{\mathcal{B}}, s'_{\mathcal{Y}})$$
2. **安全/能力拒收迁移（Fail-Closed Refusal Rule）**：若守卫裁决 $\tau_{\text{req}}(a, s_{\mathcal{B}}) = \bot_{\text{guard}}$，则宿主状态严格保持不变（$s'_{\mathcal{Y}} = s_{\mathcal{Y}}$），经 $\delta_{\text{fail}}$ 一步闭合返回 $\bot_C$ 中的同形异常或规范空对象：
   $$(s_{\mathcal{B}}, s_{\mathcal{Y}}) \;\xrightarrow{a}\; \xrightarrow{\delta_{\text{fail}}(\bot_{\text{guard}}, s_{\mathcal{B}})}\; (s_{\mathcal{B}}, s_{\mathcal{Y}})$$
3. **宿主异步故障与安全抢占迁移（Asynchronous Preemption & Reclamation Rule）**：当宿主发生外部系统事件 $e \in \{\text{PROCESS\_KILL}, \text{SERVICE\_RESTART}, \text{SECURITY\_PAGE\_SWITCH}, \text{PERMISSION\_REVOKE}, \text{TIMEOUT\_TTL}\}$ 时，触发桥态同步或零延迟退让迁移 $(s_{\mathcal{B}}, s_{\mathcal{Y}}) \xrightarrow{\tau_{\text{preempt}}} (s'_{\mathcal{B}}, s'_{\mathcal{Y}})$，强制归还所有借用资源与图形围栏；
4. **宿主原生独立迁移（Native Orthogonal Rule）**：对于任意宿主原生应用动作 $y_{\text{nat}} \in \mathrm{Native}(\mathcal{Y})$，桥态保持完全不动且控制流零交集：
   $$(s_{\mathcal{B}}, s_{\mathcal{Y}}) \;\xrightarrow{y_{\text{nat}}}\; (s_{\mathcal{B}}, s'_{\mathcal{Y}}) \quad \text{当且仅当} \quad s_{\mathcal{Y}} \xrightarrow{y_{\text{nat}}}_{\mathcal{Y}} s'_{\mathcal{Y}}$$

### 2.1.2 弱迁移与模允许残差的弱双模拟

遵循 Milner（1989）的弱迁移记法，令 $\xRightarrow{\epsilon} \triangleq (\xrightarrow{\tau})^*$ 表示零步或有限步内部静音迁移，令 $\xRightarrow{\alpha} \triangleq \xRightarrow{\epsilon} \xrightarrow{\alpha} \xRightarrow{\epsilon}$ 表示吸收内部步的可观测迁移（$\alpha \neq \tau$）。令 $\approx_{\Delta_C} \subseteq \Sigma_{\mathcal{X}}^{\text{out}} \times \Sigma_{\mathcal{X}}^{\text{out}}$ 为在锁定上下文 $C$ 下经机读契约显式声明的**允许残差等价关系**（满足自反性、对称性及有界残差约束，例如时间戳精度折算或显式降级字段声明）。

**定义 2.1（有界上下文弱双模拟，Bounded-Context Weak Bisimulation Modulo $\Delta_C, \bot_C$）** `[AXIOMATIC_PROOF]`：
在锁定上下文 $C$ 内，源系统受限输入域划分为正空间（$\Sigma_C^+ = \mathbf{Allow} \sqcup \mathbf{Degrade}$）与负空间（$\Sigma_C^- = \mathbf{Refuse}$）。称二元关系 $\mathcal{R} \subseteq S_{\mathcal{X}} \times (S_{\mathcal{B}} \times S_{\mathcal{Y}})$ 为模 $(\Delta_C, \bot_C)$ 的**有界上下文弱双模拟**，当且仅当对任意 $(s_{\mathcal{X}}, (s_{\mathcal{B}}, s_{\mathcal{Y}})) \in \mathcal{R}$ 均满足以下三条共归纳条款：

1. **正空间前向模拟（Forward Simulation on $\Sigma_C^+$）**：对任意 $a \in \Sigma_C^+$ 及 $s_{\mathcal{X}} \xRightarrow{a} \xRightarrow{o_{\mathcal{X}}} s'_{\mathcal{X}}$，存在 $(s'_{\mathcal{B}}, s'_{\mathcal{Y}})$ 与输出 $o_{\mathcal{B}}$，使得 $(s_{\mathcal{B}}, s_{\mathcal{Y}}) \xRightarrow{a} \xRightarrow{o_{\mathcal{B}}} (s'_{\mathcal{B}}, s'_{\mathcal{Y}})$、$o_{\mathcal{B}} \approx_{\Delta_C} o_{\mathcal{X}}$，且 $(s'_{\mathcal{X}}, (s'_{\mathcal{B}}, s'_{\mathcal{Y}})) \in \mathcal{R}$；
2. **正空间后向模拟（Backward Simulation on $\Sigma_C^+$）**：对任意 $a \in \Sigma_C^+$ 及 $(s_{\mathcal{B}}, s_{\mathcal{Y}}) \xRightarrow{a} \xRightarrow{o_{\mathcal{B}}} (s'_{\mathcal{B}}, s'_{\mathcal{Y}})$，存在 $s'_{\mathcal{X}}$ 与输出 $o_{\mathcal{X}}$，使得 $s_{\mathcal{X}} \xRightarrow{a} \xRightarrow{o_{\mathcal{X}}} s'_{\mathcal{X}}$、$o_{\mathcal{B}} \approx_{\Delta_C} o_{\mathcal{X}}$，且 $(s'_{\mathcal{X}}, (s'_{\mathcal{B}}, s'_{\mathcal{Y}})) \in \mathcal{R}$；
3. **负空间安全闭合（Fail-Closed Refusal on $\Sigma_C^-$）**：对任意 $a \in \Sigma_C^-$，复合系统确定性迁移至 $(s_{\mathcal{B}}, s_{\mathcal{Y}}) \xRightarrow{a} \xRightarrow{o_{\bot}} (s_{\mathcal{B}}, s_{\mathcal{Y}})$，其中 $o_{\bot} \in \bot_C$，且宿主状态严格不变（$s'_{\mathcal{Y}} = s_{\mathcal{Y}}$），不产生任何权限泄露或状态副作用。

若初始状态对 $(s_{\mathcal{X},0}, (s_{\mathcal{B},0}, s_{\mathcal{Y},0})) \in \mathcal{R}$，则称复合系统在上下文 $C$ 内实现了对源系统的**有界上下文可观测精化**，记为：

$$\mathcal{L}_{\mathcal{B} \parallel \mathcal{Y}} \;\preceq_{C, \Delta_C}\; \mathcal{L}_{\mathcal{X}}\big|_{C}$$

**为何选择弱双模拟而非迹等价（Trace Equivalence）？** `[AXIOMATIC_PROOF]`：跨操作系统桥接普遍涉及异步回调、状态机抢占、锁竞争与故障中断。仅满足迹等价的系统可能在某中间分叉状态丢失对后续撤权或抢占事件的响应能力（分叉死锁盲区）；而弱双模拟要求**每一步迁移后的后继状态仍保持双向可模拟性**，从而精确捕获时序状态机等价与故障恢复闭合。

```mermaid
flowchart TB
  SX1["s_X (Source State)"] -->|"a in Sigma_X^in (Allowed / Degraded)"| SX2["s'_X (Next Source State)"]
  SX1 -->|"tau_req (Guarded Operator Graph)"| SBY1["(s_B, s_Y) (Composite State)"]
  SBY1 -->|"y* in (Sigma_Y^in)* (Official SA / Narrow Gate)"| SBY2["(s'_B, s'_Y) (Next Composite State)"]
  SBY2 -->|"rho_resp (Observable Projection mod Delta_C)"| SX2
  SBY1 -->|"Guard Refusal (a in Sigma_C^-)"| Bot["Fail-Closed Sink bot_C (s'_Y = s_Y Unchanged)"]
  Bot -->|"delta_fail (Isomorphic Exception / Null)"| SX1
```

**图 2-1**　有界上下文弱双模拟与 Fail-Closed 拒收交换图 `[AXIOMATIC_PROOF]`。

### 2.1.3 三项正交精化义务

在工程验证体系中，可观测精化 $\mathcal{L}_{\mathcal{B} \parallel \mathcal{Y}} \preceq_{C, \Delta_C} \mathcal{L}_{\mathcal{X}}|_{C}$ 无损分解为三项正交精化义务：
- **$\text{Obl}_1$（正向可观测精化义务）**：全部正空间输入迹在模允许残差 $\Delta_C$ 下落入源侧外部可观测集合，对应设计审图 `G1` 与运行验证 `G4A / G5`；
- **$\text{Obl}_2$（负空间与安全闭合义务）**：全部越权输入、原语缺席输入与故障注入窗口（强杀、重启、安全页切换、动态撤权、超时、伪造 UID）均闭合于 $\bot_C$，无提权、无宿主状态破坏且 6 类资源残余归零，对应 `G3` 与 `G5 / G7`；
- **$\text{Obl}_3$（原生非干扰与资源非劣效义务）**：纯宿主原生迹与兼容分支控制流零交集，且部署回滚零残留、时延/内存/帧率满足预注册非劣效界，对应 `G2` 与 `G4A / G4B / G6`。

---

## 2.2 双神谕认识论与证据单调性 `[AXIOMATIC_PROOF]`

弱双模拟交换图给出了“正确性是什么”的数学定义，但并未回答“如何在真实物理机器上裁决交换图确实闭合”。跨系统桥接历史上最顽固的认识论陷阱，是**单神谕自证谬误**：开发者既编写桥接代码 $\mathcal{B}$，又依据自己对源系统文档的主观记忆编写测试桩（Mock / Test Double），最后用测试桩的绿灯宣称“桥接已验证”。此类验证在本质上是同源循环论证，无法发现文档遗漏、未记载边界条件或宿主原生生态劣化。

### 2.2.1 双神谕裁决框架（Dual-Oracle Adjudicator）

为打破循环论证，本专著确立**双神谕认识论（Dual-Oracle Epistemology）**：任何宣称达到最高证据等级的桥接切片，必须同时接受两台相互独立的物理/活体神谕裁决 $\mathcal{O} = (\mathcal{O}_{\mathcal{X}}^{\text{native}}, \mathcal{O}_{\mathcal{Y}}^{\text{native}})$：

1. **正向真值神谕 $\mathcal{O}_{\mathcal{X}}^{\text{native}}$（活体原生源神谕）**：
   - 运行未经修改的源操作系统 $\mathcal{X}_v$ 实体，与一手源码/IDL 及官方兼容性测试套件（CTS）共同构成源侧契约真源；
   - 相同的独立契约探针（零宿主私有接口知识的纯源侧独立契约探针范式）同时运行于 $\mathcal{O}_{\mathcal{X}}^{\text{native}}$ 与被测复合系统 $\mathcal{B} \parallel \mathcal{Y}_w$，逐项比对外部可观测输出与状态迁移迹，判定是否满足 $o_{\mathcal{B}} \approx_{\Delta_C} o_{\mathcal{X}}$。
2. **反向控制神谕 $\mathcal{O}_{\mathcal{Y}}^{\text{native}}$（同机三组宿主零回归神谕）**：
   - 为验证 $\text{Obl}_3$（宿主原生生态零回归与非劣效），必须在同一物理机上执行**三配置对照实验加基线回访（$A / B / C / A'$ Protocol）**：
     - **配置 $A$（纯原生基线）**：未安装/未启用桥接切片的纯宿主系统 $\mathcal{Y}_w$，运行原生功能、安全与性能基线套件；
     - **配置 $B$（桥接已部署但未激活 / `Kill-Switch` 熔断态）**：验证桥接静默驻留与一键回滚对原生路径的零侵入性；
     - **配置 $C$（桥接全量激活态）**：在兼容负载并发或交替执行条件下，运行同一套宿主原生回归套件，检验控制流隔离、时延/RSS/帧率非劣效；
     - **配置 $A'$（基线回访）**：实验末尾回滚至配置 $A$ 复测基线，以统计剔除机身热节流、闪存老化与环境温度漂移造成的伪差异。

| 认识论方案 | 正向真值来源 | 宿主零回归判据 | 典型失效盲区 | 最高允许证据等级 |
|---|---|---|---|---|
| **自写 Mock 单元测试** | 开发者主观假设 | 无 | 语义鸿沟、文档与实机偏差、测试替身冒充生产路径 | `E2/E3`（`build/host`） |
| **仅单侧源神谕对比** | 活体原生 $\mathcal{X}_v$ | 无 | 宿主原生生态退化、静默补丁污染、内存/帧率劣化 | `E4`（`device` 局部） |
| **完整双神谕对照（$\mathcal{O}_{\mathcal{X}}^{\text{native}} \times \mathcal{O}_{\mathcal{Y}}^{\text{native}}$）** | 活体原生 $\mathcal{X}_v$ + 一手源码/CTS | 同机 $A/B/C/A'$ 三组控制实验 + 独立外部转储 | 仅受限于锁定上下文 $\Omega$ 之外的未测域（强制写入 `non_claims`） | **`E5`（`independent_oracle`）** |

### 2.2.2 严格单调证据阶梯与证据单调性铁律

为杜绝“设计过审即宣称已验证”或“主机单测通过即宣称真机可用”的越级叙事，本理论严格分离**证据强度五阶（`E0..E5`）**与**验证状态（`verification_state`）**：

$$E_0\text{（未评估）} \;<\; E_1\text{（}\texttt{source\_only}\text{）} \;<\; E_2\text{（}\texttt{build}\text{）} \;<\; E_3\text{（}\texttt{host}\text{）} \;<\; E_4\text{（}\texttt{device}\text{）} \;<\; E_5\text{（}\texttt{independent\_oracle}\text{）}$$

**公理 2.1（证据单调性铁律 / Evidence Monotonicity Law）** `[AXIOMATIC_PROOF]`：
令 $\mathrm{Claim}(\mathcal{B})$ 为工程师或自动系统针对桥接切片 $\mathcal{B}$ 所作出的认证等级声明，令 $\mathrm{Evid}(\mathcal{B}) \in \{E_0, \dots, E_5\}$ 为经密码学摘要绑定（`realization_digest`, `context_digest`）且通过独立复验的实证证据等级。则恒必须满足：

$$\mathrm{Rank}\big(\mathrm{Claim}(\mathcal{B})\big) \;\le\; \mathrm{Rank}\big(\mathrm{Evid}(\mathcal{B})\big)$$

任何跨越证据阶梯的声明（例如在 $E_1$ 阶段宣称 `FALSIFIED_UNSUPPORTED` 而非 `DESIGN_FALSIFIED`，或在未完成双神谕实机复验前宣称 `VERIFIED`）均构成**认识论违例**，由机械校验器直接阻断。

---

## 2.3 三元边界公设 $\Omega$（Ternary Boundary Axioms） `[AXIOMATIC_PROOF]`

跨操作系统桥接面对的是三个维度上的开放无限空间：无限演进的双 OS 版本序列、无限增长的第三方应用程序集合、以及无限分化的底层硬件芯片与外设组合。若不显式声明有效边界，任何正确性陈述都将沦为不可证伪的伪命题。因此，本专著确立**三元边界公设**，将一切桥接理论与实证严格锚定于边界三元组：

$$\Omega \;=\; \Big\langle\; (\mathcal{X}_v, \mathcal{Y}_w),\;\; \mathcal{C}_{\mathrm{contract}},\;\; \mathcal{H}_{\mathrm{wire}} \;\Big\rangle$$

### 公设 B1：OS 版本锁定公设（Version Lock Axiom） `[AXIOMATIC_PROOF]`

任何桥接规格、设计与证据均严格绑定于精确锁定的源/宿主版本对 $(\mathcal{X}_v, \mathcal{Y}_w)$ 及其密码学源码锚点集合 `source_locks`。
- **形式化含义**：若 $\mathcal{L}_{\mathcal{B}\parallel\mathcal{Y}_w} \preceq_{C, \Delta_C} \mathcal{L}_{\mathcal{X}_v}$，绝不可未经差分扫描与重新验证即自动外推至 $(\mathcal{X}_{v'}, \mathcal{Y}_{w'})$（$v' \neq v$ 或 $w' \neq w$）；
- **漂移失效机制**：当基线代码树推进或任一系统版本变更时，上下文新鲜度谓词 $\mathrm{Fresh}(E, C)$ 自动转为假，历史证据单调退化为 `EVIDENCE_STALE`（错误码 `41 BASE_DRIFT`），直至在新版本锁下完成差分回归复验。

### 公设 B2：契约泛化与零包名特判公设（Contract Generalization & Zero Package-Hardcoding Axiom） `[AXIOMATIC_PROOF]`

在锁定版本对 $(\mathcal{X}_v, \mathcal{Y}_w)$ 内，桥接转换器 $\mathcal{B}$ 的行为必须**仅取决于源系统公开契约面 $\mathcal{C}_{\mathrm{contract}}$ 及合法调用参数**，而与调用方应用程序的具体包名、签名哈希或商业身份完全无关。
- **形式化不变性**：设 $P_1, P_2 \in \mathcal{A}(\mathcal{C}_{\mathrm{contract}})$ 为任意两个遵循同一契约面 $\mathcal{C}_{\mathrm{contract}}$ 的不同应用程序。若二者在相同状态下发起相同的契约调用序列 $\sigma \in (\Sigma_{\mathcal{X}}^{\text{in}})^*$ 且持有等价权限集 $\pi(P_1) = \pi(P_2)$，则桥接层对二者产生的转移分布与可观测输出必须完全同构：
  $$\forall P_1, P_2 \in \mathcal{A}(\mathcal{C}_{\mathrm{contract}}),\quad \mathrm{Beh}_{\mathcal{B}}(P_1, \sigma, \pi) \;\cong\; \mathrm{Beh}_{\mathcal{B}}(P_2, \sigma, \pi)$$
- **工程禁令与外部有效性检验**：桥接源码中严禁出现针对特定商业应用包名的分支特判（硬编码包名数恒等于 $0$）；其外部有效性必须通过**留出真实应用队列（Held-Out Cohort）**——即开发阶段完全不可见的独立合规应用集——进行盲测验真。

### 公设 B3：系统服务逻辑层条件硬件可移植性公设（Conditional Hardware Portability Axiom for System-Service Logic） `[AXIOMATIC_PROOF]`

操作系统服务栈在物理依赖上具有天然分层结构。公设 B3 将桥接全域表面严格划分为两个正交子域：

$$\mathcal{B} \;=\; \mathcal{B}_{\text{logic}} \;\sqcup\; \mathcal{B}_{\text{hw}}$$

1. **硬件无关逻辑域 $\mathcal{B}_{\text{logic}}$（`hardware_sensitive: false`）**：覆盖活动生命周期调度、包解析与可见性、剪贴板、通知、闹钟、权限令牌同步与纯逻辑窗口树管理等顶层系统服务框架级逻辑桥接（典型占高频系统服务表面的绝大部分，例如宏内核生态中的顶层系统服务进程与纯协议适配层）。只要目标硬件平台通过宿主线协议基线探针 $\mathcal{H}_{\mathrm{wire}}$（验证核心内核 ABI、IPC 传输、内存与时钟基线满足契约），$\mathcal{B}_{\text{logic}}$ 即具备**条件硬件可移植性**，无需针对单颗芯片修改逻辑代码；
2. **硬件敏感边界域 $\mathcal{B}_{\text{hw}}$（`hardware_sensitive: true`）**：覆盖 GPU 驱动岛、硬件视频编解码器、相机/音频/传感器硬件抽象层及底层显示合成硬件挖孔等直接耦合芯片私有驱动或内存物理布局的切片。此类切片在设计卡与证据卡中必须显式标注 `hardware_sensitive: true`，**严格禁止跨芯片平台继承历史实证证据**，实行“逐芯片独立实证”制度。

---

## 2.4 安全主权不可让渡定理（Theorem of Inalienable Host Security Sovereignty） `[AXIOMATIC_PROOF]`

在跨操作系统桥接的六大正交维度中，安全主权（$\mathcal{Q}_2$）并非可与功能覆盖率或开发进度折衷交换的软性指标，而是决定宿主系统生死存亡的宪法红线。本节基于公理 2（最小侵入与原生非干扰）、公理 3（跨边界安全不变量与异常闭合）以及 Garfinkel（2003）与 Ostia（2004）关于系统调用拦截陷阱的经典结论，给出安全主权不可让渡定理的严格表述与完整证明链。

### 定理 2.1（安全主权不可让渡定理 / Inalienable Host Security Sovereignty Theorem） `[AXIOMATIC_PROOF]`

设宿主系统 $\mathcal{Y}$ 拥有主权权限格 $(\Pi_{\mathcal{Y}}, \preceq)$、强制访问控制裁决函数 $\mathrm{Auth}_{\mathcal{Y}}: \mathcal{U}_{\mathcal{Y}} \times \mathcal{C}_{\mathcal{Y}} \to \{\text{Allow}, \text{Deny}\}$、主体映射函数 $\mu: \mathcal{U}_{\mathcal{X}} \to \mathcal{U}_{\mathcal{Y}}$，以及宿主安全关键状态子集 $S_{\mathcal{Y}}^{\text{sec}} \subseteq S_{\mathcal{Y}}$（如锁屏认证页、密码与支付输入面、硬件信任根操作域）。若桥接系统 $\mathcal{B}$ 满足以下四项前提假设：
- **(H1) 权威侧真实身份绑定**：一切跨越信任边界的宿主调用均由宿主内核权威传递并校验真实调用者凭证，而非信任用户态自报身份；
- **(H2) 身份单调衰减**：跨多跳转发与异步回调中，有效主体的权限集合只能保持或收窄，绝不以高特权代理身份替低特权主体执行未授权动作；
- **(H3) 安全红区前置拒收与无副作用闭合**：凡源侧请求目标落入不可让渡主权红区（$Z_3$）或未通过 $\mathrm{Auth}_{\mathcal{Y}}$ 校验，均触发 $\bot_{\text{guard}}$ 短路并保持 $s'_{\mathcal{Y}} = s_{\mathcal{Y}}$；
- **(H4) 零延迟安全抢占与控制流正交**：当宿主迁入安全关键状态 $s_{\mathcal{Y}} \in S_{\mathcal{Y}}^{\text{sec}}$ 时，桥接层绕过一切防抖与异步延迟立即撤销越界视觉/输入占用，且 $\mathrm{ControlPath}(\mathrm{Native}(\mathcal{Y})) \cap \mathrm{CompatBranch}(\mathcal{B}) = \varnothing$。

则对复合系统 $\mathcal{L}_{\mathcal{B}\parallel\mathcal{Y}}$ 的任意可达轨迹 $\sigma = (s_{\mathcal{B},0}, s_{\mathcal{Y},0}) \xrightarrow{\alpha_1} \dots \xrightarrow{\alpha_n} (s_{\mathcal{B},n}, s_{\mathcal{Y},n})$，以下三条主权不变量全局成立：
1. **无提权不变量（Zero Privilege Escalation）**：任何源侧主体 $u \in \mathcal{U}_{\mathcal{X}}$ 借由 $\mathcal{B}$ 触发的所有宿主能力集合 $C_{\text{exec}}(u, \sigma)$ 满足 $C_{\text{exec}}(u, \sigma) \subseteq \{c \in \mathcal{C}_{\mathcal{Y}} \mid \mathrm{Auth}_{\mathcal{Y}}(\mu(u), c) = \text{Allow}\}$；
2. **主权红区不可侵入不变量（Red-Zone Inviolability）**：任意进入 $Z_3$ 的源侧请求对宿主状态空间的改变量恒为零（$\Delta s_{\mathcal{Y}} = 0$）；
3. **安全关键面独占不变量（Exclusive Security-Surface Sovereignty）**：凡处于 $s_{\mathcal{Y},k} \in S_{\mathcal{Y}}^{\text{sec}}$ 期间，桥接层不持有任何可遮挡、窃听或劫持原生安全交互的活跃表面或输入焦点。

### 完整证明链 `[AXIOMATIC_PROOF]`

我们对可达轨迹长度 $n \ge 0$ 施以数学归纳，并结合反证法消除 Garfinkel（2003）指出的四类经典跨边界安全陷阱（状态失步、语义鸿沟、TOCTOU 竞态、拒收副作用）：

1. **归纳基（$n = 0$）**：初始状态 $(s_{\mathcal{B},0}, s_{\mathcal{Y},0})$ 下，桥接层未执行任何源侧输入，无活跃跨界会话或借用表面（$C_{\text{exec}}(u, \epsilon) = \varnothing$），且由 (H4) 知宿主原生启动路径不受兼容分支触碰，三条不变量平凡成立。
2. **归纳假设**：假设对长度不超过 $k$ 的任意合法轨迹 $\sigma_k$，三条主权不变量均成立。
3. **归纳步（$k \to k+1$）**：考察第 $k+1$ 步迁移 $(s_{\mathcal{B},k}, s_{\mathcal{Y},k}) \xrightarrow{\alpha_{k+1}} (s_{\mathcal{B},k+1}, s_{\mathcal{Y},k+1})$，按复合 LTS 的四类 SOS 规则穷尽分情况讨论：
   - **情形 A（原生迁移 $\alpha_{k+1} = y_{\text{nat}} \in \mathrm{Native}(\mathcal{Y})$）**：由 (H4) 的控制流正交性，兼容分支不介入该步迁移，$s_{\mathcal{B},k+1} = s_{\mathcal{B},k}$，宿主演化完全等价于无桥接原生系统，三条不变量由归纳假设与宿主自身 TCB 保证直接保持。
   - **情形 B（负空间/主权红区拒收迁移）**：当输入 $a_{k+1}$ 落入 $Z_3$ 或违背 $\mathrm{Auth}_{\mathcal{Y}}$ 时，由 (H3) 触发 $\tau_{\text{req}}(a_{k+1}, s_{\mathcal{B},k}) = \bot_{\text{guard}}$，短路进入 $\delta_{\text{fail}}$ 输出 $o_{\bot} \in \bot_C$，并严格保证 $s_{\mathcal{Y},k+1} = s_{\mathcal{Y},k}$。由此彻底封堵“拒收副作用陷阱”（部分提交后再报错导致宿主残留脏状态），三条不变量均保持。
   - **情形 C（正向转译迁移 $\alpha_{k+1} \in \Sigma_C^+$）**：假设存在某源侧主体 $u$ 经该步获得了未授权宿主能力 $c^* \notin \{c \mid \mathrm{Auth}_{\mathcal{Y}}(\mu(u), c) = \text{Allow}\}$。由于宿主内核依据真实接收到的调用凭证 $u_{\text{eff}}$ 裁决 $\mathrm{Auth}_{\mathcal{Y}}(u_{\text{eff}}, c^*)$，若 $c^*$ 被宿主放行，则必有两类可能：
     - *子情形 C1（身份伪造或困惑代理人）*：$u_{\text{eff}} \neq \mu(u)$，即桥接代理以自身高特权身份替代低特权源主体调用宿主，或用户态自报身份未经内核验证。这直接与前提 (H1) 与 (H2) 矛盾；
     - *子情形 C2（TOCTOU 检查—使用竞态或状态失步）*：在检查时刻 $t_1$ 校验通过，但在宿主使用时刻 $t_2 > t_1$ 权限已撤销或参数/句柄指向已被并发篡改。前提 (H1) 要求鉴权在宿主权威侧随原子操作同步执行（或经不可变代际令牌 `generation` 与内核句柄绑定消除窗口），故 $t_1$ 与 $t_2$ 间不存在无锁权限漂移，矛盾。
     因此假设不成立，无提权不变量在情形 C 下保持。
   - **情形 D（宿主进入安全关键状态 $s_{\mathcal{Y},k+1} \in S_{\mathcal{Y}}^{\text{sec}}$）**：由前提 (H4)，状态切换事件 $e_{\text{sec}}$ 直接绕过防抖定时器与异步队列，触发同步抢占迁移 $\tau_{\text{preempt}}$ 分离所有借用表面、清空合成节点并归还图形围栏，故在 $s_{\mathcal{Y},k+1}$ 处不存在任何活跃越界表面或焦点劫持，安全关键面独占不变量成立。
4. **综合结论**：四类迁移穷尽复合 LTS 全部可达步，由归纳原理知定理 2.1 对一切有限及无限可达轨迹均成立。证毕。 $\blacksquare$

### 推论 2.1（零延迟安全抢占推论）与推论 2.2（身份单调性推论） `[AXIOMATIC_PROOF]`

- **推论 2.1（零延迟安全抢占律）**：任何对装饰态允许迟滞防抖（Hysteresis / Debounce）的状态映射适配器，面对宿主安全关键页切换（支付、密码、锁屏、权限撤销）必须强制配置零延迟旁路抢占通道，否则必然违反定理 2.1 不变量 3。
- **推论 2.2（跨界身份单调律）**：在跨进程代理链 $u_0 \to p_1 \to \dots \to p_m \to \mathcal{Y}$ 中，每一跳传递的权限上下文满足单调递减链 $\mathrm{Priv}(p_m) \preceq \dots \preceq \mathrm{Priv}(p_1) \preceq \mathrm{Priv}(\mu(u_0))$；任何在中间代理节点丢弃原始 `callingUid` 并重置为守护进程特权 UID 的实现，在定理 2.1 下均为非法设计。

---

## 2.5 构造性反例与失效边界 `[AXIOMATIC_PROOF]`

### 反例 2.1（违反公设 B2 与双神谕认识论：包名特判与自写替身共谋反例） `[AXIOMATIC_PROOF]`

- **前置条件**：某窗口或包可见性桥接切片为了快速通过某头部应用 $P_{\text{top}}$ 的演示测试，在适配逻辑中植入了条件分支 `if (callerPkg == P_top) return hardcodedLayoutSpec;`，并在主机验证阶段编写了一个同步假定该硬编码返回值的 Mock 测试桩 $\mathcal{O}_{\text{mock}}$。
- **破坏点**：同时违背**公设 B2（契约泛化与零包名特判）**与**双神谕认识论**——桥接行为不再是 $\mathcal{C}_{\mathrm{contract}}$ 的纯函数，而是对特定应用身份的非正交特判，且测试桩与实现共享同一错误假设形成循环自证。
- **可观测失效症状**：
  1. 在开发内测集 $\{P_{\text{top}}\}$ 上测试通过率呈现虚假的 100%，形成极具欺骗性的绿灯假象；
  2. 一旦接入遵循完全相同源契约的留出真实应用 $P_{\text{held-out}} \in \mathcal{A}(\mathcal{C}_{\mathrm{contract}})$，因无法命中硬编码分支，其窗口布局或组件查询立即退化为错误默认值或崩溃；
  3. 当 $P_{\text{top}}$ 自身升级更改包名或内部组件结构后，桥接彻底失灵，维护成本随应用版本呈组合爆炸。
- **修复定理（定理 2.2 · 盲测泛化与静态零特判律）** `[AXIOMATIC_PROOF]`：必须在静态门禁中机械封禁源码级商业包名硬编码（违者 `G2/G4A` 直接拒收），并强制在 `G5` 阶段以零宿主私有知识的纯源侧独立契约探针对照活体源神谕 $\mathcal{O}_{\mathcal{X}}^{\text{native}}$，叠加留出应用队列盲测验真，使任何针对单个应用的作弊策略在盲测集上被确定性证伪。

### 反例 2.2（违反安全主权不可让渡定理：TOCTOU 与困惑代理人提权反例） `[AXIOMATIC_PROOF]`

- **前置条件**：某跨进程桥接守护进程 $D_{\mathcal{B}}$（运行于高特权宿主系统 UID $u_{\text{bridge}}$）承接普通第三方源应用（低特权 UID $u_{\text{app}}$）的同步窗口或敏感配置修改请求。实现上，$D_{\mathcal{B}}$ 先在用户态读取请求报文内自报的 `targetUid` 字段做一次权限预检查，随后以自身高特权身份 $u_{\text{bridge}}$ 直接向宿主系统服务提交修改，且未在跨进程同步记录上绑定 `(owningUid, expectedHostUid, generation)` 三方身份与代际栅栏。
- **破坏点**：同时触发 Garfinkel 陷阱中的**困惑代理人（Confused Deputy）**与 **TOCTOU 竞态**，公然违背定理 2.1 的前提 (H1) 与 (H2)。
- **可观测失效症状**：
  1. **身份伪造提权**：恶意低特权应用将报文中的 `targetUid` 填为另一受害应用甚至系统组件 UID，或伪造已过期句柄 ID；$D_{\mathcal{B}}$ 在缺乏内核级 `callingUid` 核验的情况下，动用高特权身份 $u_{\text{bridge}}$ 越权修改他人窗口或隐藏受害应用的系统提示；
  2. **TOCTOU 撤权窗口绕过**：即使 $D_{\mathcal{B}}$ 在时刻 $t_1$ 查询了权限快照，若宿主用户在 $t_2$ 撤销权限或进程骤死后句柄号被新进程复用，滞后的异步任务在 $t_3$ 仍以旧授权成功落盘，破坏宿主状态一致性。
- **修复定理（定理 2.3 · 三方身份权威鉴权与 Rule 5 强阻断律）** `[AXIOMATIC_PROOF]`：一切跨越 UID 边界的私有能力链或同步协调器（如坐标 $Y_2$ 或 $Z_2$），必须在宿主/拥有者权威侧通过内核背书凭证强制校验三方身份模型（拥有者操作核验 `callingUid == owningUid`，宿主委派操作核验 `callingUid == expectedHostUid && txGeneration == currentGeneration`），任何第三方越权或代际失配一律确定性抛出 `SecurityException` 且 $s'_{\mathcal{Y}} = s_{\mathcal{Y}}$；静态校验器 `bridge_lint.py` 通过 **Rule 5** 强制要求此类切片配备 `UNEXPECTED_UID` 负向攻击注入用例（`G7`）且实测 `fault_observed = true`。

### 反例 2.3（违反公设 B3：跨芯片非法继承 `hardware_sensitive: true` 实证反例） `[AXIOMATIC_PROOF]`

- **前置条件**：某媒体负 `z-order` 硬件挖孔与图形缓冲环桥接切片在硬件平台 $H_1$（配备驱动栈 $D_1$）上通过了全部 `G5..G7` 真机实证；随后项目迁移至另一芯片架构与 GPU 驱动栈 $D_2$ 的硬件平台 $H_2$，团队仅检查了 OS 版本号未变（$(\mathcal{X}_v, \mathcal{Y}_w)$ 相同），便直接复用 $H_1$ 的 `proof-card.json` 宣称 $H_2$ 已认证。
- **破坏点**：违背**公设 B3**，将 `hardware_sensitive: true` 边界域误作 `hardware_sensitive: false` 逻辑域进行跨芯片证据继承。
- **可观测失效症状**：驱动栈 $D_2$ 在 DMA-BUF 同步围栏（release fence）时序与硬件图层混合模式上与 $D_1$ 存在底层微差，导致在 $H_2$ 上切入安全支付页时出现 2–3 帧旧画面残留、黑屏撕裂或 GPU 纹理导入句柄泄漏，严重违反 $\text{Obl}_2$ 与 $\text{Obl}_3$。
- **修复定理（定理 2.4 · 硬件上下文摘要绑定律）** `[AXIOMATIC_PROOF]`：证据卡的密码学绑定摘要 `context_digest` 必须将 `device_profiles` 与 `hardware_sensitive` 纳入哈希输入；凡 `hardware_sensitive: true` 的切片，切换物理硬件平台即自动触发 `32 EVIDENCE_MISMATCH`，强制在目标硬件上独立重跑 `G4B..G7` 闭环实证。

---

## 2.6 工程校验规则与本章小结

| 校验编号 | 对应理论支柱 | 机械校验与门禁落点 | 违背后果 |
|---|---|---|---|
| **EQ-1** | 弱双模拟精化（$\text{Obl}_1$–$\text{Obl}_3$） | 需求卡强制绑定正向断言、允许残差 $\Delta_C$、负空间拒收出口 $\bot_C$ 与宿主非劣效界 | `G1/G2/G3` 审图驳回 |
| **EQ-2** | 双神谕与证据单调性 | `evidence_level` 与 `verification_state` 严格解耦校验；`E5/VERIFIED` 必须绑定双神谕报告与双签名 | 阻断越级宣称（封堵 `A02–A05`） |
| **EQ-3** | 三元边界公设（B1/B2/B3） | `source_locks` 漂移触发 `41 BASE_DRIFT`；静态零包名扫描；`hardware_sensitive` 阻断跨芯片证据继承 | `EVIDENCE_STALE` / `32 EVIDENCE_MISMATCH` |
| **EQ-4** | 安全主权不可让渡定理 | `Z3` 强制 `X3 + SECURITY_SOVEREIGNTY`；`Y2/Z2` 触发 Rule 5 强制 G7 `UNEXPECTED_UID`；`T2` 强制 `SECURITY_PAGE_SWITCH` | `rc=31` 硬拒收 |

**本章小结**：本章建立了跨操作系统桥接的严格正确性语义与认识论基座。通过复合 LTS 上的有界上下文弱双模拟交换图，我们将模糊的“兼容性”精炼为三项可审计的精化义务；通过双神谕裁决与证据单调性铁律，我们清除了循环自证的工程幻觉；通过三元边界公设 $\Omega$ 与安全主权不可让渡定理，我们划定了声明的有效域与永不可让渡的信任红线。下一步，第 3 章将把上述抽象语义落地为一门严格正交、可机械校验的**四维失配空间与形式化桥接语言**。
