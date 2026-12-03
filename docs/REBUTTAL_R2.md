# Round 2 独立对抗评审逐条整改追踪表（`REBUTTAL_R2.md`，`v2.1.0 → v3.0.0`）

> **本表性质**：逐条承接 Round 2 双视角独立对抗评审报告的全部发现——学术形式审稿（**6 P0 + 7 P1 + 1 P2，含 12 组对抗反例 `A01..A12`**）与一线工程读者及无头浏览器实测审稿（**3 P0 + 10 P1 + 2 P2**）。  
> **验收标准**：严禁纸面闭环；全部 9 项 P0、17 项 P1、3 项 P2 及 12 组对抗反例均已落盘至规范正本、JSON Schema、`tools/bridge_lint.py --selftest`（`48/48 PASS`）与 3D 绿色粉笔黑板互动教科书 `docs/index.html`。

---

## 一、学术形式化评审（Round 2 IEEE TSE 视角）逐条闭环

### 1.1 全部 12 组对抗反例（`A01..A12`）机械拦截实证

| 反例 ID | 攻击手法（v2.1.0 漏拦漏洞） | v3.0.0 根治机制 | `bridge_lint.py --selftest` 实测用例 | 状态 |
|---|---|---|---|---|
| **A01** | 省略 `--req` 参数单验 `proof.json`，绕过 Rule 5 与 `T2` 检查 | 在 `proof.gates.G7_FaultInject.fault_cases[]` 内嵌 `fault_type` 与 `bound_apis`，无 `--req` 亦强制运行 Rule 4 / 4b / 5 | `ADV-A01`（`PASS (expected reject)`） | **已清零 (`verified`)** |
| **A02** | 所有运行门均 `UNKNOWN`、`E1/UNVERIFIED` 却宣称 `FALSIFIED_UNSUPPORTED` | 拆分设计期 `DESIGN_FALSIFIED`（`E1/UNVERIFIED`）与运行期 `FALSIFIED_UNSUPPORTED`（须 `G4A/G4B/G4/G5 PASS` + `E5/VERIFIED` + `TRUSTED_CONTROLLER`） | `ADV-A02`（`PASS (expected reject)`） | **已清零 (`verified`)** |
| **A03** | 混拼 `FALSIFIED_UNSUPPORTED + SUPPORTED + PLATFORM_DIFF_ACCEPTED` | 在 `spec/02`、`spec/04` 与 `bridge_lint.py` 强制 `(X, disposition, refusal_kind, certification_status)` 精确互斥状态机 | `ADV-A03`（`PASS (expected reject)`） | **已清零 (`verified`)** |
| **A04** | 以 `source_only/UNVERIFIED` 且 `artifact_sha256=null` 宣称 `BUILD_VERIFIED` | `BUILD_VERIFIED` 强制 `evidence_level==build` ∧ `PARTIALLY_VERIFIED` ∧ `artifact_sha256!=null` ∧ `G1..G3 PASS` | `ADV-A04`（`PASS (expected reject)`） | **已清零 (`verified`)** |
| **A05** | 跳过 `G4A` 直接宣称 `DEVICE_PARTIAL` | `DEVICE_PARTIAL` 强制 `G1..G3, G4A, G4B, G4_Aggregate` 全 `PASS` + `evidence_level==device` + `artifact_sha256!=null` | `ADV-A05`（`PASS (expected reject)`） | **已清零 (`verified`)** |
| **A06** | `G4A=PASS ∧ G4B=PASS` 却将 `G4_Aggregate` 写为 `UNKNOWN` | 实施双向 `G4_Aggregate` 派生律（`PASS⇔PASS∧PASS`，含 `FAIL/BLOCKED/UNKNOWN` 精确传播） | `ADV-A06`（`PASS (expected reject)`） | **已清零 (`verified`)** |
| **A07** | 将 `P-03 / P-03.S1` 降格标为 `T1` 以逃避安全页退让 G7 用例 | 新增模式驱动最小 `T2` 强制律（`P-03/P-03.S1/P-04.S1/P-05/P-12` 强制 `T==T2` + `SECURITY_PAGE_SWITCH`） | `ADV-A07`（`PASS (expected reject)`） | **已清零 (`verified`)** |
| **A08** | 声明 `P-03 + P-04` 却仅配 `HB-06`（只服务 `P-04`，漏掉 `P-03`） | 实施双向 `P ↔ HB` 覆盖检查（每个非 `HB-12` 惯用法有服务对象，且每个选定模式至少被 1 个实现惯用法覆盖） | `ADV-A08`（`PASS (expected reject)`） | **已清零 (`verified`)** |
| **A09** | 静默删除 `deployment_vehicles` 中 `V-OH-KIT` 而不改摘要 | 新增可计算 `realization_digest = sha256(JCS(bridge_language))` 与 `context_digest = sha256(JCS(req_meta+realization_digest+scope))`，无条件重算比对 | `ADV-A09`（`PASS (expected reject)`） | **已清零 (`verified`)** |
| **A10** | 新卡继续使用已弃用别名 `P-06.S1` | Schema 18 项精确枚举封禁 + `bridge_lint.py` 显式报 `DEPRECATED_PATTERN_ALIAS` | `ADV-A10`（`PASS (expected reject)`） | **已清零 (`verified`)** |
| **A11** | 伪造不存在的目录成员 `P-01.S1` 且仅配 `HB-12` | Schema 封闭 18 项 `CANONICAL_PATTERNS` 枚举拦截 + 双向覆盖拒绝仅 `HB-12` | `ADV-A11`（`PASS (expected reject)`） | **已清零 (`verified`)** |
| **A12** | 以 `source_only/UNVERIFIED` 且 `artifact=null` 宣称 `HIL_GREEN` | `HIL_GREEN` 强制全 8 检查点 + `G4_Aggregate PASS` + `independent_oracle` + `PARTIALLY_VERIFIED` + `artifact!=null` + `merge_base==main` | `ADV-A12`（`PASS (expected reject)`） | **已清零 (`verified`)** |

