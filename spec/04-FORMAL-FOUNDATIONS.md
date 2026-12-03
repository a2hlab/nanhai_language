# 卷 4 · 形式化底座、公理体系与 7 门/8 检查点认证规范（v2.1.0）

> **文档角色**：形式化规范附录（Formal Foundations）。供架构评审、形式化建模与自动化门禁实现查阅；一线工程师可先完成 `README.md` 与 `spec/02`–`03` 后再深入本卷。

---

## 1. 统一标号迁移系统（LTS）与单一符号表

全仓数学推导严格采用下述**唯一符号表**，消除跨文档符号漂移：

| 符号 | 唯一定义 |
|---|---|
| $\mathcal{L}_A = (S_A, \Sigma_A^{\text{in}} \cup \Sigma_A^{\text{out}} \cup \{\tau_A\}, \to_A, s_{A,0}, \text{Obs}_A)$ | 源系统（AOSP 17）标号迁移系统与外部可观测投影 |
| $\mathcal{L}_H = (S_H, \Sigma_H^{\text{in}} \cup \Sigma_H^{\text{out}} \cup \{\tau_H\}, \to_H, s_{H,0}, \text{Obs}_H)$ | 宿主系统（OpenHarmony 7.0）标号迁移系统与独立宿主可观测投影 |
| $S_B$ | 桥接层有界状态空间（`X1` 时 $S_B = \varnothing$，`X2` 时 $S_B \neq \varnothing$ 且受资源硬顶与代际约束） |
| $\mathcal{B} = (\tau_{\text{req}}, \rho_{\text{resp}}, \delta_{\text{fail}})$ | 桥接转换器三元组：请求转译 $\tau_{\text{req}}$、响应/读投影 $\rho_{\text{resp}}$、失败与拒收闭合 $\delta_{\text{fail}}$ |
| $C$ | 锁定验证上下文：`(req_id, req_revision, source_locks, candidate_sha, candidate_tree, artifact_sha256, device_profiles, form_factors, hardware_sensitive, non_claims)` |
| $\Delta_C,\ \bot_C$ | 显式声明的允许残差等价关系 $\Delta_C$（如分钟级精度、1 帧非原子窗口）与显式安全/能力拒收终态集 $\bot_C$ |

### 1.1 复合系统与有界上下文交换图

复合迁移系统定义为 $\mathcal{L}_{B \parallel H} = (S_B \times S_H,\ \Sigma_A^{\text{in}} \cup \Sigma_A^{\text{out}} \cup \{\tau\},\ \to_{B \parallel H},\ (s_{B,0}, s_{H,0}),\ \text{Obs}_H)$，其迁移关系满足：
- **正向转译迁移**：给定输入 $a \in \Sigma_A^{\text{in}}$ 与状态 $(s_B, s_H)$，若守卫允许，则经 $\tau_{\text{req}}(a, s_B)$ 触发宿主迁移序列 $s_H \xrightarrow{h^*}_H s'_H$ 与桥态更新 $s_B \to s'_B$，再由 $\rho_{\text{resp}}$ 产出外部可观测结果；
- **安全/能力拒收迁移**：若守卫触发拒收，则宿主状态保持不变（$s'_H = s_H$），经 $\delta_{\text{fail}}$ 直接返回 $\bot_C$ 中的标准异常或空对象。

```text
                      a ∈ Σ_A^in（源侧调用与调用者身份）
       (s_A) ────────────────────────────────────────────────────────► (s'_A)
         │                                                               ▲
         │  τ_req（九式操作图转译）                                        │  ρ_resp / δ_fail（模 Δ_C 精化或拒收 ⊥_C）
         ▼                                                               │
   (s_B, s_H) ──────────────────────────────────────────────────────► (s'_B, s'_H)
                      h* ∈ Σ_H^in*（宿主官方原语或窄门禁受控调用）
```

