# 第 14 章（维度 $\mathcal{Q}_5$）　演进性、宿主侵入度与维护成本维度（Evolvability, Invasion & Maintenance）

> **对应教学彩版**：主版 **`Plate 08`**（《$\mathcal{Q}_6 \otimes \mathcal{S}_5$ 30 格正交张量魔方》之 $\mathcal{Q}_5$ 演进性、宿主侵入度与维护成本切片）；辅版 **`Plate 14`**（《$\mathcal{S}_5$ 水平服务批产分流：`hardware_sensitive` 剥离与 `oh_wire_contract` 探针》）  
> **所属卷次**：第三卷 · 横切六大正交维度专论（$\mathcal{Q}_1 \perp \mathcal{Q}_2 \perp \mathcal{Q}_3 \perp \mathcal{Q}_4 \perp \mathcal{Q}_5 \perp \mathcal{Q}_6$）  
> **核心科学命题**：当源操作系统 $\mathcal{X}$ 与宿主操作系统 $\mathcal{Y}$ 在数年周期内沿着各自独立路线图持续滚动升级时，跨操作系统桥接 $\mathcal{B}:\mathcal{X}\leadsto\mathcal{Y}$ **活不活得下去、维护成本会不会指数爆炸**——即如何以最小侵入分级治理、公理 4 组合非干涉、版本漂移检测与交互感知 `Bisect` 机制，系统性对抗历史上的“内核侵入衰变律”？

---

## 14.1 维度正交边界声明与内核侵入衰变律

在六维正交体系中，维度 $\mathcal{Q}_5$ 严格聚焦于**时间跨度上的长期可演进性、宿主代码侵入深度与双 OS 迭代维护经济学** `[AXIOMATIC_PROOF]`。本维度与其他五维严格划界：
- **正交于 $\mathcal{Q}_1$（功能保真）与 $\mathcal{Q}_2$（安全主权）**：即使一项桥接方案在当前时刻 $t_0$ 功能全绿且安全合规，若它以散落于宿主内核 40 个文件的魔改补丁为代价，则在宿主两次季度更新后就会陷入合并冲突死局——该长期生存危机归属 $\mathcal{Q}_5$。
- **正交于 $\mathcal{Q}_3$（性能资源）与 $\mathcal{Q}_4$（故障恢复）**：运行期时延与骤死清理归 $\mathcal{Q}_3$ 与 $\mathcal{Q}_4$；$\mathcal{Q}_5$ 考察的是**工程变更周期内**的人力/算力维护成本、单次版本升级冲突率与单切片独立回退率。
- **正交于 $\mathcal{Q}_6$（应用泛化与硬件可移植）**：$\mathcal{Q}_6$ 解决“横向跨未知应用与跨物理芯片”的泛化问题；$\mathcal{Q}_5$ 解决“纵向跨 OS 版本时间轴 $(\mathcal{X}_v, \mathcal{Y}_w) \to (\mathcal{X}_{v+1}, \mathcal{Y}_{w+1})$”的演进与抗腐化问题。

### 定律 14.1（内核侵入衰变律 / Law of Kernel-Invasion Decay）
纵观五十年跨操作系统桥接史，凡是将大量源系统专有语义深度硬编码进宿主私有内核或核心框架内部实现的项目，几乎无一例外在双 OS 独立演进中走向维护崩塌或被迫重写 `[AXIOMATIC_PROOF]`：
- **历史实证谱系**：
  1. **WSL1（`lxcore.sys` 内核系统调用翻译层）$\to$ WSL2** `[DOCUMENTATION_ONLY]`：在 NT 内核内部逐条追赶高速演进的 Linux 系统调用语义，维护成本与边角行为滞后随 Linux 新特性持续累积，最终促使架构整体迁徙至微虚机运行真实 Linux 内核；
  2. **Darling 早期 LKM 内核模块 $\to$ `darlingserver` 用户态守护** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：Linux 内核内部非稳定内部 ABI（`task_struct`、`mm_struct` 等）几乎每个内核小版本都在变动，维护私有内核模块 `darling-mach` 陷入永无止境的内核版本追赶，最终迫使项目退回用户态 `src/external/darlingserver/`；
  3. **Anbox（深度耦合宿主内核 Binder/Ashmem 模块与特定 Android 容器钩子）$\to$ Waydroid（模块化用户态 `tools/services/` + 标准 `libgbinder`）** `[UPSTREAM_PUBLIC_REPO_VERIFIED]` 与 **ARC++ $\to$ ARCVM** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：同样印证了“深耦合宿主机内部实现细节的桥接层必然随宿主升级迅速腐化”的宿命。

