# 南海桥接形式语言规范（NanHai BridgeLanguage Specification v2.0）

> **文档状态**：正式发布版（v2.0.0）｜ **规范性质**：强制性标准（Normative）  
> **冻结继承底座**：`spec/GLOSSARY.md`（SHA-256 `96e11349d40fee04`）、`spec/THREE_ASPECTS.md`、`spec/NINE_OPERATIONS.md`、`spec/VOCABULARY.md`  
> **证据边界声明**：本规范定义跨操作系统桥接的形式化模型、公理体系、代数语义、文法规则与 7-Gate 范围认证判据本身；任何具体 API 切片在未通过独立外部控制器签发的真机实证前，不得宣称运行期已证。

---

## 0. 导论：双尺度双子塔连廊统一心智模型

为消除跨操作系统桥接工程中“宏观域治理”与“单 API 工程实现”之间的认知断层，并彻底杜绝盲目堆砌“五维/多维正交表”造成的概念重叠，本规范确立**双尺度双子塔连廊（Dual-Scale Twin-Towers Skybridge）**作为形式化数学模型之上的统一心智模型。

### 0.1 宏观尺度：系统与语义域层（统领 69 项跨系统差异与 15 项 WMS 语义差异）

将源系统（Android）与宿主系统（OpenHarmony）抽象为两座具有各自垂直架构栈与安全域的异构塔楼，宏观尺度聚焦三项系统级治理对象：

1. **语义差异地形图（4 类结构错位）**：
   - **类型 I · 主权宪法红线**：涉及硬件信任根、静默撤锁与全局桌面主权；策略为**不架连廊、显式拒收**（`P-08`、`P-10.S1`）；
   - **类型 II · 全局权威缺位**：源侧依赖跨进程集中权威而宿主分散自治；策略为**联合门卫账本 `D_B` 与安装期白名单 ACL**（`P-01`、`P-02`、`P-07`）；
   - **类型 III · 空间与层级范式错位**（15 项 WMS 语义差异主力）：源侧全局 Z 序与宿主父子会话隔离范式冲突；策略为**父窗局部渲染下沉与焦点/TTL 有界租约**（`P-03`、`P-04`、`P-05`）；
   - **类型 IV · 子系统能力落点偏移**（批量开发主力）：源侧能力在宿主同名服务缺席但由另一官方子系统承接；策略为**跨子系统官方外交连廊与窄门禁复用**（`P-11`、`P-06`、`P-09`、`P-12`）。
2. **走廊群总规与预算守恒**：系统层 10 组合约与跨概念合约界定跨塔楼全局边界；一切合法桥接结构严格收敛于 Part A 的 **12 项架构模式**，并服从全系统**底座补丁最小化与原生零回归预算守恒**。
3. **全局消险战役路线**：遵循严格顺序——先确立宪法红线杜绝无效投入 → 借 8 轴降维将高危 L4/L3 难题压降为无补丁合法连廊 → 借助 Batch Train 批量列车高吞吐清零能力落点偏移项。

### 0.2 微观尺度：单个 API 的 1D→4D 双子塔连廊（与视觉正本四轴 100% 对齐）

对任意单个待桥接 API 切片 $(a, s)$，其完整空间定位与动态运行行为严格落于四轴坐标 $(X, Y, Z, T)$ 之内：

| 维度演进 | 坐标轴定义与形式刻画 | 工程语义 |
|---|---|---|
| **1D · 跨界线** | $X \in [-1, +1]$：源侧 Android (`-1`) → 桥接层 (`0`) → 宿主侧 OH (`+1`)，$S_B = \varnothing$ | 无状态同层直译，源与宿主在同层完成签名与值映射 |
| **2D · 换楼层** | $X \times Y$，叠加 $Y$ 轴「架构层级落点 4 级」（应用内渲染/RS 子树 `-1` → 进程间 `D_B` `-0.33` → 跨子系统官方通道 `+0.33` → 公共内核 `+1`） | 同层撞墙时主动换楼层，下沉父窗子树或横向转译官方子系统实现降维破局 |
| **3D · 分隔离通道** | $X \times Y \times Z$，叠加 $Z$ 轴「风险与隔离深度 3 区」（原生零触碰绿区 `-1` → 窄门受控蓝区 `0` → 不可让渡安全红区 `+1`） | 按安全域与故障域分通道隔离，保证同层多条连廊互不串扰、原生零回归 |
| **4D · 按时切廊** | $X \times Y \times Z \times T$，叠加时间与状态轴 $T$：$t \mapsto (s_B(t), s_H(t))$ | 刻画 LTS 状态迁移、支付/锁屏安全页零延迟退让、异步延迟挂载（`HB-11`）、死亡联合回收（`HB-04`）与跨版本演化 |
| **门禁关口（非 5D）** | $\text{CertifiedWithinScope}(a, s, E, C)$ | **7-Gate 不另造第 5 维**，而是每条走廊出入口的机械验收门禁（Phase I 审图 3 关 + Phase II 运行实证 5 子门） |