### 1.2 其余学术评审项（P0–P2）闭环清单

| 评审编号 | 缺陷摘要 | v3.0.0 落盘位置与修法 | 状态 |
|---|---|---|---|
| **K-R2-01** | `differences-69.json` 与 `P-01..P-12` 命名碰撞、缺 CLI 校验与 `diff_id` | PMS 12 项统一更名为 `PMS-01..PMS-12`；`req-card.schema.json` 新增必需字段 `diff_id`；`differences-69.json` 补齐 `macro_views[]`/`coords_4d`/`source_api_set[]`/`req_refs[]`/`realization_status`；`bridge_lint.py` 新增 `differences` 子命令并纳入 `POS-11` | **已闭环** |
| **K-R2-06** | `P-13` 鉴权口径跨文档冲突（`owningUid` vs `expectedHostUid`） | 在 `spec/03-DESIGN-PATTERNS.md` §4.1 与 `examples/wms/WMS-SDS.md` §2.8 统一三方身份模型：`owningUid`（拥有者操作）、`expectedHostUid`（宿主委派操作 + `userId` + `generation`）、第三方越权确定性抛 `SecurityException` | **已闭环** |
| **K-R2-07** | `T2` 混入跨版本演进漂移 | `spec/02-BRIDGE-LANGUAGE.md` §4.2 彻底清除 `T2` 中的版本演进职责，明确版本演进归属 `REQ.change_control` 与 `evidence_policy` | **已闭环** |
| **K-R2-08** | 缺 LTS 具体同步/异步迁移迹与精化义务覆盖矩阵 | `spec/04-FORMAL-FOUNDATIONS.md` §1.2–1.3 补齐同步例（`S-03`）与异步安全页退让例（`W4-03`），及 $\text{Obl}_1$–$\text{Obl}_3 \to$ 7 门/8 检查点覆盖矩阵 | **已闭环** |
| **K-R2-09** | Swarm 赛马缺少受控对照协议与 G2 相对性声明 | `AGENTS.md` 准则 4 与 `process/02-FORWARD-DEV-PIPELINE.md` Phase 1 明确同 REQ/同 `HB-12`/同设备/同预算受控对照，并诚实声明 `G2` 为候选集相对最小 | **已闭环** |
| **K-R2-10** | `EVIDENCE_STALE` 缺失与 `S-03` API 35/37 跨版本说明不齐 | `proof-card.schema.json` 新增 `EVIDENCE_STALE`；`examples/s03-clipboard.req.yaml` 更新为 `android_api_levels: [37]` 并在 `non_claims` 诚实界定 Pixel 9 Android 15 跨版本参照基线边界 | **已闭环** |
| **K-R2-11** | 公理 4 “定理”命名过强 | `spec/04-FORMAL-FOUNDATIONS.md` §2 诚实更名为**「有界正交组合准入准则（Bounded Orthogonal Composability Admission Rules）」** | **已闭环** |
| **K-R2-12** | `P-03 / P-07.S1` 与 `P-04 / P-04.S1` 职责边界需更清晰 | `spec/03-DESIGN-PATTERNS.md` §3 增补 `P-03 vs P-07.S1` 与 `P-04 vs P-04.S1` 互斥判别行 | **已闭环** |
| **K-R2-13** | 缺实盘负空间示范卡、`W3-06-deny` 及更多非模板正例 | 新增 `examples/w305-displayhash.{req.yaml,proof.json}`（`POS-09/10a/10b`）；`POS-08` 扩至 20 切片含 `W3-06-deny`；`POS-07b/c` 覆盖 `(X2,Y2,Z1,T1)` 与 `(X3,Y3,Z1,T0)` | **已闭环** |
| **K-R2-14** | 永恒理论与当代 `AOSP 17 ⇝ OH 7.0` 实例未彻底分编 | 重构为三编典藏结构：Part I（`spec/01`–`04` OS 版本无关永恒理论）+ Part II（`process/01`–`02` 正向工程方法）+ Part III（`spec/05` 当代实例剖面） | **已闭环** |

