# 第 3 章　四维正交失配空间与形式化桥接语言
## 4D Mismatch Space and the Formal Bridge Language

> **教学彩版锚点**：本章对应 3D 绿色粉笔黑板教学彩版 **`Plate 04`**（《108 格全分区立方体与四重完备性总锁链》，本章聚焦左半区 108 格分区与九式操作图，第 4 章聚焦右半区四重完备总锁链）。
> **理论定位**：本章隶属第一卷（50 年纯理论不变量），严格遵循唯一主干规范源定义，完全独立于具体商业操作系统版本与机型。本章全部形式化定义、分区闭合证明与代数定律均标注 **`[AXIOMATIC_PROOF]`**。

---

## 3.0 核心命题与边界声明 `[AXIOMATIC_PROOF]`

前两章确立了跨操作系统桥接的本体论原语（第 1 章）与正确性语义/主权边界（第 2 章）。然而，在面对真实操作系统的数千条系统调用与框架接口时，仅靠抽象的标记迁移系统（LTS）尚不足以支撑大规模团队协作与自动化机械审查：工程师需要一门**精确、无歧义、可静态校验的形式化桥接语言**，将每一条源侧契约需求无损映射到可审计的工程坐标、处置状态机与规范操作图上。

**本章核心命题（Proposition 3.0）** `[AXIOMATIC_PROOF]`：跨操作系统桥接语言服从**自顶向下唯一推导链（Top-Down Derivation Chain）**——即**合约驱动设计、设计派生坐标、证据验证设计**。在这一链条中，必须严格区分三个正交结构层：
1. **本体失配四维（1D–4D Ontological Dimensions）**：审视异构系统本质矛盾的四个渐进认知镜头；
2. **四轴正交工程坐标 $(X, Y, Z, T)$ 与 108 格闭合分区**：由已选实现路线派生的离散机检坐标空间，通过严格互斥算术分区实现自动拒收非法架构；
3. **处置—拒收正交状态机与九式规范算子代数**：彻底解耦“支持与否”与“拒收原因”，并以封闭的带守卫操作图（OperationGraph）表达一切跨界转换逻辑。

**唯一命名空间声明（Namespace Isolation）**：为防止跨层编号碰撞引发机械校验歧义，本形式语言强制隔离六套全局命名空间：`C1..C4`（合约组合层次）、`R0..R4`（工程风险级别）、`E0..E5`（证据强度五阶）、`V-*`（物理部署载具）、`SG-1..SG-5`（安全主权护栏）与 `z-order`（窗口绘制层序，严禁与安全隔离轴 `Z1..Z3` 混用裸字母 `Z`）。

---

## 3.1 本体失配四维（1D–4D Ontological Dimensions） `[AXIOMATIC_PROOF]`

将源系统 $\mathcal{X}$ 与宿主系统 $\mathcal{Y}$ 抽象为两座并立的系统塔楼，单条契约接口的桥接即是在两塔之间架设一条受控连廊。从系统本质矛盾出发，任何跨操作系统桥接问题都必须依次经过**四个不可再分且两两正交的本体维度**审查（严禁引入伪精确小数维度，亦不另造所谓“第 5 维”——7 门 / 8 检查点门禁属于连廊出入口的外部验收关口，而非失配空间维度）：

1. **1D · 机制原语维度（Mechanism Primitives）**：
   - **核心问题**：跨界调用的原子机制载体是什么？是否需要在桥接层维持跨调用辅助状态 $S_{\mathcal{B}}$，抑或因原语绝对缺席而应当显式拒收？
   - **本体焦点**：对应调用参数编解码、错误码映射、无状态直译与有界状态承接的分界。
2. **2D · 生命周期状态机维度（Lifecycle State Machines）**：
   - **核心问题**：桥接实体驻留于何种架构层次与爆炸半径域？其创建、挂靠、父子归属、异步回调与销毁状态机如何与宿主实体对齐？
   - **本体焦点**：解决跨进程实体生存期错位、孤儿句柄、进程骤死后的状态同步回收（如 `DeathRecipient` 双向闭合）。
3. **3D · 策略权限与主权维度（Policy, Permissions & Sovereignty）**：
   - **核心问题**：跨界通道是否跨越 UID/进程信任边界？是否触碰宿主原生控制流或不可让渡安全主权红线？
   - **本体焦点**：强制划分绿区（零触碰）、蓝区（受控 ACL/窄门与跨 UID 强鉴权）与红区（主权不可让渡硬拒收）。
4. **4D · 组合拓扑与资源调度维度（Composition Topology & Resource Scheduling）**：
   - **核心问题**：在调用发生后的连续时间轴与并发多切片拓扑中，当面临安全页动态抢占、动态撤权、限时租约到期、宿主服务重启或共享资源配额竞争时，系统如何保持无死锁、无泄漏与零延迟退让？
   - **本体焦点**：统摄动态时序退让、TTL 自愈、全局锁序与多切片组合非干涉约束。

表 3-1 建立了经典五类失配集合 $\mathcal{M}(\mathcal{X},\mathcal{Y})$ 与本体 1D–4D 维度及派生工程坐标 $(X,Y,Z,T)$ 之间的结构映射：

