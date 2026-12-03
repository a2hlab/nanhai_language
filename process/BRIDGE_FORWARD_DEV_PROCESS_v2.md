# 跨操作系统桥接正向开发完整工程流程规范（v2.0 正式发布版）

> **文档版本**：`2.0.0` ｜ **规范性质**：强制性工程流程标准（Normative）  
> **红队整改吸收状态**：已全面吸收独立红队评审报告 `kimi-forward-process-critique.md`（P0-01..P0-14、P1-01..P1-14）与 `kimi-headless-batch-critique.md`（P0-01..P0-10）全部核心整改条文。  
> **待合入声明**：`codex-forward-process-critique.md` 于本版归档时尚未落盘；待其落盘并完成复核后，按 `2.0.x` 或 `2.1.0` 增量合入其 P0/P1 条文，绝不静默跳过。  
> **公开仓脱敏声明**：本文档使用 `<BUILD_HOST>`、`<DEVICE_SERIAL>`、`<OHOS_SRC>`、`<AOSP_SRC>` 等逻辑占位符，不含任何内网地址、个人路径或真实设备序列号。

---

## 0. 顶层治理原则、信任边界与单一真相源

### 0.1 五条不可逾越的工程铁律

1. **基线先行与设备角色唯一铁律（Baseline-First & Single Device Matrix）**：
   - 未在锁定硬件矩阵完成现行基线复现与签名验收单之前，严禁开启 Phase 4 真机验证；
   - 建立唯一规范文件 `policy/device-matrix.yaml`，彻底消除参考机身份冲突：
     - **Android 原生参照神谕（`ANDROID_REFERENCE`）**：锁定 `Pixel 9`（绑定固定 `build_fingerprint`、Android API level、安全补丁日期与厂商配置，序列号记为 `<PIXEL9_SERIAL>`）。若需覆盖其他 Android 版本，必须登记独立 `oracle_profile`，严禁与 OH 目标机混用；
     - **OpenHarmony 目标移植变体（`OH_TARGET`）**：`DAYU600-OH`（Mali 图形栈，序列号 `<D600_SERIAL_1/2>`）与 `OnePlus6-OH`（SDM845/Adreno 图形栈，序列号 `<OP6_SERIAL_1..N>`）为**两个独立的移植目标变体**，分别构建归档、分别签发证据，严禁“一机型通过、另一机型免测”或跨机型拼装三组对照。
2. **范围认证口径铁律（Scoped Certification — 修正 P0-02）**：
   - 7-Gate 是固定上下文 $C$ 下的工程范围认证判据，而非对任意未来版本、未测形态或未知应用的普遍数学充分性证明。机内唯一认证状态为 `CERTIFIED_WITHIN_SCOPE`，对外简称 `Proven(C)` 时必须自动附带 `scope` 与 `non_claims`：
     $$\text{CertifiedWithinScope}(a, s, E, C) \iff \bigwedge_{g \in \{G_1, G_2, G_3, G_{4A}, G_{4B}, G_5, G_6, G_7\}} \text{Pass}(g, E, C) \;\land\; \text{Fresh}(E, C) \;\land\; \text{Match}(E, C) \;\land\; \text{SigValid}(E)$$
   - 门禁裁决集合严格收敛为 **`{PASS, FAIL, UNKNOWN, BLOCKED}`**；废除 `PASS_WITH_OBLIGATION`、`SKIPPED` 及未经规则证明适用性的 `NA`。
3. **不信任内环的信任域分权铁律（Zero-Trust External Control Plane — 修正 P0-04 / P0-12）**：
   - 即使操作者授权内环采用免沙箱全权限运行以提升编码效率，**门禁执行、结果签名、设备写通道与主干晋级必须处于独立信任域**（不同 OS 用户、只读挂载工具包或独立受控主机）；
   - 内环仅提交源码与声明片段，**不得持有门禁结果签名密钥、不得修改既有门禁/测试/预期/wrapper、不得直接推送受保护主干**；
   - 执行调度中枢（`BridgeOps`）与门禁策略维护分权：受保护工具链、Schema 与门禁策略的变更须由不同于执行者的两名批准者签核并锁定哈希，运行前验签失败即退出 `33 GATE_UNTRUSTED`。
4. **分支隔离与精确候选晋级铁律（Exact-Candidate Fast-Forward — 修正 P0-10 / P0-11）**：
   - 全部正向开发在 `feat/bridge-forward` 及其短生命周期 `slice/<REQ-ID>` worktree 中推进，严禁自动合入或推送 `origin/main`；
   - 实行**“测试什么就逐字晋级什么”**：`tested_candidate_sha == promoted_candidate_sha` 且 `tested_candidate_tree == promoted_candidate_tree`，目标分支未移动时由受控控制器执行 fast-forward；任何目标移动、重新解冲突或 `origin/main` 领先均立即触发 `41 BASE_DRIFT` 或 `42 CONTEXT_DRIFT`。