#### 四轴离散精确枚举（可机检契约）

为使每条 API 的 4D 坐标可直接写入 `proof-card.json` 并由 `tools/bridge_lint.py` 执行机械校验，规定四轴的唯一离散取值集合：

| 坐标轴 | 枚举值 | 精确工程定义 | 强制机械约束（`bridge_lint.py` 硬拦截） |
|---|---|---|---|
| **`X`（跨边界算子）** | `X1` / `X2` / `X3` | `X1` 无状态直译（$S_B = \varnothing$）；`X2` 有状态桥接（$S_B \neq \varnothing$）；`X3` 显式仲裁或拒收（$\in \Delta / \bot_C$） | 当 `Z = Z3` 时，`X` 必须为 `X3` |
| **`Y`（架构落点）** | `Y1` / `Y2` / `Y3` / `Y4` | `Y1` 进程内/父窗渲染；`Y2` 进程间私有链或 `D_B`；`Y3` 公开 NDK / 官方 SA；`Y4` 公共内核/宿主增强 | `Y = Y4` **严禁进入 `TRACK_B` 批量列车**，强制串行 `TRACK_C` |
| **`Z`（主权与隔离深度）** | `Z1` / `Z2` / `Z3` | `Z1` 原生零触碰绿区；`Z2` 安装期 ACL / 窄门蓝区；`Z3` 不可让渡安全红区 | `Z = Z3` **只允许 `X3` 显式拒收**，严禁放行实现 |
| **`T`（时间与状态迁移）** | `T0` / `T1` / `T2` | `T0` 单次无状态；`T1` 异步/生命周期绑定；`T2` 动态抢占退让 / 故障自愈 / 跨版本演进 | `T ∈ {T1, T2}` **必须绑定 G7 死亡清理或抢占退让故障用例** |

#### 六套查表可重复标准模式模板（Templates A–F）

| 模板编号 | 合法 4D 坐标元组 `(X, Y, Z, T)` | 标准工程语义 | 默认轨道 | 典型架构模式与惯用法 |
|---|---|---|---|---|
| **模板 A** | `(X1, Y3, Z1, T0)` | 无状态官方 NDK/SA 直译（纯查询/确定性查表） | `TRACK_B` (R1) | `P-10`, `P-11` / `HB-06`, `HB-09` |
| **模板 B** | `(X1\|X2, Y3, Z1\|Z2, T1)` | 官方跨子系统异步委派与订阅生命周期绑定 | `TRACK_B` (R1/R2) | `P-11`, `P-06` / `HB-04`, `HB-06`, `HB-11` |
| **模板 C** | `(X2, Y1, Z1, T1)` | 父窗局部渲染下沉、负 Z 挖洞与有界资源环 | `TRACK_B` (R1/R2) | `P-03 (.S1/.S2)`, `P-04.S1`, `P-07` / `HB-03`, `HB-08` |
| **模板 D** | `(X2, Y2, Z2, T1\|T2)` | 进程间私有能力链或轻量权威账本 `D_B` | `TRACK_C` (R2/R3) | `P-01`, `P-02`, `P-06.S1`, `P-07.S1` / `HB-03`, `HB-07` |
| **模板 E** | `(X2, Y3\|Y4, Z2, T2)` | 窄门禁复用 + 动态租约抢占退让与自愈（`Y4` 禁批量） | `Y4→TRACK_C` | `P-04`, `P-05`, `P-12` / `HB-10`, `HB-11` |
| **模板 F** | `(X3, Y1, Z3, T0)` | 主权安全红线前置证伪与显式拒收 | 拒收负例路径 | `P-08`, `P-10.S1` / `HB-02`, `HB-12` |

---

## 1. 形式化数学模型：标号迁移系统与有界上下文交换图

