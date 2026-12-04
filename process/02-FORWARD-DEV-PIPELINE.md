# 流程卷 2 · 跨操作系统桥接正向开发完整工程流程规范（Part II · 第 7 章，v5.0.0）

> **文档版本**：`5.0.0` ｜ **规范性质**：强制性工程流程标准  
> **演进吸收**：完整保留流程红队与批量红队全部整改条文，并在 v3.0.0 中深化 **Design/Architecture Swarm 受控对照实验协议**、双向 `G4` 与可计算摘要（`realization_digest` / `context_digest`）防篡改机制、`DESIGN_FALSIFIED` 与 `FALSIFIED_UNSUPPORTED` 实证分离、以及 Auto-Bisect **单切片 `[S_k]` 必复现验证步骤**。

---

## 0. 顶层治理原则与四角色信任域分权

### 0.1 五条不可逾越的工程铁律
1. **基线先行与唯一设备矩阵**：未完成基线验收单前严禁进入 Phase 4；唯一 `policy/device-matrix.yaml` 固定 `Pixel 9`（锁定指纹）为 `ANDROID_REFERENCE`，`DAYU600-OH`（`V-GPU-MALI`）与 `OnePlus6-OH`（`V-GPU-ADRENO`）为两个独立移植目标变体，分别构建与认证。凡 `hardware_sensitive: true` 切片严格禁止跨机型/跨 GPU 栈继承真机证明。
2. **范围认证与单调证据口径**：7 道顶层门、8 个必过执行检查点（`G4 = G4A ∧ G4B`）共同授予有界上下文认证 `CERTIFIED_WITHIN_SCOPE(C)`，强制附带 `scope` 与 `non_claims`；门禁裁决仅允许 `{PASS, FAIL, UNKNOWN, BLOCKED}`，废除 `PASS_WITH_OBLIGATION`、`SKIPPED` 及未证明 `NA`。
3. **零信任外部控制面分权**：内环可经授权免沙箱高吞吐编码，但门禁执行、结果签名、设备写 broker 与主干晋级必须处于独立信任域（只读工具包 + 控制器持有签名密钥）；受保护工具与策略双签锁定，验签失败退出 `33 GATE_UNTRUSTED`。
4. **精确候选 fast-forward 晋级**：正向开发仅在 `feat/bridge-forward` 及隔离 worktree 推进；实行“测试什么就逐字晋级什么”（`tested_sha == promoted_sha` ∧ `tested_tree == promoted_tree` ∧ `merge_base == main`），禁止自动推送 `origin/main`。
5. **只读冻结基线与 RFC 演进**：`spec/frozen/` 逐字节只读；模式与规则反哺走 `RFC-<ID>` 递增语义版本，不原地篡改历史证明。

### 0.2 四角色 RACI 与信任边界

| 角色 | 信任域边界 | 核心职责（R/A） | 禁止事项 |
|---|---|---|---|
| **Operator** | 物理与发布最高权限 | 优先级与风险接受审批、物理刷机授权、策略双签、`feat/bridge-forward → origin/main` 最终发布审批 | 不介入日常单测与重复构建 |
| **外环（主控架构师）** | 战略裁决与列车签收 | 裁决 Swarm 赛马优胜方案、处理例外队列、对 R2/R3 列车签署不可变 `train_id + integration_tree + evidence_root_sha` | 不逐片微审批、不手写海量样板代码 |
| **独立受控控制器** | 独立 OS 用户 / 持签名密钥 | 唯一集成写入、双建与 G1–G7 外部门禁、同板锁 `lockctl` 与设备 broker、签发只追加信封与原子晋级记录 | 无双签批准不得改动门禁与受保护测试 |
| **内环多车道 / Swarm** | 不可信生产输入域 | 5 层 SRS 抽取、Design/Architecture Swarm 多方案并行原型赛马、填写 REQ/Proof、编写生产代码与 `HB-12` 探针 | 禁推 `origin/main`、禁持签名密钥、禁改既有门禁/断言 |

---

## 1. 统一数据身份与切片/列车状态机

- **不可变尝试身份**：`attempt_id = SHA256(JCS(req_id, req_revision, api_signature, scenario_id, base_sha, impl_head, spec_sha, probe_apk_sha, probe_suite_sha, policy_sha, toolchain_sha, train_manifest_sha, device_profile_sha, attempt_number))`；`train_id = SHA256(JCS(train_manifest_without_train_id))`。
- **统一切片主状态流**：
  `DRAFT → READY → CLAIMED → SPEC_APPROVED (G1..G3 PASS) → BUILD_VERIFIED → HOST_VERIFIED (G4A PASS) → PACKED → QUEUED → DEVICE_RUNNING → DEVICE_PARTIAL → HIL_GREEN (G4B..G7 PASS) → REVIEWED → CERTIFIED_WITHIN_SCOPE`