**有界上下文可观测精化（$\mathcal{L}_{B \parallel H} \preceq_{C, \Delta_C} \mathcal{L}_A|_{(a,s)}$）** 要求同时满足：(1) 合法输入迹在模 $\Delta_C$ 下落入源侧允许可观测集合；(2) 越权与原语缺席输入闭合于 $\bot_C$ 且无提权或宿主状态破坏；(3) 纯原生宿主迹满足非干扰性与预注册非劣效性能界。

> **语义精化与 7-Gate 的严谨关系**：7-Gate 范围认证公式 `CertifiedWithinScope` 是**工程保证谓词**，通过 8 个独立检查点为上述精化关系在上下文 $C$ 内提供**可审计的经验与结构证据覆盖**，而不冒充对无限环境与未测应用的普遍数学充分证明。

---

## 2. 四条核心公理（含显式前提与边界声明）

### 公理 1：Becker 协议失配与 QoS 保持公理
- **学术底座**：Becker et al. (LNCS 3938, 2006)；Canal et al. (IEEE TSE 2008)；Yellin & Strom (ACM TOPLAS 1997)；Garlan et al. (ICSE 1995)。
- **内容**：任何跨 OS 接口失配归属于 $M \subseteq \{\text{Technical}, \text{Signature}, \text{Behavioral}, \text{Semantic}, \text{QoS}\}$。若宿主缺乏必需硬件信任根或不可替代状态机原语，触发**前置证伪**并路由至显式拒收；否则须明示 IPC 跳数、尾延迟非劣效界与无双向同步死锁的锁序证据。

### 公理 2：Kell / Drawbridge 最小侵入与原生非干扰公理
- **学术底座**：Kell (J.UCS 2008)；Porter et al. (Drawbridge, ACM ASPLOS 2011)；Andrus et al. (Cider, ACM ASPLOS 2014)。
- **内容**：外挂 `Adaptor` 优先于侵入式 `Edit`；跨隔离边界执行 ABI Narrowing；静态控制流满足 $\forall x \in \text{NativeOHOS},\ \text{ControlPath}(x) \cap \text{CompatBranch}(a) = \varnothing$，且侵入成本按**权限面、TCB 增量、共享状态、接口面与恢复复杂度**综合计量（绝不仅以代码行数计量），并配备独立 `Kill-Switch` 实现零残留回滚。

### 公理 3：Garfinkel / Ostia 跨边界不变量与异常闭合公理
- **学术底座**：Garfinkel (NDSS 2003)；Garfinkel, Pfaff & Rosenblum (Ostia, NDSS 2004)。
- **内容**：系统防御状态失步、语义鸿沟、TOCTOU 与拒收副作用四大陷阱；高敏操作实行委派式最小权限与权威侧真实身份核验（`callingUid` / 签名 / 异步身份绑定）；安全页切换零延迟 Fail-Closed 退让；全失败出口映射为规范异常或空对象，杜绝 `-fno-exceptions` 宿主进程 `abort()`。

### 公理 4：有界正交组合准入定理（Batch Train Composability Theorem）
- **显式组合前提（v2.1 补全，缺任一前提即不得进入批量并行）**：
  令 $\mathcal{S} = \{s_1, \dots, s_n\}$ 为拟编入同一不可变批量列车的切片集合。**仅当同时满足以下五项前提时**，各切片可安全组合并共享整列集成回归验证：
  1. **声明式唯一集成**：各切片仅交声明片段，总部署清单与 JNI 表由控制器按拓扑+字典序唯一确定性合成，无 `dst`/符号/循环依赖冲突；
  2. **三图闭合**：`requires` 语义闭包、`build_domain` 构建域冲突图与 `co_change` 部署闭包均闭合；
  3. **无共享宿主可变状态（No Shared Mutable Host State）**：任意两切片 $s_i, s_j$ 不并发改写同一宿主持久化权威槽位、同一全局系统策略表或同一跨进程锁资源；
  4. **无共享宿主配额争用（No Shared Host Quota Contention）**：各切片的提醒槽位、通知频控桶、GPU 纹理导入配额与 Binder 线程池占用之和严格低于宿主硬顶；
  5. **零 `Y4` 与零 `R3` 混装**：全部成员满足 `Y ≠ Y4` 且风险级在 `R0/R1`（受控 `R2` 上限 ≤ 5）。
