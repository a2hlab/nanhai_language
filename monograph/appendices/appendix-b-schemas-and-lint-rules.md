# 附录 B　REQ/Proof 双契约、静态规则全集与十二类对抗用例

> **图注锚点**：`Plate 10`（唯一叶决策树、双契约与机械校验器）。
> **事实基准**：本附录逐条核对 `nanhai_language/schemas/req-card.schema.json`、`nanhai_language/schemas/proof-card.schema.json` 与 `nanhai_language/tools/bridge_lint.py` 的当前实现，均标记为 `[LOCAL_TREE_VERIFIED]`。若叙述性规范与可执行代码不同，本附录分别记录，不用预期行为替代实际行为。
> **验证声明**：v5.0.0 在第一实践校准中扩展 `ADV-A13..A16`，形成 52 项自验口径；通过只证明构造用例按预期接受或拒绝，不证明任何真实桥接实现已经构建、上机或获得独立神谕认证。具体工具行为仍以受控实现与实际执行回执为准。

## B.1 双契约与校验流水线

REQ 卡回答“需要证明什么”，Proof 卡回答“某个候选在特定上下文中实际证明到了什么”。二者通过 `req_id`、`req_revision`、规范化需求摘要、实现摘要和上下文摘要连接。[LOCAL_TREE_VERIFIED]

```mermaid
flowchart LR
  R["REQ card: WHAT and verification plan"] --> P["Strict YAML or JSON parser"]
  J["Proof card: HOW and scoped evidence"] --> P
  P --> S["Schema subset validation"]
  S --> M["Semantic and cross-reference rules"]
  M --> D["Recompute realization and context digests"]
  D --> V["Verdict: PASS or diagnostics"]
  R -.->|"optional --req binding"| M
```

### B.1.1 实际校验顺序与短路边界

1. REQ 先经严格 YAML/JSON 解析，再做 Schema 校验；只有 Schema 错误为空时才执行 REQ 语义规则。
2. Proof 先经严格 JSON 解析，再做 Schema 校验；只有 Schema 错误为空时才执行 Proof 语义和可选 REQ 交叉校验。
3. 对历史弃用模式别名，入口额外插入专用诊断，即使 Schema 已拒绝该值也能给出明确迁移原因。
4. Schema 失败会阻止后续语义检查，因此一次运行可能只暴露最早层级的错误；修复后必须重跑，不能把“未显示后续错误”解释为后续规则通过。
5. 未提供 `--req` 时，Proof 内嵌的坐标、模式、惯用法和 G7 故障类型仍参与关键安全检查，不能靠省略 REQ 绕过。[LOCAL_TREE_VERIFIED]

### B.1.2 解析器与 Schema 子集的真实范围

| 机制 | 当前实现 | 明确边界 |
|---|---|---|
| 严格 YAML | 支持 JSON 兼容映射、序列、标量、注释与块缩进 | 拒绝锚点、别名、自定义标签、重复键、Tab 缩进、非有限浮点；流式写法必须是合法 JSON |
| 严格 JSON | 使用重复键拒绝钩子和非有限常量拒绝钩子 | 不是任意 JSON 扩展格式 |
| `$ref` | 仅解析本地 `#/...` 引用 | 不支持外部 Schema 引用 |
| 类型与值 | `type`、`const`、`enum`、字符串长度与正则、数值上下限 | 不实现完整 Draft 2020-12 的全部关键字 |
| 容器 | `required`、`additionalProperties:false`、数组最小长度、唯一项、逐项校验 | `uniqueItems` 依据规范化 JSON 文本判重 |
| 时间 | RFC 3339 形式及日历可解析性 | 不能证明时间戳对应真实签署事件 |
| 规范化摘要 | 键排序、紧凑分隔符、UTF-8、禁止 NaN，随后计算 SHA-256 | 属于 JCS 风格实现子集，不应外推为任意 JSON 数值与 Unicode 场景的完整 RFC 8785 实现 |

## B.2 REQ Schema：需求与验证计划的完整结构

### B.2.1 顶层身份与必需字段

`req-card.schema.json` 声明 `type:object`、`additionalProperties:false`，并要求以下 25 个顶层字段：[LOCAL_TREE_VERIFIED]

