# Round 1 评审意见逐条修改闭环追踪表（REBUTTAL_R1）

> **版本**：`v2.1.0` ｜ **覆盖审稿来源**：
> 1. **Kimi-IEEE 编委审稿（Round 1）**：24 条缺陷（`K-R1-01..24`：10 P0 / 12 P1 / 2 P2）；
> 2. **Kimi-Student 读者审稿（Round 1）**：20 条缺陷（`S-R1-01..20`：7 P0 / 11 P1 / 2 P2）；
> 3. **WMS-15 实证检验盲区**：6 项实证缺口（`GAP-1..6`：3 P0 / 2 P1 / 1 P2）；
> 4. **Codex-IEEE 编委审稿（`r1-codex-ieee.md`）**：于本版构建时尚未落盘，将在落盘后补充增补行并同步复检。

---

## 一、Kimi-IEEE 审稿意见逐条闭环（24/24 条）

| 编号 | 级别 | 核心缺陷摘要 | v2.1.0 精确修复落位 | 机检/复核状态 |
|---|---|---|---|---|
| **K-R1-01** | P0 | 四轴不互斥、多值无优先级 | `spec/02-BRIDGE-LANGUAGE.md` §2.2 & §4.2：分离 `disposition`/`refusal_kind`，确立 `Y` 主落点优先级（`Y4>Y2>Y3>Y1`），澄清 `X/Z/T` 边界 | `CLOSED` |
| **K-R1-02** | P0 | 108 格无合法全表，A–F 仅覆 11 格 | `spec/02-BRIDGE-LANGUAGE.md` §4.3–4.4：给出完整 108 格分区（24 红区非法 + 8 `X2+T0` 矛盾 + 18 模板 A–G + 58 条件合法 `NON_TEMPLATE_LEGAL`），撤回穷尽性宣称 | `CLOSED` (`POS-07`, `NEG-18`) |
| **K-R1-03** | P0 | 现有模式产生模板外合法路线 | `spec/02-BRIDGE-LANGUAGE.md` §4.4 + `tools/bridge_lint.py`：扩展 `TEMPLATE_A` 支持 `Y1\|Y3`、`TEMPLATE_C` 支持 `T1\|T2`、新增 `TEMPLATE_G` 与 `NON_TEMPLATE_LEGAL` | `CLOSED` (`POS-04..07`) |
| **K-R1-04** | P0 | 69/15 无机读清单与集合关系 | 新增 `examples/differences-69.json` + `spec/01-SCOPE-AND-BOUNDARIES.md` §2：明示 $W_{15} \subset D_{69}$（15+10+12+10+10+12=69） | `CLOSED` |
| **K-R1-05** | P0 | 宏观四类到微观坐标缺映射律 | `spec/02-BRIDGE-LANGUAGE.md` §1–2：确立四类为 `Difference` 派生诊断视图，与 `Realization` 呈多对多约束关系，坐标为实现后派生剖面 | `CLOSED` |
| **K-R1-06** | P0 | 跨文件 A–F 漂移与 `P-HB` 服务矩阵冲突 | 删除所有重复副本，四轴与模板仅留 `spec/02-BRIDGE-LANGUAGE.md` 单一规范源；`spec/03-DESIGN-PATTERNS.md` §3.3 重建 `Serves(HB, P)` 闭环并在 `bridge_lint.py` Rule 7 强检 | `CLOSED` (`NEG-22`) |
| **K-R1-07** | P0 | 能力缺失、残差与安全拒收混为 `X3/Z3` | 拆分 `disposition` 与 `refusal_kind`，区分 `TEMPLATE_F (Z3/SECURITY_SOVEREIGNTY)` 与 `TEMPLATE_G (Z1\|Z2/CAPABILITY_ABSENT\|PLATFORM_DIFF_ACCEPTED)` | `CLOSED` (`POS-04`, `NEG-19`) |
| **K-R1-08** | P0 | `T` 坐标与安全页退让/G7 义务矛盾 | `TEMPLATE_C` 扩展至 `T1\|T2`；`bridge_lint.py` 区分 `T1`（必含死亡/重启）与 `T2`（必含死亡/重启 + 抢占/安全页/撤权/TTL） | `CLOSED` (`POS-05`, `NEG-15`) |
| **K-R1-09** | P0 | `P-06.S1` 违背父不变量；变体缺继承证明 | 将原 `P-06.S1` 正式独立升格为 **`P-13`（拥有者驻留跨进程同步协调）**（`P-06.S1` 作弃用别名）；在 `spec/03` §2.3 补齐 `P-03.S1/.S2`、`P-04.S1`、`P-07.S1`、`P-10.S1` 父不变量审计 | `CLOSED` |
| **K-R1-10** | P0 | “一切结构收敛于 12 模式”缺完备性证明 | `spec/03-DESIGN-PATTERNS.md` 明确撤回穷尽宣称，改称可扩展工程目录，允许无模式简单纯查表（`arch_patterns: []`）与 RFC 扩展 | `CLOSED` (`POS-06`) |
| **K-R1-11** | P1 | LTS 符号跨文件不一致、复合语义不全 | `spec/04-FORMAL-FOUNDATIONS.md` §1 建立全仓唯一符号表并补全复合 LTS 迁移语义；`README.md` 不再另建数学三元组 | `CLOSED` |
| **K-R1-12** | P1 | 可观测精化与 7-Gate 之间缺少界定 | `spec/04-FORMAL-FOUNDATIONS.md` §1.1 明确 7-Gate 为有界上下文工程保证谓词，不冒充无限环境数学充分条件 | `CLOSED` |
| **K-R1-13** | P1 | 九式“最小代数”未证明、模式线性串倒置 | `spec/02` §3 改称“九个规范处置算子”，以带守卫和失败边的操作图取代假线性链，修正 `P-10` 为“先探测再仲裁再返回” | `CLOSED` |
| **K-R1-14** | P1 | 模式对职责交叉 | `spec/03-DESIGN-PATTERNS.md` §2.2 新增 5 组易混模式对互斥判别准则表（`P-01/P-07`、`P-02/P-12`、`P-04/P-05`、`P-08/P-10.S1`、`P-06/P-13`） | `CLOSED` |
| **K-R1-15** | P1 | `HB` 层级不纯（`HB-12` 实为验证测试床） | `spec/03-DESIGN-PATTERNS.md` §3 将 `HB-01..HB-11` 收敛为源码 Cookbook，`HB-12` 独立迁出至 §3.2 验证测试床 | `CLOSED` |
| **K-R1-16** | P1 | 四层“继承”混合组合/实例化/验证 | `spec/04-FORMAL-FOUNDATIONS.md` §3 改写为合约组合图：`C1 ∧ C2 → REQ → Instantiate(C3) → C4 Realization → Obligations → Evidence` | `CLOSED` |
| **K-R1-17** | P1 | 物理部署载具错归实例证据层 | `spec/01` §4 & `spec/03` §4 将 `V-*` 物理载具正式划归**实现部署层**，证据层仅保存其摘要与观测事实 | `CLOSED` |
| **K-R1-18** | P1 | 文法未表达 `coords_4d`、`template` 等字段 | `spec/04-FORMAL-FOUNDATIONS.md` §5 更新完整 EBNF 与 `schemas/*.schema.json` 1:1 对齐 | `CLOSED` |
| **K-R1-19** | P1 | `build` 证据阶越级允许 `HOST_VERIFIED`；7/8 混称 | `spec/04` §4 明确 **7 道顶层门 / 8 个执行检查点**，新增 `BUILD_VERIFIED` 与 `DEVICE_PARTIAL`，`bridge_lint.py` 强制 `build` 不可宣称 `HOST_VERIFIED` | `CLOSED` (`NEG-21`) |
| **K-R1-20** | P1 | 公理 4 缺组合前提、“守恒”词义不精确 | `spec/04` §2 公理 4 补全五项显式前提（含**无共享宿主可变状态**与**无共享宿主配额争用**）并降格为有界组合准入定理 | `CLOSED` |
| **K-R1-21** | P1 | 遗留未定义术语与裸 `L` 编号跨层碰撞 | `spec/01` §3 确立唯一互不重叠命名空间（`C1..C4` / `R0..R4` / `E0..E5` / `V-*` / `z-order`），删除导论中未展开的旧术语 | `CLOSED` |
| **K-R1-22** | P1 | 规范数据源重复且无冲突优先级 | `spec/01` 顶部声明唯一冲突优先级（`frozen > spec/01..04 > process > README`），全仓消除重复表 | `CLOSED` |
| **K-R1-23** | P2 | `source_only / unverified` 斜杠复合标签 | Schema 与全文拆分 `evidence_level`（`E1..E5`）与 `verification_state`（`UNVERIFIED / PARTIALLY_VERIFIED / VERIFIED`） | `CLOSED` |
| **K-R1-24** | P2 | 绝对化措辞与隐喻先于证明 | 全文统稿清理未证绝对化宣称与叠加比喻，统一使用克制严谨的工程与学术表述 | `CLOSED` |