5. **只读基线资产与语义版本演进铁律（Immutable Frozen Specs — 修正 P1-13）**：
   - 严禁原地修改已冻结规范（`GLOSSARY.md`、`THREE_ASPECTS.md`、`NINE_OPERATIONS.md`、`VOCABULARY.md`）与历史证明记录；知识反哺一律通过 `RFC-<ID>` 产出新语义版本并触发受影响 REQ 评估。

### 0.2 四角色 RACI 与信任域分权矩阵

| 角色 | 信任域与权限边界 | 核心职责（R/A） | 硬性禁止事项 |
|---|---|---|---|
| **Operator（项目负责人）** | 物理与发布最高权限 | 需求优先级与风险接受审批、物理刷机授权、受保护策略双签、`feat/bridge-forward → origin/main` 最终发布审批 | 不介入日常单测与重复构建 |
| **外环（主控架构师）** | 战略裁决与列车签收 | 审定边界与例外队列、对 R2/R3 列车签署不可变 `train_id + integration_tree + evidence_root_sha`、裁决安全/二分超预算升级 | 不手写海量样板代码、不按单 API 逐条微审批导致队列拥堵 |
| **独立受控控制器（Trusted Controller）** | 独立 OS 用户/只读工具包/持签名密钥 | 唯一集成写入、运行密封构建与 G1–G7 外部门禁、管理 `lockctl` 与设备 broker、签发只追加结果信封与原子晋级记录 | 不得在无双签批准下修改门禁策略与既有测试 |
| **内环多车道（Kimi / Codex 等）** | 不可信生产输入域（仅写 worktree） | 填写 `REQ-<ID>.yaml` 与 Phase I 设计输入、编写生产适配代码、`HB-12` 探针、主机单测与 G7 故障用例、按门定点击穿故障 | 严禁触碰 `origin/main`、严禁持有签名密钥、严禁修改既有门禁/断言/wrapper |

---

## 1. 统一状态机与数据身份（消除多套状态裂脑）

### 1.1 不可变尝试身份（Data Identity Before State）

所有状态转换禁止仅挂在 API 名称上，必须绑定不可变 `attempt_id` 与只追加事件链：

```text
attempt_id = SHA256(JCS(
  req_id, req_revision, api_signature, scenario_id,
  base_sha, impl_head, spec_sha, probe_apk_sha, probe_suite_sha,
  policy_sha, toolchain_sha, train_manifest_sha, device_profile_sha,
  attempt_number
))
train_id = SHA256(JCS(train_manifest_without_train_id))
```

### 1.2 统一切片与列车状态机

- **切片主状态流（唯一真相，废除同义词多套命名）**：
  `DRAFT → READY → CLAIMED → SPEC_APPROVED (G1..G3 PASS) → HOST_VERIFIED (G4A PASS) → PACKED → QUEUED → DEVICE_RUNNING → HIL_GREEN (G4B..G7 PASS) → REVIEWED → CERTIFIED_WITHIN_SCOPE`
- **受控异常与终态**：
  - `RETRY_PENDING`：仅限白名单基础设施 `UNKNOWN`（`BUILD_INFRA_UNKNOWN`、`TRANSPORT_UNKNOWN`、`LOCK_UNKNOWN`、`HEALTH_UNKNOWN`、`EVIDENCE_UNKNOWN`），同一密封列车设备端自动重试**上限 1 次**，功能 `FAIL` 绝不可重试洗绿；第二次 `UNKNOWN` 转 `BLOCKED` 并触发资源熔断；
  - `BISECTING`：多切片列车（$N>1$）命中可复现失败指纹时进入交互感知二分；
  - `QUARANTINED`：确定性功能失败、安全失败、flaky、交互故障或二分预算耗尽，必须提交新 `impl_head` 派生新 `attempt_id` 离开，禁止同 head 手工改绿；
  - `BLOCKED`：外部依赖、设备异常、上下文漂移或权限策略未满足；
  - `FALSIFIED_UNSUPPORTED`：G1 证明不可合法适配的终止分支；对外显式拒收须另通过负例拒收探针与零侵入验收，不计入支持 API 的 `CERTIFIED_WITHIN_SCOPE`；
  - `SUPERSEDED` / `REVOKED`：被新上下文替代或因安全/神谕/造假事件批量撤销。
- **列车状态机**：
  `OPEN → SEALED → BUILDING → BUILT → QUEUED → DEPLOYING → VERIFYING → CLEANING → CANDIDATE → SIGNED`（写板后任何清理/锁状态 `UNKNOWN` 立即标板 `DIRTY` 并转 `QUARANTINED`）。

---

## 2. 全生命周期操作规范（Phase 0 → Phase 7）

### Phase 0：基线与构建/硬件基础设施冻结