### 1.1 双系统标号迁移系统（LTS）

令源操作系统（Android / AOSP）的接口与运行时行为建模为标号迁移系统：

$$\mathcal{L}_A = (S_A,\ \Sigma_A^{\text{in}} \cup \Sigma_A^{\text{out}} \cup \{\tau_A\},\ \to_A,\ s_{A,0},\ \text{Obs}_A)$$

令宿主操作系统（OpenHarmony）的原生服务与受控运行时行为建模为标号迁移系统：

$$\mathcal{L}_H = (S_H,\ \Sigma_H^{\text{in}} \cup \Sigma_H^{\text{out}} \cup \{\tau_H\},\ \to_H,\ s_{H,0},\ \text{Obs}_H)$$

其中：
- $S_A, S_H$ 分别为源侧与宿主侧可达状态空间（涵盖进程、身份/UID、权限、资源句柄、窗口/渲染状态与持久化权威存储）；
- $\Sigma^{\text{in}}, \Sigma^{\text{out}}$ 分别为可观测调用输入与返回/回调/异常输出字母表；$\tau$ 为不可观测内部迁移；
- $\text{Obs}_A, \text{Obs}_H$ 为外部独立可观测投影函数（宿主窗口树、通知记录、存储状态、渲染帧与系统审计事实，**严格排除桥接层自打日志**）。

### 1.2 桥接转换器与有界上下文交换图

一个桥接实现 $B$ 由**桥接状态空间** $S_B$（最小化、有界、具备明确 owner 与 generation）以及三元组映射 $\mathcal{B} = (\tau_{\text{req}}, \rho_{\text{resp}}, \delta_{\text{fail}})$ 构成，并在复合状态空间 $S_{B \parallel H} = S_B \times S_H$ 上运行。

```text
                      a ∈ Σ_A^in（源侧 API 调用 / 参数 / 调用者身份）
       (s_A) ────────────────────────────────────────────────────────► (s'_A)
         │                                                               ▲
         │  α: 语义切片与抽象映射                                          │  γ_C: 有界上下文下的可观测精化
         ▼                                                               │       （允许声明残差 Δ 与显式拒收 ⊥）
   (s_B, s_H) ──────────────────────────────────────────────────────► (s'_B, s'_H)
                      τ_req(a) ∈ Σ_H^in*（九式操作组合后的宿主调用序列）
```

**定义 1（有界上下文可观测精化，Bounded-Context Observational Refinement）**  
给定验证上下文 $C$、允许残差契约 $\Delta_C$（显式声明的精度降级、非原子窗口或受限形态）与安全拒收集合 $\bot_C$，称桥接系统 $\mathcal{L}_{B \parallel H}$ 在上下文 $C$ 下精化源侧 API 切片 $(a, s)$，记作 $\mathcal{L}_{B \parallel H} \preceq_{C, \Delta_C} \mathcal{L}_A|_{(a,s)}$，当且仅当：

1. **正向迹包含**：对任意满足前置条件 $\text{Pre}(a, s)$ 的合法输入迹 $t \in \text{Traces}_C(\mathcal{L}_A|_{(a,s)})$，复合系统输出迹在模 $\Delta_C$ 等价下属于源侧允许可观测集合；
2. **负空间安全闭合**：对任意越权、非法参数、缺失原语或处于 $\bot_C$ 的输入迹，复合系统不得产生静默假成功或宿主权限提升，而须进入显式拒收终态（`SecurityException` / AOSP 同形空对象 / `[NO-EQUIV]`）；
3. **宿主原生非干扰**：对任意纯宿主原生输入迹 $t_H \in \text{NativeTraces}(\mathcal{L}_H)$，引入桥接层 $B$ 不改变其安全不变量与预设非劣效性能界。

---

## 2. 四条核心公理（Axiomatic Foundations）

本形式语言建立于四条相互正交的工程与学术公理之上；任何桥接设计与模式组合必须同时满足四条公理，违背任一条即构成前置证伪或阻断缺陷。

### 公理 1：Becker 协议失配与 QoS 保持公理（Protocol & QoS Axiom）
> **学术底座**：Becker et al. (LNCS 3938, 2006)、Canal et al. (IEEE TSE 2008)、Yellin & Strom (ACM TOPLAS 1997)、Garlan et al. (ICSE 1995)。

