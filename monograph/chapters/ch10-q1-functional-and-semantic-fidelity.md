# 第 10 章（维度 $\mathcal{Q}_1$）　功能与语义保真维度（Functional & Semantic Fidelity）

> **对应教学彩版**：主版 **`Plate 08`**（《$\mathcal{Q}_6 \otimes \mathcal{S}_5$ 30 格正交张量魔方》之 $\mathcal{Q}_1$ 功能与语义保真切片）；辅版 **`Plate 11`**（《双神谕裁决台、同机 3×3 零回归矩阵与 `G3↔G7` 故障注入实验台》）  
> **所属卷次**：第三卷 · 横切六大正交维度专论（$\mathcal{Q}_1 \perp \mathcal{Q}_2 \perp \mathcal{Q}_3 \perp \mathcal{Q}_4 \perp \mathcal{Q}_5 \perp \mathcal{Q}_6$）  
> **核心科学命题**：在锁定的版本与契约上下文 $\Omega$ 内，跨操作系统桥接 $\mathcal{B}:\mathcal{X}\leadsto\mathcal{Y}$ **做得对不对**——即源系统应用通过桥接层观察到的功能结果、状态迁移与失败语义，是否在显式披露的允许残差 $\Delta_C$ 之内忠实精化源系统权威语义（$\mathrm{Obs}_{\mathcal{Y}\circ\mathcal{B}} \approx_{\Delta_C} \mathrm{Obs}_{\mathcal{X}}$），同时对不可承接表面实现零静默黑洞的确定性处置？

---

## 10.1 维度正交边界声明与第一性原理定位

在全书张量直积空间 $\mathbf{\mathcal{U}}_{\text{Bridge}} = (\mathcal{Q}_1 \perp \cdots \perp \mathcal{Q}_6) \otimes (\mathcal{S}_1 \perp \cdots \perp \mathcal{S}_5)$ 中，维度 $\mathcal{Q}_1$ 严格聚焦于**功能正确性与契约语义保真度** `[AXIOMATIC_PROOF]`。本维度与其他五维的正交划界如下：
- **不涉 $\mathcal{Q}_2$（安全主权）**：是否允许跨越信任边界、是否触发提权或安全主权红线，归 $\mathcal{Q}_2$ 裁决；$\mathcal{Q}_1$ 仅关注既定策略下的**外部可观察语义一致性**——例如当安全策略裁定拒收时，返回的异常类型、错误码或空对象形态是否与源系统契约同形。
- **不涉 $\mathcal{Q}_3$（性能、资源与功耗）**：吞吐、帧率、内存与能耗归 $\mathcal{Q}_3$；$\mathcal{Q}_1$ 仅关注单步与多步迁移的逻辑结果与时序偏序是否保真（超时契约仅就其逻辑语义归属 $\mathcal{Q}_1$，其物理尾延迟预算归 $\mathcal{Q}_3$）。
- **不涉 $\mathcal{Q}_4$（可靠性与故障隔离）**：进程骤死回收、锁序防死锁与宿主零回归归 $\mathcal{Q}_4$；$\mathcal{Q}_1$ 考察正常运行与预期协议错误下的状态机等价性。
- **不涉 $\mathcal{Q}_5$（演进性与侵入度）**与 **$\mathcal{Q}_6$（泛化与可移植性）**：宿主补丁行数与升级维护成本归 $\mathcal{Q}_5$，留出应用泛化与跨芯片迁移归 $\mathcal{Q}_6$；$\mathcal{Q}_1$ 在给定基线 $(\mathcal{X}_v, \mathcal{Y}_w)$ 内定义“何为语义正确”。

从第一性原理出发，跨操作系统桥接之所以无法退化为简单的函数名映射，根源在于源系统 $\mathcal{X}$ 与宿主系统 $\mathcal{Y}$ 的五类结构性失配（Becker 2006 / Canal 2008）`[AXIOMATIC_PROOF]`：
$$\mathcal{M}(\mathcal{X}, \mathcal{Y}) \subseteq \{\text{Technical},\ \text{Signature},\ \text{Behavioral},\ \text{Semantic},\ \text{QoS}\}$$
其中，`Signature` 失配体现为参数类型、位掩码、枚举编码与哨兵值分叉；`Behavioral` 失配体现为同步/异步调用顺序、回调重入时机与隐含生命周期前提分叉；`Semantic` 失配则体现为同名接口背后的系统不变量、默认值与失败后置条件截然不同。功能与语义保真的全部理论任务，便是将这三类核心语义失配收敛至**可形式化表述、可机检审计、可双神谕证伪**的有限契约集合之内。

