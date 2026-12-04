# 第 18 章　AI Agent 时代的并行赛马与批量工程：Swarm、Batch Train 与 OLP v3

> **彩版锚点**：3D 绿色粉笔黑板教学彩版 **`Plate 03`**（受控 Swarm 赛马、不可变 Batch Train、`[S1..S7]` 切片列车单切片复现与 Bisect 侧线）与 **`Plate 16`**（OLP v3 外内环对抗治理双环架构与代推权分离闭环）。
>
> **证据声明**：本章关于五源真源、Swarm、Batch Train、门禁、证据状态与角色分权的描述，来自本地 `process/01-SRS-EXTRACTION-METHOD.md`、`process/02-FORWARD-DEV-PIPELINE.md`、`spec/04-FORMAL-FOUNDATIONS.md`、`AGENTS.md` 及项目内环协议的逐行阅读，标记为 **[LOCAL_TREE_VERIFIED]**。组织与证明规则的形式化归纳标记为 **[AXIOMATIC_PROOF]**。本章不报告任何新的原型跑分或真机通过率。

## 18.1 核心命题：并行探索必须受控，批量生产必须可逆

AI Agent 降低了生成候选实现的经济成本，却没有降低证明实现正确的成本。若把高吞吐生成直接接入共享主干，系统会以更快速度累积未证代码、相互污染的实验结果与无法归因的故障。工程学的中心问题因此从“如何生成更多代码”转为“如何让每次生成都有独立证据、每次组合都能还原、每次失败都能定位”。**[AXIOMATIC_PROOF]**

本章以三条约束组织全文：

1. **受控探索**：Design/Architecture Swarm 的候选必须共享同一需求、探针、设备与预算，胜出只代表候选集内相对最优；
2. **不可变批量**：Batch Train 的每次集成都绑定 `train_id`、`integration_tree` 和证据根，失败子集不能继承整列绿灯；
3. **对抗治理**：内环负责生产，外环与受控控制器负责独立复验和晋级，任何角色不得自证后自批。

这三条共同保证 $Generated\neq Verified$、$Integrated\neq Certified$、$ReviewedByAuthor\neq IndependentlyReviewed$。**[AXIOMATIC_PROOF]**

```mermaid
flowchart LR
  F["Five-source SRS extraction"] --> W["Freeze WHAT-only REQ"]
  W --> S["Isolated Design and Architecture Swarm"]
  S --> M["Measure same probe on same device and budget"]
  M --> D["Select candidate-set-relative architecture"]
  D --> I["Freeze SDS and pass G1-G3"]
  I --> B["Seal immutable Batch Train"]
  B --> G["Run G4-G7 with external oracle"]
  G -->|"failure fingerprint"| X["Bisect and single-slice reproduction"]
  X -->|"new train id"| B
  G -->|"scoped pass"| R["Independent outer review and exact promotion"]
```

## 18.2A 有界拉取式软件工厂与四轨正交调度飞轮

v5.0.0 将并行生产进一步约束为有界拉取工厂：执行者只能从已登记、带预算和证据义务的任务队列拉取工作，不能通过自由扩散子代理制造不可归属的写操作。每个 `GO-<epoch>` 必须钉死工具、规范、探针与策略的 SHA-256，并设置不超过 48h 的有效期；过期、摘要不符或基线漂移即停止新派发，旧授权不得隐式续期。**[LOCAL_TREE_VERIFIED]**

Spawn-Gate 的顺序是“先登记 writer，后放行进程”。登记项至少包含身份、允许路径、父任务、预算与预期产物；未登记、共享 writer、越界写入或不可回收进程均不得启动。任务数、并发数、迭代数、上下文、运行时长和输出字节必须有硬顶。该约束不是降低并行度，而是把并行度变成可审计、可恢复的资源。**[AXIOMATIC_PROOF]**

四轨调度飞轮将探索、实现、验证与治理正交分工：探索轨产生受控候选，实现轨只消费批准设计，验证轨独立生成构建/行为证据，治理轨负责登记、熔断、复审和晋级。四轨可并行拉取，却不能相互代签，不能把生成记录复用为验证记录，也不能把实现者自述复用为独立复审。**[LOCAL_TREE_VERIFIED]**