| 字段组 | 必需字段 | 核心约束 |
|---|---|---|
| 合约身份 | `schema,req_id,diff_id,revision,title,status` | `schema=bridge-req/v3`；`revision>=1`；`req_id` 与 `diff_id` 使用各自正则命名空间 |
| 责任与批准 | `owner,approvers` | 至少两名不同批准人；语义层禁止 owner 自我批准 |
| 来源与优先级 | `source,priority,track,hardware_sensitive` | 来源含 `origin/problem/evidence_refs`；`track=TRACK_B|TRACK_C`；硬件敏感性为布尔值 |
| API 与场景 | `apis,scenarios` | 均至少一项；场景引用必须指向卡内 API |
| 非目标与依赖 | `non_goals,dependencies` | 非目标至少一项；依赖含节点、边和共享资源 |
| 真源锁 | `source_locks` | 必须含 `aosp,oh,adapter,harness,gate_policy` |
| 行为断言 | `contract_assertions` | 至少一项；断言 ID 全集须与验证计划一致 |
| 非功能需求 | `nfr` | 性能、资源、功耗热、可靠性、恢复、兼容性、可观测性七组 |
| 安全与隐私 | `security_privacy` | 资产、信任边界、攻击者、数据类别、权限、威胁、日志策略 |
| 实现所有权 | `ownership` | 允许路径、宿主补丁预算、保护路径触及、Kill-Switch |
| 验证计划 | `verification` | 设备矩阵、断言 ID、G6 配置与套件、G7 用例 |
| 生命周期 | `lifecycle` | 活跃消费者、弃用通知、迁移指南 |
| 变更控制 | `change_control` | 创建/更新/批准时间、批准人、基线修订、替代关系和变更摘要 |
| 证据策略 | `evidence_policy` | 证据与参考缓存最大年龄、主干漂移失效 |

`slice_group` 是唯一可选顶层结构；出现时必须有 `parent_gap_id,slice_role,companion_req_ids`。`slice_role` 只能是 `ALLOW_SLICE/REFUSAL_SLICE/APPROX_SLICE/RESIDUAL_SLICE`，伴随 REQ 至少一项。它用于把允许面、拒收面、近似面与残差面拆成独立需求，而不是把冲突坐标塞入同一证明。[LOCAL_TREE_VERIFIED]

### B.2.2 来源、真源锁与 API 锚点

| 对象 | 必需结构 | 精确约束 |
|---|---|---|
| `source` | `origin,problem,evidence_refs` | `origin` 属于 `APP_COMPAT/CTS/AOSP_DIFF/OH_DIFF/SECURITY/INCIDENT/TECH_DEBT`；问题 16–1000 字符；证据引用至少一项 |
| `source_locks.aosp/oh` | `version,manifest_sha256` | 版本非空，manifest 为 64 位小写十六进制 |
| `source_locks.adapter/harness/gate_policy` | `repo,commit_sha` | 仓库非空，提交为 40 位十六进制 |
| `api` | `api_id,fqn,method_signature,facade_surface,caller_privilege,aosp_anchor,oh_anchor` | 调用面为 `public_sdk/system_api/test_api/none`；特权为 `NORMAL_APP/PRIVILEGED_APP/SYSTEM_ONLY/CROSS_UID` |
| `sourceAnchor` | `repo,path,line_start,line_end,symbol,blob_sha256` | 路径不得为绝对路径且不得含 `..`；行号从 1 开始；语义层要求起行不大于止行 |
| `scenario` | `scenario_id,title,api_refs,expected_behavior` | `api_refs` 至少一项且必须在卡内 API ID 集合中 |

### B.2.3 非功能、隐私、所有权与验证矩阵

