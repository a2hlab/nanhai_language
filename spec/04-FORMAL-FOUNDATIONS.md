# 卷 4 · 形式化底座、公理体系与 7 门/8 检查点认证规范（Part I · 第 5 章，v5.0.0）

> **文档角色**：第一编（永恒理论核心）第 5 章——操作系统版本无关的形式化语义模型、四条核心公理、精化义务覆盖矩阵、双向门禁传播法则、可计算摘要契约与完整 EBNF 文法。  
> **阅读定位**：一线工程师可先阅读 `README.md` 与 `spec/01`–`03`，在编写自动化校验或开展形式化评审时查阅本卷。

---

## 1. 统一标号迁移系统（LTS）与单一符号表

全仓数学推导采用 OS 无关的**唯一符号表**（在第三编 `spec/05-AOSP17-OH70-PROFILE.md` 中实例化为 $\mathcal{X} = \text{AOSP 17.0.0\_r1}$，$\mathcal{Y} = \text{OpenHarmony 7.0.0.39}$）：

| 符号 | 唯一定义 |
|---|---|
| $\mathcal{L}_{\mathcal{X}} = (S_{\mathcal{X}}, \Sigma_{\mathcal{X}}^{\text{in}} \cup \Sigma_{\mathcal{X}}^{\text{out}} \cup \{\tau_{\mathcal{X}}\}, \to_{\mathcal{X}}, s_{\mathcal{X},0}, \text{Obs}_{\mathcal{X}})$ | 源操作系统 $\mathcal{X}$ 的标号迁移系统与外部可观测投影 |
| $\mathcal{L}_{\mathcal{Y}} = (S_{\mathcal{Y}}, \Sigma_{\mathcal{Y}}^{\text{in}} \cup \Sigma_{\mathcal{Y}}^{\text{out}} \cup \{\tau_{\mathcal{Y}}\}, \to_{\mathcal{Y}}, s_{\mathcal{Y},0}, \text{Obs}_{\mathcal{Y}})$ | 宿主操作系统 $\mathcal{Y}$ 的标号迁移系统与独立宿主可观测投影 |
| $S_B$ | 桥接层有界状态空间（`X1` 时 $S_B = \varnothing$，`X2` 时 $S_B \neq \varnothing$ 且受资源硬顶与代际约束） |
| $\mathcal{B} = (\tau_{\text{req}}, \rho_{\text{resp}}, \delta_{\text{fail}})$ | 桥接转换器三元组：请求转译 $\tau_{\text{req}}$、响应/读投影 $\rho_{\text{resp}}$、失败与拒收闭合 $\delta_{\text{fail}}$ |
| $C$ | 锁定验证上下文：`(req_id, req_revision, source_locks, candidate_sha, candidate_tree, artifact_sha256, device_profiles, form_factors, hardware_sensitive, non_claims)` |
| $\Delta_C,\ \bot_C$ | 显式声明的允许残差等价关系 $\Delta_C$（如分钟级精度、至多 1 帧非原子窗口）与显式安全/能力拒收终态集 $\bot_C$ |

### 1.1 复合系统与有界上下文交换图

复合迁移系统定义为 $\mathcal{L}_{B \parallel \mathcal{Y}} = (S_B \times S_{\mathcal{Y}},\ \Sigma_{\mathcal{X}}^{\text{in}} \cup \Sigma_{\mathcal{X}}^{\text{out}} \cup \{\tau\},\ \to_{B \parallel \mathcal{Y}},\ (s_{B,0}, s_{\mathcal{Y},0}),\ \text{Obs}_{\mathcal{Y}})$：
- **正向转译迁移**：给定输入 $a \in \Sigma_{\mathcal{X}}^{\text{in}}$ 与状态 $(s_B, s_{\mathcal{Y}})$，若守卫放行，经 $\tau_{\text{req}}(a, s_B)$ 触发宿主迁移序列 $s_{\mathcal{Y}} \xrightarrow{y^*}_{\mathcal{Y}} s'_{\mathcal{Y}}$ 与桥态更新 $s_B \to s'_B$，再由 $\rho_{\text{resp}}$ 产出外部可观测结果；
- **安全/能力拒收迁移**：若守卫触发拒收，宿主状态保持不变（$s'_{\mathcal{Y}} = s_{\mathcal{Y}}$），经 $\delta_{\text{fail}}$ 直接返回 $\bot_C$ 中的标准异常或空对象。