1. **不可变锁定（消除“最新 master”矛盾 — 修正 2.0.1）**：
   - 锁定 5 类只读真源与工具精确 commit/SHA：`aosp`（`<AOSP_SRC>`）、`oh`（`<OHOS_SRC>`）、`adapter`、`westlake-harness`（严禁跟踪浮动 `master` 分支）、`gate_policy`（含 `hdc-wrap`、`lockctl`、`failclosed`、`adb`/`fastboot` 绝对路径与二进制 SHA-256）。
2. **密封构建与双建一致性（修正 P1-02）**：
   - 使用独立受控 Linux 构建节点 `<BUILD_HOST>`（完整固定 OS 镜像、JDK/SDK/NDK/OH 工具链、环境变量白名单、locale/UTC 时区、依赖锁文件）；
   - 要求两个干净隔离环境从同一 source lock 独立重建并产出逐字节一致归档，生成 SPDX/CycloneDX SBOM 与控制器签名；禁止用本机残缺环境或旧 `out/` 冒充构建通过。
3. **物理硬件池注册与容量模型（修正 P0-02 / P1-06）**：
   - 维护机读 `device-registry.json`（`serial`、`home_node`、`role`、`os_build`、`abi`、`ready_state`、`capabilities`、`last_cleanup_evidence`），仅 `READY_VERIFIED` 设备计入真实容量；
   - 两台 D600 默认分工为“主集成列车道”与“确认/二分专用道”；OP6 仅在镜像、SDM845/Adreno 负载、部署清单与健康套件全通后入池；
   - 基线验收单必须记录供电、温度、散热、网络、用户、locale、时区、刷新率、磁盘余量、时钟源与基线回滚演练 RTO 证据。

### Phase 1：需求定义、依赖图与风险重算分流

1. **严格需求规格卡 `REQ-<ID>.yaml`（修正 P0-13）**：
   - 必须通过 `schemas/req-card.schema.json` 与 `tools/bridge_lint.py` 全量校验，强制包含：精确 API 清单与锁定源码锚点（`file`, `line_start..line_end`, `symbol`, `blob_sha256`）、场景切片、`non_goals`、**API/资源/权限依赖图**（`nodes` + `edges`）、独立契约断言清单、**完整非功能需求 NFR**（性能 p50/p95/p99 非劣效阈值、资源 PSS/GPU/fd 上界、功耗温升、零崩溃/ANR、恢复时间、兼容矩阵、`bridge_log_only_allowed: false`）、**威胁模型与日志隐私策略**、所有权白名单、生命周期/废弃/消费者迁移与变更控制（`revision`、`supersedes`、`owner not in approvers` 且至少 2 名不同批准者）。
2. **需求变更与废弃协议（修正 P1-11）**：
   - 任何行为、权限、依赖、NFR 或范围改动必须递增 `revision` 并按失效矩阵自动使下游证据失效；`DEPRECATED` 必须提供消费者影响与迁移方案，`RETIRED` 须证实 `active_consumers == 0` 且永久保留安全负例防重新暴露。
3. **动态风险分类与双轨分流（修正 P0-09）**：
   - `REQ.track` 仅为申报值，外部风险分类器在 G2、G4A、封列前**三次重算**真实风险等级（`R1` / `R2` / `R3`）与轨道：
     - **Track-B（Batch 批量车道，R1/受限 R2）**：零宿主底座修改（含目录外生成物与构建规则）、不触及 `boot_image` / SELinux / 全局共享锁与持久化权威、依赖图与共享资源不相交、仅消费公开/版本化 `oh-kit` ABI；
     - **Track-C（Craft 精工单件车道，R3 或高危 R2）**：凡命中受保护源码树、生成器、SELinux、`zygote`、跨 UID 系统代理、全局状态或共享 GPU/WMS 管线者，强制进入 Track-C 独占列车与人工审批；申报与重算不一致返回 `50 POLICY_DENIED`。

### Phase 2：架构设计与 Phase I 审图门（G1 / G2 / G3）

1. **BridgeLanguage 规格绑定**：在 `proof-card.json` 明确声明三方面归属、九式操作序列、Part A 架构模式（`P-*`）与 Part B 工程惯用法（`HB-*`），严禁将物理运行载具混写为设计模式。
2. **G1（Becker 协议与契约审图）**：
   - 核验失配五分类、锁定源码锚点内容摘要、依赖图、NFR 与独立契约断言；对可建模协议给出状态机与锁序推导，对无法完全形式化项诚实标为工程审查，不借论文名称充当数学证明；宿主缺底层原语直接路由 `FALSIFIED_UNSUPPORTED`。
3. **G2（Kell/Drawbridge 最小侵入审图）**：
   - 审核 `Adaptor` vs `Edit` 选型、所有权白名单、调用边与动态入口（JNI/反射/`dlopen`/回调）隔离分析、资源硬顶、TTL 与独立 `Kill-Switch`；侵入度综合计量权限、TCB、共享状态、接口面与恢复难度。