| 对象 | 必须闭合的内容 | 关键硬约束 |
|---|---|---|
| `nfr.performance/resource/power_thermal` | 每项至少一个 metric | `metric_id/unit/direction/threshold/min_samples/aggregator` 完整；`min_samples>=3`；方向为 `LTE/GTE/EQ` |
| `nfr.reliability` | 崩溃率、ANR、flake、浸泡时长 | 崩溃与 ANR 上限常数 0；flake 在 0–0.01；浸泡至少 60 分钟 |
| `nfr.recovery` | 恢复时间与资源残留 | 恢复时间至少 1 ms；最大残留资源常数 0 |
| `nfr.compatibility` | API 级别、宿主构建、形态、ABI | 形态限 `PHONE/PC/TABLET/MULTI_DISPLAY`；ABI 限三种登记值 |
| `nfr.observability` | 必需信号与日志许可 | `bridge_log_only_allowed=false`，禁止只有桥层自证日志 |
| `security_privacy.permissions[]` | 双侧权限、权威执行者、撤权断言 | 撤权断言必须存在；不能自报无权威来源的授权 |
| `security_privacy.threats[]` | 威胁、严重度、类别、缓解、断言和故障引用 | 类别覆盖状态失步、语义鸿沟、TOCTOU、拒收副作用、提权、泄露、资源耗尽 |
| `security_privacy.log_policy` | 原始 PII、脱敏和保留期 | 原始 PII 禁止；保留 1–90 天 |
| `ownership.host_patch_budget` | `tier,ohos_patch_files` | `ZERO_PATCH` 时补丁文件必须为空；`TRACK_B` 同时要求不触保护路径 |
| `verification.g6_configs` | 至少四项且唯一 | 必须表达 `A_BASELINE/B_DISABLED/C_ENABLED/A_REVISIT` 的组合，而非只跑激活态 |
| `verification.g6_suites` | 至少三项且唯一 | 必须包含 `native/apps/performance` |
| `verification.g7_cases[]` | `case_id,fault_type,observation_proof,assertion_ids` | 断言引用完整；故障类型含死亡、重启、撤权、UID、动态安全页、TTL、并发压力 |

### B.2.4 REQ 语义规则全集

| 编号 | 规则 | 拒绝条件 |
|---|---|---|
| REQ-S1 | 批准独立性 | owner 出现在 `approvers` 或 `change_control.approved_by` |
| REQ-S2 | 时间顺序 | `approved_at` 早于 `updated_at` |
| REQ-S3 | 修订谱系 | `revision>1` 时基线不是前一修订，或未列 superseded 项 |
| REQ-S4 | API 与锚点 | API ID 重复，或锚点起行大于止行 |
| REQ-S5 | 场景引用 | 场景引用未知 API ID |
| REQ-S6 | 依赖图 | 节点 ID 重复，或边的端点未登记；边关系限 `REQUIRES/CALLS/SHARES_STATE/CONFLICTS_WITH/AUTHORIZES` |
| REQ-S7 | 断言与 G7 引用 | 断言 ID 重复、G7 ID 重复、未知断言引用，或验证计划断言集合不等于声明集合 |
| REQ-S8 | 权限与威胁 | 撤权断言、威胁断言或威胁故障引用悬空；威胁 ID 重复 |
| REQ-S9 | 车道与补丁策略 | `ZERO_PATCH` 携带补丁文件；`TRACK_B` 非零补丁或触及保护路径 |
| REQ-S10 | 生命周期 | `DEPRECATED` 缺通知或迁移指南；`RETIRED` 仍有活跃消费者 |

## B.3 Proof Schema：有界实现与证据的完整结构

### B.3.1 顶层、范围与摘要

Proof 顶层同样禁止附加字段，必需：`schema,spec_version,req_id,req_revision,req_sha256,attempt_id,realization_digest,context_digest,scope,non_claims,bridge_language,gates,evidence_level,verification_state,certification_status,signatures`。[LOCAL_TREE_VERIFIED]

| 字段 | 合法形式与职责 |
|---|---|
| `schema` | 常数 `bridge-proof-card/v3.0` |
| `spec_version` | 常数 `3.0.0` |
| `req_id,req_revision,req_sha256` | 与 REQ 身份、修订和规范化摘要对应 |
| `attempt_id` | 一次验证尝试的 64 位十六进制标识 |
| `realization_digest` | `SHA256(JCS风格(bridge_language))` 的现场重算比对 |
| `context_digest` | 对 `{req_id,req_revision,req_sha256,realization_digest,scope}` 的规范化摘要 |
| `non_claims` | 至少一条非空排除声明，记录未测版本、形态、硬件、攻击面或其他不可外推域 |
| `evidence_level` | `source_only/build/host/device/independent_oracle` |
| `verification_state` | `UNVERIFIED/PARTIALLY_VERIFIED/VERIFIED` |

`scope` 必须含：`candidate_sha,candidate_tree,main_sha,merge_base_sha,artifact_sha256,hardware_sensitive,device_profiles,form_factors,abis`。前四项是 Git 身份；`artifact_sha256` 在构建之前可为 null，在需要制品证据的状态中必须非空；设备档案至少一项；形态与 ABI 使用封闭枚举。[LOCAL_TREE_VERIFIED]

