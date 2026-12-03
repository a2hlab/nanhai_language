# 卷 2 · 南海桥接形式语言主干规范（v2.1.0）

> **文档角色**：本仓唯一主干语言规范源（Single Normative Source）。四轴实现剖面 `(X, Y, Z, T)`、108 格合法性谓词与 7 套模板预设 `A–G` **仅在本文件定义**，其余文档一律引用本节而不另行复制。  
> **阅读前提**：建议先阅读 `README.md`（剪贴板单案例与五个积木）与 `spec/01-SCOPE-AND-BOUNDARIES.md`（三元边界公设与命名空间）。

---

## 1. 自顶向下唯一推导链（Top-Down Derivation Chain）

NanHai BridgeLanguage 将单条跨操作系统 API 桥接的全部工程决策组织为一条严格单向、每步输出即下一步输入的推导链，绝不允许倒置或循环论证：

```text
[1. 范围与边界]    ──► 锁定版本、形态、hardware_sensitive 与 diff_id ∈ D_69
       │
       ▼
[2. 源侧语义合同]  ──► 定义正常契约、失败出口、权威来源、NFR 与 non_goals (REQ.yaml)
       │
       ▼
[3. 失配诊断]      ──► 确定接口失配五分类 M ⊆ {Technical, Signature, Behavioral, Semantic, QoS}
       │               并派生四类结构错位视图（问题属性，非实现坐标）
       ▼
[4. 可桥接性判定]  ──► 严格区分 disposition={SUPPORTED, PARTIAL_RESIDUAL, REJECTED}
       │               与 refusal_kind={NONE, SECURITY_SOVEREIGNTY, CAPABILITY_ABSENT, PLATFORM_DIFF_ACCEPTED}
       ▼
[5. 规范算子图]    ──► 以九个规范处置算子组合带守卫与失败边的操作图（OperationGraph）
       │
       ▼
[6. 架构责任结构]  ──► 经 5 步选型决策树选定主架构模式 P-*（含多模式分工）
       │
       ▼
[7. 派生 4D 剖面]  ──► 由已选定实现路线派生离散剖面 (X, Y, Z, T) 与模板预设 A–G（供机检）
       │
       ▼
[8. 源码与部署落位]──► 选择服务对应 P-* 的工程惯用法 HB-* 与物理部署载具 V-*
       │
       ▼
[9. 外部实证门禁]  ──► 生成 7 道顶层门 / 8 个执行检查点验证义务，产出有界上下文认证 proof-card
```

> **核心关系澄清**：**合约驱动设计、坐标描述设计、证据验证设计**。四轴坐标 `(X, Y, Z, T)` 是选定实现路线后的**结构化派生剖面（Derived Implementation Profile）**，用于自动化合规拦截与 G7 义务推导，**不是**替代问题分析的“盲查选型键”。

---

## 2. 失配诊断与可桥接性判定（问题域 → 策略判决）

### 2.1 接口失配五分类与宏观结构错位视图
对任一源侧 API 切片 $(a, s)$，先依据 Becker (2006) / Canal (2008) 确定接口失配集合 $M(a, s) \subseteq \{\text{Technical},\ \text{Signature},\ \text{Behavioral},\ \text{Semantic},\ \text{QoS}\}$。在系统治理层，69 项差异可按结构成因派生四个非互斥诊断视图（每项差异可带主视图与辅视图，记录于 `examples/differences-69.json`）：

1. **主权与安全红线视图（Sovereignty Redline）**：诉求触及硬件信任根、静默撤锁、全局桌面接管等不可让渡安全边界；
2. **全局权威缺位视图（Missing Global Authority）**：源侧依赖跨进程集中状态（如 `resultTo`、`PendingIntent`、跨进程嵌入式同步）而宿主无对应全局服务；
3. **空间与层级范式错位视图（Spatial & Layering Mismatch）**：源侧窗口 `z-order`、浮窗归属、边缘手势或视觉合成范式与宿主 SceneBoard 隔离模型冲突；
4. **子系统能力落点偏移视图（Subsystem Locus Offset）**：源侧接口在宿主同名服务缺席，但用户目标可由宿主另一官方子系统（Pasteboard / Reminder / ANS / FormKit / AVSession）原生承接。

### 2.2 结果处置与拒收类型分离（彻底解决 `X3 / Z3` 混写）
针对“能力缺失、可接受平台残差与安全主权红线被压入同一编码”的缺陷，本规范强制将结果处置拆分为两个正交字段：