---

## 10.2 契约表面全分区定理与处置—拒收正交状态机

传统跨 OS 适配工程最普遍的语义溃败，是存在大量未声明行为的**静默黑洞（Silent Semantic Black Hole）**：对未实现或半实现的接口返回硬编码 `0`、`true` 或空字符串，使上层应用误以为操作成功，直至数百毫秒后在无关模块触发不可追踪的状态崩溃。为从数学上根除静默黑洞，建立以下定理 `[AXIOMATIC_PROOF]`。

### 定理 10.1（契约表面全分区定理 / Total Contract Partition Theorem）
设 $\Sigma_{\mathcal{X}}|_{\Omega}$ 为锁定上下文 $\Omega$ 下源系统面向目标生态暴露的有限契约接口与场景全集。一份在 $\mathcal{Q}_1$ 上完备的需求规格与实现映射，必须对 $\Sigma_{\mathcal{X}}|_{\Omega}$ 构成两两互斥且并集全覆盖的三分区：
$$\Sigma_{\mathcal{X}}|_{\Omega} \;=\; \mathbf{Allow} \;\sqcup\; \mathbf{Degrade} \;\sqcup\; \mathbf{Refuse}, \qquad \mathbf{Allow} \cap \mathbf{Degrade} = \mathbf{Degrade} \cap \mathbf{Refuse} = \mathbf{Refuse} \cap \mathbf{Allow} = \varnothing$$
且满足**零黑洞条件**：
$$\rho_{\text{blackhole}} \;=\; \frac{\big|\Sigma_{\mathcal{X}}|_{\Omega} \setminus (\mathbf{Allow} \cup \mathbf{Degrade} \cup \mathbf{Refuse})\big|}{\big|\Sigma_{\mathcal{X}}|_{\Omega}\big|} \;=\; 0$$

在冻结的桥接形式语言（`spec/02-BRIDGE-LANGUAGE.md`）中，上述抽象三分区精确映射为 `disposition`（处置态）与 `refusal_kind`（拒收原因）两个严格正交的机读字段，并与 4D 工程坐标中的状态轴 $X \in \{X_1, X_2, X_3\}$ 绑定 `[LOCAL_TREE_VERIFIED]`：

| 抽象契约分区 | `disposition` | `refusal_kind` | 状态轴 $X$ | 语义保真承诺（$\mathcal{Q}_1$ 义务） | 对应模式与模板示例 |
|---|---|---|---|---|---|
| **$\mathbf{Allow}$（全量正向支持）** | `SUPPORTED` | `NONE` | $X_1 \mid X_2$ | 允许残差 $\Delta_C = \varnothing$，正常与边界断言全量同形 | `P-11` / `TEMPLATE_A, B` |
| **$\mathbf{Degrade}$（显式残差降级）** | `PARTIAL_RESIDUAL` | `NONE` | $X_1 \mid X_2$ | 须在契约中逐项枚举允许残差 $\Delta_C \neq \varnothing$（如精度折算、URI 字段裁剪）并附可观测判定边界 | `P-04 / P-05 / P-09` / `TEMPLATE_C, E` |
| **$\mathbf{Refuse}$（平台差异接受）** | `REJECTED` | `PLATFORM_DIFF_ACCEPTED` | $X_3$ | 显式声明并接受合理平台行为差异，通过负例行为确认闭环 | `P-10.S1` / `TEMPLATE_G` |
| **$\mathbf{Refuse}$（能力缺席负空间）** | `REJECTED` | `CAPABILITY_ABSENT` | $X_3$ | 宿主无对等原语，读查询返同形空对象，写调用抛源侧标准拒收异常，经 `HB-12` 实证 | `P-10 / P-10.S1` / `TEMPLATE_G` |
| **$\mathbf{Refuse}$（安全主权红线）** | `REJECTED` | `SECURITY_SOVEREIGNTY` | $X_3$（$Z_3$ 强制） | 语义输出闭合于 $\bot_C$（同形 `SecurityException` 或安全空值），零副作用（主权裁决本体见第 11 章） | `P-08 + P-10.S1` / `TEMPLATE_F` |