### B.3.2 `bridge_language` 的十个必需组成

| 组成 | 合法值与约束 |
|---|---|
| `coords_4d` | 必需 `X/Y/Z/T/template`；`NON_TEMPLATE_LEGAL` 时还需至少 12 字符的 `non_template_justification` |
| `disposition` | `SUPPORTED/PARTIAL_RESIDUAL/REJECTED` |
| `refusal_kind` | `NONE/SECURITY_SOVEREIGNTY/CAPABILITY_ABSENT/PLATFORM_DIFF_ACCEPTED` |
| `mismatch_set` | 至少一项，限 `TECHNICAL/SIGNATURE/BEHAVIORAL/SEMANTIC/QOS` |
| `nine_operations` | 至少一项，限九式中文名 |
| `arch_patterns` | 唯一项数组；限 13 个主模式与 5 个登记特化，共 18 个合法 ID |
| `eng_idioms` | 至少一项，限 `HB-01..HB-12` |
| `deployment_vehicles` | 至少一项，限 `V-APP-BRIDGE/V-OH-KIT/V-GPU-MALI/V-GPU-ADRENO/V-ZYGOTE-BOOT/V-BRIDGE-DAEMON` |
| `host_patch_tier` | `ZERO_PATCH/NARROW_GATE_EDIT` |
| `kill_switch` | 至少 4 字符的显式熔断标识 |

合法模式集合是：`P-01,P-02,P-03,P-03.S1,P-03.S2,P-04,P-04.S1,P-05,P-06,P-07,P-07.S1,P-08,P-09,P-10,P-10.S1,P-11,P-12,P-13`。Schema 首先执行该封闭枚举；因此未登记变体会在语义目录检查之前被拦截。[LOCAL_TREE_VERIFIED]

### B.3.3 九组门禁结果

| 门禁字段 | 结构与附加义务 |
|---|---|
| `G1_T_Becker` | 通用 `gateResult`：verdict、exit_code、reason_code、summary、evidence_refs |
| `G2_M_KellDraw` | 同上，约束最小侵入与原生非干扰 |
| `G3_F_Garf` | 同上，约束安全与负空间 |
| `G4A_BuildHost` | 同上，主机构建与测试证据 |
| `G4B_DeployRollback` | 同上，部署与回滚证据 |
| `G4_Aggregate` | 同上，但其 verdict 必须由 G4A/G4B 双向派生 |
| `G5_DualOracle` | 另需 `android_reference,oh_targets_tested,required_assertion_ids,executed_assertion_ids`；PASS 时执行集合必须等于要求集合且目标非空 |
| `G6_ZeroRegress3x3` | 另需 `same_serial_enforced,matrix_3x3,baseline_revisit_A_prime`；PASS 时同机标志、基线回访和九格结果均有强制条件 |
| `G7_FaultInject` | 另需 `fault_cases[]`；每项含 `case_id,fault_type,bound_apis,fault_observed,verdict`，可含 `resource_residual_zero` |

`verdict` 只能为 `PASS/FAIL/UNKNOWN/BLOCKED`；`PASS` 必须 `exit_code=0`，非 `PASS` 必须非零。该检查验证卡片内部一致性，不替代对真实证据文件的独立审计。[LOCAL_TREE_VERIFIED]

### B.3.4 签名角色

`signatures[]` 每项需要 `role,signer_id,signed_at,signature_ref`。角色限 `DESIGN_REVIEWER/SECURITY_REVIEWER/TRUSTED_CONTROLLER/OUTER_LOOP_SIGNER`。`CERTIFIED_WITHIN_SCOPE` 需要后两类角色同时存在；`FALSIFIED_UNSUPPORTED` 需要 `TRUSTED_CONTROLLER`。当前 lint 只检查角色存在，不验证签名算法、密钥所有权或签名内容的密码学有效性。[LOCAL_TREE_VERIFIED]

## B.3A v5.0.0 新增对抗门禁与编译器流水线

