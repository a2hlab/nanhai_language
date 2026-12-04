# 第 15 章（维度 $\mathcal{Q}_6$）　契约泛化与硬件可移植维度（Generalization & Hardware Portability）

> **对应教学彩版**：主版 **`Plate 14`**（《$\mathcal{S}_5$ 水平服务批产分流：`hardware_sensitive` 剥离与 `oh_wire_contract` 探针》）；辅版 **`Plate 11`**（双神谕与跨芯片验证台）与 **`Plate 08`**（$\mathcal{Q}_6$ 切片）  
> **所属卷次**：第三卷 · 横切六大正交维度专论（$\mathcal{Q}_1 \perp \mathcal{Q}_2 \perp \mathcal{Q}_3 \perp \mathcal{Q}_4 \perp \mathcal{Q}_5 \perp \mathcal{Q}_6$）  
> **核心科学命题**：当输入从“开发期已知的十几个标杆应用”换为**素未谋面的未知第三方合法应用**，或者运行平台从“当前开发板”换为**另一颗完全不同厂商 SoC / GPU 驱动栈的新芯片**时，跨操作系统桥接 $\mathcal{B}:\mathcal{X}\leadsto\mathcal{Y}$ **还能不能成立**——即如何以三元边界公设（B2 × B3）严格界定应用生态泛化与条件硬件可移植的数学边界？

---

## 15.1 维度正交边界声明与三元边界公设（B2 × B3）

在全书六维正交空间中，维度 $\mathcal{Q}_6$ 严格聚焦于**空间与样本维度上的外部有效性（External Validity）**——包含“跨未知应用生态的契约泛化能力”与“跨异构硬件平台的条件可移植能力”两个互补支柱 `[AXIOMATIC_PROOF]`。本维度与其他五维严格划界：
- **正交于 $\mathcal{Q}_1$（功能保真）**：$\mathcal{Q}_1$ 定义单个接口契约对不对；$\mathcal{Q}_6$ 追问该正确性是靠**通用的契约语义对齐**实现的（因而能自然泛化到未知应用），还是靠针对特定包名的硬编码特判伪造出来的（遇到未知应用立即崩塌）。
- **正交于 $\mathcal{Q}_2$（安全主权）、$\mathcal{Q}_3$（性能资源）与 $\mathcal{Q}_4$（可靠性）**：安全红线、性能预算与故障恢复在每块芯片上都必须独立满足；$\mathcal{Q}_6$ 专门决定**哪些桥接代码与验证证据可以跨芯片条件复用，哪些必须逐芯片独立重建与实证**。
- **正交于 $\mathcal{Q}_5$（纵向版本演进）**：$\mathcal{Q}_5$ 治理同一平台上随 OS 版本时间轴演进的维护成本（锚定公设 B1 版本锁）；$\mathcal{Q}_6$ 在锁定 OS 版本 $(\mathcal{X}_v, \mathcal{Y}_w)$ 的同一时间截面上，治理**横向跨应用样本空间与跨物理硬件空间**的推广边界（锚定公设 B2 与公设 B3）。

回溯第一卷确立的三元边界公设（第一卷第 2.3 节、`spec/05-AOSP17-OH70-PROFILE.md` §1）`[AXIOMATIC_PROOF]` `[LOCAL_TREE_VERIFIED]`：
$$\Omega \;=\; \Big\langle (\mathcal{X}_v, \mathcal{Y}_w),\; \mathcal{C}_{\mathrm{contract}},\; \mathcal{H}_{\mathrm{wire}} \Big\rangle$$
其中：
- **公设 B1（OS 版本锁定）**：所有结论严格限定于精确锁定的源/宿主版本对 $(\mathcal{X}_v, \mathcal{Y}_w)$（如 `AOSP 17.0.0_r1` $\leadsto$ `OpenHarmony 7.0.0.39`），此项由 $\mathcal{Q}_5$ 管控漂移；
- **公设 B2（契约泛化与零包名特判）**：桥接语义仅依赖于源系统公开及规范化 API 契约集合 $\mathcal{C}_{\mathrm{contract}}$，严禁在桥接生产代码中嵌入任何针对具体商业应用包名或签名的业务逻辑特判，从而在合法契约域内对未知应用保持结构化泛化能力；
- **公设 B3（`system_server` 逻辑层条件硬件可移植性）**：将桥接栈严格切分为“硬件无关框架逻辑层（`hardware_sensitive: false`）”与“硬件敏感驱动/外设切面（`hardware_sensitive: true`）”，前者在满足底层线协议与平台能力探针集合 $\mathcal{H}_{\mathrm{wire}}$（即 `oh_wire_contract`）的任意同版本硬件平台上具备条件可移植性，后者则强制实行逐芯片独立实证，严禁跨驱动栈继承真机证明。