| 字段 | 唯一合法枚举 | 工程含义 |
|---|---|---|
| `disposition` | `SUPPORTED` / `PARTIAL_RESIDUAL` / `REJECTED` | `SUPPORTED`：契约在上下文内完整闭合；`PARTIAL_RESIDUAL`：可用但伴随显式披露残差 $\Delta_C$（如分钟级闹钟精度、1 帧非原子窗口）；`REJECTED`：能力不可用或被拒绝（落入 $\bot_C$） |
| `refusal_kind` | `NONE` / `SECURITY_SOVEREIGNTY` / `CAPABILITY_ABSENT` / `PLATFORM_DIFF_ACCEPTED` | `NONE`：正向支持或带残差可用；`SECURITY_SOVEREIGNTY`：不可让渡安全红线拒绝（对应 `Z3`）；`CAPABILITY_ABSENT`：宿主无对等引擎且不触及安全红线（如部分统计/同步框架）；`PLATFORM_DIFF_ACCEPTED`：显式接受的平台行为差异（如切离应用后 Toast 随父窗隐藏） |

---

## 3. 九个规范处置算子与操作图语义

在逐字节继承 `spec/frozen/NINE_OPERATIONS.md` 的前提下，本版诚实定位九式为**九个规范处置算子（Nine Normative Bridge Operators）**（在未给出独立性证明前不宣称“最小正交代数基”），并用**带守卫与失败边的操作图（OperationGraph）**取代易引发字面误读的纯线性箭头串：

| 算子 | 分类角色 | 核心职责 | 强制不变量与失败边 |
|---|---|---|---|
| **透传** (`PASS`) | 数据路由 | 双侧同构原值跨界传递（恒等适配） | 编码与范围越界 → 抛 `IllegalArgumentException` |
| **垫片** (`SHIM`) | 入口承接 | 保持 A 侧调用形态（类/方法/Binder 描述符） | 切断引导期自举递归；下游不可达不返回假成功 |
| **读投影** (`PROJ`) | 事实读取 | 从宿主权威读取事实生成 A 侧只读视图 | 标注权威与失效条件；安全路径严禁陈旧缓存 |
| **适配** (`ADAPT`) | 协议转换 | 转换参数、枚举、对象或错误码调用宿主能力 | 逐参数声明去向与残差 $\Delta$；错误码确定性映射 |
| **桥代行** (`PROXY`) | 责任承接 | 桥承担宿主缺席的局部有限状态责任 | 限定有界状态机与资源上限，不膨胀为 `system_server` |
| **移植** (`PORT`) | 行为重建 | 在隔离边界内重建 A 侧逻辑（不复用原实现） | 附版本差异说明与独立外部 oracle 对照 |
| **空对象** (`NULL`) | 负空间表示 | 返回 AOSP 同形空值/默认拒收 | 与成功、暂态失败严格区分，写拒收留机读标签 |
| **桥生** (`SPAWN`) | 资源创建 | 创建仅服务跨界协作的句柄、令牌或会话状态 | 必须绑定 `owner`、`generation`、TTL 与 `linkToDeath` 清理 |
| **冲突仲裁** (`ARB`) | 守卫裁决 | A/H 约束冲突时按显式优先级分流主路与拒收边 | 宿主安全红线恒具最高优先级；不可裁决 → Fail-Closed |

**操作图规范写法**：
- 主路与守卫分流记为 `guard: ARB(policy) ? [allow -> ADAPT -> PROXY] : [deny -> NULL]`；
- 先探测再分流（如 `P-10`）记为 `PROJ(capability) -> ARB(support_level) -> {full: ADAPT | absent: NULL}`，彻底消除“先返回空对象再探测”的箭头倒置；
- 遵循三条组合工程律：**非生成律**（组合不产生新操作或模式 ID）、**安全吸收律**（任意节点触发安全拒收即短路终结）、**身份单调律**（原始调用者 UID 只能绑定与收窄，不可在异步转发中丢失或提权）。

---

## 4. 四维双子塔直觉镜头与派生 4D 实现剖面（唯一规范源）