| 规则 | 必须拒绝的反例 | 不能替代的证明 |
|---|---|---|
| `ADV-A13` | `hardware_sensitive=true` 却未在 `non_claims` 或对应非声明字段明确逐 SoC、逐芯片不可继承 | 声明本身不等于已执行逐芯测试 |
| `ADV-A14` | 声明 `HB-06` 却使用无版本 ABI 或任意硬编码路径装载；缺少 `HB-06.S1` 路径守卫 | ABI/路径合法不等于库签名或行为可信 |
| `ADV-A15` | `TEMPLATE_F` / `X3` 宪法拒收卡仍声明宿主状态写入载具、非零宿主补丁或可变宿主共享资源；零写路径是必要条件 | 拒收卡通过不等于设备负例已执行 |
| `ADV-A16` | `evidence_level=source_only` 却把 `G4A/G4B/G5/G6/G7` 任一填写为 `PASS` | 源码阅读、主机结果和真机结果不得互相冒名 |

`bridge_codegen` 的输入必须是已经通过 REQ/Proof 校验的双契约。它依据 `(X,Y,Z,T)` 与模板生成 C++17 `-fno-exceptions` 架构骨架、HB-06 版本化边界、`HB-06.S1` 路径守卫和断言/故障用例测试骨架；`TEMPLATE_F` 只生成零宿主写路径的拒收面。生成代码是候选实现输入，不是证据本身；自验必须在临时目录真实编译并运行，且不能把测试临时目录例外带入生产。**[LOCAL_TREE_VERIFIED]**

`bridge_g4a_check` 执行脱敏静态构建闭包检查：排除 macOS 专用头、C++ 异常、包名特判、危险进程/环境调用，核查头文件保护与生产清单双向覆盖。它是 G4A 前置静态门禁，不等于目标 Linux/Bionic arm64 双干净构建、SBOM、签名产物或真机部署；缺少工具链与制品摘要时结果必须保持未决。**[LOCAL_TREE_VERIFIED]**

反例一：代码生成器为 `TEMPLATE_F` 同时生成宿主策略写接口，即使主机测试可运行，也违反主权拒收不变量。反例二：静态闭包扫描通过便填写 G4A PASS，跳过目标编译器和产物证据，属于证据越级。**[AXIOMATIC_PROOF]**

```mermaid
flowchart LR
  R["Validated REQ and Proof"] --> C["bridge_codegen candidate C++17"]
  C --> H["Host compile and sanitizer tests"]
  H --> G["bridge_g4a_check static closure"]
  G --> B["Target build and artifact evidence required"]
  B --> D["Independent deployment and HIL"]
```

## B.4 Proof 语义与证据状态机

### B.4.1 摘要、聚合与实验矩阵规则

| 规则 | 当前判定 |
|---|---|
| 实现摘要防篡改 | 重算 `bridge_language` 并比对 `realization_digest`；删除载具或改字段会失配 |
| 上下文摘要防篡改 | 将 REQ 元数据、实现摘要和 scope 绑定后重算；失配诊断为 `CONTEXT_DIGEST_MISMATCH` |
| G4 双向派生 | 两者均 PASS 才 PASS；任一 FAIL 则 FAIL；否则任一 BLOCKED 则 BLOCKED；其余 UNKNOWN |
| G5 完整性 | PASS 要求执行断言集合与要求集合相同，并至少一个宿主目标 |
| G6 完整性 | PASS 要求 `same_serial_enforced=true`、基线回访 PASS，以及 A/B/C × native/apps/performance 九格均 PASS |
| G7 生效性 | PASS 要求每个故障用例 `fault_observed=true` 且自身 verdict 为 PASS |
| G7 与 REQ 对齐 | 提供 `--req` 时，REQ 的故障 ID 必须存在、fault_type 一致、bound_apis 必须属于 REQ API 集合 |

**资源边界注意**：`resource_residual_zero` 在 Proof Schema 中不是故障项的必需字段，当前 G7 PASS 语义也没有把该字段为真列为统一必要条件。因此，lint PASS 不能单独证明六类资源在真实机器上全部归零；资源结论仍需独立外部转储与场景证据。[LOCAL_TREE_VERIFIED]

### B.4.2 证据等级与认证状态