可将上述历史规律形式化为**双 OS 耦合维护熵模型** `[AXIOMATIC_PROOF]`。设每个演进周期内源侧接口漂移率为 $\lambda_{\mathcal{X}}$，宿主内部非公开符号漂移率为 $\lambda_{\mathcal{Y}}^{\text{int}}$（远高于宿主公开稳定 ABI 漂移率 $\lambda_{\mathcal{Y}}^{\text{pub}}$，即 $\lambda_{\mathcal{Y}}^{\text{int}} \gg \lambda_{\mathcal{Y}}^{\text{pub}}$）。若桥接实现触及的宿主内部非公开耦合点数为 $k_{\text{int}}$，宿主补丁与桥接切片之间的隐式耦合图边数为 $E_{\text{coup}}$，则单个升级周期的期望修复成本 $C_{\text{maint}}$ 满足：
$$C_{\text{maint}} \;=\; c_0 \cdot \lambda_{\mathcal{X}} \cdot |\mathcal{I}_{\mathcal{X}}| \;+\; c_1 \cdot \lambda_{\mathcal{Y}}^{\text{pub}} \cdot |\mathcal{I}_{\mathcal{Y}}^{\text{pub}}| \;+\; c_2 \cdot \lambda_{\mathcal{Y}}^{\text{int}} \cdot k_{\text{int}} \cdot \big(1 + \alpha E_{\text{coup}}\big)$$
可见，对抗内核侵入衰变律的唯一第一性原理出路，就是**压低 $k_{\text{int}} \to 0$（能外挂绝不改宿主）**、**消除跨切片隐式耦合 $E_{\text{coup}} \to 0$（公理 4 正交组合）**，并以自动化漂移探测与对数级二分排障压缩 $c_0, c_1$。

---

## 14.2 宿主侵入度分级治理：零补丁默认 vs. 最小可撤回窄门禁

依据公理 2（最小侵入与原生非干扰，Kell 2008 / Drawbridge 2011），外挂适配器（`Adaptor`）恒优先于侵入式宿主修改（`Edit`），且侵入成本绝不能仅用代码行数（LOC）单一衡量，而必须按五维侵入向量综合计量 `[AXIOMATIC_PROOF]` `[LOCAL_TREE_VERIFIED]`：
$$\mathbf{I}_{\text{cost}} \;=\; \big(\Delta\text{PrivSurface},\; \Delta\text{TCB},\; \Delta\text{SharedMutableState},\; \Delta\text{InternalABI},\; \text{RollbackComplexity}\big)$$

将宿主侵入度分级与冻结的 4D 坐标 $(X, Y, Z, T)$ 及 `host_patch_tier` 精确咬合，确立三级刚性治理宪章（`spec/02-BRIDGE-LANGUAGE.md`、`spec/03-DESIGN-PATTERNS.md`、`spec/05-AOSP17-OH70-PROFILE.md`）`[LOCAL_TREE_VERIFIED]`：