- **受控异常与终态**：`RETRY_PENDING`（仅限白名单基础设施 `UNKNOWN`，同密封列车设备端最多自动重试 1 次，确定性功能 `FAIL` 严禁重试洗绿）、`BISECTING`、`QUARANTINED`（须新 `impl_head` 派生新 `attempt_id` 离开）、`DESIGN_FALSIFIED`（设计期前置证伪，`E1/UNVERIFIED`）、`FALSIFIED_UNSUPPORTED`（须另过纯安卓负例探针 `G5 PASS` + 控制器签名，`E5/VERIFIED`）、`EVIDENCE_STALE`、`BLOCKED`、`SUPERSEDED`、`REVOKED`。
- **列车状态机**：`OPEN → SEALED → BUILDING → BUILT → QUEUED → DEPLOYING → VERIFYING → CLEANING → CANDIDATE → SIGNED`。

---

## 1A. 有界拉取式软件工厂执行协议

拉取式工厂只允许从已登记、有界、可复验的任务队列取工件，不允许以自由扩散的子代理数量代替吞吐证明。

1. **`GO-<epoch>` 钉版**：每轮登记工具、规范、探针和策略的 SHA-256，绑定 `epoch` 与失效时间；有效期上限 48h。过期或任一摘要不符即关闭新派发，既有证据不得跨上下文继承。
2. **Spawn-Gate**：先将 writer 身份、允许路径、预算、父任务和预期产物写入登记账本，再允许 spawn。先运行后补登记、共享 writer、越界写入或无法回收的进程均拒绝。并发、总任务、迭代、上下文、时长和输出字节均有硬顶。
3. **四轨正交调度**：探索轨生成有界候选；实现轨只消费已批准设计；验证轨独立运行构建与行为证据；治理轨负责登记、熔断、复审和晋级。四轨可并行拉取，但不得互相代签或复用对方证据。
4. **五词 fail-closed 判词**：执行回执只能为 `PASS | FAIL | UNKNOWN | NOT_OBSERVED | PROGRESSED`。未执行为 `NOT_OBSERVED`，证据不足为 `UNKNOWN`，部分推进为 `PROGRESSED`；只有目标断言在锁定上下文实跑通过才是 `PASS`。五词服务于调度观测，顶层门禁仍保持 `{PASS,FAIL,UNKNOWN,BLOCKED}`，二者不得混写或互相抹除。
5. **熔断与恢复**：工具过期、摘要漂移、writer 未登记、同指纹失败重复达到阈值、资源越界、跨切片写入、回执缺失或独立复审失败时立即停止新拉取。禁止“重试直到通过”；恢复必须新 epoch、最小复现、修正原因和独立复核。
6. **C522 双身份复审**：变更须由不同模型家族的两个独立身份复审，独立上下文、独立工具轨迹，且至少一方非作者；外环/受控控制器保留最终签收。同模型换名、复制作者结论或共享执行上下文不成立。

## 2. 全生命周期操作规范（Phase 0 → Phase 7）

### Phase 0：基线与构建/硬件池冻结
- 锁定 5 类只读真源与工具精确 commit/SHA（`aosp`、`oh`、`adapter`、`westlake-harness`、`gate_policy`，严禁跟踪浮动 `master`）。
- 于受控 Linux 节点 `<BUILD_HOST>` 完成双干净环境独立重建（逐字节一致 + SPDX/CycloneDX SBOM + 签名），杜绝以残缺本机环境或旧 `out/` 冒充构建通过。
- 建立机读 `device-registry.json`，仅 `READY_VERIFIED` 设备计入真实容量；两台 D600 分工为“主集成列车道”与“确认/二分专用道”；记录供电、温度、时钟源与基线回滚 RTO。