- **结论与反例边界**：若上述前提满足，整列集成构建与同机 `G6` 回归可作为整列共享证据绑定于 `integration_tree`；若实测出现组合故障（表明存在未建模的隐式共享宿主态交互），立即触发交互感知二分（`ddmin`）并隔离最小交互子集，**整列绿灯严禁拆解授予未单独验证的任意真子集**。

---

## 3. 合约组合图（取代过度泛化的“单向继承”）

平台接口、域约束、架构模式与实例证据之间并非单一的“子类继承”关系，而是四类严格区分的关系（使用 `C1..C4` 唯一命名空间）：

```text
C1 平台接口合约 (AOSP 17)  ──┐
                             ├──[组合 Compose]──► REQ-<ID>.yaml (需求规格合同)
C2 子系统域合约 (NFR/威胁)  ──┘          │
                                         │ [实例化 Instantiate]
C3 模式不变量合约 (P-01..13) ────────────┴──► C4 实例设计 (Realization: 4D 剖面 + HB-* + V-*)
                                                      │
                                                      │ [生成义务 Derive Obligations]
                                                      ▼
                                            7 门 / 8 检查点外部验证义务
                                                      │
                                                      │ [独立实证 Verify]
                                                      ▼
                                            实例证据 (proof-card.json, E1..E5)
                                                      │
                                                      └──[仅经 RFC 回写新版本，绝不篡改历史合约]
```

---

## 4. 7 道顶层门 / 8 个执行检查点与证据单调矩阵

为彻底统一品牌计数与执行口径，本规范明确：**7 道顶层门禁（`G1..G7`）、8 个必过执行检查点**（其中 **`G4` 由 `G4A` 与 `G4B` 两个强制检查点合取派生**：`G4_Aggregate = G4A ∧ G4B`）：

$$\text{CertifiedWithinScope}(a, s, E, C) \iff \underbrace{(G_1 \land G_2 \land G_3)}_{\text{Phase I：设计审图 3 关}} \;\land\; \underbrace{(G_{4A} \land G_{4B} \land G_5 \land G_6 \land G_7)}_{\text{Phase II：运行实证 5 个检查点}} \;\land\; \text{Fresh}(E, C) \;\land\; \text{Match}(E, C) \;\land\; \text{SigValid}(E)$$

- **唯一合法门禁裁决**：`{PASS, FAIL, UNKNOWN, BLOCKED}`（废除 `PASS_WITH_OBLIGATION`、`SKIPPED` 及未证明 `NA`）。
- **严格单调的「证据阶梯（`E0..E5`）— 验证状态 — 允许最高认证状态」对照表**：

| 证据阶梯 | `evidence_level` 枚举 | `verification_state` | 必须满足的最低检查点 | 允许声明的最高认证状态 | 严禁越级宣称示例 |
|---|---|---|---|---|---|
| **`E0`** | *(未评估)* | `UNVERIFIED` | 无 | `DRAFT` | 不可称已审图 |
| **`E1`** | `source_only` | `UNVERIFIED` | `G1 ∧ G2 ∧ G3 = PASS` | `SPEC_APPROVED` | 不可称已构建或已验证行为 |
| **`E2`** | `build` | `PARTIALLY_VERIFIED` | `SPEC_APPROVED` + 密封双建可复现（无主机行为测试） | `BUILD_VERIFIED` | **不可称 `HOST_VERIFIED`** |
| **`E3`** | `host` | `PARTIALLY_VERIFIED` | `SPEC_APPROVED` ∧ `G4A = PASS`（含主机全测+外部变异） | `HOST_VERIFIED` | 不可称 `G4 PASS` 或已上机 |
| **`E4`** | `device` | `PARTIALLY_VERIFIED` | `HOST_VERIFIED` ∧ `G4B = PASS`（含部署+回滚，未全过 G5–G7） | `DEVICE_PARTIAL` | 不可称 `HIL_GREEN` |
| **`E5`** | `independent_oracle` | `VERIFIED` | 全部 8 个检查点 `PASS` + `merge_base == main` + 外部控制器与外环双签 | **`CERTIFIED_WITHIN_SCOPE`** | 不可外推至 `non_claims` 范围外 |