### 4.1 四个渐进讲解镜头（彻底废除无单位假精确小数）
理解单个 API 的跨塔连廊时，按四个渐进镜头依次展开（**彻底删除既往版本的 `-0.33 / +0.33` 无单位假小数**）：
1. **1D（跨界路线镜头 · `X`）**：跨界是否需要维护桥接状态（无状态直译 vs 有状态桥接），还是在边界直接仲裁/拒收；
2. **2D（架构落点镜头 · `Y`）**：实现主落点位于进程内渲染/逻辑（`Y1`）、进程间私有链或账本 `D_B`（`Y2`）、公开 NDK/官方 SA（`Y3`），还是公共内核/宿主增强（`Y4`）；
3. **3D（隔离与门卫镜头 · `Z`）**：对宿主原生路径零触碰的绿区（`Z1`）、受安装期 ACL 或窄门约束的蓝区（`Z2`），还是触碰不可让渡安全红线的红区（`Z3`）；
4. **4D（时序与演化镜头 · `T`）**：单次调用即结束（`T0`）、存在异步回调与进程生命周期绑定（`T1`），还是涉及安全页动态抢占退让、租约超时自愈或跨版本演进（`T2`）。
- **7 道门 / 8 个检查点**是安装在连廊出入口的外部工程验收关口，**并非第 5 维**。

### 4.2 四轴唯一离散枚举与多落点优先级规则
写入 `proof-card.json` 的 `bridge_language.coords_4d` 必须遵守以下唯一枚举与主值判定优先级（解决多属性同时成立时的编码歧义）：

| 轴 | 枚举值 | 精确定义与多值主落点判定律 | `bridge_lint.py` 强制约束 |
|---|---|---|---|
| **`X`** | `X1` / `X2` / `X3` | `X1`：跨调用桥接状态为空（$S_B = \varnothing$）；`X2`：维护跨调用/跨进程有界桥接状态（$S_B \neq \varnothing$）；`X3`：该切片主处置为显式拒收或平台差异接受（须同步填写 `refusal_kind ≠ NONE`） | `Z == Z3 ⇒ X == X3`；`FALSIFIED_UNSUPPORTED ⇔ X == X3 ∧ refusal_kind ∈ {SECURITY_SOVEREIGNTY, CAPABILITY_ABSENT}` |
| **`Y`** | `Y1` / `Y2` / `Y3` / `Y4` | 主落点按爆炸半径从高到低取最严格级：`Y4`（修改宿主公共内核/系统服务增强）> `Y2`（新增跨进程私有链或守护账本 `D_B`）> `Y3`（调用宿主公开 NDK/官方 SA）> `Y1`（纯应用进程内/父窗局部渲染） | `Y == Y4` **严禁 `TRACK_B`** 且不得宣称 `ZERO_PATCH`；`Y == Y2` 触发 **Rule 5** 强制 `UNEXPECTED_UID` 鉴权测试 |
| **`Z`** | `Z1` / `Z2` / `Z3` | `Z1`：宿主零修改且无新增跨 UID/窄门授权边界（绿区）；`Z2`：涉及安装期 ACL、运行时敏感权限门、窄门禁或跨进程身份边界（蓝区）；`Z3`：请求本身触及不可让渡安全主权红线（红区） | `Z == Z3` 只许 `X == X3` 且 `refusal_kind == SECURITY_SOVEREIGNTY`；`Z == Z2` 触发 **Rule 5** 强制 `UNEXPECTED_UID` 用例 |
| **`T`** | `T0` / `T1` / `T2` | `T0`：单次同步无状态（无跨调用生命周期）；`T1`：含异步回调或跨调用资源/句柄绑定；`T2`：含动态抢占退让（安全页/锁屏/失焦撤回）、租约超时自愈或跨服务重启恢复 | `X == X2 ∧ T == T0` 构成跨调用状态矛盾（非法）；`T == T1` 必含死亡/重启清理 G7；`T == T2` 必含死亡/重启 **且** 含抢占/安全页/撤权/TTL G7 |

### 4.3 108 格笛卡尔积合法性分区与谓词 `Legal(x, y, z, t, r, c)`

四轴原始笛卡尔积规模为 $|X| \times |Y| \times |Z| \times |T| = 3 \times 4 \times 3 \times 3 = 108$ 格。本规范给出完整的 108 格合法性分解，彻底消除“73 格未解释悬空”问题：

$$\text{Legal}(x, y, z, t, r, c) \equiv \text{WellTyped}(x, y, z, t) \;\land\; \text{PolicyAllow}(r, c) \;\land\; \text{ObligationsClosed}(x, y, z, t, r)$$