| 本体维度 | 审视的系统本质矛盾 | 主要承接的失配类型 $\mathcal{M}$ | 派生工程坐标轴 | 典型失效模式 |
|---|---|---|---|---|
| **1D · 机制原语** | 原语同构性、桥态必要性与可适配性边界 | `Technical`, `Signature` | **$X \in \{X_1, X_2, X_3\}$** | 哨兵值混叠（如未设态 `UNSET` 与合法负值混同）、静默假成功 |
| **2D · 生命周期状态机** | 架构落点爆炸半径、跨进程归属与状态机同步 | `Behavioral`, `Technical` | **$Y \in \{Y_1, Y_2, Y_3, Y_4\}$** | 过度侵入宿主内核、进程骤死后孤儿句柄与僵尸状态泄漏 |
| **3D · 策略权限与主权** | 信任域跨越、身份防伪造与主权不可让渡边界 | `Semantic` | **$Z \in \{Z_1, Z_2, Z_3\}$** | 困惑代理人提权、原生控制流污染、软件伪造硬件信任根 |
| **4D · 组合拓扑与资源调度** | 异步时序、安全页抢占、超时回滚与并发组合 | `Behavioral`, `QoS`, `Semantic` | **$T \in \{T_0, T_1, T_2\}$** | 支付/密码安全页被遮挡、异步事务永久挂起、AB-BA 跨界死锁 |

---

## 3.2 四轴正交工程坐标 $(X, Y, Z, T)$ 与 108 格全分区闭合定理 `[AXIOMATIC_PROOF]`

### 3.2.1 四轴唯一离散枚举与机械硬规则

在自顶向下推导链的第 6 步，工程师根据选定的架构模式与实现路线派生离散四元组 $(X, Y, Z, T)$。为保证正交性与机械可判定性，四轴的取值集合严格冻结如下（特别声明：跨版本演进治理独立归属 `REQ.change_control` 与 `evidence_policy`，**彻底从运行期时间轴 `T` 中剥离**，消除轴语义污染）：

1. **跨界路线轴 $X \in \{X_1, X_2, X_3\}$（$|X| = 3$）**：
   - `X1`（无状态直译）：桥接层无跨调用持久化或会话状态（$S_{\mathcal{B}} = \varnothing$）；
   - `X2`（有界状态桥）：桥接层维护受容量硬顶与代际约束的有界状态（$S_{\mathcal{B}} \neq \varnothing$）；
   - `X3`（显式拒收或平台差异接受）：不执行正向能力转译，确定性路由至负空间拒收或显式差异契约。
2. **架构落点轴 $Y \in \{Y_1, Y_2, Y_3, Y_4\}$（$|Y| = 4$）**：
   - 当一条复杂切片涉及多层协作时，按**爆炸半径降序**取主落点：$Y_4 \succ Y_2 \succ Y_3 \succ Y_1$；
   - `Y1`：进程内适配或父窗口局部渲染子树（最小爆炸半径，零跨 UID 边界）；
   - `Y3`：调用宿主公开官方子系统通道、官方 NDK 或标准系统服务（宿主零源码补丁）；
   - `Y2`：跨进程私有能力链或独立跨进程身份/引用/代际账本 $D_{\mathcal{B}}$（跨越 UID 边界，强制触发 **Rule 5**）；
   - `Y4`：宿主公共内核或核心系统服务受控窄门禁增强（最高维护与升级风险，严禁 `ZERO_PATCH` 与低风险快车道 `TRACK_B`）。
3. **主权隔离轴 $Z \in \{Z_1, Z_2, Z_3\}$（$|Z| = 3$）**：
   - `Z1`（绿区）：宿主零源码修改且不引入新增跨 UID 或窄门权限边界；
   - `Z2`（蓝区）：涉及安装期声明式白名单 ACL、宿主窄门禁或跨进程身份边界（强制触发 **Rule 5** 要求 `G7` 包含 `UNEXPECTED_UID` 攻击注入）；
   - `Z3`（红区）：源侧请求触及宿主不可让渡安全主权红线（如静默撤锁、硬件信任根伪造、默认桌面强劫、跨用户越权诊断），强制约束 $Z = Z_3 \implies X = X_3 \land \text{refusal\_kind} = \texttt{SECURITY\_SOVEREIGNTY}$。
4. **运行期时序与动态轴 $T \in \{T_0, T_1, T_2\}$（$|T| = 3$）**：
   - `T0`：单次无状态同步调用，调用结束即无后续生命周期挂钩；
   - `T1`：含异步回调或跨调用句柄/订阅绑定，强制要求 `G7` 包含 `PROCESS_KILL` 或 `SERVICE_RESTART` 联合回收验证；
   - `T2`：涉及动态安全页零延迟抢占退让、限时租约 TTL 自愈或宿主服务重启恢复，强制要求 `G7` 同时包含死亡/重启用例 **且** 包含 `SECURITY_PAGE_SWITCH | PERMISSION_REVOKE | TIMEOUT_TTL`。此外，遵循**模式驱动最小时间轴 `T2` 强制律**：凡选用 `P-03 / P-03.S1 / P-04.S1 / P-05 / P-12` 之一者，必须声明 $T = T_2$ 并验证 `SECURITY_PAGE_SWITCH`。

### 3.2.2 定理 3.1：108 格全分区闭合定理（108-Cell Exact Partition Closure Theorem） `[AXIOMATIC_PROOF]`

**定理 3.1** `[AXIOMATIC_PROOF]`：设工程坐标笛卡尔积空间为 $\mathcal{G} = X \times Y \times Z \times T$，则其总基数为：

$$|\mathcal{G}| \;=\; |X| \times |Y| \times |Z| \times |T| \;=\; 3 \times 4 \times 3 \times 3 \;=\; 108$$

将 $\mathcal{G}$ 划分为如下四个子集：
- **分区 I（主权红区永久非法格）**：$\mathcal{G}_{\text{I}} = \{(x,y,z,t) \in \mathcal{G} \mid z = Z_3 \land x \in \{X_1, X_2\}\}$；
- **分区 II（状态—时序逻辑矛盾格）**：$\mathcal{G}_{\text{II}} = \{(x,y,z,t) \in \mathcal{G} \mid x = X_2 \land t = T_0 \land z \in \{Z_1, Z_2\}\}$；
- **分区 III（七套高频标准模板预设 `TEMPLATE_A`–`TEMPLATE_G`）**：$\mathcal{G}_{\text{III}} = \bigcup_{k \in \{A,B,C,D,E,F,G\}} \mathcal{T}_k$，其中各模板展开定义如表 3-2 所示；
- **分区 IV（条件合法非模板格 `NON_TEMPLATE_LEGAL`）**：$\mathcal{G}_{\text{IV}} = \mathcal{G} \setminus (\mathcal{G}_{\text{I}} \cup \mathcal{G}_{\text{II}} \cup \mathcal{G}_{\text{III}})$。