调度观测采用五词判词 `PASS | FAIL | UNKNOWN | NOT_OBSERVED | PROGRESSED`。`NOT_OBSERVED` 表示尚未执行或无回执，`UNKNOWN` 表示已尝试但不能判定，`PROGRESSED` 只表示存在可核验进展；三者均不能转为认证通过。顶层门禁仍保持 `{PASS,FAIL,UNKNOWN,BLOCKED}` 闭集，五词仅用于拉取与观测，不得抹除 `BLOCKED` 的控制面语义。**[AXIOMATIC_PROOF]**

熔断条件包括工具过期或摘要漂移、writer 未登记、相同失败指纹重复达到阈值、资源硬顶、跨切片写入、回执缺失以及独立复审失败。触发后停止新拉取、保留证据并进入最小复现；恢复要求新 epoch、新钉版与独立复核。C522 要求不同模型家族的两个独立执行身份复审，独立上下文和工具轨迹，至少一方非作者；同一模型换名、共享上下文或复述作者结论均不满足。**[LOCAL_TREE_VERIFIED]**

反例一：系统先启动 writer，再补登记产物路径，短期看似提高吞吐，实际上使越界写无法归因，必须整体拒绝。反例二：某任务产生大量文件但无指定断言回执，只能记为 `PROGRESSED` 或 `NOT_OBSERVED`，不能记为 `PASS`。对应彩版为 **`Plate 18`**（`docs/assets/plate-18-bounded-pull-factory.jpg`），已成图并经外环肉眼 10/10 验收。**[AXIOMATIC_PROOF]**

```mermaid
flowchart LR
  E["Pinned GO epoch and writer registry"] --> P["Bounded pull queue"]
  P --> X["Explore track"]
  P --> I["Implement track"]
  P --> V["Verify track"]
  P --> G["Governance track"]
  X --> F{"Five-word evidence calculus"}
  I --> F
  V --> F
  G --> F
  F -->|"fresh scoped PASS"| R["Independent C522 review"]
  F -->|"fault or drift"| C["Circuit breaker and new epoch"]
```

## 18.2 五源真源与 SRS/SDS 的严格分离

### 18.2.1 五源不是五种引用格式，而是五类独立纠错能力

SRS 抽取必须从真实系统证据出发，而不是从模型记忆或同名 API 直觉出发。五层流水线依次提供接口事实、官方断言、活体行为、宿主事实与生态优先级；任何一层都不能由下一层反填。**[LOCAL_TREE_VERIFIED]**

| 真源层 | 机械抽取对象 | 对 SRS 的独立贡献 | 主要失真及防线 |
|---|---|---|---|
| 源侧一手源码 | 精确接口签名、权限检查、异常、状态机与源码锚点 | 定义调用面和隐性前置 | 不用记忆手写签名，不把生成 Stub 当声明 |
| 官方兼容测试 | 正向、负向、边界与生命周期断言 | 形成可执行契约矩阵 | 不只摘正常路径，不删除安全负空间 |
| 锁定参照环境的活体神谕 | 同一独立探针的返回、异常、超时与外部状态 | 修正文档与真实行为的偏差 | 不用桥接结果反填参照预期 |
| 宿主底座对账 | 官方原语、权限门、能力缺席与硬件敏感性 | 区分主权红线、引擎缺席、窄门和跨子系统承接 | 不把门禁拦截误记为引擎缺失，不把 HOW 写入 SRS |
| 目标应用生态画像 | 静态调用、真实场景、频率与崩溃轨迹 | 切分高频合法主片与低频高危残余 | 不用低频越权封死主片，也不借主片放行红线 |

五源共同输出 `REQ-<ID>.yaml`、纯 WHAT SRS、`slice_group`、`hardware_sensitive` 与 `non_goals`。REQ 中的锚点、断言、NFR 和验证计划必须机读，外部系统事实必须独立于桥接日志。**[LOCAL_TREE_VERIFIED]**

### 18.2.2 SRS 回答 WHAT，SDS 回答 HOW

SRS 只陈述外部可观察行为、允许面、拒收面、安全主权、非功能预算与独立验收判据；SDS 才选择九式操作图、主模式、惯用法、部署载具、4D 坐标和故障处理。若 SRS 提前写入某个模式编号，后续 Swarm 就被迫在既定答案内比较实现细节，失去架构探索意义。**[LOCAL_TREE_VERIFIED]**

