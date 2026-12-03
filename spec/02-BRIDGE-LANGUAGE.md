# 第 2–3 章 · 桥接形式语言规范：主干推导链、九式算子与 108 格分区（Part I · 永恒理论核）

> **文档角色**：全仓**唯一主干语言规范源（Single Normative Source）**。冲突优先级：`spec/frozen/` > `spec/01..05` > `process/` > `README.md`。四轴派生剖面、108 格分区与 7 套模板预设仅在此定义，并由 `tools/bridge_lint.py` 机械同步校验。

---

## 1. 自顶向下唯一推导链（Top-Down Derivation Chain）

```text
[1. 范围与差异外键] ──► 绑定 diff_id、源/宿主精确版本锁与 hardware_sensitive
       │
       ▼
[2. 源侧语义合同]   ──► 正常契约、失败矩阵、权威来源、NFR、安全威胁与 non_goals (REQ.yaml)
       │
       ▼
[3. 失配与策略判定] ──► 确定 M ⊆ {Technical, Signature, Behavioral, Semantic, QoS}
       │               严格分离 disposition={SUPPORTED, PARTIAL_RESIDUAL, REJECTED}
       │               与 refusal_kind={NONE, SECURITY_SOVEREIGNTY, CAPABILITY_ABSENT, PLATFORM_DIFF_ACCEPTED}
       ▼
[4. 规范算子操作图] ──► 以九个规范处置算子组合带守卫、主路、失败与清理边的 OperationGraph
       │
       ▼
[5. 架构责任结构]   ──► 经 5 步唯一叶子选型决策树（卷 3）选定唯一首选架构模式 P-*
       │
       ▼
[6. 派生 4D 剖面]   ──► 由选定实现路线派生离散剖面 (X, Y, Z, T) 与模板预设 A–G（供机检）
       │
       ▼
[7. 源码与部署落位] ──► 选择双向闭环服务的源码惯用法 HB-* 与部署载具 V-*，计算 realization_digest
       │
       ▼
[8. 外部实证门禁]   ──► 生成 7 道顶层门 / 8 个执行检查点验证义务，产出有界上下文认证 proof-card
```

> **核心关系**：**合约驱动设计、设计派生坐标、证据验证设计**。四轴剖面 `(X, Y, Z, T)` 是选定实现后的派生记录，用于自动化机检与故障义务推导，绝非替代问题分析的盲查键。

---

## 2. 唯一命名空间规范（彻底消除跨层编号碰撞）

全仓除 `spec/frozen/` 只读历史原件外，强制执行以下互不重叠命名空间：

| 概念域 | 唯一命名空间 | 取值与含义 | 明确禁止的易混旧写法 |
|---|---|---|---|
| **合约组合层次** | `C1..C4` | `C1` 平台接口、`C2` 子系统域、`C3` 模式不变量、`C4` 实例设计 | 禁止裸 `L1..L4` |
| **工程风险级别** | `R0..R4` | `R0` 零补丁纯查询、`R1` 批量低风险、`R2` 共享构建/跨进程、`R3` 窄门禁/高敏、`R4` 主权红线 | 禁止风险侧 `L0..L4` |
| **证据强度五阶** | `E0..E5` | `E0` 未评估、`E1` `source_only`、`E2` `build`、`E3` `host`、`E4` `device`、`E5` `independent_oracle` | 禁止证据侧 `L0..L5` |
| **验证状态** | `verification_state` | `UNVERIFIED` / `PARTIALLY_VERIFIED` / `VERIFIED`（独立于 `evidence_level`） | 禁止 `source_only / unverified` 斜杠并列 |
| **物理部署载具** | `V-*` | `V-APP-BRIDGE`、`V-OH-KIT`、`V-GPU-MALI`、`V-GPU-ADRENO`、`V-ZYGOTE-BOOT`、`V-BRIDGE-DAEMON` | 禁止载具侧 `L0..L6` |
| **安全主权护栏** | `SG-1..SG-5` | 锁屏通讯门、无障碍最小能力门、虚拟屏逐帧门、提示来源门、浮窗安全页同步撤回门 | 禁止与 7 门禁共用 `G1..G5` |
| **窗口绘制层序** | `z-order` / `belowParent` | 窗口遮挡层序统一写 `z-order`、`belowParent`、`overlayLayer=9000` | 禁止与安全区 `Z1..Z3` 共用裸字母 `Z` |
| **PMS 差异 ID** | `PMS-01..PMS-12` | 包管理与安全子系统 12 项差异唯一标识 | 禁止与架构模式 `P-01..P-12` 同名 |

---

## 3. 九个规范处置算子与操作图（OperationGraph）

在逐字节继承 `spec/frozen/NINE_OPERATIONS.md` 的前提下，本规范将九式定义为**九个规范处置算子**（在未提供独立性证明前不宣称“最小正交代数基”），并以带守卫、失败边与清理边的操作图表达：