4. **G3（Garfinkel/Ostia 威胁模型与安全闭合）**：
   - 完成资产、信任边界、攻击者、数据分类、权威鉴权点、异步身份绑定、日志脱敏与四陷阱排查；
   - **高危风险—缓解—正向断言—非预期 UID 负例—G7 故障用例采用多对多覆盖矩阵**；**废除 `PASS_WITH_OBLIGATION`**，凡存在未关闭高危义务一律判 `BLOCKED`；硬件矩阵未覆盖的形态（如 PC/Tablet）必须写入 `non_claims` 而不得宣称全形态通过。

### Phase 3：隔离实现与 G4A 主机/构建门（修正 P0-04 / P1-03..05）

1. **声明式切片与唯一集成写入（修正 Batch P0-01）**：
   - 切片在独立 worktree（`slice/<REQ-ID>`）仅提交自身源码与声明片段（`deploy.fragment.tsv`、`jni.fragment.tsv`、`deps.fragment.json`），严禁直接手改总 `deploy_manifest.tsv`、总 JNI 表或 `co_change.tsv`；
   - 既有测试、门禁、断言与 suite 配置属受保护路径，实现切片禁止修改（测试变更走独立 `TEST_CHANGE` 审查列车）。
2. **交付四件套**：
   - 生产适配代码（遵守 `ownership` 白名单）；
   - `HB-12` 纯标准 Android 独立探针 APK（零 `adapter.*` 导入，覆盖正向断言与负空间拒收）；
   - Host 纯逻辑单元测试（`HB-09`），配套注册保真合同的测试替身（记录 `double_id`、`known_deviations` 与真实服务周期差分，超期返回 `55 STALE_DOUBLE`）；
   - G7 故障注入脚本（显式产出注入生效观察与资源前后计数）。
3. **G4A 外部机械门禁**：
   - 独立控制器于 `<BUILD_HOST>` 执行双干净环境重建 + SBOM + 产物签名 + 静态所有权/符号扫描 + 原生动态分析矩阵（ASan/UBSan/fuzz 适用项全绿，不可运行项显式记未覆盖）+ 外部签名目录变异测试（对声明适用集达到 100% 击杀且报告行/分支覆盖与等价变异独立裁决）；
   - **G4A 通过仅授予 `HOST_VERIFIED`，严禁在 Phase 3 写入 `G4 = PASS`**。

### Phase 4：不可变 Batch Train 集成与 Phase II 真机实证（G4B / G5 / G6 / G7）

1. **封列与列车规模上限（修正 Batch §3）**：
   - 控制器按 `requires` 拓扑序与 `slice_id` 字典序确定性合成总清单与 `co_change` 闭包，通过逻辑冲突/重复 `dst`/重复 JNI 符号/循环依赖检查后，冻结生成不可变 `train_id` 与归档；
   - 风险分级列车硬上限：`R1` 渐进爬坡 `1 → 3 → 10`（稳态硬顶 `≤ 30` 且受 `predicted_board_p95 ≤ 45 min` 窗口约束）；`R2` 稳态上限 `≤ 5`；`R3` 严格独占 `N = 1`；D600 与 OP6 归档严格分列。
2. **板级窗口、同板锁与 G4B 部署/回滚门（修正 P0-04 / Batch P0-05）**：
   - 单一 board window 经 `tool/lockctl`（含 `owner_pid`、`lease`、`heartbeat`、`root_id` 与 `fenced release`）独占目标板，所有写子进程必须先经设备 broker 登记 writer 方可执行；
   - 预检保存 `board-state.json`；执行 `G4B`：目标序列号真机部署前后文件哈希核验、服务健康检查、一键回滚至冻结基线并验证零残留，且核对 `G4A.context_digest == G4B.context_digest`；仅当 `G4A ∧ G4B` 均返回 `0` 时聚合器记 `G4 = PASS`。