### Phase 1：五层 SRS 抽取、Design Swarm 赛马与风险分流
1. **五层一手真源 SRS 抽取**：按 `process/01-SRS-EXTRACTION-METHOD.md` 产出纯 WHAT SRS 与 `REQ-<ID>.yaml`（含 `hardware_sensitive`、混合差异 `slice_group`、依赖图、NFR、威胁模型与 `owner ∉ approvers` 双签），经 `bridge_lint.py req` 校验通过。
2. **Design Swarm / Architecture Swarm 受控对照并行赛马（关键不确定切片）**：
   - 反对瀑布式纸面空等；面对存在多种可行架构路线的高难或关键切片（如跨进程同步、负 `z-order` 合成、多子系统委派取舍），在互相隔离的探索 worktree（`spike/<REQ-ID>-opt{1..k}`）中并行派生 **2–4 个正交候选架构**；
   - **受控对照协议（Controlled Comparison Protocol）**：全部候选必须共享同一份冻结 `REQ-<ID>.yaml`、同一 SHA-256 的零私有依赖 `HB-12` 独立探针 APK、同一组参照/目标物理设备与相同预算上限；
   - 以**第一实践客观实测数据**（宿主补丁与 TCB 成本、双神谕行为一致度、p95 延迟/PSS 资源、故障注入残留）横向对比，由架构师择优定型；胜出方案对 `G2` 最小侵入的证据诚实界定为**候选集相对最小（Candidate-Set-Relative）**；
   - **双态节拍与隔离纪律**：探索期快速实证赛马；裁决期选定唯一胜出架构后，在正式集成切片补全冻结 SRS/SDS 与完整 7 门 / 8 检查点门禁；淘汰原型在隔离分支归档为反例证据，**绝不合入 `feat/bridge-forward`**。
3. **三次动态风险重算与双轨分流**：
   - 在 G2、G4A、封列前由外部风险分类器三次重算风险级（`R0..R4`）与车道：
     - **`TRACK_B`（批量车道，`R0/R1` 与受限 `R2`）**：必须满足 0 宿主底座补丁（`Y ≠ Y4`）、不改 `boot_image`/SELinux、满足公理 4 无共享宿主可变状态与配额前提；
     - **`TRACK_C`（精工单件车道，`R3` 或 `Y4` 或高危 `R2`）**：凡触及宿主窄门禁、`D_B` 系统守护、跨 UID 私有链或受保护路径者强制串行精工开发与独立审批；申报与重算不一致返 `50 POLICY_DENIED`。

### Phase 2：架构定型与 Phase I 审图门（G1 / G2 / G3）
- 将胜出方案落盘为 `proof-card.json`：标定九式操作图、主架构模式（`P-01..P-13`）、工程惯用法（`HB-01..HB-11`）、部署载具（`V-*`）及派生 4D 剖面 `(X, Y, Z, T)` 与模板预设（`TEMPLATE_A..G` 或 `NON_TEMPLATE_LEGAL`）。
- 外部校验器运行 `bridge_lint.py proof --req` 强制核查：G1（失配、锚点、NFR、断言）、G2（最小侵入、控制流隔离、资源硬顶、`Kill-Switch`）、G3（威胁模型、多对多风险↔G7 覆盖、日志脱敏、**Rule 5 跨进程 `UNEXPECTED_UID` 鉴权强检**、废除 `PASS_WITH_OBLIGATION`）。通过后授予 `SPEC_APPROVED`（`E1: source_only`）。

### Phase 3：隔离实现与 G4A 构建/主机门
- 切片在 `slice/<REQ-ID>` worktree 仅提交生产代码、声明片段（`deploy.fragment.tsv` / `jni.fragment.tsv`）、`HB-12` 纯安卓独立探针、Host 单测（含登记保真合同的测试替身，超期返 `55 STALE_DOUBLE`）与 G7 故障脚本；禁止修改既有门禁/断言/总清单。
- 控制器在 `<BUILD_HOST>` 执行 `G4A`：双干净环境重建 + SBOM + 产物签名 + 静态所有权/符号扫描 + 动态分析矩阵（ASan/UBSan/fuzz）+ 外部签名目录变异测试。**`G4A` 通过仅授予 `HOST_VERIFIED`（`E3: host`），绝不写入 `G4 = PASS`**。