则 $\{\mathcal{G}_{\text{I}}, \mathcal{G}_{\text{II}}, \mathcal{G}_{\text{III}}, \mathcal{G}_{\text{IV}}\}$ 构成 $\mathcal{G}$ 的一个**严格互斥且穷尽闭合的数学分区（MECE Partition）**，满足精确基数恒等式：

$$|\mathcal{G}_{\text{I}}| + |\mathcal{G}_{\text{II}}| + |\mathcal{G}_{\text{III}}| + |\mathcal{G}_{\text{IV}}| \;=\; 24 + 8 + 18 + 58 \;=\; 108$$

| 模板预设 | 展开 4D 元组集合 $\mathcal{T}_k$ | 格数 $|\mathcal{T}_k|$ | 典型工程语义 | 强制机械校验规则 |
|---|---|---:|---|---|
| **`TEMPLATE_A`** | $\{(X_1, y, Z_1, T_0) \mid y \in \{Y_1, Y_3\}\}$ | 2 | 无状态直译（进程内查表或公开官方通道只读） | `ZERO_PATCH`、`TRACK_B` |
| **`TEMPLATE_B`** | $\{(x, Y_3, z, T_1) \mid x \in \{X_1, X_2\},\; z \in \{Z_1, Z_2\}\}$ | 4 | 官方跨子系统异步委派与订阅生命周期绑定 | `T1` 死亡回收；`Z2` 触发 Rule 5 |
| **`TEMPLATE_C`** | $\{(X_2, Y_1, Z_1, t) \mid t \in \{T_1, T_2\}\}$ | 2 | 父窗局部渲染下沉、负 `z-order` 硬件挖洞与安全页撤显 | `T1` 清理；`P-03/P-03.S1` 强制 `T2` + 安全页 |
| **`TEMPLATE_D`** | $\{(X_2, Y_2, Z_2, t) \mid t \in \{T_1, T_2\}\}$ | 2 | 跨进程私有能力链（`P-07.S1`）、跨进程同步协调（`P-13`）或 $D_{\mathcal{B}}$ | `Y2/Z2` 强制 Rule 5 `UNEXPECTED_UID` + `T1/T2` |
| **`TEMPLATE_E`** | $\{(X_2, y, Z_2, T_2) \mid y \in \{Y_3, Y_4\}\}$ | 2 | 窄门禁复用与动态租约抢占退让自愈 | `Y4` 禁 `TRACK_B/ZERO_PATCH`；`Z2` Rule 5；`T2` 抢占 |
| **`TEMPLATE_F`** | $\{(X_3, y, Z_3, T_0) \mid y \in \{Y_1, Y_3\}\}$ | 2 | 不可让渡安全主权红线前置证伪与显式拒收 | `Z3 -> X3`、`SECURITY_SOVEREIGNTY`、负例探针 |
| **`TEMPLATE_G`** | $\{(X_3, y, z, T_0) \mid y \in \{Y_1, Y_3\},\; z \in \{Z_1, Z_2\}\}$ | 4 | 非安全红线的能力缺席或显式平台差异接受 | `CAPABILITY_ABSENT \| PLATFORM_DIFF_ACCEPTED`；`Z2` Rule 5 |

### 完整证明 `[AXIOMATIC_PROOF]`

分四步验证基数、两两互不相交性（Pairwise Disjointness）与全域覆盖闭合：

1. **分区 I 基数**：条件 $z = Z_3 \land x \in \{X_1, X_2\}$ 对 $y \in \{Y_1,Y_2,Y_3,Y_4\}$（4 种）与 $t \in \{T_0,T_1,T_2\}$（3 种）无限制，故 $|\mathcal{G}_{\text{I}}| = 2 \times 4 \times 1 \times 3 = 24$。依第 2 章定理 2.1（安全主权不可让渡定理），此 24 格永久非法，机械校验器返回硬错误 `rc=31`。
2. **分区 II 基数与 $\mathcal{G}_{\text{I}} \cap \mathcal{G}_{\text{II}} = \varnothing$**：条件 $x = X_2 \land t = T_0 \land z \in \{Z_1, Z_2\}$ 中，$z \neq Z_3$ 保证与 $\mathcal{G}_{\text{I}}$ 严格无交；$y$ 有 4 种取值，$z$ 有 2 种取值，故 $|\mathcal{G}_{\text{II}}| = 1 \times 4 \times 2 \times 1 = 8$。逻辑矛盾在于：$X_2$ 断言存在跨调用状态（$S_{\mathcal{B}} \neq \varnothing$），而 $T_0$ 断言单次调用即止、无需跨调用清理与死亡回收，二者在逻辑上不可同时成立，故永久非法（`rc=31`）。
3. **分区 III 内部两两不相交、与 $\mathcal{G}_{\text{I}} \cup \mathcal{G}_{\text{II}}$ 不相交及精确基数**：
   - *与 $\mathcal{G}_{\text{I}}$ 无交*：七套模板中仅 `TEMPLATE_F` 含 $z = Z_3$，而 `TEMPLATE_F` 严格限定 $x = X_3 \notin \{X_1, X_2\}$，故 $\mathcal{G}_{\text{III}} \cap \mathcal{G}_{\text{I}} = \varnothing$；
   - *与 $\mathcal{G}_{\text{II}}$ 无交*：含 $x = X_2$ 的模板为 `TEMPLATE_B`（$t = T_1$）、`TEMPLATE_C`（$t \in \{T_1, T_2\}$）、`TEMPLATE_D`（$t \in \{T_1, T_2\}$）与 `TEMPLATE_E`（$t = T_2$），均满足 $t \neq T_0$，故 $\mathcal{G}_{\text{III}} \cap \mathcal{G}_{\text{II}} = \varnothing$；
   - *七套模板两两互不相交证明*：按判别轴分组检查：
     - $x = X_3$ 组仅含 `TEMPLATE_F`（$z = Z_3$）与 `TEMPLATE_G`（$z \in \{Z_1, Z_2\}$），由 $z$ 轴严格分离，且与 $x \in \{X_1, X_2\}$ 的 `A..E` 严格分离；
     - `TEMPLATE_A`（$t = T_0$）与 `TEMPLATE_B..E`（$t \in \{T_1, T_2\}$）由 $t$ 轴严格分离；
     - `TEMPLATE_B`（$y = Y_3, t = T_1$）、`TEMPLATE_C`（$y = Y_1$）、`TEMPLATE_D`（$y = Y_2$）与 `TEMPLATE_E`（$y \in \{Y_3, Y_4\}, t = T_2$）中：`C` 与 `D` 由 $y \in \{Y_1\}, \{Y_2\}$ 互相分离且与 `B, E`（$y \in \{Y_3, Y_4\}$）分离；而 `B`（$t = T_1$）与 `E`（$t = T_2$）由 $t$ 轴严格分离。
   - 因此七套模板两两互不相交，其并集基数为精确算术和：
     $$|\mathcal{G}_{\text{III}}| \;=\; 2 + 4 + 2 + 2 + 2 + 2 + 4 \;=\; 18$$