| 分区类别 | 格数 | 精确条件与判定结论 | 机检处置 |
|---|---:|---|---|
| **I. 主权红区非法格（`ILLEGAL_SECURITY`）** | **24** | `Z = Z3` 且 `X ∈ {X1, X2}`（$2 \times 4 \times 1 \times 3 = 24$） | **永久非法**，`bridge_lint.py` 硬拒绝（`rc=31`） |
| **II. 状态—时序矛盾格（`ILLEGAL_STATE_TIME`）** | **8** | `X = X2`（需跨调用桥状态）且 `T = T0`（单次无状态）且 `Z ∈ {Z1, Z2}`（$1 \times 4 \times 2 \times 1 = 8$） | **永久非法**，`bridge_lint.py` 硬拒绝（`rc=31`） |
| **III. 高频标准模板覆盖格（`TEMPLATE_A..G`）** | **18** | 下表 7 套常用筛选预设（`A–G`）展开覆盖的 18 个高频工程落点（覆盖 WMS 15/15 全部切片与 S-03 等批量切片） | 通过对应模板与约束规则直接放行 |
| **IV. 条件合法非模板格（`CONDITIONAL_NON_TEMPLATE`）** | **58** | 其余满足 `WellTyped` 的坐标点（例如：`(X1,Y3,Z2,T0)` 同步受控查询、`(X2,Y2,Z1,T1)` 零补丁纯应用内协作账本、`(X3,Y3,Z3,T2)` 动态安全态触发拒收、`(X2,Y4,Z2,T1)` 仅含死亡清理的内核窄门） | **允许合法使用！** 填写 `template: "NON_TEMPLATE_LEGAL"` 并附 `non_template_justification`，仍须 100% 接受全部硬规则（Rule 1–6）校验 |
| **合计** | **108** | $24 + 8 + 18 + 58 = 108$（精确闭合，无未解释悬空格） | 全空间可机检判定 |

### 4.4 七套高频标准模板预设（`TEMPLATE_A`–`TEMPLATE_G`，非穷尽预设）

> **重要声明**：下表 7 套模板是面向高频跨 OS 场景的**标准筛选预设（Common Presets）**，而非宣称穷尽一切合法工程路线；合法非模板路线一律可通过 `NON_TEMPLATE_LEGAL` 通道进入同等严格的机械检验。

| 模板 ID | 展开坐标元组 `(X, Y, Z, T)` | 展开格数 | 标准工程语义 | 典型关联模式（选型以卷 3 决策树为准） | 必过机械规则 |
|---|---|---:|---|---|---|
| **`TEMPLATE_A`** | `(X1, Y1\|Y3, Z1, T0)` | 2 | 无状态直译（进程内纯查表或官方 NDK 同步只读） | 无模式简单直译 / `P-10`, `P-11` | 0 宿主补丁、`TRACK_B` |
| **`TEMPLATE_B`** | `(X1\|X2, Y3, Z1\|Z2, T1)` | 4 | 官方跨子系统异步委派与订阅生命周期绑定 | `P-11`, `P-06`, `P-04`, `P-09` | `T1` 死亡清理；`Z2` 触发 Rule 5 |
| **`TEMPLATE_C`** | `(X2, Y1, Z1, T1\|T2)` | 2 | 父窗局部渲染下沉、负 `z-order` 挖洞、局部动效与安全页撤显 | `P-03 (.S1/.S2)`, `P-04 (.S1)`, `P-07` | `T1` 死亡清理；`T2` 加安全页抢占 |
| **`TEMPLATE_D`** | `(X2, Y2, Z2, T1\|T2)` | 2 | 进程间私有能力链、拥有者同步组或轻量权威账本 `D_B` | `P-01`, `P-02`, `P-07.S1`, `P-13` | `Y2/Z2` 强制 Rule 5 `UNEXPECTED_UID` + `T1/T2` |
| **`TEMPLATE_E`** | `(X2, Y3\|Y4, Z2, T2)` | 2 | 窄门禁复用 + 动态租约抢占退让与故障自愈 | `P-12`, `P-02`, `P-04`, `P-05`, `P-11` | `Y4` 禁 `TRACK_B`；`Z2` Rule 5；`T2` 死亡+抢占 |
| **`TEMPLATE_F`** | `(X3, Y1\|Y3, Z3, T0)` | 2 | 不可让渡安全主权红线前置证伪与显式拒收 | `P-08`, `P-10.S1` | `Z3→X3`、`refusal_kind=SECURITY_SOVEREIGNTY` |
| **`TEMPLATE_G`** | `(X3, Y1\|Y3, Z1\|Z2, T0)` | 4 | 非安全红线的显式差异接受或能力缺席负空间披露 | `P-10`, `P-10.S1`, `P-06` | `X3` + `CAPABILITY_ABSENT / PLATFORM_DIFF_ACCEPTED`；`Z2` Rule 5 |

*(展开格数合计：$2+4+2+2+2+2+4 = 18$ 格，互不重叠。)*