### Phase 4：不可变 Batch Train 集成与 Phase II 真机实证（G4B / G5 / G6 / G7）
1. **封列与规模上限**：控制器按 `requires` 拓扑序与 `slice_id` 字典序合成总清单与 `co_change` 闭包，核验公理 4（无共享宿主可变状态/配额）后冻结 `train_id`；规模硬上限：`R1` 渐进 `1→3→10`（稳态 ≤ 30 且 `p95 ≤ 45 min`），`R2` ≤ 5，`R3` 独占 `N = 1`；D600 与 OP6 分列归档。
2. **板窗口、`lockctl` 与 `G4B` 部署/回滚门**：经 `tool/lockctl`（`owner_pid/lease/heartbeat/root_id/fenced release`）与设备 broker 独占目标板；执行 `G4B`（目标序列号部署前后哈希、服务健康、一键回滚至基线零残留，且 `G4A.context_digest == G4B.context_digest`）；聚合派生 `G4 = G4A ∧ G4B`。
3. **`G5` 双神谕对照与 `run_suite.py` 六条假绿灯防伪包装**：
   - ① 校验 `--only` 与冻结 `suite.json` 精确匹配且非空（堵死 `0/0 passed`）；
   - ② 强制 `required_assertion_ids == executed_assertion_ids`，正向契约仅收显式 `pass`，废除 `outcome != "fail"` 放行 `ABSENT`（未预期 `ABSENT/NOT_RUN → 20 UNKNOWN`）；
   - ③ Transport broker 层保存每条 `hdc/adb` 命令完整 `argv`/设备真实 rc/stdout/stderr/结束标记；
   - ④ 独立 `<run_id>` 目录只追加并生成 `INDEX.sha256`，禁用覆盖旧记录的 `merge_results()`；
   - ⑤ 双端探针 APK 逐字节 SHA-256 锁定，Android 参考缓存绑定 5 元键；
   - ⑥ 外部聚合器以宿主独立系统事实（`hidumper`/窗口树/通知/截屏）重算 verdict，拒绝脚本自带 `rc=0` 或桥接日志自证。
4. **`G6` 统一口径：同机 3 配置 × 3 套件 + 基线回访 `A'`**：
   - 同一物理序列号顺序执行：`A_BASELINE`（冻结原生）× `B_DISABLED`（落盘代码但开关关闭）× `C_ENABLED`（同字节开启兼容）三配置 × `native` / `apps` / `performance` 三套件（9 块全齐）+ 基线回访 `A'` + `Kill-Switch` 零残留；离散崩溃/越权零容忍，连续指标按 REQ 预注册 p95 非劣效阈值与置信区间判定。
5. **`G7` 并发故障注入与板态恢复**：
   - 强制观察故障生效（`fault_observed = true`）、故障窗口安全断言、6 类资源（Java Map / Binder Death / InputChannel / RS Node / GPU Fence / SyncGroup）前后计数与按 `installed-by-run.txt` 恢复原值；任何清理失败或锁状态不明立即标板 `DIRTY`（`61 DEVICE_DIRTY`）并保持隔离。

### Phase 5：失败指纹、交互感知 Auto-Bisect 与 30 分钟熔断
- 构造结构化失败指纹；在同型号同序列号复核冻结基线 A 与原列车可复现性（不可复现记 `FLAKY / QUARANTINED`，禁止重跑洗绿）。
- 按 `requires` 闭包拆分子集并重建部署闭包，执行交互感知自动二分（`budget = min(8, max(4, ceil(log2 N) + 2))`）：
  1. 凡二分缩小至双元素区间（如 `{S4, S5}`）后，**必须显式执行单切片复现实验 `[S4] → REPRODUCED` 与单切片对照实验 `[S5] → NOT_REPRODUCED`**，方可裁决 `SINGLE_CAUSE(S4)`；若 `[S4]` 与 `[S5]` 均不复现但 `{S4, S5}` 复现，则裁决 `INTERACTION_SET({S4, S5})`（`ddmin`）；
  2. 未复现该失败指纹的其他子集只能标记为 **`SUSPECT_CLEARED_FOR_FP`**（仅排除当前故障指纹嫌疑），**严禁**在未重新密封整列前标记为 `CLEAN` 或 `CERTIFIED`；放行其余切片必须重组新 `train_id` 并完整重跑 `G4–G7`；
  3. 明确输出 `SINGLE_CAUSE / INTERACTION_SET (ddmin) / MULTIPLE_FAILURES / INCONCLUSIVE`；同一根因试错超 30 分钟强制输出 `ACK(blocked)` 升级外环。