---

## 15.2 公设 B2 深度解剖：零包名特判、契约泛化与留出真实应用队列

### 15.2.1 为何包名特判是跨 OS 桥接的学术毒药？

在商业跨 OS 兼容层实践中，迫于短期交付压力，工程团队极易滑向“按热门应用包名打补丁（App-Specific Hack）”的捷径，例如编写 `if (pkgName.equals("com.vendor.superapp")) { forceCustomLayout(); }`。从第一性原理审视，包名特判同时破坏了三项基本科学原则 `[AXIOMATIC_PROOF]`：
1. **破坏语义函数的外延独立性**：在源系统 $\mathcal{X}$ 的标号迁移系统中，合法 API 的行为是接口签名、参数值与权限状态的函数 $f_{\mathcal{X}}(\text{api}, \text{args}, \text{perms})$，而非应用标识符 $\text{pkgId}$ 的任意函数。引入 $\text{pkgId}$ 条件分支等价于在桥接转换器 $\tau_{\text{req}}$ 中人为注入源系统并不存在的隐藏状态依赖；
2. **导致组合爆炸与过拟合**：应用生态包含数百万款独立演进的二进制包，按包名修补使维护规模随应用总数 $N_{\text{eco}}$ 线性发散（$O(N_{\text{eco}})$），而按系统接口契约对齐的复杂度仅与有限 API 表面规模 $|\Sigma_{\mathcal{X}}|_{\Omega}|$ 成正比（$O(1)$ 相对于生态规模）；
3. **掩盖真实契约缺口**：特判绕过了根因分析，使真正缺失的通用语义（例如某个窗口避让区计算错误或广播派发时序偏差）继续潜伏，一旦该热门应用改版重构，或用户安装一款同机制的新应用，缺陷立即全面复发。

因此，公设 B2 与定理 III（实现完备）强制规定：**桥接生产代码中的硬编码商业包名特判数必须严格等于 $0$**（注：安装期读取应用自身清单声明的 `<queries>` 白名单 ACL 属于通用元信息机制 `P-02`，绝非硬编码商业包名）。

### 15.2.2 训练集画像 vs. 留出真实应用队列（Held-out Cohort）外部有效性验证

需要精确区分五层真源管道中的 **Layer 5（商业 APK 生态画像）** 与 **公设 B2 留出集验收**：
- **探索/发现期（Training / Discovery Cohort $\mathcal{A}_{\text{train}}$）**：使用一组代表性商业应用扫描高频调用 API 与真实交互意图，其唯一合法产出是**提炼出通用的、剥离包名的 API 契约需求 `REQ-<ID>.yaml`**，绝不是面向该应用集的私有分支；
- **独立泛化验收期（Held-out Cohort $\mathcal{A}_{\text{heldout}}$）**：构造与发现期应用集合严格不相交（$\mathcal{A}_{\text{train}} \cap \mathcal{A}_{\text{heldout}} = \varnothing$）的真实第三方应用留出队列，覆盖金融、社交、媒体、工具、办公等异构类型，在不修改一行桥接代码的前提下直接部署实测核心链路（安装 $\to$ 冷启动 $\to$ 渲染/输入 $\to$ 通知/剪贴板 $\to$ 后台恢复 $\to$ 卸载）。