```text
                      a ∈ Σ_X^in（源侧调用与调用者身份）
       (s_X) ────────────────────────────────────────────────────────► (s'_X)
         │                                                               ▲
         │  τ_req（九式操作图转译）                                        │  ρ_resp / δ_fail（模 Δ_C 精化或拒收 ⊥_C）
         ▼                                                               │
    (s_B, s_Y) ──────────────────────────────────────────────────────► (s'_B, s'_Y)
                      y* ∈ Σ_Y^in*（宿主官方原语或窄门禁受控调用）
```

**有界上下文可观测精化（$\mathcal{L}_{B \parallel \mathcal{Y}} \preceq_{C, \Delta_C} \mathcal{L}_{\mathcal{X}}|_{(a,s)}$）** 包含三项显式精化义务：
- **$\text{Obl}_1$（正向可观测精化）**：合法输入迹在模 $\Delta_C$ 下落入源侧允许外部可观测集合；
- **$\text{Obl}_2$（负空间与安全闭合）**：越权输入、原语缺席输入与故障窗口输入均闭合于 $\bot_C$，无提权且无宿主状态破坏或资源泄漏；
- **$\text{Obl}_3$（原生非干扰与资源非劣效）**：纯宿主原生迹不受兼容分支控制流干扰，且时延/内存/帧率满足预注册非劣效界。

### 1.2 两条具体迁移迹示例（同步例与异步/生命周期例）

1. **同步无状态/短会话迹示例（剪贴板写读 `S-03`，`TEMPLATE_B`）**：
   - 输入 $a_1 = \text{setPrimaryClip}(\text{uid}_1, \text{"hello"})$ 触发 $\tau_{\text{req}}$ 校验前台焦点后调用宿主官方 Pasteboard 原语 $y_1 = \text{Pasteboard.SetData}(\text{"hello"})$，返回 `OK`；
   - 合法读取 $a_2 = \text{getPrimaryClip}(\text{uid}_1)$ 触发 $\rho_{\text{resp}}$ 读投影返回 `"hello"`（满足 $\text{Obl}_1$，模 $\Delta_C = \{\text{URI 字段降级披露}\}$）；
   - 越权后台读取 $a_3 = \text{getPrimaryClip}(\text{uid}_2, \text{background})$ 触发守卫拒收：$s'_{\mathcal{Y}} = s_{\mathcal{Y}}$，$\delta_{\text{fail}}$ 返回空对象 `null`（满足 $\text{Obl}_2$）。