4. **分区 IV 基数与全域闭合**：由于 $\mathcal{G}_{\text{I}}, \mathcal{G}_{\text{II}}, \mathcal{G}_{\text{III}}$ 为 $\mathcal{G}$ 的两两不相交子集，补集 $\mathcal{G}_{\text{IV}} = \mathcal{G} \setminus (\mathcal{G}_{\text{I}} \sqcup \mathcal{G}_{\text{II}} \sqcup \mathcal{G}_{\text{III}})$ 与前三者两两不相交且并集等于全集 $\mathcal{G}$，精确基数为 $|\mathcal{G}_{\text{IV}}| = 108 - 24 - 8 - 18 = 58$。证毕。 $\blacksquare$

**认识论诚实声明**：定理 3.1 所证明的是离散坐标空间的**完备分类记账与非法架构硬过滤闭合**；落入分区 IV（58 格 `NON_TEMPLATE_LEGAL`）并不意味着架构自动安全，而是必须显式填写 `non_template_justification` 并通过全部机械硬规则（Rule 1–8）与外部实证门禁（`G1..G7`）。

```mermaid
flowchart TD
  Root["4D Engineering Space G = X x Y x Z x T (3 x 4 x 3 x 3 = 108 Cells)"] --> P1["Partition I: Sovereignty Red-Zone Illegal (24 Cells, Z=Z3 and X in {X1,X2}, rc=31)"]
  Root --> P2["Partition II: State-Time Contradiction (8 Cells, X=X2 and T=T0 and Z in {Z1,Z2}, rc=31)"]
  Root --> P3["Partition III: 7 Canonical Templates A-G (18 Cells, Pairwise Disjoint)"]
  Root --> P4["Partition IV: Conditional Legal NON_TEMPLATE_LEGAL (58 Cells, Rules 1-8 + Justification)"]
  P3 --> TA["TEMPLATE_A (2): X1, Y1|Y3, Z1, T0"]
  P3 --> TB["TEMPLATE_B (4): X1|X2, Y3, Z1|Z2, T1"]
  P3 --> TC["TEMPLATE_C (2): X2, Y1, Z1, T1|T2"]
  P3 --> TD["TEMPLATE_D (2): X2, Y2, Z2, T1|T2"]
  P3 --> TE["TEMPLATE_E (2): X2, Y3|Y4, Z2, T2"]
  P3 --> TF["TEMPLATE_F (2): X3, Y1|Y3, Z3, T0"]
  P3 --> TG["TEMPLATE_G (4): X3, Y1|Y3, Z1|Z2, T0"]
```

**图 3-1**　四轴正交工程空间 108 格精确分区闭合树 `[AXIOMATIC_PROOF]`。

---

## 3.3 `disposition` 与 `refusal_kind` 正交分离状态机 `[AXIOMATIC_PROOF]`

早期跨系统兼容工程中一个高频致命缺陷，是将“是否支持该接口（处置结果）”与“为何拒绝该接口（拒收机理）”压平为单一枚举，导致安全主权红线拒收与普通能力缺席或平台差异接受混作一谈，甚至在设计审图阶段就冒充实机负例验证终态。

为此，本形式语言在需求侧语义三分（$\mathbf{Allow} \sqcup \mathbf{Degrade} \sqcup \mathbf{Refuse}$）与机检模式层之间建立精确同构，并严格正交分离两个字段：
- **处置结果字段 `disposition`** $\in \{\texttt{SUPPORTED},\; \texttt{PARTIAL\_RESIDUAL},\; \texttt{REJECTED}\}$：
  - `SUPPORTED` 对应需求语义 $\mathbf{Allow}$（完整正向支持，残差为空或可忽略）；
  - `PARTIAL_RESIDUAL` 对应需求语义 $\mathbf{Degrade}$（带显式披露残差 $\Delta_C$ 的受控可用）；
  - `REJECTED` 对应需求语义 $\mathbf{Refuse}$（显式拒收或平台差异接受，不执行正向能力转译）。