**外部有效性判定律与 `non_claims` 诚实边界** `[AXIOMATIC_PROOF]` `[LOCAL_TREE_VERIFIED]`：
$$\mathrm{GenRate}(\mathcal{A}_{\text{heldout}}) \;=\; \frac{\big|\{ a \in \mathcal{A}_{\text{heldout}} \mid \mathrm{CoreJourneyPass}(a) \land \mathrm{NoUnclaimedCrash}(a) \}\big|}{|\mathcal{A}_{\text{heldout}}|}$$
同时依据证据单调性铁律，即便 $\mathcal{A}_{\text{heldout}}$ 达到高通过率，任何未被抽样覆盖的商业应用私有 NDK 路径或未实测设备形态（如 `PC`、`TABLET`、`FOLDABLE`、`MULTI_DISPLAY`）仍必须显式写入 `proof-card.json` 的 **`non_claims`** 字段，绝不允许将有限队列结果夸大为“100% 兼容全域未知应用”。

---

## 15.3 公设 B3 深度解剖：条件硬件可移植性 vs. 硬件敏感切面显式剥离

### 15.3.1 为何 `system_server` 框架逻辑层（$D_{69}$ 中精确 `58/69 = 84.1%`）具备条件硬件可移植性？

操作系统软件栈呈现出清晰的物理—逻辑分层特征。经对冻结机读台账 `nanhai_language/examples/differences-69.json` 逐条统计，在 Android $\leadsto$ OpenHarmony 跨 OS 桥接全域 69 项系统差异（$D_{69}$）及高频 `system_server` 服务（AMS 10 项、PMS 12 项中 11 项、WMS 逻辑树与剪贴板/通知/闹钟/权限代理等）中，精确有 **`58/69（84.1%）`** 的差异项标定为 `hardware_sensitive: false`，工作在**纯指令集无关或标准 ABI 封装的框架逻辑层**（Java/ART 字节码与只依赖标准 POSIX/`musl`/官方 SA 接口的 C++ 适配层；注：面向全量 `system_server` 逻辑表面的宏观估算区间约 85–90%，属待全量标定项）`[LOCAL_TREE_VERIFIED]`。

**定理 15.1（条件硬件可移植性定理 / Conditional Hardware Portability Theorem）** `[AXIOMATIC_PROOF]`：
设桥接切片 $s$ 标注为 `hardware_sensitive: false`，且其依赖集合仅包含标准用户态 ABI、框架协议转换与宿主官方 SA/NDK 契约（不直接触碰特定 GPU 驱动扩展、专有 Gralloc 内存布局、硬件编解码器私参或 SoC 专属 TEE/HAL 实现）。若目标新硬件平台 $H_2$ 在相同锁定版本 $(\mathcal{X}_v, \mathcal{Y}_w)$ 下完整通过平台线协议基线探针集合 **`oh_wire_contract`**（即 $H_2 \models \mathcal{H}_{\mathrm{wire}}$），则切片 $s$ 在 $H_2$ 上具备**源码零修改复用的条件可移植性**：
$$\Big(\neg \mathrm{HardwareSensitive}(s) \;\land\; H_1 \models \mathcal{H}_{\mathrm{wire}} \;\land\; H_2 \models \mathcal{H}_{\mathrm{wire}}\Big) \;\Longrightarrow\; \mathrm{CodePortable}(s, H_1 \to H_2)$$

其中，**`oh_wire_contract`**（底层平台线协议基线探针集）是公设 B3 成立的**必要先决条件**——它绝非一句口头假设，而是一套上新芯片时最先运行的自动化基线自检套件，负责核验五类基础契约在新板卡内核与系统镜像上均如实就位 `[LOCAL_TREE_VERIFIED]`：
1. **IPC / Binder 线协议探针**：核验内核 Binder 驱动事务大小上限、跨进程 `fd` 传递、`DeathRecipient` 投递与 `callingUid/callingPid` 凭证准确性；
2. **共享内存与 POSIX/VFS 探针**：核验 `Ashmem`/memfd 匿名共享内存映射、文件锁、原子重命名与宿主应用沙箱挂载路径语义；
3. **官方 SA / NDK ABI 版本探针**：核验宿主 `SAMGR` 注册表、`AccessToken`、Pasteboard、Notification、`WindowManager` 官方 SA 符号版本表（对接 `HB-06` `struct_version/struct_size` 强检）；
4. **运行时底座与信号探针**：核验 ART/Bionic 与宿主 `musl`/ELF Linker 符号命名空间隔离及信号栈行为；
5. **系统时钟与唤醒基础探针**：核验单调时钟（`CLOCK_MONOTONIC`）精度与基础电源事件派发。