形式化地，令需求空间为 $\mathcal{R}$，候选设计空间为 $\mathcal{D}$，证据空间为 $\mathcal{E}$。正确顺序是：

$$
\mathcal{R}\xrightarrow{design\ choice}\mathcal{D}
\xrightarrow{realization}\mathcal{I}
\xrightarrow{independent\ verification}\mathcal{E},
$$

而不是 $\mathcal{D}\xrightarrow{reverse\ engineering}\mathcal{R}$。需求可以由实测盲区修正，但修正必须回到五源并形成新修订，不能用实现妥协静默改写。**[AXIOMATIC_PROOF]**

SRS 准出还需满足六项 DoR：纯 WHAT 洁净、三元边界显式、允许面与拒收面闭合、独立外部判据、非功能硬预算、REQ 机检通过。SDS 则在 Phase I 经 G1/G2/G3 审图，只有这些门通过才授予 `SPEC_APPROVED`，且证据仍为 `source_only`、验证状态仍为 `UNVERIFIED`。**[LOCAL_TREE_VERIFIED]**

## 18.3 Design/Architecture Swarm：隔离原型与第一实践择优

### 18.3.1 两类 Swarm 的问题边界

Design Swarm 比较适合同一信任边界内的操作图、状态表示和局部算法；Architecture Swarm 比较责任落点、跨进程拓扑、宿主侵入与故障域。两者都针对高难或关键切片生成 **2–4 个正交候选**，每个候选位于独立 `spike/<REQ-ID>-opt{1..k}` worktree，不共享未提交状态。**[LOCAL_TREE_VERIFIED]**

“正交候选”要求差异发生在架构假设，而非变量命名、日志格式或表层重构。若两个候选共享同一全局权威、同一权限边和同一故障模式，它们不能被视为独立架构路线。**[AXIOMATIC_PROOF]**

### 18.3.2 受控对照协议的五个相同

全部候选必须共享：同一冻结 REQ 及修订、同一 SHA-256 的零私有依赖 HB-12 探针、同一组锁定参照/目标设备、相同时间与算力预算、相同证据采集与故障注入协议。任何一项不同，横向比较就可能测量到环境差异而非架构差异。**[LOCAL_TREE_VERIFIED]**

| 记分维度 | 第一实践观测 | 不可接受的替代证据 |
|---|---|---|
| $\mathcal{Q}_1$ 语义 | 双神谕行为差异、允许/拒收矩阵、残差数量 | 候选实现自报成功 |
| $\mathcal{Q}_2$ 安全 | 新增权限边、TCB、越权注入结果 | “使用官方接口”这一名称判断 |
| $\mathcal{Q}_3$ 资源 | p95 时延、PSS、帧稳定性、配额占用 | 无测量的复杂度断言 |
| $\mathcal{Q}_4$ 恢复 | 骤死、超时、安全页与重启后的残留 | 正常路径退出码 |
| $\mathcal{Q}_5$ 侵入 | 补丁与触及面、Kill-Switch、回滚恢复 | 只比较文本行数而忽略权限与 TCB |
| $\mathcal{Q}_6$ 泛化 | 留出应用、未测形态排除、逐芯证据 | 以单款应用或单个 GPU 外推全部环境 |

安全与主权条件是前置否决项，不应被其他维度的高分抵消。通过前置项后，再以六维证据向量比较候选；未测数值保留为**待实机标定项（Measurement Slot）**，不得生成貌似精确的跑分。**[AXIOMATIC_PROOF]**

### 18.3.3 候选集相对最小与淘汰证据

胜出方案的 G2 最小侵入只能表述为 **Candidate-Set-Relative Minimality**：在已经受控比较的候选集合内，其权限面、TCB、共享状态、接口面与恢复成本相对最小。有限 Swarm 不可能证明遍历无限设计空间。**[LOCAL_TREE_VERIFIED]**

淘汰候选不是无价值废料。它们记录某条路线在何种前置条件下失败、出现何种症状、由哪项测量否决，因而成为后续模式的反例证据。淘汰原型保留在隔离探索分支，不直接进入 `feat/bridge-forward`；裁决后才在正式集成切片补齐 SDS 与完整门禁。**[LOCAL_TREE_VERIFIED]**