---

## 二、Kimi-Student 审稿意见逐条闭环（20/20 条）

| 编号 | 级别 | 读者痛点摘要 | v2.1.0 精确改造落位 | 状态 |
|---|---|---|---|---|
| **S-R1-01** | P0 | README 首页编号轰炸、不见案例 | `README.md` 重写为「5 分钟剪贴板贯穿案例 + 5 个直觉积木 + 三层阅读分工」，全部编号后移 | `CLOSED` |
| **S-R1-02** | P0 | 假精确小数 `-0.33/+0.33` | 全仓文档与 HTML 彻底删除无单位小数，仅保留离散分类码与直觉镜头 | `CLOSED` |
| **S-R1-03** | P0 | 两份模板表漂移 | 删去重复表，仅在 `spec/02` 保留唯一规范源，并由 `bridge_lint.py` 校验 | `CLOSED` |
| **S-R1-04** | P0 | 缺从用户动作到代码与证据的完整单案例 | `README.md` §1 与 HTML 舞台 2 完整贯通「微信复制→备忘录粘贴」五积木 + 最小伪代码 + 独立双神谕 | `CLOSED` |
| **S-R1-05** | P0 | 7-Gate 与 8 检查点计数打架 | 全仓统一为「**7 道顶层门、8 个必过检查点（`G4 = G4A ∧ G4B`）**」 | `CLOSED` |
| **S-R1-06** | P0 | 裸 `L` 编号一物多名 | 统一命名空间：`C1..C4`、`R0..R4`、`E0..E5`、`V-*` | `CLOSED` |
| **S-R1-07** | P0 | 多对多表却宣称“查表唯一落位” | 改称“坐标用于派生机检与筛选，决策树与问题签名用于定选”，`spec/03` 首屏给出 5 步选型决策树 | `CLOSED` |
| **S-R1-08** | P1 | 宏观比喻过多 | 收敛为统一双子塔语境，去除冗余比喻叠加 | `CLOSED` |
| **S-R1-09** | P1 | `Z` 同时指安全区与窗口层序 | 窗口一律写 `z-order` / `belowParent` / `overlayLayer=9000`，不再与安全区 `Z1..Z3` 混淆 | `CLOSED` |
| **S-R1-10** | P1 | `X3` 混写残差与拒收 | 拆出 `disposition` 与 `refusal_kind` 两个明确字段 | `CLOSED` |
| **S-R1-11** | P1 | `T2` 捆绑多种时序问题 | `spec/02` §4.2 明确 `T1/T2` 对应的具体 G7 故障义务并在 HTML 舞台 1 逐场景动画演示 | `CLOSED` |
| **S-R1-12** | P1 | 模板 F 强绑 `Y1` | `TEMPLATE_F` 扩展至 `Y1\|Y3`，且动态拒收可通过 `NON_TEMPLATE_LEGAL` 合法记录 | `CLOSED` |
| **S-R1-13** | P1 | 数学符号跨文档换皮 | 数学与形式化统一收敛至 `spec/04` 唯一符号表 | `CLOSED` |
| **S-R1-14** | P1 | “完全正交”未讲清真实依赖 | 明确“合约驱动设计、设计决定部署与风险、证据验证上下文”的真实依赖链 | `CLOSED` |
| **S-R1-15** | P1 | “0 宿主补丁”误导低侵入 | `P-01` 明确并列标注“0 源码补丁，但新增跨 UID 高 TCB 系统守护” | `CLOSED` |
| **S-R1-16** | P1 | `P-10` 箭头顺序反直觉 | 修正为 `PROJ(host_probe) -> ARB(level) -> {full: ADAPT \| absent: NULL}` | `CLOSED` |
| **S-R1-17** | P1 | 证据等级/验证状态/门禁混写 | 拆分为独立字段并给出单调对照表（`spec/04` §4） | `CLOSED` |
| **S-R1-18** | P1 | 缩写与高密度源码阻塞阅读 | `HB` 改写为「触发症状 → 最小落法 → 红队反例」按需 Cookbook 形态 | `CLOSED` |
| **S-R1-19** | P2 | 宣传性语气过重 | 全文改为中性、客观的工程规范与教学表述 | `CLOSED` |
| **S-R1-20** | P2 | 快速开始太晚、ID 喧宾夺主 | `README.md` 第一屏给命令行快速开始；`spec/03` 按问题导向标题与决策树检索 | `CLOSED` |