**正交分离的深层意义**：若将“因宿主缺乏硬件能力而拒收”与“因触及不可让渡安全主权而拒收”混为单一的 `UNSUPPORTED` 状态，不仅会误导上层应用重试逻辑，更会在后续版本演进时引发灾难性误判——能力缺席可通过宿主新版本增补 SA 演进为 `SUPPORTED`，而安全主权红线属于宪法级禁区，永不随版本放宽。同时，对于混合诉求（例如某窗口 API 中 95% 为普通应用弹窗需求，5% 为越权系统浮窗需求），必须依据唯一叶决策树 Step 5 通过 `slice_group` 拆分为成对独立切片，分别进入 $\mathbf{Allow}$ 与 $\mathbf{Refuse}$，严禁在同一张契约卡中混拼冲突坐标 `[LOCAL_TREE_VERIFIED]`。

---

## 10.3 五源权威真源抽取管道：消除二手文档与直觉失真

语义保真的第一前提是**准确知道源系统 $\mathcal{X}$ 究竟承诺了什么**。工程史反复证明，仅依赖公开 SDK 文档或工程师记忆编写跨 OS 桥接规格，必然引入隐性前提遗漏（例如未记录的调用线程约束、静默裁剪规则或特定版本变更）。为此，规范确立了五层一手真源反向抽取管道（`process/01-SRS-EXTRACTION-METHOD.md`），强制在进入任何设计模式选型之前完成纯 WHAT 语义锚定 `[LOCAL_TREE_VERIFIED]`：

```mermaid
flowchart TD
    L1["Layer 1: 源系统一手源码与 AIDL/IDL 锚点"] --> L2["Layer 2: 官方 CTS 契约断言与负例矩阵"]
    L2 --> L3["Layer 3: 活体原生参照机 HB-12 实时神谕校准"]
    L3 --> L4["Layer 4: 宿主源码底座能力与门禁逐行对账"]
    L4 --> L5["Layer 5: 商业应用生态静态/动态画像与意图切片"]
    L5 --> OUT["纯 WHAT 需求规格 SRS 与 REQ.yaml (全分区闭合)"]
    L3 -.->|"纠正文档偏差"| L1
    L4 -.->|"识别红线/缺席/外交/窄门"| OUT
```

五层真源在 $\mathcal{Q}_1$ 维度上承担严格互补的去噪职能：
1. **Layer 1（源系统一手源码与 IDL）**：提取精确方法描述符、权限校验注解、边界条件判断与内部状态迁移路径，绑定 `path + line_start..line_end + blob_sha256`，彻底杜绝凭记忆手写签名或将生成 Stub 误作接口契约。
2. **Layer 2（官方合规测试套 CTS）**：抽取平台官方强制保护的外部行为不变量、非法参数异常（如 `IllegalArgumentException`、`NullPointerException`）与边界状态切换序列，补足源码中分散于多层调用链的契约意图。
3. **Layer 3（活体原生源神谕实时校准）**：在锁定系统指纹的物理原生参照机（例如 `AOSP 17.0.0_r1` 实证中的原生参照机 `Pixel 9`）上运行零私有依赖的 `HB-12` 独立探针 APK，实测真实返回值、异常类型与可观测状态，纠偏公开文档过时或厂商行为微差。
4. **Layer 4（宿主底座对账）**：逐项核对宿主系统（如 `OpenHarmony 7.0.0.39`）官方 SA、NDK 与系统服务源码锚点，精确区分“宿主已有跨子系统官方原语（`P-11`）”“宿主引擎缺席（`P-01/P-03/P-10`）”与“仅门禁拦阻（`P-02/P-12`）”，并界定无法无损对齐的允许残差 $\Delta_C$。
5. **Layer 5（目标生态应用画像与意图切片）**：扫描真实应用集合的静态调用与运行期轨迹，分离高频核心语义与低频边缘特权调用，使 $\mathbf{Allow} \sqcup \mathbf{Degrade} \sqcup \mathbf{Refuse}$ 的切分贴合真实用户意图而非盲目一刀切。