**反例 C18-1（不公平赛马）**：前置为候选 A 使用旧探针、候选 B 使用新探针；破坏点是输入制品不同；观测症状为行为差异无法归因于架构；修复定理是废弃该轮比较，锁定同一探针 SHA 并重跑。**[AXIOMATIC_PROOF]**

**反例 C18-2（候选集内优胜冒充全局最优）**：前置为只探索两条同拓扑路线；破坏点是把未探索的第三条路线从结论中抹去；观测症状为后续新证据推翻“最小侵入”绝对说法；修复定理是把结论限定为候选集相对最小，并归档候选清单。**[AXIOMATIC_PROOF]**

## 18.4 Batch Train `[S1..S7]`：不可变集成、单切片验真与 Bisect 侧线

### 18.4.1 切片编号与不可变身份

本章以 **`[S1..S7]`** 表示一列中的七个切片身份，便于说明故障定位；这些编号不是七个固定流程阶段，也不表示所有列车必须恰好七片。真实列车按 `requires` 拓扑序与 `slice_id` 字典序确定性合成，风险级决定规模上限。**[LOCAL_TREE_VERIFIED]**

每次尝试由不可变输入生成 `attempt_id`，列车由去除 `train_id` 字段后的规范清单生成：

$$
train\_id=SHA256(JCS(train\_manifest\_without\_train\_id)).
$$

因此，换实现、换探针、换工具链、换设备配置或换列车清单都意味着新身份，旧证据不得直接继承。主切片状态流从 DRAFT 经审图、构建、主机、部署、设备与复审进入范围认证；异常态包括 `DESIGN_FALSIFIED`、`FALSIFIED_UNSUPPORTED`、`BISECTING`、`QUARANTINED`、`EVIDENCE_STALE`、`BLOCKED` 等，各自具有不同证据含义。**[LOCAL_TREE_VERIFIED]**

### 18.4.2 公理 4 的五项合装准入

公理 4 是批量合装的**工程准入规则**，不是无条件组合定理。只有五项同时成立才可进入 Batch Train：**[LOCAL_TREE_VERIFIED]**

1. **声明式唯一集成**：成员只交声明片段，总清单与注册表由控制器确定性合成，无符号、路径或循环依赖冲突；
2. **三图闭合**：`requires` 语义闭包、`build_domain` 构建冲突图与 `co_change` 部署闭包完整；
3. **无共享宿主可变状态**：成员不并发改写同一宿主权威槽位、全局策略表或跨进程锁；
4. **无共享宿主配额争用**：提醒、通知频控、GPU 纹理与线程池等配额总和低于硬顶；
5. **零 Y4 与零 R3 混装**：批量成员不得含公共宿主增强或高风险精工切片，受限 R2 另受数量约束。

规模策略规定 R1 采取渐进 `1→3→10`，稳态上限与 p95 时限属于流程预算而非本章实测值；R2 最多五片，R3 必须 `N=1` 独占。不同硬件目标分别封列和归档，硬件敏感证据不得跨驱动栈继承。**[LOCAL_TREE_VERIFIED]**

**反例 C18-3（局部正确、组合失配）**：前置为 `[S1]` 与 `[S2]` 各自单测通过，但共享同一宿主配额；破坏点是公理 4 第四项不成立；观测症状为合装后超时或资源耗尽；修复定理是撤销批量准入，重新划分配额或改为串行精工车道，不能通过重跑掩盖共享交互。**[AXIOMATIC_PROOF]**

### 18.4.3 G4B–G7 的整列外部实证

G4A 只授予构建主机证据；G4B 通过设备锁、部署前后哈希、服务健康和一键回滚后，才与 G4A 派生 G4。G5 要求冻结套件非空、必需断言与执行断言精确一致、传输层保留真实命令与返回、双端探针 SHA 锁定，并由宿主独立事实重算 verdict。**[LOCAL_TREE_VERIFIED]**

G6 在同一物理序列号上执行 `A_BASELINE/B_DISABLED/C_ENABLED × native/apps/performance` 九块矩阵，再回访 `A'` 并验证 Kill-Switch 零残留。G7 要求故障确实生效、六类资源前后计数与恢复一致；清理失败或锁状态不明即标板 DIRTY 并隔离。**[LOCAL_TREE_VERIFIED]**