### 15.3.2 `hardware_sensitive: true` 切面的显式剥离与逐芯片独立实证制度

与上述 $D_{69}$ 中 `58/69（84.1%）` 的硬件无关逻辑层形成鲜明对比的是余下精确 **`11/69（15.9%）`** 的**硬件强敏感切面**（逐项清单：`W3-05`、`W4-03`、`W4-04`、`PMS-06`、`M-01`、`M-02`、`M-04`、`M-05`、`M-06`、`M-11`、`M-12`）——这些切面直接暴露于不同 SoC 厂商（例如 ARM Mali GPU 栈 vs. Qualcomm Adreno GPU 栈）在显存步幅对齐（Gralloc stride/modifier）、色彩格式（AFBC / UBWC 压缩纹理）、GPU 同步围栏（Sync Fence）语义、硬解色彩空间、相机/音频 HAL 缓冲队列与物理安全芯片（TEE）上的深层异构性 `[LOCAL_TREE_VERIFIED]`。

```mermaid
flowchart TD
    SLICE["待认证桥接切片 s (位于锁定版本 Xv -> Yw)"] --> CHECK{"是否触及 GPU/HAL/编解码/硬件挖洞/TEE?"}
    CHECK -- "否: hardware_sensitive = false (D69 中 58/69 = 84.1%)" --> WIRE{"新芯片平台 H2 是否通过 oh_wire_contract 探针?"}
    WIRE -- "通过" --> PORT["条件免改代码复用: 逻辑层跨芯片可移植 (仅需平台基线确认)"]
    WIRE -- "未通过" --> BLOCK["退出 60 DEVICE_UNHEALTHY: 须先补齐底座线协议契约"]
    CHECK -- "是: hardware_sensitive = true (D69 中 11/69 = 15.9%)" --> SPLIT["强制显式剥离至独立载具与构建队列"]
    SPLIT --> MALI["V-GPU-MALI (如 DAYU600-OH): 独立构建 + G4B..G7 全量真机取证"]
    SPLIT --> ADRENO["V-GPU-ADRENO (如 OnePlus6-OH): 独立构建 + G4B..G7 全量真机取证"]
    MALI -.->|"严禁跨驱动栈继承证明"| ADRENO
    ADRENO -.->|"严禁反向跨驱动栈继承"| MALI
```

在 `AOSP 17.0.0_r1` $\leadsto$ `OpenHarmony 7.0.0.39` 的工程实例剖面（`spec/05-AOSP17-OH70-PROFILE.md` §1.3 & §6、`process/02-FORWARD-DEV-PIPELINE.md` §0.1）中，规范对硬件敏感切片实施四项刚性隔离制度 `[LOCAL_TREE_VERIFIED]`：
1. **显式布尔标定与载具分流**：在 `REQ-<ID>.yaml` 中强制声明 `hardware_sensitive: true`，物理部署载具必须显式绑定具体驱动栈（`V-GPU-MALI` 或 `V-GPU-ADRENO`），严禁混装在通用的 `V-APP-BRIDGE` 中偷渡跨芯复用；
2. **强制显式剥离清单**：凡涉及 **`W4-03` 媒体负 `z-order` 硬件挖洞（`hwBelow=1`）**、**`W4-04` 有界缓存环离屏合成（`P-04.S1` + `HB-08`）**、**`W3-05` 硬件显示哈希**、EGL/Vulkan 驱动岛、视频硬件编解码（MediaCodec）、相机/音频 HAL 及硬件信任根者，一律强制标为 `hardware_sensitive: true`；
3. **逐芯片独立列车与独立归档**：在唯一 `policy/device-matrix.yaml` 下，`DAYU600-OH`（`V-GPU-MALI`）与 `OnePlus6-OH`（`V-GPU-ADRENO`）作为两个独立移植目标变体分别构建、分别封列（Batch Train 分列归档）、分别执行 `G4B..G7`；
4. **跨驱动栈证明禁继承门禁**：`proof-card.json` 的 `scope.device_profiles` 与 `context_digest` 密码学锁定物理硬件剖面；任何企图将 Mali 平台生成的 `CERTIFIED_WITHIN_SCOPE` 证明卡直接套用于 Adreno 平台（或反之）的行为，均会被校验器直接判 `32 EVIDENCE_MISMATCH` / `42 CONTEXT_DRIFT` 阻断。