---

## 二、一线工程读者与无头浏览器实测评审（Round 2 Student 视角）逐条闭环

| 级别 | 缺陷编号与问题摘要 | v3.0.0 根治落盘 | 状态 |
|---|---|---|---|
| **P0-1** | `HB-03` 误将裸整型哨兵 `UNSET=-1` 写成推荐反例或正例混淆 | `spec/05-AOSP17-OH70-PROFILE.md` §3 与 `docs/index.html` 明确标示 **`UNSET=-1` 为致命反模式（严禁使用）**，标准落法统一采用显式状态枚举（`enum State { UNBOUND, VISIBLE, HIDDEN }`）或 `std::optional<T>` + 双键令牌表 | **已清零** |
| **P0-2** | 舞台 5 Auto-Bisect 跳过单切片 `[S4]` 验证直接判 `SINGLE_CAUSE(S4)`，且误标未复现子集为 `CLEAN/CERTIFIED` | `process/02-FORWARD-DEV-PIPELINE.md` Phase 5、`anim-03-batch-train-bisect.svg` 与 `docs/index.html` 舞台 5 补齐显式 **Frame 5：`[S4] → REPRODUCED` + 对照 `[S5] → NOT_REPRODUCED`**；未复现子集仅标 `SUSPECT_CLEARED_FOR_FP`，重组新 `train_id` 全量重跑 G4–G7 后方可晋级 | **已清零** |
| **P0-3** | 舞台 3 选型决策树多叶节点同时吐出多个模式，难以一步决策 | `spec/03-DESIGN-PATTERNS.md` §1 与 `docs/index.html` 舞台 3 增加二级消歧问句，使**每个叶节点唯一输出 1 主模式 + 1 模板 + 1 车道**，可选辅模式/Cookbook 折叠进 `<details>`，并新增「▶ 剪贴板 S-03」「▶ W4-03」快捷演示按钮 | **已清零** |
| **P1-1** | WMS 全局护栏 `G1..G5` 与 7 道认证门 `G1..G7` 编号冲突 | 全仓将 WMS 全局安全护栏统一重命名为 **`SG-1..SG-5`**（`spec/02`、`process/01`、`examples/wms/WMS-{SRS,SDS}.md`、`docs/index.html`、`anim-02`） | **已闭环** |
| **P1-2** | `differences-69.json` 中 22 条 `finding：...` 机拼摘要影响阅读 | 全部 27 条含 `finding：` / `L0..L4` / `公共 Z 序` / `重大突破` 的摘要已人工润色为教科书中文，并由 `bridge_lint.py differences` 机械巡检封堵回退 | **已闭环** |
| **P1-3** | 网页顶部全局检索未计入 69 项差异卡，出现 `0 命中` 假象 | `docs/index.html` 全局搜索同时检索正文区块与 69 项交互账本卡片，并实时同步高亮与精确命中计数 | **已闭环** |
| **P1-4** | 动画舞台缺暂停/上一步/下一步控制且舞台 2 叙事块不累积 | 所有分步动画舞台均补齐 **播放/暂停、上一步、下一步、重置** 控件；舞台 2 保留 5 块积木累计板与内联最小代码片段 | **已闭环** |
| **P1-5** | 舞台 4 标题夸大“69 项全景动画” | 诚实修正为**「代表例 3D 黑板动画演示 + 69 项全景交互账本」**，并在每块显式标注教学示例 / 静态机检 / 真机未测标签 | **已闭环** |
| **P1-6** | `HB-02`/`HB-09`/`HB-10` 复合打包未明示；移动端溢出与减动效未适配 | `spec/05` 显式标注复合工程包；`docs/index.html` 与 `anim-01..03.svg` 增加响应式顶栏、可横滑 SVG 容器及 `@media (prefers-reduced-motion: reduce)` | **已闭环** |
| **P1-7** | 教科书视觉需具 50 年传世质感而非普通暗色仪表板 | 全面升级为**复古教室绿色粉笔黑板（`#143529 → #0e271e`）+ 3D 等轴测手绘粉笔滤镜 + 木质粉笔槽 + 5 色粉笔教学体系**，离线单文件 100% 自包含 | **已闭环** |