对任意目标 API 切片 $(a, s)$，其源侧与宿主侧接口差异必归属于五个失配维度之子集：
$$M(a, s) \subseteq \{\text{Technical},\ \text{Signature},\ \text{Behavioral},\ \text{Semantic},\ \text{QoS}\}$$
- **可适配性边界**：依据 Yellin & Strom (1997)，若源侧合约要求的硬件信任根、全局同步原子性或内核主权在宿主中不存在且无合法等价状态机，则数学上不存在保真软件适配器，必须触发**前置证伪（Falsified / Unsupported）**并显式暴露拒收，严禁以伪实现掩盖语义断裂。
- **QoS 可观测界**：一切同步/异步跨边界调用必须显式声明 IPC 跳数预算、超时界、非劣效尾延迟（p95/p99）与无 A↔H 双向同步死锁的锁序证据。

### 公理 2：Kell / Drawbridge 非侵入与原生非干扰公理（Non-Intrusiveness & Native Non-Interference Axiom）
> **学术底座**：Kell (J.UCS 2008)、Porter et al. (Drawbridge, ACM ASPLOS 2011)、Andrus et al. (Cider, ACM ASPLOS 2014)。

- **最小侵入择优**：在非侵入外挂适配器（`Adaptors`）与侵入式宿主补丁（`Edits`）之间，默认坚持零宿主源码补丁；仅当证明不存在等价 `Adaptor` 时方可引入受控窄门禁 `Edit`，且侵入成本按**权限面、TCB 增量、共享状态、接口面与恢复复杂度**综合计量，而非仅计代码行数。
- **窄 ABI 与原生控制流隔离**：跨隔离边界只暴露最小版本化 ABI（ABI Narrowing），并满足：
  $$\forall x \in \text{NativeOHOS},\quad \text{ControlPath}(x) \cap \text{CompatBranch}(a) = \varnothing$$
  且动态共享资源（CPU、PSS 内存、RenderService 管线、Binder 线程池、GPU/dmabuf、功耗）受硬上限与独立 `Kill-Switch` 约束，确保原生非干扰可经同机三配置实测复核。

### 公理 3：Garfinkel / Ostia 跨边界不变量与异常闭合公理（Cross-Boundary Invariants & Exception Closure Axiom）
> **学术底座**：Garfinkel (NDSS 2003)、Garfinkel, Pfaff & Rosenblum (Ostia, NDSS 2004)。

任何跨边界桥接层都必须系统防御四类经典安全与语义陷阱，并遵循**委派式最小权限（Ostia Delegation）**：
1. **防状态失步（Anti-State-Desynchronization）**：以宿主权威为唯一真源；影子状态必须绑定单调代际号（`generation` / `epoch`）与 `DeathRecipient` 联合回收，禁止脏缓存冒充权威。
2. **防语义鸿沟（Anti-Semantic-Gap）**：高危操作须在宿主权威侧按调用方真实身份（`getCallingUid` / 安装期签名 ACL / 异步身份绑定）与明确业务用途二次裁决，禁止低层原语遮蔽高层意图。
3. **防检查-使用竞态（Anti-TOCTOU）**：鉴权、安全页退让（支付/密码/锁屏）与资源撤销必须消除异步竞争窗口，敏感态切换遵循零延迟 Fail-Closed 优先原则。
4. **异常与拒收闭合（Exception & Denial Closure）**：全部失败出口映射为 AOSP 同形异常或规范空对象，严禁静默吞异常、伪造成功返回值或触发 `-fno-exceptions` 宿主进程 `abort()`。

### 公理 4：正交可组合批量定理（Orthogonal Composability & Batch Train Theorem）
> **工程底座**：吸收多切片并发集成与自动二分红队理论，约束大规模并行桥接开发。

令 $\mathcal{S} = \{s_1, s_2, \dots, s_n\}$ 为一批拟共同集成到同一不可变列车（Batch Train）中的桥接切片。集合 $\mathcal{S}$ 可安全组合并共享集成验证，当且仅当同时满足四项正交条件：
1. **声明式切片与唯一集成写入**：各切片仅提交独立声明片段（源码、`deploy.fragment.tsv`、`jni.fragment.tsv`），总部署清单与注册表由外部控制器按确定性字典序唯一合成，无目的地/符号冲突；
2. **三图闭合与分离**：明确区分并检查三张依赖图——`requires` 语义依赖闭包、`build_domain` 构建域冲突图、`co_change` 部署闭包图；
3. **共享运行时资源非干扰检查**：文件不相交不等于运行时不相交；凡触及受保护内核/SELinux/共享全局状态/跨 UID 特权者强制升级为串行精工单件（Track-C），不得混入高并发批量列车；
4. **失败可归因性（Attributability）**：整列验证结论严格绑定于整列不可变候选提交树 `integration_tree`；失败时须按依赖闭包执行交互感知二分（区分单因 `SINGLE_CAUSE`、交互集 `INTERACTION_SET`、多故障 `MULTIPLE_FAILURES` 与预算耗尽 `INCONCLUSIVE`），禁止在未复核新上下文的情况下将整列绿灯拆分授予未测子集。

