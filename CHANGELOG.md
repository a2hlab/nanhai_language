# Changelog — NanHai BridgeLanguage (`nanhai_language`)

本文件记录南海跨操作系统桥接形式语言（NanHai BridgeLanguage）、设计模式正本与工程开发流程规范的语义版本演进。既有冻结核心原件（`spec/frozen/`）保持逐字节只读，全部增强均通过递增语义版本号与迁移记录发布。

## [2.1.0] — 2026-12-03

### Major Restructuring (Closing Round 1 IEEE / Student / WMS-15 Findings)
- **三层递进、零重复贴表目录重构**：
  - `README.md` 重写为「10 分钟入门导读」：以单个贯穿案例（微信复制纯文本 → 备忘录粘贴）与 5 个直觉积木（合同 / 差异 / 接法 / 护栏 / 证据）切入，首页取消编号轰炸与重复规范表，首屏即给 `bridge_lint.py` 快速运行命令。
  - 拆分规范为严格单向推导的四卷：`spec/01-SCOPE-AND-BOUNDARIES.md` → `spec/02-BRIDGE-LANGUAGE.md` → `spec/03-DESIGN-PATTERNS.md` → `spec/04-FORMAL-FOUNDATIONS.md`；冻结原件集中归档于 `spec/frozen/`。
  - 全仓消除跨文件重复贴表：四轴与选型模板仅在 `spec/02-BRIDGE-LANGUAGE.md` 保留唯一规范源，其余文件统一引用。
- **三元边界公设与命名空间净化（`spec/01-SCOPE-AND-BOUNDARIES.md`）**：
  - 正式确立版本边界（`AOSP 17.0.0_r1 ↔ OpenHarmony 7.0.0.39`）、应用契约泛化边界（有限独立探针抽样 + 显式 `non_claims`）与硬件可移植性边界（`system_server` 逻辑层条件硬件无关，极少数图形/芯片/驱动相关项显式标注 `hardware_sensitive: true`）。
  - 彻底消除裸 `L` 编号跨层碰撞：合约层使用 `C1..C4`，风险等级使用 `R0..R4`，证据阶梯使用 `E0..E5`，物理部署载具使用 `V-*`；窗口层序统一写 `z-order` / `belowParent`，不再与安全区字母碰撞。
  - 彻底删除教学与规范中的无单位假精确小数（`-0.33 / +0.33`）。
  - 交付机读 69 项全局差异清单 `examples/differences-69.json`，明示 `W15 ⊂ D69`（WMS 15 + AMS 10 + PMS 12 + Widget/Clip/Share 10 + Notif/Sched/Data 10 + Media/Net/Storage 12 = 69）。
- **形式语言主干推导与 108 格合法谓词收敛（`spec/02-BRIDGE-LANGUAGE.md` & `spec/04-FORMAL-FOUNDATIONS.md`）**：
  - 明确 `(X, Y, Z, T)` 坐标为选定实现后的**派生剖面**而非前置唯一选型键；给出完整 108 格合法性分区与 `Legal(x, y, z, t, r, c)` 谓词（区分 24 个红区非法格、8 个 `X2+T0` 矛盾格、核心高频模板覆盖区与受控非模板合法路线），撤回未证明的穷尽性措辞。
  - 严格分离 `disposition` / `refusal_kind`（`SECURITY_SOVEREIGNTY` vs `CAPABILITY_ABSENT` vs `PLATFORM_DIFF_ACCEPTED`），解决 `X3/Z3` 混写问题。
  - 统一 LTS 符号表，明确 **7 道顶层门 / 8 个执行检查点**（`G4 = G4A ∧ G4B`）；分离 `evidence_level` 与 `verification_state`；将物理运行载具从“实例证据”迁回“实现部署层”；公理 4 补全“无共享宿主可变状态与无共享宿主配额”组合前提。
- **模式目录净化与 `P-06.S1` 独立归位（`spec/03-DESIGN-PATTERNS.md`）**：
  - 开篇先给「5 步选型决策树」，再给按问题检索的唯一模式目录；
  - 将违背 `P-06` 无状态不变量的原 `P-06.S1` 独立升格为 **`P-13`（拥有者驻留跨进程同步协调）**，保留 `P-06.S1` 为弃用别名；
  - 补全 `P-04.S1` 与 `P-07.S1` 的父不变量边界说明，厘清 `P-01/P-07`、`P-02/P-12`、`P-04/P-05`、`P-08/P-10.S1` 判别准则，并将 `HB-12` 移入独立验证测试床章节，同时重建机检闭环的 `P ↔ HB` 服务关系表。
- **工程流程与标杆文档补全（`process/`、`examples/wms/`、`docs/REBUTTAL_R1.md`）**：
  - 新增 `process/01-SRS-EXTRACTION-METHOD.md`（5 层一手真源 SRS 反向抽取流水线）；
  - 正式归档 `examples/wms/WMS-SRS.md` 与 `examples/wms/WMS-SDS.md`（升级至 v2.1.0 复检 **`15/15 FULL_FIT`**）；
  - 新增 `docs/REBUTTAL_R1.md` 逐条闭环追踪 Round 1 全部评审意见。
- **Schema 与 `bridge_lint.py` 4 项硬修复（实测 25/25 自测全绿）**：
  - 新增 `TEMPLATE_G: (X3, Y1|Y3, Z1|Z2, T0)`（非安全显式差异接受/能力缺席）；
  - 扩展 `TEMPLATE_C: (X2, Y1, Z1, T1|T2)`、`TEMPLATE_A: (X1, Y1|Y3, Z1, T0)`；
  - 新增 **Rule 5**：凡 `Z2`/`Y2`/`P-02`/`P-07.S1`/`P-12`/`HB-07` 强制检查 G7 包含 `UNEXPECTED_UID` 越权用例（实测以 `rc=31` 拦截红队 `callingUid` 缺失用例）；
  - 新增 `slice_group` 成对切片关联与 `hardware_sensitive` 字段及 `P-13`、`FALSIFIED_UNSUPPORTED ↔ X3` 双向机检。
- **全图形化、动画化单文件离线交互教科书（`docs/index.html`）**：
  - 升级为 **5 大可点击、可播放动画交互舞台**：① 1D→4D 双子塔连廊时空动画模拟器；② 5 积木一镜到底单案例动画（剪贴板 / WMS 双切换）；③ 交互式 5 步选型决策树发光动画；④ WMS 15 + AMS 10 + PMS 12 + 全量 69 项难题动画剧场与全景热力筛选；⑤ Batch Train + Auto-Bisect 故障二分动画与 7-Gate 交互计算器。

## [2.0.0] — 2026-12-03
- 发布首版完整形式规范、去重模式目录、正向开发流程 v2.0、Draft 2020-12 Schema、`bridge_lint.py` 与离线教科书 HTML。

## [0.1.0] — 2026-11-21
- 冻结核心原件：`GLOSSARY.md`、`THREE_ASPECTS.md`、`NINE_OPERATIONS.md`、`VOCABULARY.md`。