3. **G5 双神谕对照与 `run_suite.py` 假绿灯防呆包装器（修正 P0-07 / Batch P0-07）**：
   - 未加固的 `westlake-harness/probes/run_suite.py` 与 `android_oracle.py` 仅允许作为底层采集器，严禁直接作为 G5 裁决器；控制器侧外部包装器强制堵死全部 6 条已实证假绿灯路径：
     1. 校验 `--only` 列表与冻结 `suite.json` 精确匹配且**非空**（拒绝未知探针名与 `0/0 passed` 假绿）；
     2. 校验 `REQ.required_assertion_ids == executed_assertion_ids` 完全相等；**正向契约仅接受显式 `pass`**，彻底废除 `outcome != "fail"` 放行 `ABSENT`（任何未预期 `ABSENT`/`NOT_RUN` 映射为 `20 UNKNOWN`）；仅预先声明的负例允许预期拒收；
     3. 在 transport broker 层完整捕获每条 `hdc`/`adb` 命令的 `argv`、传输 rc、设备真实退出码、stdout/stderr 与结束标记（堵死 `Device.shell()` 丢弃 rc 漏洞）；
     4. 每次执行写入独立不可变 `<run_id>` 目录并生成 `INDEX.sha256`，彻底禁用按 `(probe, commit)` 覆盖历史结果的 `merge_results()`；
     5. 校验双端探针 APK 逐字节 SHA-256 一致，Android 参考侧按 `probe_apk_sha + suite_sha + android_build_fingerprint + oracle_tool_sha + scenario_data_sha` 精准缓存；
     6. 外部聚合器基于宿主独立系统事实（通知/提醒/窗口树/`hidumper`/帧截屏）重算 verdict，拒绝桥接自打日志或脚本自带 rc=0 替代裁决。
4. **G6 统一口径：同机三配置 × 三类套件 + 基线回访（修正 P0-01 / P0-05）**：
   - 必须在**同一物理设备序列号**上按固定受控顺序完成 3 种系统配置 × 3 类测试套件（共 9 个结果块）并追加至少 1 次基线回访 `A'`：

| 系统配置 \ 测试套件 | 套件 1：`native`（OH 原生桌面 SceneBoard 与核心系统服务存活） | 套件 2：`apps`（既有基准应用集启动与核心交互） | 套件 3：`performance`（冷启动/帧率/输入延迟/PSS/功耗/致命日志） |
|---|---|---|---|
| **配置 A（冻结原生零修改基线）** | 必测块 `A×native` | 必测块 `A×apps` | 必测块 `A×performance`（含预热、固定重复次数与温控记录） |
| **配置 B（合入新代码，开关关闭）** | 必测块 `B×native`（须读回证实代码落盘且开关关） | 必测块 `B×apps` | 必测块 `B×performance` |
| **配置 C（同字节代码，开启兼容）** | 必测块 `C×native` | 必测块 `C×apps` | 必测块 `C×performance` |
| **基线回访 `A'` + `Kill-Switch` 回滚** | 证实回滚零残留与漂移受控 | 证实零跨实验污染 | 离散崩溃/越权零容忍；连续指标按 REQ 预注册 p95 非劣效阈值与置信区间判定 |

   - 缺少 9 块中任一块、缺 `A'`、跨设备拼凑、仅报均值或事后修改阈值均强制判 `FAIL` 或 `UNKNOWN`。
5. **G7 并发故障注入与板态恢复闭环（修正 P0-14 / Batch P0-05）**：
   - 每条故障用例必须记录前置态、**真实注入生效观察（`fault_observed = true`）**、故障窗口内安全断言、恢复态与六类资源前后计数（Java Map、Binder Death、InputChannel、RS Node、GPU Fence、SyncGroup）；
   - 测试结束执行按运行登记表（`installed-by-run.txt`）卸载、系统参数恢复原值、回滚零差异检查与 `lockctl check --released-token` 释放证明；任一清理步骤失败或 `UNKNOWN` 立即标板 `DIRTY`（退出码 `61`）并保留隔离，直至经授权重刷、镜像核验与健康复测签名方可重新入池。

### Phase 5：失败指纹、交互感知 Auto-Bisect 与根因收敛（修正 P1-08）

1. **结构化失败指纹与基线先行**：
   - 控制器按 `gate_id + probe/contract_id + independent_oracle_code + metric_id + fault_case_id + resource_leak_class` 生成失败指纹；
   - 二分前必须在**同型号同序列号**上验证冻结基线 A 仍健康（基线失败判设施/底座问题，不归责切片），并对原列车做一次可复现性确认（不可复现立即归入 `FLAKY / QUARANTINED`，禁止靠重跑取一次绿灯）。
2. **交互感知自动二分状态机（Auto-Bisect + `ddmin`）**：
   - 拆分子集必须保持 `requires` 传递闭包，每个子集重新生成完整构建与部署闭包并独立跑测；预算 `budget = min(8, max(4, ceil(log2 N) + 2))`；
   - `run_subset` 仅输出 `REPRODUCED / NOT_REPRODUCED / UNKNOWN`；算法最终必须精确区分四类结果：
     - `SINGLE_CAUSE`：定位到唯一最小故障切片；
     - `INTERACTION_SET`：左右半区均 `NOT_REPRODUCED` 但全集 `REPRODUCED`，启动 `ddmin` 定位最小交互子集（如 A+B 组合死锁）并验证其真子集；
     - `MULTIPLE_FAILURES`：左右半区均 `REPRODUCED`，分别追踪多独立故障；
     - `INCONCLUSIVE`：预算耗尽或环境阻断，整列隔离升级外环，**禁止随机挑一切片背责或直接签发其余切片清白**。