- **拒收机理字段 `refusal_kind`** $\in \{\texttt{NONE},\; \texttt{SECURITY\_SOVEREIGNTY},\; \texttt{CAPABILITY\_ABSENT},\; \texttt{PLATFORM\_DIFF\_ACCEPTED}\}$：仅在 `disposition == REJECTED` 时取非 `NONE` 值，精确区分主权红线拒收、底层能力绝对缺席与经架构裁决接受的平台行为差异。

### 精确互斥状态机与机械不变量

四元组 $(X,\; \texttt{disposition},\; \texttt{refusal\_kind},\; \texttt{certification\_status})$ 必须服从以下三条布尔不变量与表 3-3 的状态迁移真值表：

$$\begin{aligned}
\text{(INV-D1)} &\quad X \in \{X_1, X_2\} \;\Longleftrightarrow\; \texttt{disposition} \in \{\texttt{SUPPORTED}, \texttt{PARTIAL\_RESIDUAL}\} \land \texttt{refusal\_kind} = \texttt{NONE} \\
\text{(INV-D2)} &\quad X = X_3 \;\Longleftrightarrow\; \texttt{disposition} = \texttt{REJECTED} \land \texttt{refusal\_kind} \neq \texttt{NONE} \\
\text{(INV-D3)} &\quad Z = Z_3 \;\Longrightarrow\; X = X_3 \land \texttt{disposition} = \texttt{REJECTED} \land \texttt{refusal\_kind} = \texttt{SECURITY\_SOVEREIGNTY}
\end{aligned}$$

| 业务语义类别 | $X$ 轴 | `disposition` | `refusal_kind` | 设计期认证态 (`E1/UNVERIFIED`) | 运行期已证终态 (`E5/VERIFIED`) |
|---|---|---|---|---|---|
| **完整正向支持（$\mathbf{Allow}$）** | `X1 \| X2` | `SUPPORTED` | `NONE` | `SPEC_APPROVED` | `CERTIFIED_WITHIN_SCOPE` |
| **显式残差降级（$\mathbf{Degrade}$）** | `X1 \| X2` | `PARTIAL_RESIDUAL` | `NONE` | `SPEC_APPROVED` | `CERTIFIED_WITHIN_SCOPE` |
| **平台差异接受（$\mathbf{Refuse}$ 子类）** | `X3` | `REJECTED` | `PLATFORM_DIFF_ACCEPTED` | `SPEC_APPROVED` | `CERTIFIED_WITHIN_SCOPE`（须行为确认） |
| **能力缺席负空间（$\mathbf{Refuse}$ 子类）** | `X3` | `REJECTED` | `CAPABILITY_ABSENT` | `DESIGN_FALSIFIED` | `FALSIFIED_UNSUPPORTED`（须 `G5 PASS` 负例探针） |
| **主权安全红线拒收（$\mathbf{Refuse}$ 子类）** | `X3` | `REJECTED` | `SECURITY_SOVEREIGNTY` | `DESIGN_FALSIFIED` | `FALSIFIED_UNSUPPORTED`（须 `G5 PASS` 负例探针） |

表 3-3 的关键设计在于彻底封堵两类对抗绕过（`A02 / A03`）：首先，安全主权拒收与普通能力缺席无法互相伪装；其次，设计审图期对负空间切片最高只能授予 `DESIGN_FALSIFIED`（`E1 / UNVERIFIED`），绝不允许跳过真机负例探针（`G5 PASS`）直接宣称已实证终态 `FALSIFIED_UNSUPPORTED`（`E5 / VERIFIED`）。

---

## 3.4 九式规范处置算子与操作图代数闭包（9-Op Calculus） `[AXIOMATIC_PROOF]`

在确定需求失配、处置与拒收策略后，如何以结构化且可审计的方式表达桥接转换器 $\mathcal{B} = (\tau_{\text{req}}, \rho_{\text{resp}}, \delta_{\text{fail}})$ 的内部计算图？本形式语言定义**九式规范处置算子集合** $\mathcal{O}_9$，并将其组织为带守卫边、主路边、失败边与清理边的**规范操作图（OperationGraph）**。

### 3.4.1 九式规范处置算子定义表

令算子集 $\mathcal{O}_9 = \{\texttt{PASS}, \texttt{SHIM}, \texttt{PROJ}, \texttt{ADAPT}, \texttt{PROXY}, \texttt{PORT}, \texttt{NULL}, \texttt{SPAWN}, \texttt{ARB}\}$。每个算子在复合状态空间 $(S_{\mathcal{B}}, S_{\mathcal{Y}})$ 上的语义角色与闭合约束如表 3-4 所示：