| `certification_status` | 最低证据和验证状态 | 额外必要条件 |
|---|---|---|
| `DRAFT` | `source_only,UNVERIFIED` | 草案，不表示已审图 |
| `SPEC_APPROVED` | `source_only,UNVERIFIED` | G1/G2/G3 全 PASS；安全或能力拒收分支不得误用此状态 |
| `DESIGN_FALSIFIED` | `source_only,UNVERIFIED` | G1/G2/G3 全 PASS，且 `X3+REJECTED` 配合安全或能力拒收 |
| `BUILD_VERIFIED` | `build,PARTIALLY_VERIFIED` | Phase I PASS，制品摘要非空 |
| `HOST_VERIFIED` | `host,PARTIALLY_VERIFIED` | Phase I 与 G4A PASS，制品摘要非空 |
| `DEVICE_PARTIAL` | `device,PARTIALLY_VERIFIED` | Phase I、G4A、G4B、G4_Aggregate 全 PASS，制品摘要非空 |
| `HIL_GREEN` | `independent_oracle,PARTIALLY_VERIFIED` | 全部九组门禁 PASS，制品摘要非空，merge base 等于 main |
| `CERTIFIED_WITHIN_SCOPE` | `independent_oracle,VERIFIED` | HIL 条件、双签、merge base 等于 main；不得用于安全/能力拒收分支 |
| `FALSIFIED_UNSUPPORTED` | `independent_oracle,VERIFIED` | `X3` 安全/能力拒收，Phase I、G4A、G4B、G4_Aggregate、G5 PASS，制品摘要非空和受信控制者签名 |
| `EVIDENCE_STALE` | 原验证状态不得为 VERIFIED | 基线或上下文已失效，必须重验 |
| `BLOCKED/REVOKED` | 不得为 VERIFIED | 阻塞或撤销状态，禁止晋级 |

基础单调性还包括：`source_only` 只能配 `UNVERIFIED`；`build/host/device` 只能配 `PARTIALLY_VERIFIED`；`host` 要求 G4A PASS；`device` 要求 G4A/G4B/G4_Aggregate PASS；`independent_oracle` 要求 G5 PASS 和制品摘要非空。[LOCAL_TREE_VERIFIED]

`EVIDENCE_STALE/BLOCKED/REVOKED` 在规范文本中限为 `UNVERIFIED` 或 `PARTIALLY_VERIFIED`，但当前 `validate_proof_semantics` 没有为这三种状态另设专门分支。故不能由 lint 推断所有非法状态组合均已被识别；过期、阻塞和撤销仍需外部控制面强制处理。[LOCAL_TREE_VERIFIED]

## B.5 坐标、模板与跨层规则全集

下表按代码中的实际编号和函数分区列出。`spec` 的“Rule 1–8”是叙述性归组；实现另标 Rule 1b、4b，并把可选 REQ 交叉校验放在第 8 组。[LOCAL_TREE_VERIFIED]

| 规则 | 强制谓词 | 典型诊断 |
|---|---|---|
| Rule 1 | `Z3` 只能是 `X3` 且 `refusal_kind=SECURITY_SOVEREIGNTY` | `COORDS_SECURITY` |
| Rule 1b | `X2` 不得配 `T0` | `COORDS_CONTRADICTION` |
| Rule 2 | 模板必须匹配 A–G 的坐标集合；非模板必须给理由；G 仅接受能力缺席或平台差异接受 | `TEMPLATE_MISMATCH`、`NON_TEMPLATE_JUSTIFICATION`、`TEMPLATE_G_REFUSAL` |
| Rule 3 | `Y4` 不得配 `ZERO_PATCH`；提供 REQ 时还禁止 `TRACK_B` | `COORDS_POLICY`、`POLICY_DENIED` |
| Rule 4 | `T1` 必含死亡/重启；`T2` 必含死亡/重启及安全页/撤权/TTL | `COORDS_G7_REQUIRED` |
| Rule 4b | 指定高敏模式必须为 `T2` 且含 `SECURITY_PAGE_SWITCH` | `PATTERN_T2_REQUIRED`、`PATTERN_SECURITY_PAGE_G7_REQUIRED` |
| Rule 5 | `Z2/Y2`、指定鉴权模式或 `HB-07` 必须含 `UNEXPECTED_UID` | `RULE5_CALLING_UID_AUTH` |
| Rule 6 | 历史弃用别名和未登记模式目录成员禁止 | `DEPRECATED_PATTERN_ALIAS`、`UNKNOWN_PATTERN`；但 Schema 可先行拒绝 |
| Rule 7 | `P↔HB` 双向服务覆盖；只有模式时不能只有 `HB-12`；无模式纯表仅允许指定惯用法 | `SERVES_CLOSURE`、`SERVES_UNCOVERED_PATTERN` |
| Rule 8 | 可选 REQ 交叉校验：硬件敏感性、REQ 身份/修订/摘要、G5 断言、G7 ID/类型/API 对齐 | `CROSS_REF`、`DIGEST_MISMATCH` |