| 侵入治理层级 | 对应 4D 坐标与 `host_patch_tier` | 适用模式与工程惯用法 | 准入铁律与硬预算约束 |
|---|---|---|---|
| **一级：零补丁默认宪章（Default Zero-Patch）** | `host_patch_tier = ZERO_PATCH`；主力落于无状态 $X_1$（`TEMPLATE_A`: `(X1, Y1\|Y3, Z1, T0)`）与有界状态 $X_2$ 外挂域（`Y1/Y3`, `Z1`） | `P-11`（官方 SA 外交）、`P-03`（父窗局部下沉）、`P-07`、`HB-06`（版本化 C ABI 弱耦合） | 绝对默认选项；关键高漂移子系统（如 OH `foundation/window/`）实行 **0 补丁铁律**；满足公理 4 时直接进入 `TRACK_B` 高吞吐批量车道 |
| **二级：最小可撤回窄门禁（Minimal Retractable Narrow Gate）** | `host_patch_tier = NARROW_GATE_EDIT`；受限于有界态 $X_2$ 窄门禁复用（`TEMPLATE_E`: `(X2, Y3\|Y4, Z2, T2)`） | `P-12`（底座既有引擎窄门禁复用）+ `P-02`（安装期 ACL）+ `HB-10`（无异常预检窄补丁） | 必须同时通过**五道硬门**：① 必要性证伪证明；② 补丁行数与触及文件数硬预算；③ 原生控制流零交集；④ 独立 `Kill-Switch` 一键零残留可撤回；⑤ 强制入 `TRACK_C` 串行精工车道与独立人工 GO（`Y4` 严禁 `TRACK_B`） |
| **三级：架构级显式退让（Architectural Withdrawal）** | `X = X3`（`TEMPLATE_F` / `TEMPLATE_G`） | `P-08`（主权红线拒收）、`P-10 / P-10.S1`（能力缺席与差异接受） | 若维持功能需要大规模侵入宿主核心或突破补丁预算/主权边界，果断选择显式拒收或平台差异接受，绝不以不可维护的魔改换取虚高兼容率 |

### 最小可撤回窄门禁（$X_2 + \text{P-12} + \text{HB-10}$）的必要性证明协议
以 `AOSP 17.0.0_r1` $\leadsto$ `OpenHarmony 7.0.0.39` 的 AMS 窄门禁（例如针对 `APP_ANDROID` 租户的 `IsAndroidServiceTarget` 分流入口）为例，任何申请开启 `NARROW_GATE_EDIT` 的切片必须提交机读**必要性证明（Necessity Proof）** `[LOCAL_TREE_VERIFIED]`：
1. **零补丁路径证伪证据**：在隔离 worktree 中经 Design Swarm 受控对照实验证实，纯 `ZERO_PATCH`（`Y1 / Y3`）路线因宿主硬编码可见性检查或租户类型门拦截而无法在公开 ABI 上完成契约目标；
2. **原生控制流零交集证明（公理 2）**：静态控制流图（CFG）与动态覆盖率证实：
   $$\forall x \in \mathrm{Native}(\mathcal{Y}),\quad \mathrm{ControlPath}(x) \;\cap\; \mathrm{CompatBranch}(a) \;=\; \varnothing$$
   原生应用流量绝不执行任何兼容补丁分支，且 `Kill-Switch` 关闭时整段补丁退化为恒等空操作（`B_DISABLED` 与 `A_BASELINE` 行为等价）；
3. **补丁行数与触及面硬预算**：在子系统 `REQ.yaml` 与策略清单中对每个允许窄门禁的子系统设定单点触及文件数与净增代码行数硬顶（`diff` 越界即被 `G4A` 静态所有权扫描判 `51 OWNERSHIP_VIOLATION`），并且所有入口执行 `HB-10` 无异常 JSON/Schema 预检，不连带放宽原生权限校验。

---

## 14.3 公理 4 组合非干涉与切片级独立可维护性

即便单条桥接切片实现了零补丁，当工程规模扩展至几十乃至上百条差异（如 $D_{69}$ 全局差异全集）并行开发与演进时，切片之间的隐式耦合依然会迅速制造“改一处崩十处”的维护泥潭。桥接形式语言以**公理 4（有界正交组合准入准则）**建立批量集成的数学防火墙（`spec/04-FORMAL-FOUNDATIONS.md` §2）`[AXIOMATIC_PROOF]` `[LOCAL_TREE_VERIFIED]`：