整列绿灯绑定 `integration_tree`，不能拆赠给任意子集。即使 `[S1..S7]` 合装通过，也只能证明该集成上下文中的整列结果，不能自动证明 `[S4]` 在另一组合或另一设备上同样通过。**[AXIOMATIC_PROOF]**

### 18.4.4 `[S4]` 单切片隔离验真与 Bisect 判定

当整列出现结构化失败指纹 $FP$，先在相同型号、相同序列号环境复核冻结基线 A 与原列车的可复现性；不可复现则标记 FLAKY/QUARANTINED，禁止通过重复运行洗绿。随后按 `requires` 闭包拆分子集、重建部署闭包并执行交互感知二分。**[LOCAL_TREE_VERIFIED]**

假设二分缩小至 `{S4,S5}`，此时不能只凭“包含 S4 的子集失败”就断言根因。必须执行：

- **`[S4] → REPRODUCED`**：单独部署 S4 复现同一失败指纹；
- **`[S5] → NOT_REPRODUCED`**：单独部署 S5 作为对照，不出现该指纹；
- 只有两项同时成立，才可裁决 `SINGLE_CAUSE(S4)`；
- 若两者单独均不复现而合装复现，则应裁决 `INTERACTION_SET({S4,S5})`，继续以 `ddmin` 缩小交互集合。

若 `[S1,S2,S3]` 未复现，只能标记 `SUSPECT_CLEARED_FOR_FP`，含义是排除当前失败指纹的嫌疑，不是 `CLEAN` 或 `CERTIFIED`。其余切片若要放行，必须重新密封新 `train_id` 并完整重跑 G4–G7。二分预算按规范公式有界，且同一根因长时间无法收敛时应升级为阻塞，而不是无限试错。**[LOCAL_TREE_VERIFIED]**

**反例 C18-4（缺少单片复现的错误归因）**：前置为 `{S4,S5}` 失败；破坏点是未分别运行 S4/S5 就声称 S4 单因；观测症状可能是两片单独均通过、合装仍失败；修复定理是补做 S4/S5 单片实验，并按结果区分 SINGLE_CAUSE 与 INTERACTION_SET。**[AXIOMATIC_PROOF]**

## 18.5 证据单调性与范围认证

### 18.5.1 证据强度、验证状态与认证状态三轴分离

`evidence_level` 表示证据来源强度，`verification_state` 表示实际验证程度，`certification_status` 表示当前生命周期与门禁结论。三者相关但不能合并为一个“完成”布尔值。**[LOCAL_TREE_VERIFIED]**

| 当前结论 | 最低证据与状态 | 必需条件及禁止外推 |
|---|---|---|
| DRAFT | source_only；UNVERIFIED | 草案，不可称已审图 |
| SPEC_APPROVED | source_only；UNVERIFIED | G1–G3 PASS，不可称已构建或设备验证 |
| DESIGN_FALSIFIED | source_only；UNVERIFIED | X3 + REJECTED + 指定拒收类型，不可冒充实测不支持 |
| BUILD_VERIFIED | build；PARTIALLY_VERIFIED | 制品非空与 Phase I PASS，不可称主机行为已测 |
| HOST_VERIFIED | host；PARTIALLY_VERIFIED | G4A PASS，不可写 G4 总体 PASS |
| DEVICE_PARTIAL | device；PARTIALLY_VERIFIED | G4A/G4B/G4 PASS，不可外推 G5–G7 |
| HIL_GREEN | independent_oracle；PARTIALLY_VERIFIED | 全部检查点与基线一致，等待最终签收 |
| CERTIFIED_WITHIN_SCOPE | independent_oracle；VERIFIED | 双签、全部门禁与范围匹配，不覆盖 non_claims |
| FALSIFIED_UNSUPPORTED | independent_oracle；VERIFIED | 负例 G5、控制器签名与 X3 拒收坐标，不是支持型认证 |

证据单调性要求：结论强度不得高于实际证据强度；`main` 或上下文漂移后旧证据进入 `EVIDENCE_STALE`，不能继续作为新基线证明。范围认证谓词还同时要求 Fresh、Match 和签名有效。**[LOCAL_TREE_VERIFIED]**