---

## 15.4 跨历史与当代项目的泛化与硬件可移植对照矩阵

| 系统项目 | 证据分级 | 应用泛化机制（对标 B2） | 硬件可移植与驱动剥离架构（对标 B3） |
|---|---|---|---|
| **Wine / Proton（DXVK / VKD3D）** | `[UPSTREAM_PUBLIC_REPO_VERIFIED]` | 基于 Win32 / DirectX 公开 ABI 契约泛化海量商业游戏；极少数游戏历史引擎 Bug 以独立可审配置层隔离，而非破坏通用内核契约 | 通过将 Direct3D 翻译至标准 Vulkan 契约实现跨 AMD/NVIDIA/Intel GPU 的逻辑可移植性，而将特定 GPU 驱动缺陷显式隔离于驱动 quirk 探测层 |
| **Waydroid** | `[UPSTREAM_PUBLIC_REPO_VERIFIED]` | 用户态 `tools/services/` 面向标准 Android 框架接口实现通用硬件/剪贴板/通知桥接 | 逻辑服务层硬件无关，而 `hwcomposer/wayland-hwc.cpp` 的 DMA-BUF/Gralloc 缓冲区格式与 GPU 渲染路径高度依赖宿主机 Mesa/专有驱动栈，须按板卡适配 |
| **ChromeOS ARCVM** | `[UPSTREAM_PUBLIC_REPO_VERIFIED]` | 面向完整 Android 框架契约运行商店未知应用 | `crosvm` 与 `sommelier` 协议层高度跨平台复用，而 `virtio-gpu` / 硬件视频编解码直通层严格按不同 Chromebook SoC（x86 Intel/AMD vs. ARM MediaTek/Qualcomm）逐芯实证 |
| **Android 17 $\leadsto$ OH 7.0.0.39（范式 VI）** | `[LOCAL_TREE_VERIFIED]` | 零硬编码商业包名特判 + 留出真实 APK 队列独立验收 + 未测形态强制写入 `non_claims` | $D_{69}$ 中逻辑层精确 **`58/69（84.1%）`**（AMS/PMS/WMS 逻辑树与官方 SA 外交）经 `oh_wire_contract` 实现条件跨芯复用；精确 **`11/69（15.9%）`**（`W4-03`/`W4-04`/`W3-05`/`PMS-06` 及 `M-*` 编解码/HAL）标定 `hardware_sensitive: true`，`DAYU600-OH (V-GPU-MALI)` 与 `OnePlus6-OH (V-GPU-ADRENO)` 逐芯独立取证 |

---

## 15.5 $\mathcal{Q}_6$ 量化度量指标与校验矩阵

| 度量符号 | 指标名称 | 形式化判据 | 硬门禁目标 | 校验与采集载体 |
|---|---|---|---|---|
| $G_{\text{pkg}}$ | 生产代码硬编码商业包名数 | 桥接源码静态 AST/词法扫描命中的硬编码商业包名特判分支总数 | $= 0$ | `G4A` 静态扫描门禁（禁商业包名特判） |
| $G_{\text{heldout}}$ | 留出真实 APK 队列核心链路通过率 | $\mathcal{A}_{\text{heldout}}$（与发现集严格不相交）核心场景零崩溃通过比例 | 满足目标里程碑预注册外部有效性阈值 | 待实机标定项（Measurement Slot：独立留出队列跑批） |
| $G_{\text{wire}}$ | 新芯片 `oh_wire_contract` 通过率 | 目标硬件平台对 5 类线协议与官方 ABI 基础探针的通过率 | $= 100\%$（逻辑层迁移前置条件） | Phase 0 新硬件准入基线套件 |
| $G_{\text{reuse}}$ | 跨芯片免改代码复用率 | 在满足 `oh_wire_contract` 的新 SoC 上源码零修改直接通过 `G5` 的逻辑层切片占比 | 对应 $D_{69}$ 全部 `hardware_sensitive: false` 切面（实盘基线 **`58/69 = 84.1%`**；全量 `system_server` 估算约 85–90% 待全量标定） | 待实机标定项（Measurement Slot：`DAYU600-OH` ↔ `OnePlus6-OH` 跨板对账） |
| $G_{\text{hw\_iso}}$ | 硬件敏感项跨芯非法继承拦截率 | 企图复用他芯 `hardware_sensitive: true` 证明卡时被校验器阻断的占比 | $= 100\%$ | `bridge_lint.py` `context_digest` 与 `device_profiles` 强检 |