`X/disposition/refusal_kind` 另有独立状态机：`X1/X2` 只能配 `SUPPORTED/PARTIAL_RESIDUAL+NONE`；`X3` 必须配 `REJECTED` 和非 `NONE` 拒收类型。安全与能力拒收分支不得直接写成 `SPEC_APPROVED` 或 `CERTIFIED_WITHIN_SCOPE`，其设计和实证终态分别是 `DESIGN_FALSIFIED` 与 `FALSIFIED_UNSUPPORTED`。[LOCAL_TREE_VERIFIED]

## B.6 69 项差异账本的附加校验

`differences` 子命令并不复用 Proof 的全部证据状态机，而是对 `bridge-differences-ledger/v3.0` 做专门检查：[LOCAL_TREE_VERIFIED]

1. 顶层 `items` 必须恰好 69 项，其中 `wms_subset=true` 恰好 15 项；
2. `diff_id` 不得重复，包管理差异不得与架构模式命名冲突；
3. `primary_pattern` 必须属于规范模式集合；坐标不得含主权或状态矛盾，模板必须合法；
4. 每项必须有非空 `macro_views`、`source_api_set`、`req_refs`、`realization_status`；
5. `req_refs` 指向的文件必须在逻辑仓库内存在；
6. 摘要不得保留机械拼接的原始发现字段，不得含已淘汰层级记号或混用层序术语。

**反例 B-1（Schema 通过但语义失败）**：一张 Proof 的字段类型、枚举和摘要都合法，G4A/G4B 也都是 PASS，却把 G4_Aggregate 写成 UNKNOWN。它能通过结构校验，却违反双向派生律，最终以 `G4_AGGREGATE_VIOLATION` 拒绝。说明“Schema 合格”与“证据逻辑闭合”是独立门。[AXIOMATIC_PROOF]

**反例 B-2（省略 REQ 不能绕过鉴权）**：Proof 自带 `Z2` 坐标，但调用方未提供 `--req`，且 G7 只有进程死亡，没有 `UNEXPECTED_UID`。实现直接从 Proof 内嵌故障集合判定缺少鉴权用例并触发 Rule 5。说明关键安全条件不是 REQ 的可选附属信息。[AXIOMATIC_PROOF]

## B.7 十二类对抗性反例 `A01..A12` 机械拦截表

内置自验的每个 ADV 项都期望拒绝；下表记录攻击构造、实际拦截层和证明边界。[LOCAL_TREE_VERIFIED]

| 用例 | 对抗性构造 | 实际拦截机制与代表诊断 |
|---|---|---|
| **A01** | 省略 `--req`，在 `Y2/Z2/T2` 与私有协调模式下仅保留死亡用例 | Proof 内嵌故障规则仍生效；`COORDS_G7_REQUIRED`，并应继续检查 `RULE5_CALLING_UID_AUTH` |
| **A02** | 在 `E1/UNVERIFIED`、运行门禁未完成时声称 `FALSIFIED_UNSUPPORTED` | 证据状态机和前置门检查；`STATUS_VIOLATION` |
| **A03** | `X3` 却使用 `SUPPORTED`，同时混用平台差异接受和实证不支持终态 | `DISPOSITION_MISMATCH`，后续还会检查拒收终态坐标 |
| **A04** | `BUILD_VERIFIED` 使用 `source_only/UNVERIFIED` 且制品摘要为空 | `EVIDENCE_MONOTONICITY`，证据、状态和制品三重不一致 |
| **A05** | `DEVICE_PARTIAL` 仅补 G4B，缺 G4A | `EVIDENCE_MONOTONICITY`，设备证据不能以部署替代主机构建 |
| **A06** | G4A/G4B 均 PASS，但 G4_Aggregate 写 UNKNOWN | `G4_AGGREGATE_VIOLATION` |
| **A07** | 高敏合成模式降为 `T1` 以逃避安全页测试 | `PATTERN_T2_REQUIRED`；若只换 T2 而未配安全页用例，仍受 Rule 4b 拒绝 |
| **A08** | 同时声明多个模式，但惯用法只覆盖其中一个 | `SERVES_UNCOVERED_PATTERN`；另可伴随惯用法不相容的 `SERVES_CLOSURE` |
| **A09** | 删除部署载具但保留旧 `realization_digest/context_digest` | `REALIZATION_DIGEST_MISMATCH`；重新计算实现摘要后上下文也会变化 |
| **A10** | 使用 `P-06` 的历史 `S1` 子别名逃避独立 `P-13` | Schema 封闭枚举与入口专用诊断共同拒绝；`DEPRECATED_PATTERN_ALIAS` |
| **A11** | 声明未登记的 `P-01.S1`，且只给 `HB-12` | 首先由 `arch_patterns` 的 Schema 枚举拒绝，不能声称必然进入 `UNKNOWN_PATTERN` 语义分支 |
| **A12** | `HIL_GREEN` 使用 `source_only/UNVERIFIED` 且制品摘要为空 | `EVIDENCE_MONOTONICITY`，另有全门禁状态不一致 |