### Phase 6：独立双链复审、原子签收与 `feat/bridge-forward` 防漂移协议
- 至少两条独立审查链，其中一条须从原始 REQ/AOSP/参考观测独立重建断言；Track-C 与安全变更须具名人类安全 owner 签收；多仓通过单一不可变签名 `promotion_record` 原子晋级。
- **`origin/main` ↔ `feat/bridge-forward` 防漂移**：单向发布、强制回流；共享分支禁 `rebase/force-push/squash`；四项强不变量（`merge_base == main` ∧ `tested_sha == promoted_sha` ∧ `tested_tree == promoted_tree` ∧ `context_digest` 一致，`main_observed_at ≤ 15 min`）；`main` 推进立即判 `41 BASE_DRIFT` 与旧证据 `40 EVIDENCE_STALE`；连续 14 天未向 `main` 产有效发布候选自动冻结扩增新列车；发布须经 `release-candidate/<ID>` 跨板全量回归 + Operator 审批后 fast-forward 精确候选。

### Phase 7：紧急 Hotfix 通道、技术债治理、SLO 与 RFC 版本反哺
- **紧急 Hotfix**：优先触发 `Kill-Switch` 或回滚至签名最后已知良好制品；修复分支 `hotfix/<ID>` 仅从 `main` 拉出，合 `main` 后 4 小时内强制回流 `feat/bridge-forward`（期间阻断新列车），24 小时内补齐事故记录、逃逸用例与受影响证明撤销清单。
- **技术债与 SLO**：每次隔离、降级、风险接受与 flaky 强制登记 `DEBT-<ID>`（逾期阻断规模化列车）；看板并行展示逃逸密度、证据失效率、flaky 率、MTTR、回滚 RTO、behind 时长与真实设备可用率。
- **版本化反哺**：共性故障经 `RFC-<ID>` 增补模式或 `bridge_lint.py` 机械规则，经回归用例验证后递增版本发布。

---

## 3. 外部防伪门禁统一退出码规范（`0..127`）

退出码 `0` 是唯一可能允许当前子门通过的值；退出码、签名结果信封 `gate-result.json` 与 stdout 末行 `GATE_RESULT gate=<G> verdict=<V> exit_code=<N> result_sha256=<HEX>` 三者不一致即判 `91 RESULT_ENVELOPE_INVALID`。

| 退出码 | `reason_code` | 信封 `verdict` | 典型触发条件 |
|---:|---|---|---|
| **0** | `PASS` | `PASS` | 当前检查点全部必需项通过且签名与只追加序号有效 |
| **10** | `FAIL` | `FAIL` | 确定的契约、编译、安全、测试或回归违背 |
| **20** | `UNKNOWN` | `UNKNOWN` | 断言 `ABSENT/NOT_RUN`、未观察故障生效、二分 `INCONCLUSIVE` |
| **30 / 31** | `INVALID_INPUT` / `SCHEMA_VIOLATION` | `BLOCKED` | 输入非法、Schema 违背、4D/Rule 5/跨引用校验失败 |
| **32 / 33** | `EVIDENCE_MISMATCH` / `GATE_UNTRUSTED` | `BLOCKED` | 摘要/签名不符、预期源自 `BRIDGE_LOG` 或工具链验签失败 |
| **40 / 41 / 42** | `EVIDENCE_STALE` / `BASE_DRIFT` / `CONTEXT_DRIFT` | `BLOCKED` | 证据过期、`main` 领先候选或被测与待晋级上下文不一致 |
| **50 / 51 / 52** | `POLICY_DENIED` / `OWNERSHIP_VIOLATION` / `APPROVAL_MISSING` | `BLOCKED` | Track/Y4 违背、diff 越界或审批缺失/角色冲突 |
| **53 / 54 / 55** | `TEST_INSUFFICIENT` / `BUILD_UNREPRODUCIBLE` / `STALE_DOUBLE` | `BLOCKED` | 覆盖/样本不足、双建不一致或测试替身保真差分过期 |
| **60 / 61 / 62** | `DEVICE_UNHEALTHY` / `DEVICE_DIRTY` / `DEVICE_LOCK_TIMEOUT` | `BLOCKED` | 设备异常、清理残留隔离或同板锁租约/fencing 失败 |
| **70 / 80 / 81** | `DEPENDENCY_UNAVAILABLE` / `INFRA_ERROR` / `INFRA_TIMEOUT` | `UNKNOWN` | 远端依赖不可用、非产品基础设施故障或外层超时杀停 |
| **90 / 91 / 126 / 127** | `GATE_INTERNAL_ERROR` / `RESULT_ENVELOPE_INVALID` / `NOT_EXEC` / `MISSING` | `UNKNOWN` | 门禁自身崩溃、信封与退出码矛盾或工具缺失 |