---

## 3. 四层合约继承体系（Four-Layer Contract Inheritance）

为防止抽象概念与具体实例混为一谈，NanHai BridgeLanguage 规定合约按四个严格分层自上而下继承，下层只能**细化或收紧**上层约束，不得弱化上层不变量：

| 层级 | 合约名称 | 所属正交方面 | 职责与核心内容 | 典型载体 |
|---|---|---|---|---|
| **L1** | **平台接口合约（Platform Interface Contract）** | 语义基础 | 固定 AOSP 源版本（如 AOSP 17）的 AIDL/SDK/NDK 方法签名、发布面（`public_sdk`/`system_api`/`none`）、参数语义、异常矩阵与调用方权限前置条件 | `spec/GLOSSARY.md`、AOSP 源码锚点 |
| **L2** | **子系统域合约（Subsystem / Domain Contract）** | 语义基础 | 定义跨方法共享的领域概念、身份主权、权威数据源、跨进程可见性、全局资源上限与形态矩阵（Phone/PC/Tablet/Multi-Display）约束 | `REQ-<ID>.yaml`（`dependencies`, `nfr`, `security_privacy`） |
| **L3** | **模式不变量合约（Pattern Invariant Contract）** | 桥接机制 | 绑定九式操作序列、架构模式（`P-01..P-12` 及其变体）与工程惯用法（`HB-01..HB-12`）必须满足的结构不变量、反例红线与失败出口 | `spec/BRIDGE_PATTERNS_CANONICAL.md` |
| **L4** | **方法实例与证据合约（Method Instance & Evidence Contract）** | 实例证据 | 绑定具体 `commit`/`tree`、物理实现载具落点（`oh-kit`/`app-bridge` 等）、构建产物 SHA-256、设备序列号、双神谕独立判据、三配置回归与故障注入签名回执 | `proof-card.json`、外部控制器签名证据包 |

**继承单调性法则**：
- 实例层（L4）发现的新约束可经 RFC 回写至 L2/L3，但不得原地篡改已冻结的 L1 概念定义；
- 若 L4 证据不足（如缺乏 PC 物理设备），只能缩小 L4 的 `scope` 并将未覆盖形态写入 `non_claims`，不得宣称继承了全形态通过。

---

## 4. 九式操作代数语义（Algebraic Semantics of the Nine Operations）

在完全继承 `spec/NINE_OPERATIONS.md` 冻结定义的基础上，本节给出九式最小算子 $\Omega = \{\text{PASS}, \text{SHIM}, \text{PROJ}, \text{ADAPT}, \text{PROXY}, \text{PORT}, \text{NULL}, \text{SPAWN}, \text{ARB}\}$ 的代数语义规范：