- **负空间显式不支持分支**：若 `G1` 触发前置证伪（`FALSIFIED_UNSUPPORTED`）或 `TEMPLATE_G` 确认平台差异接受，仍须经独立纯安卓负例探针（`HB-12`）验证返回同形异常/空值且调用方零崩溃，授予独立终态 `FALSIFIED_UNSUPPORTED`（`UNSUPPORTED_VERIFIED` 负例闭合），不计入支持 API 的 `CERTIFIED_WITHIN_SCOPE`。

---

## 5. 桥接语言完整 EBNF 正式文法（与 JSON Schema 1:1 对齐）

```ebnf
BridgeArtifact  ::= ReqCard | ProofCard ;

ReqCard         ::= "schema: bridge-req/v2" ReqId Revision Title Status Owner Approvers
                    SourceBlock Priority Track HardwareSensitive [ SliceGroup ]
                    ApiList ScenarioList NonGoals DependencyGraph SourceLocks
                    AssertionList NfrBlock SecurityPrivacy Ownership VerificationPlan
                    Lifecycle ChangeControl EvidencePolicy ;

ProofCard       ::= "schema: bridge-proof-card/v2.1" SpecVersion ReqRef AttemptId ContextDigest
                    ScopeBlock NonClaims MechanismBlock Gate8Map
                    EvidenceLevel VerificationState CertStatus Signatures ;

MechanismBlock  ::= "coords_4d:" "{" "X:" XEnum "," "Y:" YEnum "," "Z:" ZEnum "," "T:" TEnum ","
                    "template:" TemplateEnum [ "," "non_template_justification:" String ] "}"
                    "disposition:" ("SUPPORTED" | "PARTIAL_RESIDUAL" | "REJECTED")
                    "refusal_kind:" ("NONE" | "SECURITY_SOVEREIGNTY" | "CAPABILITY_ABSENT" | "PLATFORM_DIFF_ACCEPTED")
                    "mismatch_set:" MismatchList
                    "nine_operations:" OpList
                    "arch_patterns:" ArchIdList
                    "eng_idioms:" IdiomIdList
                    "deployment_vehicles:" VehicleList
                    "host_patch_tier:" ("ZERO_PATCH" | "NARROW_GATE_EDIT")
                    "kill_switch:" Identifier ;

XEnum           ::= "X1" | "X2" | "X3" ;
YEnum           ::= "Y1" | "Y2" | "Y3" | "Y4" ;
ZEnum           ::= "Z1" | "Z2" | "Z3" ;
TEnum           ::= "T0" | "T1" | "T2" ;
TemplateEnum    ::= "TEMPLATE_A" | "TEMPLATE_B" | "TEMPLATE_C" | "TEMPLATE_D"
                  | "TEMPLATE_E" | "TEMPLATE_F" | "TEMPLATE_G" | "NON_TEMPLATE_LEGAL" ;
EvidenceLevel   ::= "source_only" | "build" | "host" | "device" | "independent_oracle" ;
VerificationState ::= "UNVERIFIED" | "PARTIALLY_VERIFIED" | "VERIFIED" ;
CertStatus      ::= "DRAFT" | "SPEC_APPROVED" | "BUILD_VERIFIED" | "HOST_VERIFIED"
                  | "DEVICE_PARTIAL" | "HIL_GREEN" | "CERTIFIED_WITHIN_SCOPE"
                  | "FALSIFIED_UNSUPPORTED" | "BLOCKED" | "REVOKED" ;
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