| 算子符号 | 英文原语 | 语义角色 | 对 $(S_{\mathcal{B}}, S_{\mathcal{Y}})$ 的迁移语义 | 强制失败与清理边约束 |
|---|---|---|---|---|
| **透传** | `PASS` | 数据路由 | 双侧同构原值恒等传递（$S_{\mathcal{B}}$ 不变） | 值域越界须抛同形参数异常（如 `IllegalArgumentException`） |
| **垫片** | `SHIM` | 入口承接 | 保持 $\mathcal{X}$ 侧类/方法/描述符调用形态 | 切断启动期自举递归；下游不可达严禁返假成功 |
| **读投影** | `PROJ` | 事实读取 | 从 $\mathcal{Y}$ 权威服务只读投影生成 $\mathcal{X}$ 视图 | 显式标注权威源与失效条件；安全路径严禁陈旧缓存 |
| **适配** | `ADAPT` | 协议转换 | 参数、枚举、哨兵、对象与错误码双向确定性转换 | 逐参数声明去向与允许残差 $\Delta_C$；错误映射确定闭合 |
| **桥代行** | `PROXY` | 责任承接 | 在 $S_{\mathcal{B}}$ 内承担 $\mathcal{Y}$ 缺席的有界局部状态 | 必须绑定容量硬顶 $K_{\max}$ 与 `owner`，禁止膨胀为第二内核 |
| **移植** | `PORT` | 行为重建 | 在进程隔离边界内纯逻辑重建 $\mathcal{X}$ 算法/行为 | 附版本差异说明与独立源神谕 $\mathcal{O}_{\mathcal{X}}^{\text{native}}$ 对照 |
| **空对象** | `NULL` | 负空间闭合 | 返回 $\mathcal{X}$ 同形空值或抛出标准拒收异常（$\bot_C$） | 与成功/暂态失败严格区分；写拒收留机读诊断标签 |
| **桥生** | `SPAWN` | 资源创建 | 创建跨界协作句柄、令牌、图层或会话记录 | 强制绑定 `owner`、`generation`、有限 TTL 与死亡回收边 |
| **冲突仲裁** | `ARB` | 守卫裁决 | 当 $\mathcal{X}/\mathcal{Y}$ 约束冲突或鉴权判定时按优先级分流 | 宿主安全红线恒最高优先；不可裁决一律 Fail-Closed 至 `NULL` |

### 3.4.2 操作图定义与代数闭包定理

**定义 3.1（带守卫规范操作图 / Guarded OperationGraph）** `[AXIOMATIC_PROOF]`：
一张合法的桥接操作图是一个有限有向标号图 $G = (V, v_{\text{in}}, E_{\text{main}}, E_{\text{fail}}, E_{\text{clean}}, \ell)$，其中：
- $V$ 为有限节点集，$v_{\text{in}} \in V$ 为唯一入口节点（通常标注为 `SHIM` 或 `ARB`）；
- $\ell : V \to \mathcal{O}_9$ 将每个节点映射至九式算子之一；
- $E_{\text{main}}$ 为主路控制/数据流边，$E_{\text{fail}}$ 为异常/拒收闭合边（终结于 `NULL` 节点），$E_{\text{clean}}$ 为异步清理与死亡回收边（用于所有含 `SPAWN` 或 `PROXY` 的图，保证状态归零）。

**定理 3.2（九式操作图代数闭包与三条组合工程律）** `[AXIOMATIC_PROOF]`：
令 $\mathfrak{G}(\mathcal{O}_9)$ 为全部满足主权守卫与失败/清理闭合的合法操作图集合。定义三种图组合算子：顺序串联（$G_1 \mathbin{;} G_2$）、仲裁分支（$\texttt{ARB}(g) \mathbin{?} G_1 \mathbin{:} G_2$）与生命周期清理挂接（$G \triangleright_{\text{clean}} C$）。则 $\mathfrak{G}(\mathcal{O}_9)$ 满足以下三条代数律：

1. **非生成闭包律（Non-Generation Closure Law）**：对任意 $G_1, G_2 \in \mathfrak{G}(\mathcal{O}_9)$，其串联、分支与清理挂接结果仍属于 $\mathfrak{G}(\mathcal{O}_9)$，即节点标号像集恒满足 $\ell(V(G_1 \circ G_2)) \subseteq \mathcal{O}_9$，组合绝不衍生第十个未登记原语或越界模式编号（`P-01..P-13` 闭集不变）；
2. **安全吸收律（Security Absorption Law）**：令 $\bot_{\text{sec}} \in \mathfrak{G}(\mathcal{O}_9)$ 表示由 `ARB(sovereignty) -> NULL(SecurityException)` 构成的红区拒收子图。在顺序组合与分支短路语义下，$\bot_{\text{sec}}$ 构成**无条件左吸收零元**；且对于任意**无宿主副作用的纯守卫/只读前缀** $G_{\text{pure}}$（满足执行前后 $s'_{\mathcal{Y}} = s_{\mathcal{Y}}$），满足**受限右吸收律**：
   $$\bot_{\text{sec}} \mathbin{;} G \;=\; \bot_{\text{sec}}, \qquad G_{\text{pure}} \mathbin{;} \bot_{\text{sec}} \;=\; \bot_{\text{sec}} \quad (\text{当且仅当 } G_{\text{pure}} \text{ 无宿主状态写副作用})$$
   若前缀 $G_1$ 已经提交了宿主状态修改（$s'_{\mathcal{Y}} \neq s_{\mathcal{Y}}$），则 $G_1 \mathbin{;} \bot_{\text{sec}}$ 不能逆向抹消已产生的宿主副作用，因而 $G_1 \mathbin{;} \bot_{\text{sec}} \neq \bot_{\text{sec}}$；这从代数上强制规定：**一切主权与鉴权 `ARB` 守卫必须前置在所有宿主写迁移边之前**（确保触发 $\bot_{\text{sec}}$ 时恒有 $s'_{\mathcal{Y}} = s_{\mathcal{Y}}$）；
3. **身份单调律（Identity Monotonicity Law）**：令 $\preceq_{\text{id}}$ 为主体权限偏序格，对操作图中任意有向边 $e = (u, v) \in E_{\text{main}} \cup E_{\text{fail}} \cup E_{\text{clean}}$，其入口绑定身份 $\mathrm{id}(u)$ 与出口有效身份 $\mathrm{id}(v)$ 满足单调不增关系：
   $$\forall e = (u, v) \in E(G),\quad \mathrm{id}(v) \;\preceq_{\text{id}}\; \mathrm{id}(u)$$
   即原始调用者身份在操作图流转与异步转发中只能被绑定验证或收窄降权，绝不可丢失或提权。