| 算子符号 | 中文名 | 形式语义签名 | 必须保持的不变量 | 强制失败出口 |
|---|---|---|---|---|
| `PASS` | **透传** | $v_A \mapsto v_H,\ v_A \cong v_H$ | 身份、值域编码与生命周期在双侧严格同构 | 编码/范围越界 → `IllegalArgumentException` |
| `SHIM` | **垫片** | $f_A(x) \mapsto \text{entry}(x) \to \text{dispatch}$ | 保持 A 侧调用形态（类/方法/Binder 描述符）且不引入自举递归 | 下游不可达 → 显式错误码，不静默返回空成功 |
| `PROJ` | **读投影** | $\text{Auth}_H \mapsto \text{View}_A$ | 只读引用宿主权威，标注来源、可见性与失效条件（`staleSince` / `nonce`） | 权威不可用 → `UNKNOWN` 或显式 `STALE`（安全路径 Fail-Closed） |
| `ADAPT` | **适配** | $(x_A, \text{proto}_A) \mapsto (x_H, \text{proto}_H)$ | 逐参数声明去向、查表映射与转换损失 $\Delta$ | 不可映射参数/错误码 → 确定性映射为 AOSP 同形异常 |
| `PROXY` | **桥代行** | $\text{Resp}_A \mapsto \text{State}_B$ | 明确责任 owner、有限状态机与资源上限，不膨胀为通用 `system_server` | 代理不可用 → 按业务分级 `FAIL_CLOSED` 或 `PARTIAL_UNAVAILABLE` |
| `PORT` | **移植** | $\text{Spec}_A \mapsto \text{Impl}_B$ | 仅限隔离边界内重建逻辑，附版本差异表与独立 oracle 对照 | 边界外输入 → 显式降级或规范异常 |
| `NULL` | **空对象** | $a \mapsto \bot_A(\text{reason})$ | 返回 AOSP 同形空值/默认拒收，可与成功、不可见、暂态失败严格区分 | 写操作拒收须留机读分级日志（`[NO-EQUIV]`），禁止假成功 |
| `SPAWN` | **桥生** | $\text{ctx} \mapsto (h_B, \text{owner}, \text{gen})$ | 显式声明 `owner`、`generation`、释放协议与 `linkToDeath` 死亡回收 | 创建超上限/落盘失败 → 拒绝创建并释放半成品 |
| `ARB` | **冲突仲裁** | $(\text{Rule}_A, \text{Rule}_H) \mapsto \text{Winner}$ | 按显式优先级裁决（宿主安全红线恒高于功能兼容），产出可审计证据 | 不可裁决冲突 → Fail-Closed 拒绝并记 `CONFLICT` |

### 4.1 算子组合律（Composition Laws）

1. **顺序组合非生成律**：算子串行组合记作 $\omega_1 \triangleright \omega_2 \triangleright \dots \triangleright \omega_k$，必须显式列出执行顺序、各步责任方与失败短路出口；**组合本身不自动产生新的操作 ID 或模式 ID**（严格遵守 `spec/NINE_OPERATIONS.md` 第 15 行）。
2. **吸收与短路律（Fail-Closed Absorption）**：若组合链中任一步骤触发安全拒收 $\bot_{\text{sec}}$，则 $\omega_1 \triangleright \bot_{\text{sec}} \triangleright \omega_3 \equiv \bot_{\text{sec}}$，禁止后续步骤覆写为正常返回。
3. **身份单调传递律**：跨 `SHIM` / `ADAPT` / `PROXY` 组合时，原始调用方身份（UID/PID/UserId/Package）只能被绑定与收窄，不得在异步转发中丢失或提升为桥接进程自身特权。

---

## 5. 桥接语言正式文法（Formal Grammar: EBNF & YAML Subset）

### 5.1 EBNF 抽象文法

```ebnf
BridgeSpec      ::= AspectHeader SemanticBlock MechanismBlock EvidenceBlock ;

AspectHeader    ::= "schema:" StringLiteral
                    "req_id:" ReqId
                    "revision:" PositiveInt ;

SemanticBlock   ::= "apis:" "[" ApiDecl { "," ApiDecl } "]"
                    "authority:" AuthorityRef
                    "assertions:" "[" AssertionDecl { "," AssertionDecl } "]"
                    "non_goals:" "[" StringLiteral { "," StringLiteral } "]" ;

MechanismBlock  ::= "mismatch_set:" "[" MismatchKind { "," MismatchKind } "]"
                    "operations:" OpSequence
                    "arch_patterns:" "[" ArchPatternId { "," ArchPatternId } "]"
                    "eng_idioms:" "[" IdiomId { "," IdiomId } "]"
                    "host_patch_tier:" ("ZERO_PATCH" | "NARROW_GATE_EDIT")
                    "kill_switch:" Identifier
                    "failure_exits:" "[" FailureExit { "," FailureExit } "]" ;

EvidenceBlock   ::= "scope:" ContextScope
                    "non_claims:" "[" StringLiteral { "," StringLiteral } "]"
                    "gates:" SevenGateRecord
                    "evidence_level:" EvidenceTier
                    "certification_status:" CertStatus ;

OpSequence      ::= NineOp { "->" NineOp } ;
NineOp          ::= "透传" | "垫片" | "读投影" | "适配" | "桥代行"
                  | "移植" | "空对象" | "桥生" | "冲突仲裁" ;

MismatchKind    ::= "TECHNICAL" | "SIGNATURE" | "BEHAVIORAL" | "SEMANTIC" | "QOS" ;
ArchPatternId   ::= "P-" Digit Digit [ ".S" Digit ] ;
IdiomId         ::= "HB-" Digit Digit ;
EvidenceTier    ::= "source_only" | "build" | "host" | "device" | "independent_oracle" ;
GateVerdict     ::= "PASS" | "FAIL" | "UNKNOWN" | "BLOCKED" ;
CertStatus      ::= "DRAFT" | "SPEC_APPROVED" | "HOST_VERIFIED"
                  | "HIL_GREEN" | "CERTIFIED_WITHIN_SCOPE"
                  | "FALSIFIED_UNSUPPORTED" | "BLOCKED" | "REVOKED" ;
```