3. **排查优先级启发与 30 分钟熔断**：
   - `G5→G1`、`G6→G2`、`G7→G3` 作为根因排查优先顺序（非自动因果标签），最终根因须由最小复现包（含统一时钟、随机种子、部署顺序、温度与生效点）及修复后反证确认；同一根因试错超 30 分钟强制输出 `ACK(blocked)` 升级外环。

### Phase 6：独立双链复审、原子签收与 `feat/bridge-forward` 防漂移合流

1. **防同源盲区的独立复审（修正 P1-09）**：
   - 至少两条独立审查链，其中至少一条必须从原始 REQ、AOSP 锚点与参考机原始观察独立重建关键断言，严禁两模型仅互相复述证明卡摘要；Track-C 与安全/权限变更必须附具名人类安全/系统 owner 签名；
   - 存在开放 P0 直接阻断；P1 风险接受必须登记具名责任人、到期日、补偿控制与 `DEBT-<ID>`，且安全越权/证据造假/未测候选不可豁免。
2. **多仓库原子签收（修正 P1-14）**：
   - 控制器按唯一 `context_digest` 重新验签全部 G1–G7 回执、确认有效期与精确候选一致性后，写入不可变签名 `promotion_record`，各仓库仅引用该记录，消除代码/证明卡/harness 版本裂脑。
3. **`feat/bridge-forward` ↔ `origin/main` 防长期漂移协议（吸收附件 C）**：
   - **单向发布、强制回流**：`origin/main` → `feat/bridge-forward` 为强制同步方向，`feat/bridge-forward` → `origin/main` 为受控发布方向；共享分支（`main` / `feat/bridge-forward` / `train/*`）严禁 `rebase`、`force-push` 与破坏祖先关系的 `squash/cherry-pick`；
   - **四项强不变量**（每次 G4、封列、签收、晋级前重读远端 `main`，`main_observed_at ≤ 15 min`）：
     `merge_base(main_sha, candidate_sha) == main_sha` ∧ `tested_candidate_sha == promoted_candidate_sha` ∧ `tested_candidate_tree == promoted_candidate_tree` ∧ `tested_context_digest == promotion_context_digest`；
   - **落后阻断与证据失效**：一旦 `main` 前进，立即判 `41 BASE_DRIFT`，禁止新建列车，并按依赖图自动将旧基线上未晋级证据置为 `40 EVIDENCE_STALE`；同步合并中生成清单必须由生成器重建；
   - **14 天最大未发布年龄硬顶**：若 `feat/bridge-forward` 连续 14 天未向 `main` 产生有效发布候选，自动冻结新批量列车扩增，仅允许同步、修复与发布准备（Operator 最多批一次 7 天具名延期）；
   - **发布晋级**：通过 `release-candidate/<ID>` 完成跨板全量回归、长稳拷机与 Operator 审批后，若 `main` 未移动则由控制器 fast-forward 精确候选，禁止在网页端再生成一个不同 SHA 的新 merge commit。

### Phase 7：紧急 Hotfix 通道、技术债治理、SLO 与版本化反哺

1. **紧急 Hotfix 通道（修正 P1-10）**：
   - **先止损**：优先触发独立 `Kill-Switch` 或部署已签名的最后已知良好制品（并核验恢复后健康与安全断言，不只看回滚 rc=0）；
   - **从 `main` 拉出 `hotfix/<ID>`**：禁止从落后 `feat/bridge-forward` 挑旧提交；紧急仅压缩排队时间，不伪造证据（定向验证仅允许功能保持关闭态 `MITIGATED_NOT_CERTIFIED`）；
   - **4 小时强制回流**：Hotfix 合入 `main` 后立即触发 `main → feat/bridge-forward` 同步（最迟 4 小时完成，期间阻断新列车），24 小时内形成事故记录、逃逸回归用例与受影响 `Proven` 批量撤销清单。
2. **技术债 `DEBT-<ID>` 到期治理（修正 P1-11）**：
   - 每次降级、隔离、风险接受、flaky 与回滚强制登记 `DEBT-<ID>`（含 owner、severity、due、补偿控制）；逾期未关闭自动阻断新规模化列车。
3. **防博弈 SLO 看板与爬坡门控（修正 P2-01）**：
   - 看板并列展示列车规模、逃逸密度、证据失效率、flaky 率、MTTR、回滚 RTO、分支 behind 时长、设备真实可用率与逾期债务；任何外环认知负载目标不得压制安全升级；数据源缺失或超 24 小时未更新一律显示 `UNKNOWN`；
   - 爬坡节奏遵循条件式升级：`Phase 0 基线通过 → 1 片全流程走通 → 3 片小列车 → 10 片稳态批量 →（仅 R1 成熟类）30 片上限`。