令 $\mathcal{S} = \{s_1, \dots, s_n\}$ 为拟合并进入同一不可变批量列车（Batch Train）或共享演进基线的切片集合，其满足**组合非干涉可维护性**的五项准入条件为：
1. **声明式唯一集成**：每枚切片严禁直接手改总清单、总注册表或全局构建脚本，只能提交独立声明片段（如 `deploy.fragment.tsv`、`jni.fragment.tsv`），由独立控制器按 `requires` 拓扑序与 `slice_id` 字典序确定性合成，根除手工合并冲突；
2. **三图闭合**：语义依赖图（`requires`）、构建域冲突图（`build_domain`）与部署闭包图（`co_change`）全部闭合且无环；
3. **写集正交（无共享宿主可变状态）**：令 $W_{\mathcal{Y}}(s_i)$ 为切片 $s_i$ 对宿主持久化槽位、全局系统策略表或跨进程共享锁的可变写集，强制满足：
   $$\forall i \neq j,\quad W_{\mathcal{Y}}(s_i) \;\cap\; W_{\mathcal{Y}}(s_j) \;=\; \varnothing$$
4. **配额可加性（无共享宿主配额争用）**：各切片占用的提醒槽位、通知频控桶、GPU 纹理导入配额与线程池预算之和严格小于宿主硬顶：
   $$\sum_{i=1}^{n} \mathrm{Quota}_q(s_i) \;<\; \mathrm{Cap}_{\mathcal{Y}, q}$$
5. **高危串行隔离（零 `Y4` 与零 `R3` 混装）**：凡触及宿主补丁（`Y4`）、跨 UID 守护（`V-BRIDGE-DAEMON`）或引导镜像（`V-ZYGOTE-BOOT`）的高敏切片，强制退出批量列车进入 `TRACK_C`（$N=1$ 独占验证），杜绝高爆炸半径变更污染常规演进车道。

---

## 14.4 双 OS 滚动升级漂移检测与 `Bisect` 可维护性经济学

### 14.4.1 版本锁、可计算摘要与四类漂移防线

为防止双 OS 滚动升级将“昨日绿灯的证明”悄然变成“今日失效的废纸”，规范构筑了四道机械漂移探测防线 `[LOCAL_TREE_VERIFIED]`：
1. **精确版本锁与基线漂移阻断（`41 BASE_DRIFT` / `40 EVIDENCE_STALE`）**：依据公设 B1 与 Phase 0 规则，全部真源仓（`aosp`、`oh`、`adapter`、`westlake-harness`、`gate_policy`）均绑定精确 commit SHA，严禁跟踪浮动分支；一旦主干 `main` 推进（`merge_base != main`）或观测窗口超时（`main_observed_at > 15 min`），晋级控制器立即判 `41 BASE_DRIFT` 并将旧证明标为 `EVIDENCE_STALE`，迫使变更在最新基线重验。
2. **密码学可计算摘要（`realization_digest` & `context_digest`）**：经 RFC 8785 规范序列化计算的 `realization_digest` 锁定全部坐标、模式、惯用法与载具，`context_digest` 绑定源需求摘要与验证范围，任何静默修改配置或遗漏载具都会立即触发 `32 EVIDENCE_MISMATCH`。
3. **JNI 签名漂移单点隔离（`HB-05`）**：面对源系统大版本升级导致的个别 Java/JNI 方法签名漂移，工程惯用法 **`HB-05`** 强制逐方法调用 `RegisterNatives(cls, &m, 1)`，单条签名失配时执行 `ExceptionClear()` 保留原生实现并精确上报该单点漂移，末行严格返回 `0`（严禁返回成功计数冒充 `JNI_OK`），避免 1 个签名变化拖垮整组模块注册 `[LOCAL_TREE_VERIFIED]`。
4. **测试替身保真漂移拦截（`55 STALE_DOUBLE`）**：主机单测（`G4A`）使用的宿主行为替身必须登记保真合同并定期与真实宿主接口差分对账，超期未对账直接返回 `55 STALE_DOUBLE`，杜绝替身与真实宿主越漂越远。