### 5.2 机器交换序列化约束（YAML 1.2 JSON-Compatible Subset）

所有需求规格卡（`REQ-<ID>.yaml`）与证明卡（`proof-card.json`）在工程落地时须满足：
1. **YAML 子集约束**：仅允许 YAML 1.2 的 JSON 兼容子集；**禁止使用锚点（`&`）、别名（`*`）、自定义 tag（`!tag`）、非有限浮点值（`NaN`/`Inf`）及重复键**；
2. **规范摘要（Canonical Digest）**：将对象按 RFC 8785（JCS）序列化为规范 JSON 后计算 SHA-256，确保注释与排版空白不改变语义哈希，而任何语义改动必然变更哈希并要求递增 `revision`；
3. **严格模式校验**：启用 `additionalProperties: false` 与跨字段引用校验，由 `schemas/req-card.schema.json`、`schemas/proof-card.schema.json` 与 `tools/bridge_lint.py` 机械强制执行。

---

## 6. 7-Gate 范围认证公式与证据五阶

吸收红队对早期“普遍充分条件”表述的修正意见，本规范将 7-Gate 严格界定为**有界上下文下的工程范围认证判据（Scoped Engineering Certification）**，并拆分 `G4` 为 `G4A`（构建与主机门）与 `G4B`（真机部署与回滚门），统一 `G6` 为「3 种系统配置 × 3 类测试套件 + 基线回访」。

### 6.1 规范公式

$$\text{CertifiedWithinScope}(a, s, E, C) \iff \underbrace{\Big(G_1 \land G_2 \land G_3\Big)}_{\text{Phase I：设计审图门}} \;\land\; \underbrace{\Big(G_{4A} \land G_{4B} \land G_5 \land G_6 \land G_7\Big)}_{\text{Phase II：运行实证门}} \;\land\; \text{Fresh}(E, C) \;\land\; \text{Match}(E, C) \;\land\; \text{SigValid}(E)$$

其中验证上下文 $C$ 必须显式包含：`req_id`、`req_revision`、`source_locks`（AOSP/OH/Adapter/Harness/Policy）、`candidate_sha`、`candidate_tree`、`artifact_sha256`、`device_profiles`（精确序列号与构建指纹）、`form_factors` 与 `non_claims`。