---

## 10.4 状态机弱双模拟、精确值域规范化与 `HB-03` 反模式纠偏

### 10.4.1 标号迁移系统（LTS）与模 $\Delta_C$ 有界上下文可观测精化

令源系统 $\mathcal{X}$ 与宿主系统 $\mathcal{Y}$ 分别建模为标号迁移系统 $\mathcal{L}_{\mathcal{X}} = (S_{\mathcal{X}}, \Sigma_{\mathcal{X}}^{\text{in}} \cup \Sigma_{\mathcal{X}}^{\text{out}} \cup \{\tau_{\mathcal{X}}\}, \to_{\mathcal{X}}, s_{\mathcal{X},0}, \mathrm{Obs}_{\mathcal{X}})$ 与 $\mathcal{L}_{\mathcal{Y}}$，桥接转换器为三元组 $\mathcal{B} = (\tau_{\text{req}}, \rho_{\text{resp}}, \delta_{\text{fail}})$，伴随有界桥接状态空间 $S_B$（$X_1$ 时 $S_B = \varnothing$，$X_2$ 时 $S_B \neq \varnothing$）`[AXIOMATIC_PROOF]`。

由于桥接层在内部可能需要将单次源系统调用展开为多次宿主内部迁移（$\tau$ 沉默步序列 $y^* \in (\Sigma_{\mathcal{Y}}^{\text{in}})^*$），强双模拟（Strong Bisimulation）在跨 OS 场景下过于严苛且不成立；$\mathcal{Q}_1$ 的形式化正确性判据定义为**模允许残差 $\Delta_C$ 的有界上下文弱双模拟精化（Bounded-Context Weak Observational Refinement）** `[AXIOMATIC_PROOF]`：