### B.7.1 核心负例与对抗负例的数量关系

代码头部注释仍写“10 deliberate negative FAIL cases”，当前实现实际包含 `NEG-01..NEG-22`、`ADV-A01..ADV-A12` 与 v5.0.0 新增 `ADV-A13..ADV-A16`；再与 14 个正向检查合计为 **52 项**。附录用可执行用例数而非旧注释计数。[LOCAL_TREE_VERIFIED]

### B.7.2 反例 B-3：封闭枚举先于语义目录检查

未登记的 `P-01.S1` 看似应由 `UNKNOWN_PATTERN` 拒绝，但 `lint_proof_data` 先执行 Schema；该值不在枚举中，所以语义函数不会运行。审稿必须记录真实拦截层，不能把每一个非法模式都写成同一种诊断。[LOCAL_TREE_VERIFIED]

### B.7.3 反例 B-4：门禁全绿字段仍可能对应虚假实验

卡片可把 `same_serial_enforced` 写成 true、把 `fault_observed` 写成 true、把签名角色填齐，同时没有真实同机记录或有效签名。lint 能验证这些字段的内部一致性，不能证明其物理真实性。独立复验必须检查原始回执、设备身份、实验日志、外部资源转储和签名信任链。[AXIOMATIC_PROOF]

## B.8 CLI 退出语义与规范差异

当前 `main()` 的实际退出行为为：[LOCAL_TREE_VERIFIED]

| 退出码 | 当前含义 |
|---:|---|
| 0 | REQ、Proof 或 differences 校验通过；自验全部通过 |
| 30 | 缺少有效子命令或用法错误，打印帮助 |
| 31 | 解析、Schema 或语义校验失败 |

规范叙述中出现的 `32 EVIDENCE_MISMATCH`、`41 BASE_DRIFT` 等编号属于较大的门禁/控制面错误分类，不是当前 `bridge_lint.py` `main()` 对所有相应错误实际返回的退出码。当前实现会把 `CONTEXT_DIGEST_MISMATCH` 等语义错误打印为 `ERROR [31 SCHEMA_VIOLATION]` 并返回 31。审稿和自动化脚本不得仅依赖规范叙述中的 32/41 判断当前 CLI 结果，必须同时读取诊断文本和真实退出码。

## B.9 lint 不能替代的独立证明

1. **不验证真实签名**：只检查角色和字符串结构，不验证密钥、签名或信任链。
2. **不验证真实同机与真实故障**：布尔字段不能替代同机证据、`fault_observed` 的外部观察和残留资源转储。
3. **不扫描全部生产源码**：包名特判、实际空桩、生产路径替换、真实锁序和补丁行数需其他扫描器与代码审计。
4. **不证明完整 JSON Schema 或完整 RFC 8785**：实现是有意限制的离线子集。
5. **不证明 Mermaid、章节或历史叙述**：这些属于 `monograph_lint.py` 与独立编辑审稿的范围。
6. **不把正向自验当独立神谕**：内置 52 项只覆盖已构造攻击形状，不能排除未知绕过。

因此，完整验收链应是“Schema/语义静态校验 → 真实构建与生产路径测试 → 同机双神谕和故障注入 → 独立外环复验”，不得由单一命令跳级。[LOCAL_TREE_VERIFIED]