**反例 C18-5（证据越级）**：前置为只有 G4A 主机结果；破坏点是把 `HOST_VERIFIED` 写成 `DEVICE_PARTIAL`；观测症状为缺 G4B 部署与回滚证据；修复定理是降低认证状态，补齐目标环境证据后再晋级。**[AXIOMATIC_PROOF]**

## 18.6 OLP v3 外内环对抗治理与精确晋级

### 18.6.1 四角色信任域

Operator 掌握物理与发布最高权限；外环主控架构师负责 Swarm 裁决、例外处理和列车签收；独立受控控制器持有集成写入、设备 broker、门禁执行与签名能力；内环多车道与 Swarm 负责 SRS 抽取、原型、生产代码和探针。内环不得持有发布签名，也不得修改既有门禁来使自己的实现通过。**[LOCAL_TREE_VERIFIED]**

在 OLP v3 的内环契约中，执行者读取编号任务、只提交自己获授权的文件、保留他人 dirty 现场、只 commit 不 push，并以 `ACK(done|wontdo|blocked)` 回报精确命令和证据。外环在隔离环境重跑复验后才拥有代推权；单元部署另有实现方与复验方分工，实现方不能自行向 hub 宣告最终 done。**[LOCAL_TREE_VERIFIED]**

这一治理结构把“生成能力”与“认证权力”拆开。高吞吐内环并非低信任结论的豁免者，强模型外环也不能凭身份免除逐字复验。独立审查至少两条链，其中一条应从原始 REQ、源侧事实与参照观察重建断言。**[LOCAL_TREE_VERIFIED]**

### 18.6.2 只追加证据与精确 fast-forward

证据目录按 `run_id` 只追加，清单与结果摘要可重算；禁止覆盖旧记录或合并出另一个更有利的结果。晋级要求 `tested_sha == promoted_sha`、`tested_tree == promoted_tree`、`merge_base == main`，并保持 `context_digest` 一致。`main` 前进会触发基线漂移，旧证据失效。**[LOCAL_TREE_VERIFIED]**

共享分支禁止 rebase、force-push 与 squash 来改变已验证身份；发布采用精确候选 fast-forward，而不是把未测的最新生成物再次混入。Hotfix 优先 Kill-Switch 或回滚到最后已知良好制品，随后补齐事故记录、逃逸用例和受影响证明撤销清单。**[LOCAL_TREE_VERIFIED]**

**反例 C18-6（作者自证与制品漂移）**：前置为内环在提交 A 上测试通过后，又在同一分支追加提交 B；破坏点是把 A 的测试证据用于 B；观测症状为 `tested_sha != promoted_sha`；修复定理是停止晋级，在 B 的精确 tree 上重建并重跑所需门禁。**[AXIOMATIC_PROOF]**

## 18.7 工程执行清单与小结

一个可审查的 AI Agent 批量工程周期应依次满足：**[LOCAL_TREE_VERIFIED]**

1. 五源真源形成纯 WHAT SRS，REQ 机检通过，混合需求已切片；
2. 高难切片在隔离 worktree 中进行 2–4 路受控 Swarm，对照制品、设备、预算和故障协议一致；
3. 以六维第一实践记分卡择优，只声称候选集相对最小，淘汰路线归档为反例；
4. 胜出路线冻结 SDS，通过 G1–G3 后才进入实现；构建、主机、设备和独立神谕分别取证；
5. Batch Train 满足公理 4，身份、清单、集成树和证据根不可变，风险车道与规模上限一致；
6. 失败按指纹复现，Bisect 到双元素区间后必须执行 `[S4]` 单片复现与 `[S5]` 对照；未复现子集不自动转绿；
7. 证据等级、验证状态和认证状态分别记录，`non_claims` 不随通过数量增加而减少；
8. 内环交付精确命令与制品，外环独立复验，控制器签名，最终只晋级已经测试的精确 SHA/tree。

AI Agent 的工程价值不在于绕过需求、设计与验证，而在于让更多候选能够接受同一套可证伪实验。Swarm 扩大受控探索，Batch Train 扩大可逆集成，Bisect 缩小失败归因，OLP v3 分离生产与认证权力。四者共同约束后，生成速度才转化为可审计的工程吞吐，而不是未证复杂度的高速累积。**[AXIOMATIC_PROOF]**