设关系 $\mathcal{R} \subseteq S_{\mathcal{X}} \times (S_B \times S_{\mathcal{Y}})$，称复合系统 $\mathcal{L}_{B \parallel \mathcal{Y}}$ 在锁定上下文 $C$ 下模 $\Delta_C$ 语义保真精化 $\mathcal{L}_{\mathcal{X}}$（记作 $\mathcal{L}_{B \parallel \mathcal{Y}} \preceq_{C, \Delta_C} \mathcal{L}_{\mathcal{X}}$），当且仅当 $(s_{\mathcal{X},0}, (s_{B,0}, s_{\mathcal{Y},0})) \in \mathcal{R}$ 且对任意 $(s_{\mathcal{X}}, (s_B, s_{\mathcal{Y}})) \in \mathcal{R}$ 与任意上下文合法输入 $a \in \Sigma_{\mathcal{X}}^{\text{in}}|_C$：
1. **正向模拟（Forward Observable Match）**：若 $a \in \mathbf{Allow} \cup \mathbf{Degrade}$ 且 $(s_B, s_{\mathcal{Y}}) \xrightarrow{a}_{B \parallel \mathcal{Y}} \xRightarrow{\tau^*} (s'_B, s'_{\mathcal{Y}})$ 产出外部观察 $o_{\mathcal{Y}} = \rho_{\text{resp}}(s'_B, s'_{\mathcal{Y}})$，则存在源系统弱迁移 $s_{\mathcal{X}} \xRightarrow{a}_{\mathcal{X}} s'_{\mathcal{X}}$ 产出观察 $o_{\mathcal{X}} = \mathrm{Obs}_{\mathcal{X}}(s'_{\mathcal{X}})$，使得 $(o_{\mathcal{X}}, o_{\mathcal{Y}}) \in \Delta_C$ 且 $(s'_{\mathcal{X}}, (s'_B, s'_{\mathcal{Y}})) \in \mathcal{R}$。
2. **负空间拒收闭合（Refusal Closure）**：若 $a \in \mathbf{Refuse}$，则 $(s_B, s_{\mathcal{Y}}) \xrightarrow{a}_{B \parallel \mathcal{Y}} (s_B, s_{\mathcal{Y}})$ 保持宿主状态不变，且 $\delta_{\text{fail}}(a) \in \bot_C$ 与源系统契约定义的异常类或空对象同形。
3. **九式算子语义保持**：九个规范处置算子（`PASS`、`SHIM`、`PROJ`、`ADAPT`、`PROXY`、`PORT`、`NULL`、`SPAWN`、`ARB`）组合而成的 `OperationGraph` 必须逐参数声明去向与残差，确保任何输入分支既不丢弃必要状态，也不在下游不可达时伪造成功响应 `[LOCAL_TREE_VERIFIED]`。

### 10.4.2 精确值域、枚举查表（`HB-09`）与 `HB-03` 哨兵规范化

跨 OS 语义失真极易隐藏在“类型看似兼容但值域编码失配”的细节之中，典型表现有三类：
1. **枚举与位掩码盲猜失配**：两个操作系统的标志位（如窗口布局标志、音频流类型、通知重要级别、输入键码）往往仅在名称上相近而数值完全独立。工程惯用法 **`HB-09`** 强制要求逐名核对双侧真实头文件，以有序 `constexpr` 查表实现双射或显式单射映射；遇到未映射枚举值必须返回 `std::nullopt` 或显式 `UNMAPPED` 枚举，**严禁静默折叠为数值 `0`**（例如未知电池电量绝不可静默映射为 `0%` 触发应用误判低电关机，未知可见性不可静默映射为 `View.VISIBLE == 0`）`[LOCAL_TREE_VERIFIED]`。
2. **错误码双向无损投影**：源系统与宿主系统的错误码集合通常不存在全局双射。正确的投影策略是将宿主底层错误码映射至源系统契约定义的等价语义异常或 POSIX `errno` / `NTSTATUS` 簇，并在 `ADAPT` 算子中固定确定性映射表，避免将“瞬态资源忙（`EAGAIN`）”误投为“永久权限拒绝（`EACCES`）”或反之。
3. **`HB-03` 显式未设态规范化与反转反模式纠偏**：当桥接层需要管理双端主键（例如 `IBinder ↔ ohHandle`）与跨调用会话字段时，工程惯用法 **`HB-03`** 规定采用**双键令牌注册表 + 单实体原子 `*SessionRecord` + 显式未设态编码**——即使用显式状态枚举（如 `enum class BindState { UNBOUND, VISIBLE, HIDDEN }`）或代数和类型（`std::optional<T>` / `Optional<T>`）严格隔离“尚未绑定/尚未设置（`UNSET`）”与一切合法业务值 `[LOCAL_TREE_VERIFIED]`。
   - **致命反模式纠偏**：早期适配器代码中常见将裸整型字段初始化为 `-1`（`const int UNSET = -1`）作为未设哨兵。这种写法在跨 OS 语义投影中构成严重的**类型—状态混叠缺陷**：一方面，在许多源/宿主 API 中，`-1` 本身即是合法业务值（如 Android `WindowManager.LayoutParams.MATCH_PARENT == -1`、相对层序 `z = -1`、POSIX 错误返回 `-1`）；另一方面，若某次字段重置误将未设态写为 `0`，又会与 `View.VISIBLE == 0`、`DISPLAY_DEFAULT == 0` 或 `RESULT_OK == 0` 发生静默碰撞。因此，`HB-03` 的正确铁律是**以类型系统在编译期彻底消灭魔数哨兵混叠**，绝不用带内魔数替代代数状态位。

---

## 10.5 双神谕观察偏差度量与防伪绿灯机制

理论上的弱双模拟必须落地为可自动化判定的实验度量体系。$\mathcal{Q}_1$ 维度的量化指标由**三项核心度量**与**一条防伪铁律**共同组成 `[AXIOMATIC_PROOF]` `[LOCAL_TREE_VERIFIED]`：

| 度量符号 | 名称 | 形式化定义 | 合格门禁阈值 | 数据来源与防伪约束 |
|---|---|---|---|---|
| $M_{\text{bh}}$ | 未定义语义黑洞率 | $\big|\Sigma_{\mathcal{X}}|_{\Omega} \setminus (\mathbf{Allow}\sqcup\mathbf{Degrade}\sqcup\mathbf{Refuse})\big| / \big|\Sigma_{\mathcal{X}}|_{\Omega}\big|$ | $= 0$ | `bridge_lint.py req` 静态全分区核查 |
| $M_{\text{oracle}}$ | 双神谕观察偏差数 | $\big|\{ t \in \mathcal{T}_{\text{probe}} \mid (\mathrm{Obs}_{\mathcal{X}}^{\text{ref}}(t), \mathrm{Obs}_{\mathcal{Y}\circ\mathcal{B}}(t)) \notin \Delta_C \}\big|$ | $= 0$（$\mathbf{Allow}/\mathbf{Degrade}$）；负例全同形（$\mathbf{Refuse}$） | 同一 SHA-256 `HB-12` 纯安卓探针双跑，外部独立观测比对 |
| $M_{\text{exec}}$ | 必选断言实际执行率 | $\big|\text{ExecutedAssertions} \cap \text{RequiredAssertions}\big| / \big|\text{RequiredAssertions}\big|$ | $= 100\%$（且 `Required ≠ ∅`） | `run_suite.py` 强制 `required == executed`，废除 `ABSENT` 放行 |
| $M_{\text{resid}}$ | 未披露隐性残差数 | 运行期观测到偏差但未登记于 `REQ.allowed_residuals` 的条目数 | $= 0$ | 外部聚合器基于 `hidumper`/窗口树/通知库/截屏独立重算 |

**防伪绿灯核心规则（`process/02-FORWARD-DEV-PIPELINE.md` G5 校验链）** `[LOCAL_TREE_VERIFIED]`：
1. **阻断空跑假绿**：校验 `--only` 过滤集与冻结 `suite.json` 精确匹配且非空，彻底堵死 `0/0 passed` 伪造通过。
2. **阻断 `ABSENT` 洗绿**：正向契约仅接受显式 `pass`；废除 `outcome != "fail"` 判定逻辑，任何未预期 `ABSENT` 或 `NOT_RUN` 一律判退出码 `20 UNKNOWN`。
3. **阻断桥层自证**：外部聚合器必须以宿主系统独立可观测事实（如窗口树转储、系统通知队列、合成截屏像素、审计日志）重算裁决；若断言预期值源自 `BRIDGE_LOG`（桥层自身打印的成功日志），校验器直接判 `32 EVIDENCE_MISMATCH`。

---

## 10.6 跨历史与当代实例解剖：语义保真的五十年实证

不同历史范式的经典系统与当代工业实证，在 $\mathcal{Q}_1$ 维度上呈现出高度一致的结构规律：

| 系统项目 | 证据分级 | 核心语义失配锚点 | $\mathcal{Q}_1$ 保真机制与残差治理 |
|---|---|---|---|
| **FreeBSD Linuxulator** | `[UPSTREAM_PUBLIC_REPO_VERIFIED]` | `sys/amd64/linux/linux_sysvec.c` 与 `sys/compat/linux/linux_emul.c` 中的系统调用号、`errno` 映射表与信号号转换 | 内核态逐表无损双向投影 `errno` 与信号掩码，维持 Linux 二进制 ABI 在信号传递与错误返回上的弱双模拟一致性 |
| **Wine / Proton** | `[UPSTREAM_PUBLIC_REPO_VERIFIED]` | `dlls/ntdll/` 的 `NTSTATUS ↔ POSIX errno` 映射与 `dlls/win32u/` 窗口消息队列语义 | 以 `ntdll` 作为 NT 原语语义边界，对大小写不敏感路径、重解析点与 SEH 异常语义执行确定性转换，无法对齐的内核驱动接口显式拒收 |
| **Cygwin** | `[UPSTREAM_PUBLIC_REPO_VERIFIED]` | `winsup/cygwin/path.cc`（POSIX 路径与符号链接语义）与 `winsup/cygwin/sigproc.cc`（异步信号递送） | 在 Win32 对象语义之上通过用户态模拟层重建 POSIX 路径与信号状态机，以高额实现复杂度换取 POSIX 语义保真（其代价将在第 12 章 $\mathcal{Q}_3$ 另行解剖） |
| **Android 17 $\leadsto$ OH 7.0.0.39（`S-03` 剪贴板）** | `[LOCAL_TREE_VERIFIED]` | 剪贴板读写与前台焦点约束、URI 权限载体语义差异 | 采用 `TEMPLATE_B`（`P-11` 官方 Pasteboard 外交转译）：文本读写归入 $\mathbf{Allow}$；URI 跨生态字段裁剪显式登记为 $\Delta_C$（$\mathbf{Degrade}$）；后台越权读取归入 $\mathbf{Refuse}$ 并闭合返回同形 `null` |
| **Android 17 $\leadsto$ OH 7.0.0.39（`W4-01a/b` 常规与特权悬浮窗）** | `[LOCAL_TREE_VERIFIED]` | AOSP `Settings.canDrawOverlays` / `IWindowSession.addToDisplayAsUser`（常规浮窗）与 `WindowManager.LayoutParams.TYPE_SYSTEM_ERROR`（特权后台浮窗）在 OH `SceneBoard` 浮窗配置/ACL 门禁与安全主权红线上的分叉 | 经 `slice_group` 拆分为常规悬浮窗受控放行（`W4-01a`，$\mathbf{Allow}$ / `P-12` `TEMPLATE_E` 配置与 ACL 窄门禁）与特权后台悬浮窗主权拒收（`W4-01b`，$\mathbf{Refuse}$ / `P-08` `TEMPLATE_F` `SECURITY_SOVEREIGNTY`，仅提供 LiveView 信息型降级路径），双跑 `HB-12` 探针校验常规浮窗可见性精化与特权浮窗同形拒收闭合 |

---

## 10.7 构造性反例与失效边界分析

### 反例 10.1：`HB-03` 反转反模式——裸整型哨兵 `UNSET = -1` 引发的可见性与布局语义撕裂 `[LOCAL_TREE_VERIFIED]` `[AXIOMATIC_PROOF]`
- **前置条件**：桥接层在会话记录中将窗口可见性或布局尺寸缓存为 `int cachedWidth = -1; int cachedVisibility = -1;`，约定 `-1` 表示“尚未同步到宿主（`UNSET`）”，并在重排函数中使用 `if (cachedWidth == -1) skipHostUpdate();` 或在未初始化回退中默认返回 `0`。
- **破坏点**：
  1. 在 Android `ViewGroup.LayoutParams` 中，`MATCH_PARENT` 的精确常量值恰为 `-1`。当应用显式将子窗宽度由固定像素 `480` 切换为 `MATCH_PARENT (-1)` 时，桥接层将合法业务值 `-1` 误判为 `UNSET` 哨兵并跳过宿主更新，导致双端状态机彻底失步；
  2. 反向情形同样致命：若开发者为规避 `-1` 冲突而改用 `0` 作为未设哨兵，则 `View.VISIBLE == 0` 立即与未设态混叠，使尚未挂载的隐藏窗口被错误投影为可见态。
- **观测症状**：在 `HB-12` 几何探针中，原生参照机窗口随父容器拉伸至全宽，目标机却僵死在旧尺寸 `480 px`；双神谕偏差度量 $M_{\text{oracle}} > 0$，且桥层日志因“跳过未设态”无任何报错。
- **修复定理**：严格执行 `HB-03` 代数状态隔离原则——以显式判别联合（C++ `std::optional<int>` / `enum class BindState { UNBOUND, BOUND }`；Java 独立 `boolean isBound` + 不可变值对象或 `enum`）将**存在性/绑定态**与**业务值域**正交解耦，并在主机单测（`G4A`）中对 `-1`、`0`、`INT_MIN`、`INT_MAX` 全部边界哨兵值执行变异测试。

### 反例 10.2：残差隐匿与 `ABSENT` 静默放行导致的假弱双模拟 `[LOCAL_TREE_VERIFIED]` `[AXIOMATIC_PROOF]`
- **前置条件**：某跨 OS 通知或剪贴板适配切片在宿主缺失某项可选元数据（例如自定义富媒体行动按钮或跨进程 URI 授权令牌）时，未将该行为登记为 `PARTIAL_RESIDUAL` 与允许残差 $\Delta_C$，而是直接丢弃参数并返回 `true`；同时测试套件采用宽松判据 `outcome != "fail"` 聚合结果。
- **破坏点**：当上层应用依赖 `setPrimaryClip()` 返回成功即假设接收方可通过 `ContentProvider` URI 读取附件时，接收方在另一进程读取到空载荷并崩溃；而验证流水线因对应 URI 断言未执行（标记为 `ABSENT`）被 `outcome != "fail"` 误判通过，导致缺陷穿透上线。
- **观测症状**：表面呈现 `100% pass` 假绿灯，实则 $M_{\text{exec}} < 100\%$ 且 $M_{\text{resid}} > 0$，违反定理 10.1 的零黑洞条件与弱双模拟精化义务 $\text{Obl}_1$。
- **修复定理**：强制启用双道机械防线——设计期凡存在参数丢弃或行为折算必须在 `REQ.yaml` 显式声明 `disposition = PARTIAL_RESIDUAL` 与结构化 `allowed_residuals`（$\Delta_C$）；验证期 `run_suite.py` 强制执行 `required_assertion_ids == executed_assertion_ids` 且正向断言只接受显式 `pass`，将任何未预期 `ABSENT` 立即阻断为 `20 UNKNOWN`。

### 反例 10.3：未知枚举静默折叠为 `0` 引发的反向语义反转 `[LOCAL_TREE_VERIFIED]`
- **前置条件**：某位掩码转换函数使用默认分支 `default: return 0;` 处理宿主新增或未识别的枚举值（例如音频焦点状态或电源健康状态），未遵循 `HB-09` 显式 `UNMAPPED` 规范。
- **破坏点**：在目标源系统语义中，数值 `0` 往往并非“无/未知”，而是具有强烈正向或极端语义的合法常量（如 `BATTERY_HEALTH_UNKNOWN` 与 `0%` 电量区分、`AUDIOFOCUS_NONE` 与特定流类型索引 `0 = STREAM_VOICE_CALL`）。静默返回 `0` 将未知状态强制映射为特定合法状态，破坏状态机单调性。
- **观测症状**：当宿主扩展新状态码时，应用被错误路由至通话音量通道或触发虚假低电量保护逻辑。
- **修复定理**：严格落实 `HB-09` 逐名 `constexpr` 查表与显式 `std::nullopt` / `UNMAPPED` 返回，并在调用边界结合 `P-10.S1` 输出机读降级/拒收标记，绝不以魔法零值掩盖映射缺口。

---

## 10.8 工程校验规则与本章小结

为将 $\mathcal{Q}_1$ 的理论不变量固化为不可绕过的工程红线，全流水线执行四项机械校验门禁 `[LOCAL_TREE_VERIFIED]`：
1. **静态全分区与纯 WHAT 门禁（`G1`）**：`bridge_lint.py req` 核查每个 `REQ.yaml` 必须具备完备的五层真源锚点（`aosp_anchor`、`oh_anchor`）、互斥合法的 `(X, disposition, refusal_kind)` 状态组合、显式 `non_goals` 与 `slice_group` 拆分边界，且 SRS 正文零实现方案污染。
2. **值域与算子一致性审图（`G1 / G4A`）**：静态扫描与主机变异测试核查 `HB-03` 无裸 `-1/0` 哨兵混叠、`HB-09` 无静默零值折叠，验证 `OperationGraph` 全部失败边闭合至 $\bot_C$。
3. **双神谕独立实证门禁（`G5`）**：锁定同一 SHA-256 的 `HB-12` 纯安卓探针 APK 双跑参照机与目标机，以宿主外部独立事实重算 $M_{\text{oracle}} = 0$ 与 $M_{\text{exec}} = 100\%$。
4. **证据单调性约束**：未经 `G5` 双神谕与负空间实证通过前，状态最高仅可停留于 `SPEC_APPROVED`（`E1`）或 `DESIGN_FALSIFIED`（`E1`），严禁越级宣称 `CERTIFIED_WITHIN_SCOPE` 或 `FALSIFIED_UNSUPPORTED`（`E5`）。

**小结**：维度 $\mathcal{Q}_1$ 确立了跨操作系统桥接的“语义真理标准”。通过**契约全分区定理**消灭静默黑洞，通过**五源真源管道**锚定事实真相，通过**弱双模拟与 `HB-03`/`HB-09` 规范化**封堵值域与哨兵混叠，并通过**防伪双神谕实验**将语义等价性转化为可复现、可证伪的客观度量，从而为后续安全、性能、可靠性、演进性与可移植性五个正交维度奠定了严密的正确性基石。