**证明**：
- *律 1*：三种图组合操作仅合并有限节点集并添加有向边（至多引入新 `ARB` 分支节点，而 $\texttt{ARB} \in \mathcal{O}_9$），故新图标号集合为原标号集合之并集，仍为 $\mathcal{O}_9$ 子集；且若 $G_1, G_2$ 的每条 `SPAWN`/`PROXY` 路径均存在终结于状态清空的清理边，则合并图中对应路径仍继承原清理边或经 $\triangleright_{\text{clean}}$ 闭合，故封闭于 $\mathfrak{G}(\mathcal{O}_9)$。
- *律 2*：依据复合 LTS 的 Fail-Closed 拒收 SOS 规则（第 2 章 §2.1.1），一旦前置 `ARB` 节点判定触发 $\bot_{\text{sec}}$，控制流经 $E_{\text{fail}}$ 立即直达 `NULL` 出口并中止后续图 $G$ 求值，故 $\bot_{\text{sec}} \mathbin{;} G = \bot_{\text{sec}}$ 无条件成立且 $G$ 中任何宿主写操作皆不可达；对于无宿主副作用的纯守卫/只读前缀 $G_{\text{pure}}$，执行 $G_{\text{pure}}$ 后宿主态保持 $s_{\mathcal{Y}}$ 不变，继而进入 $\bot_{\text{sec}}$ 输出同一拒收终态且 $s'_{\mathcal{Y}} = s_{\mathcal{Y}}$，故受限右吸收 $G_{\text{pure}} \mathbin{;} \bot_{\text{sec}} = \bot_{\text{sec}}$ 成立（若前缀含已提交宿主写副作用则可观测状态已改变，故右吸收必须限定于无副作用前缀）。
- *律 3*：检查 $\mathcal{O}_9$ 九个算子的局部身份语义——`PASS/SHIM/PROJ/ADAPT/PORT/NULL` 均不改变调用者主体；`ARB` 仅过滤拒绝非法主体；`SPAWN` 与 `PROXY` 强制记录不可篡改的 `owner = callingUid` 并遵循三方身份模型。对路径长度归纳即得任意路径上有效权限单调不增。证毕。 $\blacksquare$

**严格学术声明（闭包 vs 最小独立性）** `[AXIOMATIC_PROOF]`：定理 3.2 证明了 $\mathcal{O}_9$ 在规范操作图组合下构成**代数封闭体系**；本专著刻意保持严谨克制——在尚未提供九式之间两两不可互相表达的形式化独立性证明（Independence Proof）之前，不将其轻率宣称为“最小正交代数基”，而精准定名为**九个规范处置算子（Nine Canonical Operations）**。

```mermaid
flowchart LR
  In["Source Call x (with callingUid)"] --> Shim["SHIM: Entry Contract Binding"]
  Shim --> Arb["ARB: Sovereignty, ACL and Identity Guard"]
  Arb -->|"Sovereignty / Auth Denied (bot_sec)"| NullSec["NULL: Fail-Closed Exception / Empty (s'_Y = s_Y)"]
  Arb -->|"Stateless Path (X1)"| Adapt1["ADAPT / PROJ / PASS"]
  Arb -->|"Bounded Stateful Path (X2)"| Spawn["SPAWN: Handle + Owner + Generation + TTL"]
  Spawn --> Proxy["PROXY: Bounded State S_B (|S_B| <= K_max)"]
  Proxy --> Adapt2["ADAPT / PORT: Host Primitive Invocation"]
  Adapt1 --> Out["Observable Result (mod Delta_C)"]
  Adapt2 --> Out
  Adapt2 -->|"Host Error / Timeout"| NullErr["NULL: Deterministic Error Closure"]
  Proxy -->|"PROCESS_KILL / SECURITY_PAGE_SWITCH"| Clean["Cleanup Edge: Zero Residual State & Release Fence"]
```

**图 3-2**　九式规范处置算子的带守卫操作图（OperationGraph）与安全吸收/清理闭合拓扑 `[AXIOMATIC_PROOF]`。

---

## 3.5 构造性反例与失效边界 `[AXIOMATIC_PROOF]`

### 反例 3.1（状态—时序矛盾格反例：$(X_2, Y_2, Z_2, T_0)$ 隐式泄漏与僵尸句柄） `[AXIOMATIC_PROOF]`

- **前置条件**：某跨进程能力链切片在实现上维护了跨调用会话映射表 $S_{\mathcal{B}} \neq \varnothing$（属于 $X_2$）并跨越应用与桥接守护进程的 UID 边界（属于 $Y_2, Z_2$），但设计者为逃避 `T1/T2` 强制要求的死亡通知回收（`PROCESS_KILL`）与超时清理验证义务，将坐标错填为 $(X_2, Y_2, Z_2, T_0)$。
- **破坏点**：该四元组精确落入定理 3.1 的**分区 II（8 个状态—时序逻辑矛盾格）**——宣称同时拥有跨调用状态（$X_2$）与无跨调用生命周期（$T_0$），导致操作图中 `SPAWN`/`PROXY` 节点缺乏对应的 `E_clean` 清理边。
- **可观测失效症状**：正常路径测试全部通过；一旦对源应用进程注入 `SIGKILL` 骤杀（或发生多次冷启崩溃循环），$S_{\mathcal{B}}$ 中的跨进程句柄条目永不释放，触发句柄表耗尽（达到 $K_{\max}$ 后拒绝服务）或宿主底层对象长期僵尸化泄漏。
- **修复定理（定理 3.3 · 有界态强制生命周期绑定律）** `[AXIOMATIC_PROOF]`：机械校验器 `bridge_lint.py` 对分区 II 全部 8 个坐标格无条件返回硬错误 `rc=31`；任何 $X_2$ 切片必须晋升至 $T_1$ 或 $T_2$，在操作图中补全跨进程双向死亡通知联合回收边（Death-Notification Joint Reclamation Edge），并在 `G7` 中以 `fault_observed = true` 证实强杀后 6 类资源残留严格归零。