---

## 三、WMS-15 实证盲区闭环（6/6 项 → `15/15 FULL_FIT`）

| 盲区编号 | 级别 | 实证暴露缺陷 | v2.1.0 落位修复 | 实测验证 |
|---|---|---|---|---|
| **GAP-1** | P0 | 缺非安全 `X3/Z1` 差异接受/能力缺席模板 | 新增 `TEMPLATE_G: (X3, Y1\|Y3, Z1\|Z2, T0)` | `POS-04`, `POS-08` PASS |
| **GAP-2** | P0 | `TEMPLATE_C` 锁死 `T1`、`TEMPLATE_A` 锁死 `Y3` | 扩展 `TEMPLATE_C: (X2,Y1,Z1,T1\|T2)`、`TEMPLATE_A: (X1,Y1\|Y3,Z1,T0)` | `POS-05`, `POS-06`, `POS-08` PASS |
| **GAP-3** | P0 | `bridge_lint.py` 漏拦 `W3-03` 缺失 `callingUid` (`CASE-3C`) | 新增 **Rule 5**：`Z2/Y2/P-02/P-07.S1/P-12/P-13/HB-07` 强检 G7 `UNEXPECTED_UID` | `NEG-17` 以 `rc=31` 硬拦截 |
| **GAP-4** | P1 | 混合切片无成对关联原语 | `req-card.schema.json` 新增 `slice_group` | Schema + `WMS-SDS.md` §4.5 |
| **GAP-5** | P1 | 缺 `FALSIFIED_UNSUPPORTED ↔ X3` 双向机检 | `bridge_lint.py` Rule 6 强检 | `NEG-20` PASS |
| **GAP-6** | P2 | `P-04` 漏挂 `TEMPLATE_B/C` | `spec/02` §4.4 与 `spec/03` 同步补全 | `POS-08` 15/15 `FULL_FIT` |

---

## 四、Codex-IEEE Round 1 评审吸收状态
- `draft/ieee-review-r1/r1-codex-ieee.md` 与 `draft/ams-pms-22-bridge-architecture.md` 截至 `v2.1.0` 本次构建时尚在后台生成未落盘；落盘后将由外环统筹增量合入本追踪表并同步进入 Round 2 复审。