### 14.4.2 不可变 Batch Train 与交互感知 `Auto-Bisect` 的维护经济学

在规模化维护数十枚切片的演进周期中，若每次合入单个切片即独占物理硬件跑全套 `G4B–G7`（假设单次整列设备窗口耗时 $T_{\text{dev}}$），处理 $N$ 枚切片的串行成本高达 $N \cdot T_{\text{dev}}$。采用不可变批量列车（Batch Train `[S1..S7]`，稳态批大小 $N \le 30$）合并验证可将无故障场景下的单切片硬件成本摊薄至 $T_{\text{dev}} / N$。

当集成列车出现回归故障时，维护经济学的核心挑战是**快速精准归因且不误赦罪魁或交互故障**。流程规范（`process/02-FORWARD-DEV-PIPELINE.md` Phase 5）采用**交互感知自动二分（Interaction-Aware Auto-Bisect + `ddmin`）** `[LOCAL_TREE_VERIFIED]`：

```mermaid
flowchart TD
    FAIL["不可变 Batch Train 实测回归 (提取失败指纹 FP)"] --> REPRO{"同板复核基线 A 与原列车可复现?"}
    REPRO -- "不可复现" --> FLAKY["标记 FLAKY / QUARANTINED (禁重跑洗绿)"]
    REPRO -- "确定复现" --> SPLIT["按 requires 闭包二分拆分子集 (预算 <= ceil(log2 N) + 2)"]
    SPLIT --> PAIR["收敛至双元素区间 {S4, S5}"]
    PAIR --> S4["必跑单切片隔离实验: [S4] 与 [S5]"]
    S4 -- "[S4] 复现 且 [S5] 不复现" --> SINGLE["裁决 SINGLE_CAUSE(S4): 踢出并重封新 train_id"]
    S4 -- "[S4] 与 [S5] 均不复现 但 {S4,S5} 复现" --> DDMIN["裁决 INTERACTION_SET({S4,S5}): 暴露违反公理 4 隐式耦合"]
    SINGLE --> NOTE["其余切片仅标 SUSPECT_CLEARED_FOR_FP (须重封整列重跑 G4-G7)"]
```

**经济学复杂度对比** `[AXIOMATIC_PROOF]`：
- 设批量规模为 $N$，单因素回归发生概率为 $p$。纯串行单件验证的期望硬件轮次为 $N$；批量列车 + 交互感知 `Auto-Bisect` 在无故障时仅需 $1$ 轮，在出现单切片故障时仅需 $1 + \lceil \log_2 N \rceil + 2$ 轮（含强制的 `[S4]`/`[S5]` 单切片复现确认步），在 $N = 16$ 时将定位轮次上限压缩在 $7$ 轮以内（复杂度由 $O(N)$ 降至 $O(\log N)$）；
- 当故障源于罕见的双切片未建模交互时，`ddmin` 自动识别最小交互故障集 `{S4, S5}`，并将其转化为新的公理 4 静态检查规则经 `RFC-<ID>` 反哺 `bridge_lint.py`，使同类维护成本随时间单调递减而非累积膨胀。