---

## 15.6 构造性反例与失效边界分析

### 反例 15.1：针对热门应用硬编码包名特判引发留出队列与改名马甲包即刻失效 `[AXIOMATIC_PROOF]` `[LOCAL_TREE_VERIFIED]`
- **前置条件**：在解决某热门商业绘图/阅读应用边缘滑动与宿主返回手势冲突问题（`W3-07` 边缘手势排除区，`View.setSystemGestureExclusionRects`）时，开发者未深入排查源/宿主手势排除契约失配，而是在桥接层硬编码 `if (pkg.equals("com.example.topdraw")) disableSystemEdgeBackForWindow();`。
- **破坏点**：
  1. 当留出真实应用队列 $\mathcal{A}_{\text{heldout}}$ 中一款同为侧边滑块/绘图场景的未知应用（包名不同）调用标准的 `View.setSystemGestureExclusionRects()` 时，特判分支未命中，用户拖拽边缘控件仍被宿主系统侧滑返回误拦截；
  2. 即使原热门应用自身发布国际版/极速版（包名变更）或切入无需屏蔽返回手势的普通设置页，硬编码全局开关立即失效或产生越界交互回归。
- **观测症状**：发现集应用表面正常，而留出队列核心链路通过率 $G_{\text{heldout}}$ 骤降，且静态扫描立即检出 $G_{\text{pkg}} > 0$ 触发 `G4A` 拒收。
- **修复定理**：严守公设 B2 与五层真源抽取规范——将发现集暴露的问题还原为通用的 **`W3-07` 边缘手势排除区契约**（`View.setSystemGestureExclusionRects` 映射至 `P-12` 整窗级有限能力并显式披露矩形级排除残差 $\Delta_C$，且遵守安全页 `T2` 退让），删除一切商业包名分支，并在留出队列 $\mathcal{A}_{\text{heldout}}$ 上独立复测外部有效性。

### 反例 15.2：将 Mali 芯片 `W4-03` 硬件挖洞证明直接外推继承至 Adreno 芯片导致花屏与 Fence 死等 `[LOCAL_TREE_VERIFIED]`
- **前置条件**：切片 `W4-03`（媒体负 `z-order` 硬件挖洞，`P-03.S1` + `HB-08`）与 `W4-04`（有界缓存环离屏合成，`P-04.S1`）在搭载 Mali GPU 的 `DAYU600-OH`（`V-GPU-MALI`）上跑通全部 `G4B–G7` 并获认证；团队为节省测试周期，误将其标为 `hardware_sensitive: false`，直接将同一份 `proof-card.json` 继承授予搭载 Adreno GPU 的 `OnePlus6-OH`（`V-GPU-ADRENO`）。
- **破坏点**：Mali 与 Adreno 在外部图形缓冲区的内存对齐步幅、私有压缩修饰符（AFBC vs. UBWC）与 `EGLImage` / 合成器 `release fence` 信号触发时机上存在底层驱动差异。原本在 Mali 上正常归还的同步围栏在 Adreno 驱动栈上出现格式协商回退或围栏延迟释放，导致负 `z-order` 挖洞区域渲染绿屏/花屏或在切入安全页时未能在 $\le 1$ 帧内清空黑帧。
- **观测症状**：在 `OnePlus6-OH` 真机上直接复现媒体黑屏、纹理撕裂与 `G7 SECURITY_PAGE_SWITCH` 失败，暴露跨驱动栈外推的灾难性盲区。
- **修复定理**：严格落实公设 B3 与 `spec/05` 硬件敏感性边界——凡触及 GPU 合成、硬件挖洞、离屏缓存环、编解码或外设 HAL 的切片必须强制标定 `hardware_sensitive: true` 与精确载具（`V-GPU-MALI` / `V-GPU-ADRENO`），通过 `context_digest` 机械锁死物理剖面，对每颗芯片独立构建、独立跑满 `G4B–G7` 并独立归档。

