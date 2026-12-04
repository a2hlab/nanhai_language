# 第 17 章　唯一叶子决策树与静态机械校验器：从确定性选型到可证伪门禁

> **彩版锚点**：3D 绿色粉笔黑板教学彩版 **Plate 10**——唯一叶决策树、REQ/Proof 双契约与十二类对抗性反例。
>
> **证据声明**：本章对决策树、Schema、校验函数、诊断与对抗用例的描述，来自本地 `spec/02-BRIDGE-LANGUAGE.md`、`spec/03-DESIGN-PATTERNS.md`、`spec/04-FORMAL-FOUNDATIONS.md`、`schemas/req-card.schema.json`、`schemas/proof-card.schema.json` 与 `tools/bridge_lint.py` 的逐行阅读，标记为 **[LOCAL_TREE_VERIFIED]**。形式化推导标记为 **[AXIOMATIC_PROOF]**。本章讨论的是静态机检能力，不把它等同于设备行为认证。

## 17.1 核心命题：选型必须是函数，校验必须能否定

若同一需求可以被多个“主模式”同时解释，模式目录就会退化为事后命名。唯一叶决策树要求选型成为确定函数：

$$
D(r)=\langle p_r,\tau_r,k_r\rangle,
$$

其中 $p_r$ 是唯一主模式，$\tau_r$ 是一套高频 4D 模板，$k_r$ 是工程车道或拒收路径。这里的“唯一”并不禁止正交辅模式，而是禁止在同一需求切片上同时宣称多个互斥的主要责任结构。混合需求必须先经 `slice_group` 分解为独立 REQ，再分别求值。**[AXIOMATIC_PROOF]**

静态校验器则承担相反方向的职责：不是为设计寻找赞美，而是寻找可以否决设计的反例。其判定可写为：

$$
Lint(x)=
\begin{cases}
\varnothing,&x\text{ 通过已实现 Schema 与语义规则},\\
\{\epsilon_1,\ldots,\epsilon_n\},&\text{至少一项约束被违反}.
\end{cases}
$$

“通过”只表示在当前规则集和输入卡片上没有发现违规，不能推出未建模场景正确，更不能推出运行时等价。**[AXIOMATIC_PROOF]**

```mermaid
flowchart TD
  R["Freeze REQ and split mixed slices"] --> S1{"Sovereignty conflict?"}
  S1 -->|"yes"| L1["L1: P-08, TEMPLATE_F, refusal"]
  S1 -->|"no"| S2{"Absent capability or accepted difference?"}
  S2 -->|"dynamic"| L2A["L2a: P-10, TEMPLATE_G, TRACK_B"]
  S2 -->|"static"| L2B["L2b: P-10.S1, TEMPLATE_G, TRACK_B"]
  S2 -->|"no"| S3{"Official subsystem or gated engine?"}
  S3 -->|"official"| L3["L3a-L3d: direct or stateful delegation"]
  S3 -->|"ACL or narrow gate"| L3G["L3e-L3f: P-02 or P-12, TRACK_C"]
  S3 -->|"no engine"| S4{"Cross-process authority or local rendering?"}
  S4 -->|"cross-process"| L4A["L4a-L4c: P-01, P-07.S1, P-13"]
  S4 -->|"local"| L4B["L4d-L4j: rendering, lease, approximation"]
  L1 --> C["Validate coordinates, idioms, digests and evidence"]
  L2A --> C
  L2B --> C
  L3 --> C
  L3G --> C
  L4A --> C
  L4B --> C
```

## 17.2 五步唯一叶判定及完备性边界

### 17.2.1 Step 1：安全主权红线先于能力复用

第一问不是“宿主有没有接口”，而是“请求是否触及不可让渡的安全主权”。静默撤锁、硬件信任根签名、默认桌面接管和越权系统诊断一旦成立，直接落入 **L1：P-08 + `TEMPLATE_F (X3,Y1,Z3,T0)` + 拒收路径**，并以 P-10.S1 提供统一机读拒收。该顺序阻止后续“发现既有引擎”反向洗白主权冲突。**[LOCAL_TREE_VERIFIED]**

### 17.2.2 Step 2：动态能力缺席与静态差异接受分叶