| 算子 | 分类角色 | 核心职责 | 失败与清理边约束 |
|---|---|---|---|
| **透传** (`PASS`) | 数据路由 | 双侧同构原值跨界传递（恒等适配） | 范围越界 → `IllegalArgumentException` |
| **垫片** (`SHIM`) | 入口承接 | 保持 $\mathcal{X}$ 侧调用形态（类/方法/描述符） | 切断引导期自举递归；下游不可达不返假成功 |
| **读投影** (`PROJ`) | 事实读取 | 从 $\mathcal{Y}$ 侧权威读取事实生成 $\mathcal{X}$ 只读视图 | 标注权威与失效条件；安全路径禁陈旧缓存 |
| **适配** (`ADAPT`) | 协议转换 | 转换参数、枚举、对象或错误码调用 $\mathcal{Y}$ 能力 | 逐参数声明去向与残差 $\Delta_C$；错误确定性映射 |
| **桥代行** (`PROXY`) | 责任承接 | 桥承担 $\mathcal{Y}$ 缺席的有界局部状态责任 | 明确上限与 owner，不膨胀为第二个全局内核 |
| **移植** (`PORT`) | 行为重建 | 在隔离边界内重建 $\mathcal{X}$ 逻辑 | 附版本差异表与独立外部 oracle 对照 |
| **空对象** (`NULL`) | 负空间表示 | 返回 $\mathcal{X}$ 同形空值或标准拒收异常 | 与成功、暂态失败严格区分，写拒收留机读标签 |
| **桥生** (`SPAWN`) | 资源创建 | 创建跨界协作句柄、令牌或会话记录 | 绑定 `owner`、`generation`、TTL 与死亡回收 |
| **冲突仲裁** (`ARB`) | 守卫裁决 | $\mathcal{X}/\mathcal{Y}$ 约束冲突时按优先级分流 | 宿主安全红线恒最高优先；不可裁决 → Fail-Closed |

**三条组合工程律**：① **非生成律**（操作图组合不产生新操作或模式 ID）；② **安全吸收律**（任一守卫触发安全拒收 $\bot_{\text{sec}}$ 即短路终结）；③ **身份单调律**（原始调用者身份只能绑定与收窄，不可在异步转发中丢失或提权）。

---

## 4. 结果处置、派生 4D 剖面与 108 格完整分区

### 4.1 结果处置与拒收状态机（消除 `A02 / A03` 歧义）

`(X, disposition, refusal_kind, certification_status)` 必须满足下述**精确互斥状态机**：

| 业务语义 | `X` | `disposition` | `refusal_kind` | 设计期状态 (`E1/UNVERIFIED`) | 运行期已证终态 (`E5/VERIFIED`) |
|---|---|---|---|---|---|
| 完整正向支持 | `X1 \| X2` | `SUPPORTED` | `NONE` | `SPEC_APPROVED` | `CERTIFIED_WITHIN_SCOPE` |
| 带显式残差可用 | `X1 \| X2` | `PARTIAL_RESIDUAL` | `NONE` | `SPEC_APPROVED` | `CERTIFIED_WITHIN_SCOPE` |
| 显式平台差异接受 | `X3` | `REJECTED` | `PLATFORM_DIFF_ACCEPTED` | `SPEC_APPROVED` | `CERTIFIED_WITHIN_SCOPE`（负例/行为确认） |
| 能力缺席负空间 | `X3` | `REJECTED` | `CAPABILITY_ABSENT` | `DESIGN_FALSIFIED` | `FALSIFIED_UNSUPPORTED`（须 `G5 PASS` 负例探针） |
| 主权安全红线拒收 | `X3` | `REJECTED` | `SECURITY_SOVEREIGNTY` | `DESIGN_FALSIFIED` | `FALSIFIED_UNSUPPORTED`（须 `G5 PASS` 负例探针） |

### 4.2 四轴唯一离散枚举与机械硬规则（彻底消除 `T2` 版本漂移）

> **时序轴 `T` 净化声明（回应 R2-05 / S-R2-06）**：跨平台版本演进由 `REQ.change_control` 与 `evidence_policy` 独立治理，**不再混入 `T2`**。`T` 轴严格仅描述运行期调用与状态生命周期特征：