### 反例 15.3：忽视新芯片 `oh_wire_contract` 线协议探针前置校验导致逻辑层静默失灵 `[AXIOMATIC_PROOF]`
- **前置条件**：某新移植目标板卡虽然标称运行相同版本号的宿主 OS，但其板级内核配置（BSP `defconfig`）裁剪了匿名共享内存兼容选项或使用了与参考板不同的 Binder 事务缓冲区上限。团队认为 AMS/PMS 切片标注了 `hardware_sensitive: false`，便跳过 `oh_wire_contract` 基线自检直接部署运行。
- **破坏点**：条件硬件可移植性定理（定理 15.1）的前提 $H_2 \models \mathcal{H}_{\mathrm{wire}}$ 已被破坏。当某应用通过 Binder 传递大尺寸 `Parcel` 或申请共享内存句柄时，底层内核返回非预期错误码，引发上层逻辑层桥接出现与芯片看似无关的诡异失败。
- **观测症状**：原本在参照板上 100% 通过的纯框架逻辑层切片在新板上随机失败，排障团队耗费大量时间误查上层 Java 代码而非底层 BSP 契约缺失。
- **修复定理**：将 `oh_wire_contract` 固化为 Phase 0 新硬件接入的**强制准入门（Entry Gate）**——任何未通过 100% 线协议基础探针的硬件板卡一律不得进入 `READY_VERIFIED` 设备池（退出码 `60 DEVICE_UNHEALTHY`），确保“条件可移植”的先决条件永远被机械验证而非口头假定。

---

## 15.7 工程校验规则与本章小结

维度 $\mathcal{Q}_6$ 通过四道严密制度将“泛化与可移植”从主观宣称转化为可证伪的工程契约 `[LOCAL_TREE_VERIFIED]`：
1. **零包名特判静态门禁（`G4A`）**：对全部桥接生产代码执行静态扫描，阻断针对特定商业包名或签名的业务逻辑分支，守护公设 B2 的纯净契约泛化。
2. **留出队列与 `non_claims` 诚实披露（`G5` + 证据卡）**：独立留出应用队列检验外部有效性，同时强制将未测形态（`PC`、`TABLET`、`FOLDABLE`、`MULTI_DISPLAY`）与未测生态路径写入 `non_claims`，绝不越界吹嘘。
3. **`oh_wire_contract` 硬件准入基线（Phase 0）**：新芯片/新板卡上机前必须全量跑通底层 IPC、共享内存、官方 SA ABI 与运行时线协议探针，验证定理 15.1 的条件前提。
4. **`hardware_sensitive: true` 密码学锁芯（`G1 / G4B / context_digest`）**：高敏图形/媒体/HAL 切片强制显式剥离并绑定具体驱动载具与物理硬件剖面，逐芯独立封列、独立认证、绝不跨芯继承证明。

**小结**：维度 $\mathcal{Q}_6$ 为第三卷六大横切正交维度画上了严密的收官句号。公设 B2 以**零包名特判与留出应用队列**守住了应用生态的横向泛化真理，公设 B3 以 **`oh_wire_contract` 条件复用与 `hardware_sensitive: true` 逐芯显式剥离**划清了硬件架构的现实边界——既避免将 $D_{69}$ 中 `58/69（84.1%）` 的逻辑层陷入“换一颗芯片就重写一遍”的泥潭，也杜绝将 `11/69（15.9%）` 硬件敏感驱动硬核盲目外推引发真机事故。至此，$\mathcal{Q}_1$（功能）$\perp$ $\mathcal{Q}_2$（安全）$\perp$ $\mathcal{Q}_3$（性能）$\perp$ $\mathcal{Q}_4$（可靠性）$\perp$ $\mathcal{Q}_5$（演进性）$\perp$ $\mathcal{Q}_6$（泛化可移植性）六维横切科学坐标体系全面闭合，为第四卷设计模式与工程方法论及第五卷纵切五大子系统实证提供了完备、正交、可机械检验的理论剖析武器库。