| 度量符号 | 指标名称 | 形式化判据 | 硬门禁目标 | 采集与校验载体 |
|---|---|---|---|---|
| $E_{\text{patch}}$ | 宿主底座侵入量 | 宿主底座净增补丁行数与触及文件数（分 `foundation/window/` 等高敏域独立计账） | `foundation/window/ = 0`；非 WMS 窄门禁严格受 REQ 硬顶与 `HB-10` 约束 | `G2` 侵入审图 + `G4A` 静态 diff 所有权扫描 |
| $E_{\text{drift}}$ | 单次 OS 升级冲突率 | OS 版本步进时需人工重写的切片占总认证切片之比 | 公开 ABI 切片趋近 $0$；任何基线变动自动触发 `41 BASE_DRIFT` | `Phase 6` 防漂移守护 + `HB-05/HB-06` 边界探针 |
| $E_{\text{revert}}$ | 单切片独立可回退率 | 通过 `Kill-Switch` 或剔除声明片段可零残留独立撤回的切片占比 | $= 100\%$ | `G4B` 一键回滚门 + 声明式唯一合成校验 |
| $E_{\text{bisect}}$ | 集成故障归因轮次 | 从整列回归到锁定 `SINGLE_CAUSE` / `INTERACTION_SET` 所需硬件复现轮次 | $\le \min(8, \max(4, \lceil \log_2 N \rceil + 2))$ | `Phase 5` Auto-Bisect 控制器日志 |

---

## 14.5 构造性反例与失效边界分析

### 反例 14.1：整组批量 `RegisterNatives` 因源 OS 单方法签名漂移引发整模块连坐瘫痪 `[LOCAL_TREE_VERIFIED]`
- **前置条件**：桥接层将窗口与输入子系统的 25 个 JNI 桥接方法打包为一个 `JNINativeMethod gMethods[25]` 数组，在加载初始化函数 `JNI_OnLoad` 中一次性调用 `env->RegisterNatives(cls, gMethods, 25)`。
- **破坏点**：当源系统从旧小版本滚动升级至新修订版时，其中一个非核心调试辅助方法的新增参数导致其 JNI 签名发生变化。由于 `RegisterNatives` 批量注册具有“一处失配整体中止并挂起 `NoSuchMethodError`”的语义，剩余 24 个完全兼容的核心方法全部注册失败，且未清除的挂起异常导致后续任意 JNI 调用直接崩溃。
- **观测症状**：一次微小的源系统安全补丁升级即令整个窗口桥接模块启动黑屏，升级冲突率 $E_{\text{drift}}$ 瞬间放大 25 倍。
- **修复定理**：严格落实 **`HB-05`** 逐方法隔离注册——循环执行 `RegisterNatives(cls, &m, 1)`，捕获单条失败后立即 `ExceptionClear()` 并记录结构化漂移日志、保留未覆写的原实现，循环结束后严格返回 `0`（`JNI_OK`），将单方法升级漂移的爆炸半径精确收束至该单一方法。

### 反例 14.2：违反公理 4 混装共享宿主可变状态切片，并将整列绿灯拆授予未重测真子集 `[AXIOMATIC_PROOF]` `[LOCAL_TREE_VERIFIED]`
- **前置条件**：切片 $S_4$ 与切片 $S_5$ 均需写入宿主的同一全局通知频控配置槽位（即 $W_{\mathcal{Y}}(S_4) \cap W_{\mathcal{Y}}(S_5) \neq \varnothing$），但编列时疏忽了写集冲突检查，将二者共同编入批次 $\{S_1, \dots, S_8\}$；随后整列在合并测试中触发频控越界失败，二分后排除 $S_4$ 时，团队直接假设“其余子集 $\{S_1,S_2,S_3,S_5,S_6,S_7,S_8\}$ 已经随原列车验证完毕”，未经重封重跑即直接签发 `CERTIFIED_WITHIN_SCOPE`。
- **破坏点**：
  1. 两枚切片单独运行时各占配额 60% 均合法，但并置后合计占用 120% 触发宿主配额溢出（典型的非单调组合交互故障）；
  2. 更危险的是，整列绿灯或局部二分排除仅绑定于特定的 `integration_tree` 与单一失败指纹 `FP`——剔除 $S_4$ 后构建产物与运行时调度时序已发生变化，可能暴露出此前被 $S_4$ 掩盖的 $S_5$ 隐藏缺陷。
