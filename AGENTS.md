# AGENTS.md — NanHai BridgeLanguage (`a2hlab/nanhai_language`)

> **项目定位**：面向跨操作系统桥接（Cross-OS Bridging）领域的**理论引领者**与**工程实践引领者**。  
> 本仓库承载 NanHai BridgeLanguage 形式规范、设计模式正本、需求抽取方法、正向工程流程、JSON Schema 与离线校验工具链。任何人类协作者与自动化 Agent 在本仓库开展规范修订、模式演进、案例编撰或工具维护时，均须无条件遵守以下四大最高作业准则与不可逾越红线。

---

## 一、四大最高作业准则（Supreme Engineering Tenets）

### 1. 基于第一性原理（First Principles）
- **定义完备、严格正交、零重复**：全仓对同一核心概念（四轴实现剖面、模板预设、命名空间、符号表）只维护**唯一规范源（Single Normative Source）**，其余文档仅通过显式引用或机器派生生成，严禁多处复制贴表导致语义分叉。
- **SRS（WHAT）与 SDS（HOW）严格分离**：需求规格说明书只陈述外部可观察契约、允许面与拒收面、安全红线、非功能预算与独立验收判据，严禁混入设计模式编号、源码惯用法或适配层内部实现细节。
- **反对维度堆砌与二手臆测**：一切接口行为、错误码、权限约束与宿主能力判断，必须追溯至一手源码、CTS 契约或实测神谕；严禁凭 API 同名猜测能力等价，严禁在 1D–4D 之外虚构冗余维度。

### 2. 基于严密逻辑推理（Rigorous Logical Deduction）
- **显式假设与完整推导链**：任何公理、模式特化关系、批量组合定理或门禁传播规则，必须明示前置假设（例如多切片安全组合须满足无共享宿主可变状态与无共享宿主配额）、精确推导链与失效反例边界；无法证明充要性或穷尽性的结论必须诚实降格为限定性工程准入规则。
- **双视角独立对抗审稿**：重大规范演进须同时接受「学术形式审稿（严查公理闭合、正交性、覆盖分母与特化继承）」与「一线工程读者审稿（严查认知负载、唯一叶选型决策树与可操作性）」双视角独立对抗检验，逐条在 `docs/REBUTTAL_R1.md` / `docs/REBUTTAL_R2.md` 等追踪表中闭环。
- **机检规则先于口头承诺**：凡声明为“强制规则”的约束（如 `Y4` 禁入批量、`Z3` 必配 `X3` 拒收、模式驱动最小 `T2`、可计算 `realization_digest`/`context_digest`、双向 `G4` 与双向 `P↔HB` 覆盖、`Z2/Y2/HB-07` 必配 `UNEXPECTED_UID` 越权用例），必须在 `schemas/` 与 `tools/bridge_lint.py` 中实现可重复执行的正/负例自动化拦截。

### 3. 基于第一性原理实验（First-Principles Empirical Verification）
- **实证为终极裁判**：设计期推演（Phase I）仅具前置证伪与准入资格，绝不能替代运行期实证（Phase II）；真机结论必须由零私有依赖的纯标准探针（`HB-12`）、独立双神谕对照、同机三配置回归（`A/B/C × native/apps/performance + A'`）与证实生效（`fault_observed=true`）的故障注入共同裁决。
- **证据单调性与范围诚实**：严格分离证据强度（`E0..E5`）与验证状态（`UNVERIFIED / PARTIALLY_VERIFIED / VERIFIED`），结论强度永不得高于实际证据强度；硬件敏感切片必须显式声明 `hardware_sensitive: true` 并按机型独立取证；未测形态与未测场景强制写入 `non_claims`。
- **实验反哺理论正本**：每当真实子系统建模（如 WMS-15）或真机实测暴露出模板缺口或门禁漏拦时，必须诚实披露覆盖缺口（如 `PARTIAL_FIT / DEFINITION_GAP`），通过版本化修订补齐 Schema 与校验器，再以回归测试验证 100% 闭环。

### 4. AI Agent 时代的并行多方案赛马与第一实践择优（Design Swarm & Architecture Swarm）
- **反对传统瀑布式空等**：面对存在显著架构不确定性的关键子系统或高难桥接切片，严禁陷入“必须把纸面需求与设计文档全部论证完毕才允许写一行代码”的瀑布僵局。
- **受控对照并行赛马（Controlled Swarm Exploration）**：通过 **Design Swarm / Architecture Swarm** 在互相隔离的 Git worktree 中并行生成 **2–4 个正交候选架构**及其最小可运行原型（Spike / PoC），**必须严格遵守受控对照协议**：所有候选共享同一份冻结 `REQ-<ID>.yaml`、同一份零私有依赖 `HB-12` 独立探针 APK、同一台锁定参照机/目标机与相同时间/算力预算；以**第一实践客观实测数据**（宿主补丁与 TCB 成本、双神谕行为一致度、p95 时延与 PSS 内存、故障注入残留）向架构师呈现横向对照。胜出方案对 `G2` 最小侵入的证明明确界定为**候选集相对最小（Candidate-Set-Relative Minimality）**，不虚称遍历了全局无限设计空间。
- **双态节拍与反例归档**：严格执行「**探索期 Swarm 受控赛马实证 → 裁决期依第一实践择优 → 集成期补全冻结 SRS/SDS 与 7 门 / 8 检查点门禁**」双态节拍；淘汰的候选原型在隔离探索分支归档为反例证据，**绝不污染 `feat/bridge-forward` 主干**。

---

## 二、不可逾越的仓库红线（Non-Negotiable Rules）

1. **冻结原件只读**：严禁修改 `spec/frozen/{GLOSSARY,THREE_ASPECTS,NINE_OPERATIONS,VOCABULARY}.md` 逐字节内容（`GLOSSARY.md` SHA-256 前缀恒为 `96e11349d40fee04`）；一切演进通过外围规范递增语义版本完成。
2. **公开仓库卫生门禁（Public Hygiene Gate）**：严禁提交任何内网/公网 IP、个人用户名或本机绝对路径、内部主机名、个人邮箱/凭证或真实物理设备序列号；统一使用逻辑路径与占位符（如 `<BUILD_HOST>`、`<ANDROID_REF_DEVICE>`、`<OH_TARGET_DEVICE>`），且提交前须经正则全仓扫描确认零泄漏。
3. **专业行文与符号洁净**：正文禁用口语化词汇与未定义缩写；严禁裸 `L` 编号跨层混用，严格遵守唯一命名空间：`C1..C4`（合约层）、`R0..R4`（风险级）、`E0..E5`（证据阶梯）、`V-*`（物理载具）、`SG-1..SG-5`（WMS 全局安全护栏）、`G1..G7`（7 道顶层认证门）、`P-01..P-13`（架构模式）、`PMS-01..PMS-12`（包管理差异）与 `z-order`（窗口层序）。
4. **交付前四项硬自检**：任何提交进入 `main` 前，必须实测全绿通过：
   - `python3 tools/bridge_lint.py --selftest`（全量正反例 PASS）；
   - 若修改 `docs/index.html`，提取内嵌 `<script>` 运行 `node --check` 确认 `rc=0`；
   - 更新并运行 `shasum -a 256 -c MANIFEST.sha256` 确认全部跟踪文件校验通过；
   - 执行公开仓库脱敏 `rg` 扫描确认零敏感信息。