4. **版本化知识反哺（修正 P1-13）**：
   - 发现的新共性缺陷通过 `RFC-<ID>` 提案新增检查与新版本模式，至少经一项针对性回归测试验证后生效，绝不原地修改已冻结规范与历史证据。

---

## 3. 外部防伪门禁统一退出码与结果信封规范

### 3.1 结果信封不变量

- 每次外部机械门禁运行必须产出受保护的 `gate-result.json`，并在 stdout 末行输出：
  `GATE_RESULT gate=<G> verdict=<V> exit_code=<N> result_sha256=<HEX>`
- 退出码、结果信封与 stdout 三者任一不一致即判 `91 RESULT_ENVELOPE_INVALID`；**退出码 `0` 是唯一可能允许当前子门通过的值，一切非零码均阻断晋级**。
- 信封强制字段：`schema`、`gate`、`subgate`、`verdict`、`exit_code`、`reason_code`、`req_id`、`req_revision`、`req_sha256`、`context_digest`、`candidate_sha`、`candidate_tree`、`main_sha`、`merge_base_sha`、`artifact_sha256`、`test_suite_sha256`、`gate_binary_sha256`、`device_facts[]`、`started_at`、`finished_at`、`checks[]`、`raw_evidence_refs[]`、`append_only_sequence`、`signer_key_id`、`signature`。

### 3.2 统一退出码表（`0..127`）

| 退出码 | `reason_code` | 信封 `verdict` | 触发条件与工程处置语义 |
|---:|---|---|---|
| **0** | `PASS` | `PASS` | 当前门/子门全部必需检查通过，信封、序号与外部签名有效 |
| **10** | `FAIL` | `FAIL` | 确定的契约、编译、安全、测试或回归违背（产品缺陷，不可自动重试洗绿） |
| **20** | `UNKNOWN` | `UNKNOWN` | 必需断言 `ABSENT/NOT_RUN`、故障注入未观察生效、二分 `INCONCLUSIVE` |
| **30** | `INVALID_INPUT` | `BLOCKED` | 输入文件缺失、参数非法或上下文组合不合法 |
| **31** | `SCHEMA_VIOLATION` | `BLOCKED` | REQ、proof-card 或结果信封 Schema/跨字段引用校验失败 |
| **32** | `EVIDENCE_MISMATCH` | `BLOCKED` | 摘要/签名不符、参考预期源自 `BRIDGE_LOG` 或原始证据与断言不一致 |
| **33** | `GATE_UNTRUSTED` | `BLOCKED` | 门禁/wrapper/工具链签名无效、执行者越权或 PATH 工具被劫持 |
| **40** | `EVIDENCE_STALE` | `BLOCKED` | 证据超出 REQ 有效期、参考缓存过期或版本 diff 后未重验证 |
| **41** | `BASE_DRIFT` | `BLOCKED` | `origin/main` 不是候选祖先、merge-base 变化或分支落后 |
| **42** | `CONTEXT_DRIFT` | `BLOCKED` | 被测与待晋级 commit/tree、REQ revision、构件或设备镜像不一致 |
| **50** | `POLICY_DENIED` | `BLOCKED` | 申报 Track 与重算风险不符、共享分支 force-push、越权改保护树 |
| **51** | `OWNERSHIP_VIOLATION` | `BLOCKED` | 实际 diff 或生成物越过所有权白名单或受保护文件缺独立批准 |
| **52** | `APPROVAL_MISSING` | `BLOCKED` | 必需人类/外环/安全审批缺失、角色冲突（如 `owner ∈ approvers`）或过期 |
| **53** | `TEST_INSUFFICIENT` | `BLOCKED` | 必需覆盖、变异算子、样本量、重复次数或设备角色不足 |
| **54** | `BUILD_UNREPRODUCIBLE` | `BLOCKED` | 双干净环境重建不一致、SBOM 或构建输入锁缺失 |
| **55** | `STALE_DOUBLE` | `BLOCKED` | 测试替身未登记或与真实服务差分过期 |
| **60** | `DEVICE_UNHEALTHY` | `BLOCKED` | 设备角色/型号/镜像不符、健康快照失败或关键系统服务异常 |
| **61** | `DEVICE_DIRTY` | `BLOCKED` | 清理或回滚存在残留，板子已隔离，禁止下一任务进入 |
| **62** | `DEVICE_LOCK_TIMEOUT` | `BLOCKED` | 无法取得同板租约、锁 fencing 失败或锁状态不明 |
| **70** | `DEPENDENCY_UNAVAILABLE` | `UNKNOWN` | 远端仓库、构建依赖、签名服务或参考缓存不可用 |
| **80** | `INFRA_ERROR` | `UNKNOWN` | 构建节点、harness、存储或设备通信发生非产品性故障 |
| **81** | `INFRA_TIMEOUT` | `UNKNOWN` | 外层超时杀停，严禁采信被测进程最后一条成功日志 |
| **90** | `GATE_INTERNAL_ERROR` | `UNKNOWN` | 门禁自身异常或被信号终止（wrapper 统一接管 `128+N` 原始信号） |
| **91** | `RESULT_ENVELOPE_INVALID` | `UNKNOWN` | 信封缺失/损坏、退出码与信封/stdout 不一致或只追加序号不连续 |
| **126** | `GATE_NOT_EXECUTABLE` | `UNKNOWN` | 门禁入口不可执行或权限不足 |
| **127** | `GATE_OR_TOOL_MISSING` | `UNKNOWN` | 门禁或必需工具缺失，禁止混同为产品测试失败 |