未触及主权红线时，先区分负空间。运行时探测后按能力分级落 **L2a：P-10 + `TEMPLATE_G` + `TRACK_B`**；静态确定的差异接受落 **L2b：P-10.S1 + `TEMPLATE_G` + `TRACK_B`**。两者的 `X3/disposition/refusal_kind` 必须一致：能力缺席使用 `CAPABILITY_ABSENT`，平台差异接受使用 `PLATFORM_DIFF_ACCEPTED`，不得借 `TEMPLATE_G` 承载安全主权拒收。**[LOCAL_TREE_VERIFIED]**

### 17.2.3 Step 3：官方承接、声明式 ACL 与窄门复用分叶

宿主存在另一官方子系统时，按状态与责任分为四叶：**[LOCAL_TREE_VERIFIED]**

| 叶 | 必要条件 | 唯一主模式、模板与车道 |
|---|---|---|
| L3a | 纯无状态字段或枚举直译，$S_B=\varnothing$ | P-11；`TEMPLATE_A (X1,Y1|Y3,Z1,T0)`；TRACK_B |
| L3b | 后台单向受控文本投递，无跨进程可变会话 | P-06；`TEMPLATE_E (X2,Y3,Z2,T2)`；TRACK_B |
| L3c | 安全声明式微件或卡片子集 | P-09；`TEMPLATE_B (X2,Y3,Z1,T1)`；TRACK_B |
| L3d | 有状态跨子系统外交转译与生命周期绑定 | P-11；`TEMPLATE_B (X2,Y3,Z1,T1)`；TRACK_B |

若底座已有引擎但被门禁拦截，则进入另外两叶：仅需安装期 ACL 与跨 UID 可见性过滤时为 **L3e：P-02 + `TEMPLATE_E` + TRACK_C**；需向核准租户开放含安全页退让的窄门时为 **L3f：P-12 + `TEMPLATE_E (X2,Y3|Y4,Z2,T2)` + TRACK_C**。P-02 可以先裁决资格，P-12 再复用引擎，但主责任只能选一个。**[LOCAL_TREE_VERIFIED]**

### 17.2.4 Step 4：跨进程权威与局部渲染分叶

宿主确无对应服务或引擎时，先判别缺位根源。跨进程共享权威或协调缺位进入 `Y2`，局部渲染与近似进入 `Y1/Y3`：**[LOCAL_TREE_VERIFIED]**

| 叶 | 缺位形状 | 唯一主模式、模板与车道 |
|---|---|---|
| L4a | 跨进程独立生存的轻量键值或令牌账本 | P-01；`TEMPLATE_D (X2,Y2,Z2,T1|T2)`；TRACK_C |
| L4b | 跨进程父子嵌入收养与输入链 | P-07.S1；`TEMPLATE_D (X2,Y2,Z2,T2)`；TRACK_C |
| L4c | 拥有者驻留跨进程事务同步 | P-13；`TEMPLATE_D (X2,Y2,Z2,T2)`；TRACK_C |
| L4d | 媒体负 `z-order` 硬件挖洞 | P-03.S1；`TEMPLATE_C (X2,Y1,Z1,T2)`；TRACK_B |
| L4e | 同任务局部不可触摸覆盖层 | P-03.S2；`TEMPLATE_C (X2,Y1,Z1,T2)`；TRACK_B |
| L4f | 常规父窗内局部合成层 | P-03；`TEMPLATE_C (X2,Y1,Z1,T2)`；TRACK_B |
| L4g | 依附存活父实体的本地归属账本 | P-07；`TEMPLATE_C (X2,Y1,Z1,T1)`；TRACK_B |
| L4h | NDK 有界缓存环离屏近似 | P-04.S1；`TEMPLATE_E (X2,Y3,Z2,T2)`；TRACK_C |
| L4i | 整窗限时租约能力近似 | P-04；`TEMPLATE_E (X2,Y3,Z2,T2)`；TRACK_B |
| L4j | 连续态到离散态的单调折算与防抖 | P-05；`TEMPLATE_E (X2,Y3,Z2,T2)`；TRACK_B |

Step 5 不再选模式，而是执行完整性检查：原始需求若同时包含允许面与拒收面，必须拆成独立 REQ 并重新从 Step 1 走起。简单无状态局部纯函数查表可以使用 `arch_patterns=[]` 配合 HB-09，不必强行制造架构模式。**[LOCAL_TREE_VERIFIED]**

### 17.2.5 唯一性证明与不可外推条件