| 阶段 | 门禁 | 规范定义与最小通过要件 | 不可逾越否决条件 |
|---|---|---|---|
| **Phase I** | **$G_1$ (`T_Becker`)** | 失配五分类、锁定源码锚点（文件路径+行号+内容摘要）、协议/时延/锁序假设、依赖图、NFR 与独立契约断言 | 底层原语缺失且无合法替代 → 直接 `FALSIFIED_UNSUPPORTED`；仅列论文名无契约模型 → `FAIL/BLOCKED` |
| **Phase I** | **$G_2$ (`M_KellDraw`)** | `Adaptor` vs `Edit` 选型、绑定模式（`P-*`/`HB-*`）、所有权白名单、控制流与资源边界推导、硬顶与 `Kill-Switch`、机器重算 Track 一致 | 越界修改、无回滚机制或申报 Track 与风险分类不符 → `BLOCKED` |
| **Phase I** | **$G_3$ (`F_Garf`)** | 资产/信任边界/攻击者威胁模型、四陷阱逐项排查、权威侧鉴权与异步身份绑定、日志隐私、高危风险—断言—G7 多对多覆盖矩阵 | 存在任何未关闭高危义务（**废除 `PASS_WITH_OBLIGATION`**）或未测形态越界宣称 → `BLOCKED` |
| **Phase II** | **$G_{4A}$ (`Build+Host`)** | 双干净隔离环境可复现构建（含 SBOM）、受控工具链签名、主机全量测试与外部签名目录变异测试（100% 击杀声明适用集） | 缺构建链、双建不一致、自选弱变异或旧 `out/` 冒充 → `FAIL/BLOCKED/UNKNOWN` |
| **Phase II** | **$G_{4B}$ (`Deploy+Rollback`)** | 目标序列号真机部署前后哈希一致、服务启动健康检查、一键回滚至最后已知良好基线并复核零残留，且与 `G4A` 共享 `context_digest` | 未上机部署即宣称 `G4 PASS`、或回滚后存在残留 → `FAIL/BLOCKED` |
| **Phase II** | **$G_5$ (`DualOracle`)** | 同一签名 `HB-12` 纯安卓探针在锁定 Android 参照机（Pixel 9）与独立 OH 目标变体（DAYU600 / OP6）运行；`required_assertions == executed_assertions`；以宿主独立事实裁决 | 任一断言 `ABSENT/NOT_RUN` → `UNKNOWN`；空集 `0/0`、桥接自证或参考机混用 → `FAIL/BLOCKED` |
| **Phase II** | **$G_6$ (`ZeroRegress 3×3`)** | **同机同序列号**执行 3 种系统配置（`A` 冻结基线、`B` 合入兼容代码但开关关闭、`C` 开启兼容）× 3 类测试套件（`native` 原生桌面服务、`apps` 基准应用、`performance` 延迟/帧率/PSS/功耗/致命日志）+ 至少一次基线回访 `A'`，满足预注册非劣效阈值与置信区间，且 `Kill-Switch` 零残留 | 缺少 `A/B/C` 任一配置或 `A'` 回访、跨板拼接、仅报均值或事后修改阈值 → `FAIL/UNKNOWN` |
| **Phase II** | **$G_7$ (`FaultInject`)** | 覆盖全部高危威胁：证明故障实际生效（`fault_observed=true`）、故障窗口内安全断言成立、强杀六类资源联合回收（Java Map/Binder Death/InputChannel/RS Node/GPU Fence/SyncGroup）、撤权/非预期 UID/安全页/适用形态验证与板态清理签收 | 仅发送命令未观察故障生效、清理失败未标 `DIRTY` → `UNKNOWN/FAIL` |

### 6.2 门禁裁决与证据五阶单调律

- **唯一合法门禁裁决集合**：`PASS | FAIL | UNKNOWN | BLOCKED`。严禁出现 `PASS_WITH_OBLIGATION`、`SKIPPED` 或未经规则证明适用性的 `NA`。
- **证据五阶与认证状态单调对齐**（严禁结论等级高于实际证据等级）：

| 证据阶梯（`VOCABULARY.md`） | 对应最低门禁前置 | 允许声明最高状态 | 诚实对外表述 |
|---|---|---|---|
| `source_only` | `G1 ∧ G2 ∧ G3 = PASS` | `SPEC_APPROVED` | 设计期通过，仅获构建与实验入场券，尚未验证运行行为 |
| `build` | `SPEC_APPROVED` + 编译归档通过 | `HOST_VERIFIED`（局部） | 指定源码锁下可复现构建，尚未验证行为 |
| `host` | `SPEC_APPROVED` ∧ `G4A = PASS` | `HOST_VERIFIED` | 主机单测与外部变异通过，尚未完成真机部署与双神谕验证 |
| `device` | `HOST_VERIFIED` ∧ `G4B = PASS`（及部分真机项） | `HIL_GREEN`（未全绿前仅局部） | 绑定精确设备序列号与镜像的局部真机实测 |
| `independent_oracle` | 全部 8 项子门 `G1..G7` 均为 `PASS` 且独立外部控制器验签 | `CERTIFIED_WITHIN_SCOPE`（对外简称 `Proven(C)`） | 在声明上下文 $C$ 内经独立外部判据与同机三配置验证通过 |

- **前置证伪分支**：若 $G_1$ 证实宿主缺乏底层原语且不可合法适配，状态进入 `FALSIFIED_UNSUPPORTED`；若需对外暴露显式拒收契约，须另行通过负例拒收探针与零侵入检查，不得将 $G_4..G_7$ 填为 `NA` 后冒充 `CERTIFIED_WITHIN_SCOPE`。