| 轴 | 枚举 | 精确定义与多值优先级 | `bridge_lint.py` 强制规则（无 `--req` 亦不可旁路） |
|---|---|---|---|
| **`X`** | `X1` / `X2` / `X3` | `X1` 无跨调用桥态（$S_{\mathcal{B}}=\varnothing$）；`X2` 有界桥态（$S_{\mathcal{B}}\neq\varnothing$）；`X3` 显式拒收或平台差异接受 | `Z==Z3 ⇒ X==X3 ∧ refusal_kind==SECURITY_SOVEREIGNTY`；`X==X3 ⇔ disposition==REJECTED ∧ refusal_kind≠NONE` |
| **`Y`** | `Y1` / `Y2` / `Y3` / `Y4` | 按爆炸半径降序取主落点：`Y4`（公共内核/宿主增强）> `Y2`（跨进程私有链或 `D_B`）> `Y3`（公开 NDK/官方 SA）> `Y1`（进程内/父窗局部渲染） | `Y==Y4` 禁 `TRACK_B` 且禁 `ZERO_PATCH`；`Y==Y2` 触发 **Rule 5** 强制 G7 `UNEXPECTED_UID` |
| **`Z`** | `Z1` / `Z2` / `Z3` | `Z1` 宿主零改且无新增跨 UID/窄门边界（绿区）；`Z2` 安装期 ACL、窄门或跨进程身份边界（蓝区）；`Z3` 请求触及安全主权红线（红区） | `Z==Z3` 仅许 `X==X3`；`Z==Z2` 触发 **Rule 5** 强制 G7 `UNEXPECTED_UID`（绑定跨 UID 入口） |
| **`T`** | `T0` / `T1` / `T2` | `T0` 单次无状态调用；`T1` 异步回调或跨调用句柄/订阅绑定；`T2` 动态安全页抢占退让、限时租约自愈或宿主服务重启恢复 | `X==X2 ∧ T==T0` 非法；`T1` 必含 `PROCESS_KILL \| SERVICE_RESTART`；`T2` 必含死亡/重启 **且** 含 `SECURITY_PAGE_SWITCH \| PERMISSION_REVOKE \| TIMEOUT_TTL`；含 `P-03/P-03.S1/P-04.S1/P-05/P-12` 的实现强制 `T==T2` 与 `SECURITY_PAGE_SWITCH` |

### 4.3 108 格算术分区与工程合法谓词

四轴笛卡尔积 $|X|\times|Y|\times|Z|\times|T| = 3\times 4\times 3\times 3 = 108$ 格划分为四个严格互斥分区（**说明：本分区为结构化分类记账与已实现机检规则集合，非对无限具体路线的普遍充分证明**）：

| 分区 | 格数 | 条件与机检处置 |
|---|---:|---|
| **I. 主权红区非法格** | **24** | `Z=Z3 ∧ X∈{X1,X2}` → 永久非法，硬拒绝（`rc=31`） |
| **II. 状态—时序矛盾格** | **8** | `X=X2 ∧ T=T0 ∧ Z∈{Z1,Z2}` → 永久非法，硬拒绝（`rc=31`） |
| **III. 高频标准模板预设（A–G）** | **18** | 下表 7 套互不重叠高频预设展开覆盖 |
| **IV. 条件合法非模板格** | **58** | 填写 `template: "NON_TEMPLATE_LEGAL"` + `non_template_justification`，须通过全部已实现机械硬规则（Rule 1–8） |
| **合计** | **108** | $24 + 8 + 18 + 58 = 108$（精确互斥闭合） |

### 4.4 七套高频标准模板预设（`TEMPLATE_A`–`TEMPLATE_G`）

| 模板预设 | 展开 4D 元组 `(X,Y,Z,T)` | 格数 | 工程落位语义 | 强制机械规则摘要 |
|---|---|---:|---|---|
| **`TEMPLATE_A`** | `(X1, Y1\|Y3, Z1, T0)` | 2 | 无状态直译（进程内纯查表或公开 NDK 同步只读） | `ZERO_PATCH`、`TRACK_B` |
| **`TEMPLATE_B`** | `(X1\|X2, Y3, Z1\|Z2, T1)` | 4 | 官方跨子系统异步委派与订阅生命周期绑定 | `T1` 死亡清理；`Z2` Rule 5 `UNEXPECTED_UID` |
| **`TEMPLATE_C`** | `(X2, Y1, Z1, T1\|T2)` | 2 | 父窗局部渲染下沉、负 `z-order` 挖洞与安全页撤显 | `T1` 死亡清理；`P-03/P-04.S1` 强制 `T2` + 安全页 |
| **`TEMPLATE_D`** | `(X2, Y2, Z2, T1\|T2)` | 2 | 跨进程私有能力链（`P-07.S1`）、同步组（`P-13`）或 `D_B` | `Y2/Z2` Rule 5 `UNEXPECTED_UID` + `T1/T2` |
| **`TEMPLATE_E`** | `(X2, Y3\|Y4, Z2, T2)` | 2 | 窄门禁复用 + 动态租约抢占退让与故障自愈 | `Y4` 禁 `TRACK_B`；`Z2` Rule 5；`T2` 死亡+抢占 |
| **`TEMPLATE_F`** | `(X3, Y1\|Y3, Z3, T0)` | 2 | 主权安全红线前置证伪与显式拒收 | `Z3→X3`、`SECURITY_SOVEREIGNTY`、负例探针 |
| **`TEMPLATE_G`** | `(X3, Y1\|Y3, Z1\|Z2, T0)` | 4 | 非安全红线的显式差异接受或能力缺席披露 | `CAPABILITY_ABSENT \| PLATFORM_DIFF_ACCEPTED`；`Z2` Rule 5 |