**命题**：在同一已切片的 REQ 上，决策树至多产生一个叶。证明依赖三条：每个 Step 只沿满足条件的分支继续；各分支的判定条件互斥；叶节点被定义为返回点而非继续扩展点。混合输入若同时满足多个分支，说明切片前提被破坏，应返回 Step 5 拆片，而非引入“多主模式叶”。**[AXIOMATIC_PROOF]**

这是一棵**有限、工程可判定的路由树**，不是对无限实现空间的全局最优证明。自然语言问题仍可能需要源码和实验才能回答；无法判定时应保留 UNKNOWN，而不是把不确定答案强行推进某个叶。高频模板也只覆盖 108 格中的 18 格，其余合法非模板格必须给出 `non_template_justification` 并通过全部硬规则。**[LOCAL_TREE_VERIFIED]**

## 17.3 REQ 与 Proof 双契约：WHAT、HOW 与证据的三分

双契约不是把同一份 YAML 拆成两份，而是建立三个不可互相替代的陈述面：REQ 描述外部可观察需求，Proof 的 `bridge_language` 描述实现选择，Proof 的 `gates/scope/evidence_*` 描述该实现已取得的证据。Schema 顶层均设置 `additionalProperties:false`，先阻断未登记字段，再进入语义交叉校验。**[LOCAL_TREE_VERIFIED]**

| 契约面 | 顶层必需内容 | 核心不变量 | 不得替代的职责 |
|---|---|---|---|
| REQ `bridge-req/v3` | 身份/修订、owner/approvers、source、priority/track、hardware_sensitive、apis、scenarios、non_goals、dependencies、source_locks、contract_assertions、nfr、security_privacy、ownership、verification、lifecycle、change_control、evidence_policy | 纯 WHAT、正负双面、来源锁定、独立外部判据、owner 不自批 | 不写架构模式或适配层内部实现来替代需求分析 |
| Proof `bridge-proof-card/v3.0` | spec_version、REQ 三元引用、attempt_id、两个摘要、scope、non_claims、bridge_language、gates、evidence_level、verification_state、certification_status、signatures | HOW 与证据受同一上下文约束，范围外结论显式排除 | 不用实现存在或自填门禁替代外部实证 |

### 17.3.1 REQ 的关键子结构

`apis[]` 至少一项，每项包含精确 FQN、方法签名、facade、调用者权限和双侧 `sourceAnchor`；锚点要求相对路径、正行号、符号与 blob SHA-256。`scenarios[]` 通过 `api_refs` 引用接口，`contract_assertions[]` 再绑定 API、预期来源与外部 oracle。`verification.assertion_ids` 必须与断言 ID 集合精确相等，`g7_cases[]` 只能引用已声明断言。**[LOCAL_TREE_VERIFIED]**

`nfr` 覆盖性能、资源、功耗热、可靠性、恢复、兼容性与可观测性，其中崩溃率与 ANR 上限为零，残留资源上限为零，桥日志不得作为唯一观察面。`security_privacy` 要求资产、信任边界、攻击者、数据分类、权限、威胁与日志政策；权限撤权断言和威胁的 G7 引用必须能回指。`ownership` 将允许路径、补丁预算、受保护路径与 Kill-Switch 绑定，`TRACK_B` 要求 `ZERO_PATCH` 且不触碰受保护路径。**[LOCAL_TREE_VERIFIED]**

### 17.3.2 Proof 的关键子结构

`scope` 固定 candidate SHA/tree、main/merge-base、制品 SHA、硬件敏感性、设备、形态与 ABI；`non_claims` 至少一项。`bridge_language` 包含 4D 坐标、处置、拒收类型、失配集合、九式、架构模式、惯用法、部署载具、补丁层级和 Kill-Switch。`disposition` 与 `refusal_kind` 是不同坐标，不能以一个“支持/不支持”字段混写。**[LOCAL_TREE_VERIFIED]**

`gates` 包含 G1、G2、G3、G4A、G4B、G4_Aggregate、G5、G6、G7 九个结果对象，对应 7 道顶层门和 8 个执行检查点。G5 另含参照端、实际目标端、要求与已执行断言；G6 含同序列号、三配置×三套件和基线回访；G7 的每个故障用例绑定 API、`fault_observed` 与 verdict。裁决闭集只有 `PASS/FAIL/UNKNOWN/BLOCKED`，PASS 必须配 `exit_code=0`，其他裁决必须非零。**[LOCAL_TREE_VERIFIED]**

### 17.3.3 两个可计算摘要与上下文绑定