---

## 4. 红队挑刺整改吸收追踪矩阵

| 红队来源与编号 | 原流程核心缺陷 | v2.0 落位章节与强制机检条文 |
|---|---|---|
| 流程 P0-01 / 批量 P0-09 | G5 参考机、G4 时点、G6 三组定义跨文档冲突 | §0.1 + §2 Phase 4：统一 `device-matrix.yaml`、拆分 G4A/G4B、统一 G6 为 3 配置 × 3 套件 + A' |
| 流程 P0-02 / 批量 §0.1 | 把有限真机实测夸大为普遍充分证明 | §0.1 + `BRIDGE_LANGUAGE_SPEC.md` §6：机内统一为 `CERTIFIED_WITHIN_SCOPE` 并强制附 `scope` 与 `non_claims` |
| 流程 P0-03 / 批量 P0-08 | 示例 JSON 冒充 Schema；`PASS_WITH_OBLIGATION` 放水 | `schemas/*.schema.json` + `tools/bridge_lint.py`：真正 Draft 2020-12 Schema，`additionalProperties:false`，废除义务性 PASS |
| 流程 P0-04 / 批量 P0-03 | G4 未拆分导致未部署即 PASS、缺真编译链 | §2 Phase 0/3/4：强制双建 + SBOM 归 `G4A`，目标板部署/前后哈希/回滚归 `G4B`，聚合派生 `G4` |
| 流程 P0-05 | G6 缺同机三配置、基线回访与统计有效性 | §2 Phase 4.4：强制同序列号 A/B/C × 3 套件 + A'、预注册非劣效阈值与置信区间 |
| 流程 P0-06 / P0-12 / 批量 P0-04 | 哈希无独立签名与信任域分权；`BridgeOps` 既改又检 | §0.1/0.2 + §3：独立控制器持密钥签名、只追加序号、工具链双签锁定与 `33 GATE_UNTRUSTED` |
| 流程 P0-07 / 批量 P0-07 | G5 仅检非空；`run_suite.py` 存在 6 条假绿灯路径 | §2 Phase 4.3：`required == executed`、`ABSENT→UNKNOWN`、捕获设备 rc、独立 `<run_id>`、外部重算 verdict |
| 流程 P0-08 / P0-14 | 安全审查缺威胁模型与隐私；G7 未证实故障生效 | §2 Phase 1/2/4.5：REQ 必填威胁与日志脱敏；多对多 G3↔G7 矩阵；强制 `fault_observed=true` |
| 流程 P0-09 / 批量 P0-01 | 目录与文件不相交代替风险分类；并发合入制造逻辑冲突 | §2 Phase 1.3 / 3.1 / 4.1：三次风险重算 + 声明式片段 + 唯一集成写入 + 三图闭包检查 |
| 流程 P0-10 / P0-11 | 被测 train 与合流提交不同一；`forward` 与 `main` 漂移 | §2 Phase 6.3：精确 candidate/tree fast-forward、`main` 祖先不变量、证据失效矩阵、14 天硬顶 |
| 流程 P0-13 | REQ 缺 NFR、依赖图、revision 与废弃协议 | §2 Phase 1 + `schemas/req-card.schema.json`：全量补齐并由 `bridge_lint.py` 跨引用强检 |
| 批量 P0-02 / P0-05 / P0-06 / P0-10 | 硬件账面容量虚高、脏板污染、整列误归因、外环过载 | §2 Phase 0/4/5 + §0.2：真实容量排产、board window + `lockctl` + 脏板隔离、交互感知二分、列车级例外审批 |
| 流程 P1-01..P1-14 | 版本漂移、双建、替身保真、变异博弈、动态分析、锁协议、flaky、交互二分、独立复审、Hotfix、技术债、形态边界、RFC 反哺、多仓原子性 | 全面落位于 §1、§2 Phase 0–7 与 §3 退出码规范（`40/53/54/55/61/62`） |
| `codex-forward-process-critique.md` | 截至本版归档时尚未落盘 | **标注待合入**：落盘后由外环组织独立复核，以 `2.0.x` / `2.1.0` 增量修订并入 |