### 反例 3.2（`disposition` / `refusal_kind` 混叠及模式驱动 `T2` 降格绕过反例） `[AXIOMATIC_PROOF]`

- **前置条件**：包含两类典型的形式语言误用场景：
  1. 场景 A（拒收机理混叠）：某涉及硬件信任根或静默锁屏绕过的红区切片（$Z_3$）被错标为 `refusal_kind: CAPABILITY_ABSENT`，并直接将设计期状态写为 `FALSIFIED_UNSUPPORTED`；
  2. 场景 B（模式驱动 `T2` 降格）：某采用父窗局部渲染下沉（`P-03`）或底座窄门禁复用（`P-12`）的可见覆盖切片，为绕过安全页切换零延迟退让测试，将时间轴从 `T2` 降格声明为 `T1`。
- **破坏点**：场景 A 违背不变量 `(INV-D3)` 及证据单调性铁律，混淆了“将来宿主补齐能力即可支持”与“宪法级永不放行主权红线”的本质区别，且伪造了未上机实测的终态；场景 B 违背**模式驱动最小时间轴 `T2` 强制律**与第 2 章推论 2.1（零延迟安全抢占律）。
- **可观测失效症状**：场景 A 导致后续版本评审误将安全红线当作功能缺口排期“攻关”，埋下架构级提权隐患；场景 B 导致用户切入宿主密码输入页或支付确认页时，兼容应用浮层或底层硬件挖洞画面仍延迟停留数帧，直接构成点击劫持（Tapjacking）与视觉窃听漏洞。
- **修复定理（定理 3.4 · 机读策略正交与模式最小 `T2` 锁死律）** `[AXIOMATIC_PROOF]`：静态校验器须在无外部依赖条件下直接执行 `(INV-D1)`–`(INV-D3)` 互斥检查（封堵 `A02/A03`），并对 `arch_patterns` 含 `P-03 / P-03.S1 / P-04.S1 / P-05 / P-12` 的任意设计卡硬性锁死 $T = T_2$ 且强制绑定 `G7` `SECURITY_PAGE_SWITCH` 用例。

### 反例 3.3（轴语义污染反例：将双 OS 版本演进混入运行期时间轴 `T2`） `[AXIOMATIC_PROOF]`

- **前置条件**：假设某早期分类法将 `T2` 同时定义为“运行期安全页抢占与故障自愈 **以及** 跨 OS 大版本升级导致的接口漂移”，试图用单一时间轴同时刻画微秒级运行期动态与年度级软件演化。
- **破坏点**：破坏了四轴空间的**严格正交性**——运行期故障自愈是复合 LTS 内部的状态迁移性质（由 `G7` 在锁定版本 $(\mathcal{X}_v, \mathcal{Y}_w)$ 上单机验证），而跨 OS 版本演进是边界公设 B1 的外部上下文变更事件（由 `source_locks` 与 `REQ.change_control` 治理）。二者时间尺度相差九个数量级，验证机理完全不同。
- **可观测失效症状**：若将版本演进混入 `T2`，则几乎所有长期维护的简单无状态切片（本应属 `TEMPLATE_A` 的 `T0`）都被迫背负 `T2` 标签，导致 108 格分区坍塌、模板失效、`G7` 测试义务泛滥成灾。
- **修复定理（定理 3.5 · 运行期时间轴净化律）** `[AXIOMATIC_PROOF]`：工程坐标轴 $T \in \{T_0, T_1, T_2\}$ 严格仅刻画**锁定版本 $(\mathcal{X}_v, \mathcal{Y}_w)$ 下的运行期生命周期与动态抢占语义**；一切跨版本演进与基线漂移均正交剥离至 `REQ.change_control`、`evidence_policy` 与 `41 BASE_DRIFT` 失效机制独立治理。

---

## 3.6 工程校验规则与本章小结

| 校验编号 | 语言与坐标不变量 | `bridge_lint.py` 机械规则 | 退出码 / 动作 |
|---|---|---|---|
| **BL-1** | 108 格非法与矛盾分区阻断 | 分区 I（24 格 `Z3 ∧ X∈{X1,X2}`）与分区 II（8 格 `X2 ∧ T0 ∧ Z∈{Z1,Z2}`）硬拒收 | `rc=31` 阻断 |
| **BL-2** | `disposition` / `refusal_kind` 正交 | 强制校验 `(INV-D1)`–`(INV-D3)` 及 `DESIGN_FALSIFIED` 与 `FALSIFIED_UNSUPPORTED` 隔离 | 阻断越级宣称 |
| **BL-3** | 模式驱动 `T2` 与 Rule 5 强绑定 | `Y2/Z2 -> UNEXPECTED_UID`；`P-03/P-03.S1/P-04.S1/P-05/P-12 -> T2 + SECURITY_PAGE_SWITCH` | 阻断降格绕过 |
| **BL-4** | 九式算子图闭合与 18 模式闭集 | 节点标号 $\subseteq \mathcal{O}_9$，模式编号 $\subseteq$ 18 项冻结 ID，禁用越界或弃用别名 | 硬拒收 |

**本章小结**：本章建立了跨操作系统桥接的完整形式化语言，清晰划定了本体失配四维（1D–4D）与派生工程四轴 $(X, Y, Z, T)$ 的层级关系，严格证明了 **108 格全分区闭合定理（$24 + 8 + 18 + 58 = 108$）**，确立了 `disposition` 与 `refusal_kind` 的正交互斥状态机，并形式化证明了九式规范算子操作图的非生成闭包、安全吸收与身份单调三大工程律。至此，单条桥接切片的建模与校验已完全严密；第 4 章将把视角推进至多切片并发组合与系统级完备性，证明**公理 4 非干涉充分条件定理、Rice 不可判定元定理与四重完备性总锁链**。