`realization_digest=SHA256(JCS(bridge_language))` 锁定实现选择；`context_digest=SHA256(JCS({req_id,req_revision,req_sha256,realization_digest,scope}))` 再把需求版本、实现与验证范围绑定。`sync_proof_digests` 只是生成示范卡的辅助函数，校验器始终独立重算，不能信任卡片自报值。**[LOCAL_TREE_VERIFIED]**

形式化地说，若攻击者修改载具 $v$ 而保持摘要不改，则 $\text{Digest}(v')\neq\text{Digest}(v)$ 会在摘要比较中暴露；SHA-256 的抗碰撞性质不是本章要重新证明的命题，工程重点是**校验器确实重算并比较，而非仅检查字段存在**。**[AXIOMATIC_PROOF]**

## 17.4 `bridge_lint.py` 全规则剖面

### 17.4.1 解析与 Schema 子集

解析层只接受严格 YAML 1.2 的 JSON 兼容子集：拒绝 anchor、alias、自定义 tag、tab 缩进、非有限浮点数与重复键；flow syntax 必须是合法 JSON。JSON 同样拒绝重复键和非有限常量。Schema 校验覆盖本地 `$ref`、const、enum、type、字符串长度/正则/RFC3339、数值范围、数组最小项/唯一项、对象必需字段与禁止附加字段；外部 `$ref` 不在支持范围内。**[LOCAL_TREE_VERIFIED]**

### 17.4.2 REQ 语义与引用完整性

| 检查面 | 机械条件 | 代表诊断 |
|---|---|---|
| 审批独立 | owner 不得出现在 approvers 或 change_control.approved_by | `APPROVAL_CONFLICT` |
| 时间与修订 | approved_at 不早于 updated_at；revision>1 时 base_revision 必须前一版且有 supersedes | `TIMESTAMP_ORDER`、`REVISION_LINEAGE` |
| API 与锚点 | api_id 唯一，line_start 不大于 line_end | `DUPLICATE_ID`、`ANCHOR_RANGE` |
| 场景与依赖图 | api_refs 有目标；节点唯一，边的 from/to 均存在 | `DANGLING_REF` |
| 断言与 G7 | verification.assertion_ids 与声明集合精确相等；G7 ID 唯一且引用有效 | `ASSERTION_MISMATCH`、`DANGLING_REF` |
| 权限与威胁 | 撤权断言、威胁断言和 G7 引用均存在 | `DANGLING_REF` |
| 车道与补丁 | ZERO_PATCH 不得列补丁文件；TRACK_B 必须零补丁且不碰受保护路径 | `POLICY_DENIED` |
| 生命周期 | DEPRECATED 需要通知与迁移指南；RETIRED 不得有活动消费者 | `LIFECYCLE_VIOLATION` |

Schema 通过后才执行这些语义检查；因此“字段形状合法”不能掩盖引用悬空或审批冲突。**[LOCAL_TREE_VERIFIED]**

### 17.4.3 Proof 门禁、证据与状态机

| 检查面 | 机械条件 | 代表诊断 |
|---|---|---|
| 摘要 | 两个摘要现场重算并逐值比较 | `REALIZATION_DIGEST_MISMATCH`、`CONTEXT_DIGEST_MISMATCH` |
| 门禁信封 | PASS 对应零退出码，非 PASS 对应非零退出码 | `GATE_ENVELOPE` |
| G4 双向派生 | 双 PASS→PASS；任一 FAIL→FAIL；否则任一 BLOCKED→BLOCKED；其余 UNKNOWN | `G4_AGGREGATE_VIOLATION` |
| G5 完整性 | PASS 要求执行断言集合等于要求集合且目标端非空 | `G5_INCOMPLETE` |
| G6 零回归 | PASS 要求同序列号、A' 为 PASS、3×3 全 PASS | `G6_VIOLATION` |
| G7 故障实证 | PASS 要求每例 `fault_observed=true` 且 verdict=PASS | `G7_VIOLATION` |
| 证据单调性 | source_only→UNVERIFIED；build/host/device→PARTIALLY_VERIFIED 及相应门禁/制品；independent_oracle→G5 PASS | `EVIDENCE_MONOTONICITY`、`SCOPE_INCOMPLETE` |
| 认证状态 | 每种 certification_status 精确检查坐标、证据、门禁、制品、签名和基线 | `STATUS_VIOLATION`、`FALSIFIED_COORDS`、`SIGNATURE_MISSING`、`BASE_DRIFT` |

`SPEC_APPROVED` 只需 G1–G3，但不得用于安全主权或能力缺席的拒收终态；`DESIGN_FALSIFIED` 必须保持 `source_only/UNVERIFIED`。`BUILD_VERIFIED`、`HOST_VERIFIED`、`DEVICE_PARTIAL` 分别对应 build、host、device 证据及递增门禁。`HIL_GREEN` 要求全部检查点、独立 oracle 与基线一致；`CERTIFIED_WITHIN_SCOPE` 另需 VERIFIED 和双签；`FALSIFIED_UNSUPPORTED` 需要负例 G5 与控制器签名，不能与支持型认证混用。**[LOCAL_TREE_VERIFIED]**

### 17.4.4 4D 坐标、模式与惯用法硬规则

| 规则 | 机械拦截内容 | 代表诊断 |
|---|---|---|
| Rule 1 / 1b | Z3 只允许 X3 且必须是安全主权拒收；X2 与 T0 矛盾 | `COORDS_SECURITY`、`COORDS_CONTRADICTION` |
| Rule 2 | 模板元组精确匹配；非模板合法格必须说明；TEMPLATE_G 限定负空间类型 | `TEMPLATE_MISMATCH`、`NON_TEMPLATE_JUSTIFICATION`、`TEMPLATE_G_REFUSAL` |
| Rule 3 | Y4 不得声称 ZERO_PATCH，且不得进入 TRACK_B | `COORDS_POLICY`、`POLICY_DENIED` |
| Rule 4 | T1 需要死亡/重启故障；T2 同时需要死亡/重启与抢占/撤权/TTL | `COORDS_G7_REQUIRED` |
| Rule 4b | 指定高敏模式必须 T2 且含 SECURITY_PAGE_SWITCH | `PATTERN_T2_REQUIRED`、`PATTERN_SECURITY_PAGE_G7_REQUIRED` |
| Rule 5 | Z2、Y2、指定鉴权模式或 HB-07 必须含 UNEXPECTED_UID | `RULE5_CALLING_UID_AUTH` |
| Rule 6 | 历史弃用别名和目录外模式一律拒绝 | `DEPRECATED_PATTERN_ALIAS`、`UNKNOWN_PATTERN` |
| Rule 7 | 每个实现惯用法服务已选模式，每个已选模式有实现惯用法；HB-12 不算实现 | `SERVES_CLOSURE`、`SERVES_UNCOVERED_PATTERN` |

这些规则直接读取 Proof 内嵌 G7 `fault_type`，即使调用时省略 `--req`，Rule 4、Rule 5 与模式驱动 T2 仍然生效。该设计封堵“去掉配对 REQ 就降低检查强度”的旁路。**[LOCAL_TREE_VERIFIED]**

### 17.4.5 可选 REQ 交叉校验与 69 项账本

提供 `--req` 时，校验器继续比较硬件敏感性、REQ ID/修订、REQ 规范摘要、G5 必需断言、REQ/Proof 的 G7 case ID 与 fault_type，以及 Proof `bound_apis` 是否属于 REQ。69 项差异账本另有独立入口：固定 `bridge-differences-ledger/v3.0`、恰好 69 项、WMS 子集恰好 15 项，检查差异 ID 唯一、PMS 命名空间不撞模式、主模式属于闭集、4D 模板一致、宏观视图/API 集/REQ 引用/实现状态存在，并拒绝机拼摘要与遗留符号。**[LOCAL_TREE_VERIFIED]**

## 17.5 十二类对抗性反例的机械拦截剖析

以下反例均来自校验器内建 `ADV-A01..A12`，描述的是静态测试构造，不是本章重新执行设备攻击。**[LOCAL_TREE_VERIFIED]**

| 反例 | 前置与破坏点 | 机械观测与修复定理 |
|---|---|---|
| **A01　省略 REQ 旁路** | Proof 使用 Z2/Y2、T2 与鉴权模式，却只在 G7 留 PROCESS_KILL，并不提供配对 REQ | 内嵌 fault_type 仍触发 Rule 5 与 T2 检查；修复为补 UNEXPECTED_UID、抢占与死亡用例，不能靠省略参数降规 |
| **A02　设计期冒充实证拒收** | 在运行门禁 UNKNOWN、E1/UNVERIFIED 时声明 FALSIFIED_UNSUPPORTED | 状态机要求 G4A/G4B/G4/G5 与独立 oracle；修复为退回 DESIGN_FALSIFIED 或补齐负例实证 |
| **A03　处置和认证自相矛盾** | X3 却声明 SUPPORTED，同时把 PLATFORM_DIFF_ACCEPTED 写成 FALSIFIED_UNSUPPORTED | `DISPOSITION_MISMATCH` 与状态分支约束同时拒绝；修复为分别表达差异接受与实证不支持 |
| **A04　无制品声称构建验证** | BUILD_VERIFIED 搭配 source_only、UNVERIFIED 和空 artifact | 构建证据、部分验证状态和非空制品缺一不可；修复为降级 DRAFT/SPEC_APPROVED 或真实双建 |
| **A05　跳过构建主机门** | G4B PASS、device 证据和 DEVICE_PARTIAL，但 G4A 未 PASS | device 证据与 DEVICE_PARTIAL 均要求 G4A/G4B/G4；修复为完成构建主机门 |
| **A06　G4 聚合被人为改写** | G4A 与 G4B 都 PASS，G4_Aggregate 却 UNKNOWN | 双向派生函数要求 PASS；修复为重新计算聚合而非手填结论 |
| **A07　高敏模式降格时间轴** | P-03/P-03.S1 被写成 T1，以逃避安全页测试 | 模式驱动最小 T2 规则直接拒绝；修复为 T2 并加入 SECURITY_PAGE_SWITCH |
| **A08　单向填写惯用法** | 同时声明 P-03/P-04，仅 HB-06 服务 P-04，P-03 无支撑 | `SERVES_UNCOVERED_PATTERN` 暴露覆盖缺项；修复为增加服务 P-03 的真实惯用法 |
| **A09　删除载具但保留摘要** | 修改 deployment_vehicles 而不更新 realization/context digest | 两个摘要现场重算后失配；修复为重新生成卡片并审查上下文变化，而非复制旧摘要 |
| **A10　历史封禁别名复活** | 在 arch_patterns 中填入规范已封禁的历史别名 | Schema 枚举与显式 `DEPRECATED_PATTERN_ALIAS` 双重拒绝；修复为使用现行独立主模式，不保留旧字面 |
| **A11　目录外成员与空实现覆盖** | 使用未登记的 P-01.S1，并只填写 HB-12 | `UNKNOWN_PATTERN` 先拒绝非法 ID，Serves 规则亦不允许验证设施冒充实现；修复为登记内 ID 与真实服务惯用法 |
| **A12　源码证据冒充硬件在环** | HIL_GREEN 搭配 source_only、UNVERIFIED、空 artifact | 全部检查点、独立 oracle、制品和基线条件不满足；修复为降低认证状态并补齐实证 |

**反例 C17-1（规则全集不等于行为全集）**：前置为一张 Proof 通过全部静态规则；破坏点可以是测试从未运行或宿主存在未建模共享状态；观测症状为静态 PASS 与运行时失败并存；修复定理是将静态 PASS 限定为设计期证据，再由 G4–G7 和独立神谕取得运行证据。**[AXIOMATIC_PROOF]**

**反例 C17-2（切片遗漏破坏唯一叶）**：前置为同一 REQ 同时含合法通知与越权锁窗；破坏点是把允许面和主权拒收面塞入同一坐标；观测症状为任何单叶都无法同时保持两类结果；修复定理是建立 `slice_group`，分别求值并保留 companion REQ 引用。**[AXIOMATIC_PROOF]**

## 17.6 工程校验顺序与小结

可复现的静态审查应按以下顺序进行：先以严格解析器读取 REQ；执行 REQ Schema 与语义检查；再解析 Proof；重算两个摘要；检查门禁信封、G4/G5/G6/G7；核对认证状态和证据等级；执行 4D、模式与 Serves 硬规则；最后在提供 REQ 时做双向交叉校验。差异账本使用独立 `differences` 入口，不能与单张 Proof 的通过混为一谈。**[LOCAL_TREE_VERIFIED]**

唯一叶树解决“主要责任结构是否确定”，双契约解决“需求、实现与证据是否分账”，全规则校验解决“已知旁路能否被机械否定”。三者共同形成可证伪的工程基线，但其结论强度始终受输入真源、规则覆盖和实际执行证据约束。静态 PASS 的正确解释是**获准进入下一验证阶段**，而不是系统行为已被证明。**[AXIOMATIC_PROOF]**