- **观测症状**：在 `Auto-Bisect` 中呈现 `[S4] → NOT_REPRODUCED`、`[S5] → NOT_REPRODUCED` 而 `{S4, S5} → REPRODUCED`；若绕过重封直接放行剩余子集，在线上立即引发另一类未捕获回归。
- **修复定理**：严守公理 4 写集与配额准入检查；二分阶段必须执行 `[S4]` 与 `[S5]` 单切片隔离复现以精确区分 `SINGLE_CAUSE` 与 `INTERACTION_SET`；其余切片在重组新 `train_id` 并完整重跑 `G4–G7` 之前，**只允许标注 `SUSPECT_CLEARED_FOR_FP`**，绝不可拆解授予 `CERTIFIED_WITHIN_SCOPE`。

### 反例 14.3：缺失 `Kill-Switch` 与原生零交集约束的侵入式宿主补丁引发升级死锁 `[AXIOMATIC_PROOF]` `[LOCAL_TREE_VERIFIED]`
- **前置条件**：开发者为缩短短期排期，绕过 `P-12` 必要性审查直接在宿主 `WindowManager` 核心布局算法中内联插入 180 行兼容判断逻辑，既未隔离于 `APP_ANDROID` 租户分支（破坏原生控制流零交集），也未设置独立运行时 `Kill-Switch`。
- **破坏点**：当宿主 OS 升级至下一季度基线并重构窗口布局管线时，180 行侵入代码产生大面积三方合并冲突；且在生产环境发现原生窗口出现偶发错位时，无法通过开关瞬间熔断回退，只能等待重新刷写完整系统镜像。
- **观测症状**：合并升级停滞数周，紧急回滚 RTO 从秒级劣化至小时级，完美重演内核侵入衰变律。
- **修复定理**：坚决捍卫 `foundation/window/` 等高漂移核心的 `ZERO_PATCH` 铁律；确需在非禁区实施 `NARROW_GATE_EDIT` 时，强制过 `P-12` 五道门与 `G4B` 一键回滚验收，确保任意宿主补丁随时可一键归零撤回。

---

## 14.6 工程校验规则与本章小结

维度 $\mathcal{Q}_5$ 通过四项机械化治理规则保障桥接工程跨越多年双 OS 演进周期而不腐化 `[LOCAL_TREE_VERIFIED]`：
1. **侵入度与车道强联锁（`G2`）**：`bridge_lint.py` 硬性禁止 `Y == Y4` 进入 `TRACK_B` 或伪标 `ZERO_PATCH`；凡启用 `HB-10` 或 `P-12` 窄补丁均须提交必要性证明、独立 `Kill-Switch` 并落入 `TRACK_C` 串行审批。
2. **公理 4 封列准入与声明式合成（Phase 4）**：控制器在封列前自动核查三图闭合、写集正交与配额硬顶，禁止切片直接篡改共享总清单。
3. **漂移零容忍与防伪晋级（Phase 6）**：强制 `merge_base == main`、`tested_sha == promoted_sha`、`tested_tree == promoted_tree` 与 `context_digest` 四重一致，连续 14 天未产出有效 `main` 候选自动冻结扩列，迫使分支及时回流。
4. **交互感知二分与 `DEBT-<ID>` 记账（Phase 5 & 7）**：单切片 `[S4]` 实证分离单因与交互集，所有临时降级与技术债必须登记 `DEBT-<ID>` 并纳入逾期阻断门禁，共性失配经 `RFC-<ID>` 反哺校验器规则。

**小结**：维度 $\mathcal{Q}_5$ 决定了跨操作系统桥接是“一次性演示原型”还是“可服役十年的工业基础设施”。唯有正视**内核侵入衰变律**，将**零补丁默认**刻入架构基因，把极少数必需的**窄门禁**关进必要性证明、补丁硬预算与 `Kill-Switch` 的制度笼子，再辅以**公理 4 正交组合**、**`HB-05`/`HB-06` 漂移防火墙**与对数级 **`Auto-Bisect`** 排障机制，方能在源与宿主双双高速演进的洪流中永葆架构生命力。