2. **异步生命周期与安全页退让迹示例（媒体负 `z-order` `W4-03`，`TEMPLATE_C + T2`）**：
   - 输入 $a_1 = \text{addMediaSubWindow}(\text{parent}_p, z=-2)$ 经 $\tau_{\text{req}}$ 在桥态建立 $s_B = \{\text{layer}_k \mapsto (\text{parent}_p, \text{ACTIVE})\}$，并调用宿主父窗挖洞原语 $y_1 = \text{placeUnder}(\text{parent}_p, \text{layer}_k)$；
   - 异步系统事件 $e_{\text{sec}} = \text{EnterSecurityPage}(\text{payment})$ 到达时，不经迟滞防抖直接触发内部抢占迁移 $(s_B, s_{\mathcal{Y}}) \xrightarrow{\tau_{\text{preempt}}} (\{\text{layer}_k \mapsto \text{DETACHED}\}, s'_{\mathcal{Y}})$，同步执行 `detach` 并归还 GPU release fence；
   - 强杀事件 $e_{\text{kill}} = \text{SIGKILL}(\text{parent}_p)$ 触发 `DeathRecipient` 回收迁移，$s_B \to \varnothing$，宿主外部转储确认合成节点数归零（满足 $\text{Obl}_2$ 与 $\text{Obl}_3$）。

### 1.3 精化义务与 7 门 / 8 检查点覆盖矩阵

> **严谨关系声明**：7-Gate 范围认证谓词 `CertifiedWithinScope` 是**可审计工程保证谓词**，在锁定上下文 $C$ 内为 $\text{Obl}_1$–$\text{Obl}_3$ 提供结构与实证证据覆盖，但不冒充对无限输入空间与未测形态的形式化完备证明。

| 精化义务 | 设计审图覆盖（Phase I：`G1..G3`） | 运行实证覆盖（Phase II：`G4A, G4B, G5, G6, G7`） | 不可外推边界（强制写进 `non_claims`） |
|---|---|---|---|
| **$\text{Obl}_1$ 正向精化** | `G1`（失配分类、源码锚点、断言绑定、允许残差 $\Delta_C$） | `G4A`（主机单测+外部变异）、`G5`（双神谕对照，纯 `HB-12` 探针与宿主独立事实判据） | 未测商业应用路径、未测形态（PC/平板/多屏）、未测 OS 版本 |
| **$\text{Obl}_2$ 安全与负空间闭合** | `G3`（威胁模型、多对多风险↔G7 覆盖、Rule 5 `UNEXPECTED_UID`、模式驱动 `T2`） | `G5`（负空间拒收探针）、`G7`（证实生效 `fault_observed=true` 的强杀/安全页/撤权/越权注入与 6 类资源归零） | 未建模的未知宿主内核漏洞、越权 root 物理攻击 |
| **$\text{Obl}_3$ 原生非干扰与非劣效** | `G2`（最小侵入、原生零控制流交集、资源硬顶、`Kill-Switch`、公理 4 准入检查） | `G4A`（双干净重建+符号/所有权扫描）、`G4B`（部署哈希+一键回滚零残留）、`G6`（同机 3 配置 × 3 套件 + 基线回访 `A'`） | 跨机型/跨 GPU 栈性能外推（`hardware_sensitive=true` 项禁继承） |

---

## 2. 四条核心公理（含显式前提与边界声明）

### 公理 1：协议失配与 QoS 保持公理（Becker / Canal / Yellin-Strom / Garlan）
- 任何跨 OS 接口失配归属于 $M \subseteq \{\text{Technical}, \text{Signature}, \text{Behavioral}, \text{Semantic}, \text{QoS}\}$。若宿主缺乏必需硬件信任根或不可替代状态机原语，触发**前置证伪**并路由至显式拒收；否则须明示 IPC 跳数、尾延迟非劣效界与无双向同步死锁的锁序证据。

### 公理 2：最小侵入与原生非干扰公理（Kell / Drawbridge / Cider）
- 外挂 `Adaptor` 优先于侵入式 `Edit`；跨隔离边界执行 ABI Narrowing；静态控制流满足 $\forall x \in \text{Native}(\mathcal{Y}),\ \text{ControlPath}(x) \cap \text{CompatBranch}(a) = \varnothing$。侵入成本按**权限面、TCB 增量、共享状态、接口面与恢复复杂度**综合计量（绝不仅以代码行数计量），并配备独立 `Kill-Switch` 实现零残留回滚。

### 公理 3：跨边界不变量与异常闭合公理（Garfinkel / Ostia）
- 系统防御状态失步、语义鸿沟、TOCTOU 与拒收副作用四大陷阱；高敏操作实行委派式最小权限与权威侧真实身份核验（三方 UID 模型 / 签名 / 代际绑定）；安全页切换零延迟 Fail-Closed 退让；全失败出口闭合于 $\bot_C$，杜绝 `-fno-exceptions` 宿主进程 `abort()`。

### 公理 4：有界正交组合准入准则（Bounded Orthogonal Composability Admission Rules）
> **诚实定位**：本条是指导不可变批量列车安全合装的**工程准入规则**（而非无条件充要数学定理）；当真机集成仍暴露出未建模的隐式宿主交互时，立即降级至交互感知二分（`ddmin`）隔离故障。

令 $\mathcal{S} = \{s_1, \dots, s_n\}$ 为拟编入同一不可变批量列车的切片集合，仅当同时满足五项准入条件时允许合装：
1. **声明式唯一集成**：各切片仅交声明片段，总清单与注册表由控制器按拓扑+字典序确定性合成，无符号/路径/循环依赖冲突；
2. **三图闭合**：`requires` 语义闭包、`build_domain` 构建域冲突图与 `co_change` 部署闭包均闭合；
3. **无共享宿主可变状态**：任意两切片不并发改写同一宿主持久化权威槽位、同一全局系统策略表或同一跨进程锁；
4. **无共享宿主配额争用**：成员的提醒槽位、通知频控桶、GPU 纹理导入配额与线程池占用之和严格低于宿主硬顶；
5. **零 `Y4` 与零 `R3` 混装**：全部成员满足 `Y ≠ Y4` 且风险级在 `R0/R1`（受控 `R2` 上限 ≤ 5）。

**反例边界**：整列绿灯绑定于 `integration_tree`，**严禁**不经重跑直接将整列绿灯拆解授予任意未单独验证的真子集。

---

## 3. 合约组合图（`C1..C4` 唯一命名空间）

```text
C1 源平台接口合约 (X)    ──┐
                           ├──[组合 Compose]──► REQ-<ID>.yaml (需求规格合同，含 diff_id)
C2 子系统域合约 (NFR/威胁) ──┘          │
                                       │ [实例化 Instantiate]
C3 模式不变量合约 (P-01..13) ──────────┴──► C4 实例实现 (Realization: 4D 剖面 + HB-* + V-*)
                                                    │
                                                    │ [可计算摘要 realization_digest]
                                                    ▼
                                          7 门 / 8 检查点外部验证义务
                                                    │
                                                    │ [独立实证 Verify + context_digest]
                                                    ▼
                                          实例证据 (proof-card.json, E0..E5)
                                                    │
                                                    └──[仅经 RFC 回写新版本，绝不篡改历史合约]
```

---

## 4. 7 道顶层门 / 8 检查点、双向 `G4` 传播与可计算摘要法则

### 4.1 范围认证公式与双向 `G4` 派生律
- **唯一合法门禁裁决**：`{PASS, FAIL, UNKNOWN, BLOCKED}`（废除 `PASS_WITH_OBLIGATION`、`SKIPPED` 及未证明 `NA`）。
- **双向 `G4_Aggregate` 派生律（`bridge_lint.py` 强制校验，封堵 `A06` 旁路）**：
  $$\text{G4\_Aggregate} = \begin{cases} \text{PASS} & \text{if } G_{4A} = \text{PASS} \land G_{4B} = \text{PASS} \\ \text{FAIL} & \text{else if } G_{4A} = \text{FAIL} \lor G_{4B} = \text{FAIL} \\ \text{BLOCKED} & \text{else if } G_{4A} = \text{BLOCKED} \lor G_{4B} = \text{BLOCKED} \\ \text{UNKNOWN} & \text{otherwise} \end{cases}$$
- **范围认证谓词**：
  $$\text{CertifiedWithinScope}(a, s, E, C) \iff (G_1 \land G_2 \land G_3) \land (G_{4A} \land G_{4B} \land G_5 \land G_6 \land G_7) \land \text{Fresh}(E, C) \land \text{Match}(E, C) \land \text{SigValid}(E)$$

### 4.1A 有界拉取式软件工厂与五词 Fail-Closed 演算

有界拉取工厂把“生成了多少任务”与“已观察、已证明多少结果”分离。对任务 $t$、工具钉版 $k$、登记写入者 $w(t)$ 与证据 $e(t)$，仅当

$$\operatorname{Admit}(t) \iff \operatorname{Fresh}(k) \land \operatorname{SHA256}(k)=\operatorname{Pin}(k) \land \operatorname{Registered}(w(t)) \land \operatorname{Bound}(t)$$

成立时，拉取器才可派发 $t$。`GO-<epoch>` 的工具 SHA-256 必须钉死，有效期不超过 48h；过期、摘要不符或上下文漂移一律 `FAIL/UNKNOWN`，不得续用旧授权。Spawn-Gate 必须**先登记 writer、后放行**，登记失败不创建进程；进程数、任务数、上下文、迭代、运行时长和输出均有硬顶。

观测判词采用五词闭集 $\mathcal V=\{\mathrm{PASS,FAIL,UNKNOWN,NOT\_OBSERVED,PROGRESSED}\}$：

| 判词 | 必要事实 | 禁止推断 |
|---|---|---|
| `PASS` | 指定断言已在锁定上下文实际执行且通过 | 不推断未测门、其他芯片或真机通过 |
| `FAIL` | 已执行的可反驳断言失败 | 不改写为“尚未观察” |
| `UNKNOWN` | 已尝试但证据不足、不可判定或不可信 | 不等于失败，也不等于通过 |
| `NOT_OBSERVED` | 尚未执行或没有可用观测回执 | 严禁以“无失败”替代通过 |
| `PROGRESSED` | 有可核验进展，但目标断言未完成 | 不是通过，不继承任何认证 |

五词是**观测与进展代数**，不替换顶层门禁的 `{PASS,FAIL,UNKNOWN,BLOCKED}` 闭集。`BLOCKED` 表示独立控制面阻止执行，仍须单独保留。归并 $\sqcup$ 的优先级为 `FAIL ≻ UNKNOWN ≻ PROGRESSED ≻ PASS ≻ NOT_OBSERVED`；其中 `PROGRESSED` 是吸收态，`PASS ⊔ NOT_OBSERVED = PROGRESSED`，`NOT_OBSERVED ⊔ NOT_OBSERVED = NOT_OBSERVED`。完整 $5\times5$ 真值表如下（行与列可交换）：

| $a \sqcup b$ | PASS | FAIL | UNKNOWN | NOT_OBSERVED | PROGRESSED |
|---|---|---|---|---|---|
| **PASS** | PASS | FAIL | UNKNOWN | **PROGRESSED** | PROGRESSED |
| **FAIL** | FAIL | FAIL | FAIL | FAIL | FAIL |
| **UNKNOWN** | UNKNOWN | FAIL | UNKNOWN | UNKNOWN | UNKNOWN |
| **NOT_OBSERVED** | **PROGRESSED** | FAIL | UNKNOWN | NOT_OBSERVED | PROGRESSED |
| **PROGRESSED** | PROGRESSED | FAIL | UNKNOWN | PROGRESSED | PROGRESSED |

只有全部必需断言均有匹配通过证据，归并结果才为 `PASS`；旧证据、缺 writer、缺目标断言或未执行项均不能合成 `PASS`。因此 `NOT_OBSERVED` 不是可把部分观测提升为通过的格底元。

熔断至少覆盖：工具过期/摘要不符、writer 未登记、重复同指纹失败达到阈值、资源硬顶、跨切片写入、基线漂移、证据回执缺失与独立复审失败。触发后停止新拉取，保留已观察证据；恢复必须新 `epoch`、新钉版与独立复核。

**C522 跨模型双身份独立复审**：同一变更必须由不同模型家族的两个独立执行身份复核，二者使用独立上下文与工具轨迹，至少一方不得是作者；最终签收仍由外环/受控控制器完成。同一进程换名、同一上下文复述或作者自审不满足 C522。

### 4.2 可计算摘要防篡改法则（封堵 `A09` 静默删除载具/字段旁路）
任何 `proof-card.json` 必须包含两项由 `bridge_lint.py` 现场重算并逐字符比对的 SHA-256 摘要（采用 RFC 8785 规范 JSON 排序序列化 `JCS`）：
1. **`realization_digest`** $= \text{SHA256}(\text{JCS}(\text{proof.bridge\_language}))$：完整锁定 4D 坐标、模板、处置态、拒收类型、九式算子、架构模式、工程惯用法、物理部署载具、补丁层级与 `Kill-Switch`；任意增删载具（如删除 `V-OH-KIT`）或篡改坐标将立即触发 `REALIZATION_DIGEST_MISMATCH`。
2. **`context_digest`** $= \text{SHA256}(\text{JCS}(\{\text{req\_id},\ \text{req\_revision},\ \text{req\_sha256},\ \text{realization\_digest},\ \text{scope}\}))$：将实现摘要、源 REQ 摘要与锁定验证范围密码学绑定；凡 `context_digest` 失配立即退出 `32 EVIDENCE_MISMATCH`。

### 4.3 严格单调证据阶梯与认证状态真值表（封堵 `A02 / A03 / A04 / A05 / A12`）

| `certification_status` | 允许的 `evidence_level` | 允许的 `verification_state` | 必须满足的最低门禁与制品条件 | 典型用途与禁止越级声明 |
|---|---|---|---|---|
| **`DRAFT`** | `source_only` | `UNVERIFIED` | 无 | 草案阶段，不可称已审图 |
| **`SPEC_APPROVED`** | `source_only` | `UNVERIFIED` | `G1 ∧ G2 ∧ G3 = PASS`（`X∈{X1,X2}` 或 `PLATFORM_DIFF_ACCEPTED`） | 设计审图完成，不可称已构建或已验证行为 |
| **`DESIGN_FALSIFIED`** | `source_only` | `UNVERIFIED` | `G1..G3 = PASS` ∧ `X == X3` ∧ `disposition == REJECTED` ∧ `refusal_kind ∈ {SECURITY_SOVEREIGNTY, CAPABILITY_ABSENT}` | **设计期前置证伪**（尚未上机跑负例探针），严禁宣称为 `FALSIFIED_UNSUPPORTED` |
| **`BUILD_VERIFIED`** | `build` | `PARTIALLY_VERIFIED` | `G1..G3 = PASS` ∧ `artifact_sha256 ≠ null` | 双干净重建通过，不可称已过主机行为测试 |
| **`HOST_VERIFIED`** | `host` | `PARTIALLY_VERIFIED` | `G1..G3 = PASS` ∧ `G4A = PASS` ∧ `artifact_sha256 ≠ null` | 主机单测与外部变异通过，不可写 `G4_Aggregate = PASS` |
| **`DEVICE_PARTIAL`** | `device` | `PARTIALLY_VERIFIED` | `G1..G3, G4A, G4B, G4_Aggregate = PASS` ∧ `artifact_sha256 ≠ null` | 已部署并过一键回滚，但 `G5..G7` 尚未全绿 |
| **`HIL_GREEN`** | `independent_oracle` | `PARTIALLY_VERIFIED` | **全部 8 检查点 + `G4_Aggregate` 均 `PASS`** ∧ `artifact_sha256 ≠ null` ∧ `merge_base == main` | 硬件在环全绿，等待外环最终签收 |
| **`CERTIFIED_WITHIN_SCOPE`** | `independent_oracle` | **`VERIFIED`** | `HIL_GREEN` 全部条件 ∧ `TRUSTED_CONTROLLER` + `OUTER_LOOP_SIGNER` 双签 ∧（`X∈{X1,X2}` 或 `PLATFORM_DIFF_ACCEPTED`） | 锁定上下文 $C$ 内正式认证终态，不可外推至 `non_claims` |
| **`FALSIFIED_UNSUPPORTED`** | `independent_oracle` | **`VERIFIED`** | `X == X3` ∧ `disposition == REJECTED` ∧ `refusal_kind ∈ {SECURITY_SOVEREIGNTY, CAPABILITY_ABSENT}` ∧ `G1..G3, G4A, G4B, G4_Aggregate, G5 = PASS` ∧ `artifact_sha256 ≠ null` ∧ `TRUSTED_CONTROLLER` 签名 | **实证负空间终态**：纯安卓负例探针（`HB-12`）实测返回同形异常/空值且零崩溃 |
| **`EVIDENCE_STALE`** | 任意 | `UNVERIFIED` / `PARTIALLY_VERIFIED` | 基线 `main` 推进（`41 BASE_DRIFT`）或上下文失效触发 | 历史证据过期，须在最新基线重跑验证 |
| **`BLOCKED` / `REVOKED`** | 任意 | `UNVERIFIED` / `PARTIALLY_VERIFIED` | 阻塞或事故撤销 | 禁止晋级 |

---

## 5. 桥接语言完整 EBNF 正式文法（v3.0.0，与 JSON Schema 1:1 对齐）

```ebnf
BridgeArtifact    ::= ReqCard | ProofCard ;

ReqCard           ::= "schema: bridge-req/v3" ReqId DiffId Revision Title Status Owner Approvers
                      SourceBlock Priority Track HardwareSensitive [ SliceGroup ]
                      ApiList ScenarioList NonGoals DependencyGraph SourceLocks
                      AssertionList NfrBlock SecurityPrivacy Ownership VerificationPlan
                      Lifecycle ChangeControl EvidencePolicy ;

ProofCard         ::= "schema: bridge-proof-card/v3.0" SpecVersion ReqRef AttemptId
                      RealizationDigest ContextDigest ScopeBlock NonClaims
                      MechanismBlock Gate8Map EvidenceLevel VerificationState
                      CertStatus Signatures ;

MechanismBlock    ::= "coords_4d:" "{" "X:" XEnum "," "Y:" YEnum "," "Z:" ZEnum "," "T:" TEnum ","
                      "template:" TemplateEnum [ "," "non_template_justification:" String ] "}"
                      "disposition:" ("SUPPORTED" | "PARTIAL_RESIDUAL" | "REJECTED")
                      "refusal_kind:" ("NONE" | "SECURITY_SOVEREIGNTY" | "CAPABILITY_ABSENT" | "PLATFORM_DIFF_ACCEPTED")
                      "mismatch_set:" MismatchList
                      "nine_operations:" OpList
                      "arch_patterns:" CanonicalPatternList
                      "eng_idioms:" IdiomIdList
                      "deployment_vehicles:" VehicleList
                      "host_patch_tier:" ("ZERO_PATCH" | "NARROW_GATE_EDIT")
                      "kill_switch:" Identifier ;

G7FaultCase       ::= "{" "case_id:" Identifier "," "fault_type:" FaultTypeEnum ","
                      "bound_apis:" ApiIdList "," "fault_observed:" Boolean ","
                      "resource_residual_zero:" Boolean "}" ;

XEnum             ::= "X1" | "X2" | "X3" ;
YEnum             ::= "Y1" | "Y2" | "Y3" | "Y4" ;
ZEnum             ::= "Z1" | "Z2" | "Z3" ;
TEnum             ::= "T0" | "T1" | "T2" ;
TemplateEnum      ::= "TEMPLATE_A" | "TEMPLATE_B" | "TEMPLATE_C" | "TEMPLATE_D"
                    | "TEMPLATE_E" | "TEMPLATE_F" | "TEMPLATE_G" | "NON_TEMPLATE_LEGAL" ;
FaultTypeEnum     ::= "PROCESS_KILL" | "SERVICE_RESTART" | "SECURITY_PAGE_SWITCH"
                    | "PERMISSION_REVOKE" | "TIMEOUT_TTL" | "UNEXPECTED_UID" ;
EvidenceLevel     ::= "source_only" | "build" | "host" | "device" | "independent_oracle" ;
VerificationState ::= "UNVERIFIED" | "PARTIALLY_VERIFIED" | "VERIFIED" ;
CertStatus        ::= "DRAFT" | "SPEC_APPROVED" | "DESIGN_FALSIFIED"
                    | "BUILD_VERIFIED" | "HOST_VERIFIED" | "DEVICE_PARTIAL"
                    | "HIL_GREEN" | "CERTIFIED_WITHIN_SCOPE" | "FALSIFIED_UNSUPPORTED"
                    | "EVIDENCE_STALE" | "BLOCKED" | "REVOKED" ;
```

---

## 6. 核心学术文献谱系

| 编号 | 文献出处 | 支撑规范环节 |
|---|---|---|
| **[R1]** | S. Becker et al. (2006), *Towards an Engineering Approach to Component Adaptation*, Springer LNCS 3938 | 公理 1：接口五类失配与模式化适配 |
| **[R2]** | C. Canal, P. Poizat, G. Salaün (2008), *Model-Based Adaptation of Behavioural Mismatching Components*, IEEE TSE 34(4):546–563 | 公理 1：LTS 行为失配与适配契约 |
| **[R3]** | D. M. Yellin & R. E. Strom (1997), *Protocol Specifications and Component Adaptors*, ACM TOPLAS 19(2):292–333 | 公理 1：有限状态可适配性与前置证伪边界 |
| **[R4]** | D. Garlan, R. Allen, J. Ockerbloom (1995), *Architectural Mismatch: Why Reuse Is So Hard*, ICSE 1995 / IEEE Software | 公理 1：隐含架构假设审查 |
| **[R5]** | S. Kell (2008), *A Survey of Practical Software Adaptation Techniques*, J.UCS 14(13):2110–2157 | 公理 2：`Adaptors` vs `Edits` 最小侵入选型 |
| **[R6]** | D. E. Porter et al. (2011), *Rethinking the Library OS from the Top Down (Drawbridge)*, ACM ASPLOS 2011 | 公理 2：ABI Narrowing 窄隔离边界 |
| **[R7]** | J. Andrus et al. (2014), *Cider: Native Execution of iOS Apps on Android*, ACM ASPLOS 2014 | 公理 2：跨子系统外交函数与线程人格隔离 |
| **[R8]** | T. Garfinkel (2003), *Traps and Pitfalls...*, NDSS 2003; T. Garfinkel, B. Pfaff, M. Rosenblum (2004), *Ostia*, NDSS 2004 | 公理 3：拦截层四大安全陷阱与委派式最小权限 |
