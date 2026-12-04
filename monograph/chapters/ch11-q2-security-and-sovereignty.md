# 第 11 章（维度 $\mathcal{Q}_2$）　安全主权与信任边界维度（Security & Sovereignty）

> **对应教学彩版**：主版 **`Plate 12`**（《安全主权红线（`Z3/X3`）、`SG-1..SG-5` 五护栏与跨边界三方身份防线》）；辅版 **`Plate 08`**（《$\mathcal{Q}_6 \otimes \mathcal{S}_5$ 30 格正交张量魔方》之 $\mathcal{Q}_2$ 切片）  
> **所属卷次**：第三卷 · 横切六大正交维度专论（$\mathcal{Q}_1 \perp \mathcal{Q}_2 \perp \mathcal{Q}_3 \perp \mathcal{Q}_4 \perp \mathcal{Q}_5 \perp \mathcal{Q}_6$）  
> **核心科学命题**：跨操作系统桥接 $\mathcal{B}:\mathcal{X}\leadsto\mathcal{Y}$ **守不守得住宿主系统的信任红线**——即在承接异构源应用的同时，如何以数学与机械门禁保证零身份伪造、零权限放大、零信任域逃逸与零安全主权让渡？

---

## 11.1 维度正交边界声明与跨边界安全第一性原理

在六维正交体系中，维度 $\mathcal{Q}_2$ 严格聚焦于**主体身份真实性、权限最小衰减、隔离边界完整性与宿主不可让渡主权** `[AXIOMATIC_PROOF]`。本维度与其他五维严格解耦：
- **正交于 $\mathcal{Q}_1$（功能与语义保真）**：$\mathcal{Q}_1$ 决定“合契约的功能应返回什么结果”，$\mathcal{Q}_2$ 决定“调用主体有没有资格触发该操作，以及该操作是否触碰宿主宪法红线”。当两者冲突时，**安全吸收律**赋予 $\mathcal{Q}_2$ 绝对最高优先级。
- **正交于 $\mathcal{Q}_3$（性能开销）**与 **$\mathcal{Q}_4$（故障恢复）**：鉴权与隔离带来的上下文切换成本由 $\mathcal{Q}_3$ 计量，进程崩溃后的资源清理归 $\mathcal{Q}_4$ 治理；$\mathcal{Q}_2$ 关注恶意或被攻陷的源应用在任意故障窗口内是否能趁机提权、窃听或驻留受保护界面（如支付/密码安全页）。
- **正交于 $\mathcal{Q}_5$（维护侵入度）**与 **$\mathcal{Q}_6$（泛化可移植性）**：$\mathcal{Q}_2$ 不以代码改动行数衡量安全性——一段仅 5 行的桥接代码若放宽了宿主系统检查或引入了新的跨 UID 困惑代理人，其 TCB（可信计算基）破坏力远超数千行进程内只读适配代码。

从安全体系结构的第一性原理看，任何跨 OS 桥接层天然坐落于两个独立安全模型（主体标识体系、自主/强制访问控制策略、硬件信任根）的断层带上。正如 Garfinkel（2003）与 Ostia（2004）在系统调用拦截安全研究中所揭示的，跨边界适配层面临四类结构性威胁 `[AXIOMATIC_PROOF]`：
1. **困惑代理人（Confused Deputy）**：桥接守护进程或高权代理以自身特权代低权源应用向宿主发起请求，却未在权威入口校验真实内核凭证（`callingUid / callingPid`），导致权限横向越界或纵向提权；
2. **语义鸿沟与检查—使用竞态（TOCTOU）**：桥接层与宿主对同一路径、句柄或窗口归属的解释不一致，或在检查权限与实际执行之间发生目标替换或安全页切换；
3. **身份丢失与权限膨胀**：在异步回调、跨进程停放事务或代理转发链中丢失原始调用者身份，以宿主系统组件身份执行本应受限的动作；
4. **主权让渡与软伪造信任根**：为追求兼容率而用软件模拟硬件信任根（TEE / StrongBox），或向第三方兼容应用开放宿主锁屏、默认桌面、设备管理（MDM）等排他性系统主权。

据此，桥接形式语言确立三条贯穿 $\mathcal{Q}_2$ 的**安全基石律**（`spec/02-BRIDGE-LANGUAGE.md`、`spec/04-FORMAL-FOUNDATIONS.md`）`[AXIOMATIC_PROOF]` `[LOCAL_TREE_VERIFIED]`：
- **安全吸收律**：操作图中任一守卫触发安全拒收 $\bot_{\text{sec}}$，整条调用链立即短路终结，宿主状态严格不变（$s'_{\mathcal{Y}} = s_{\mathcal{Y}}$），零副作用退出；
- **身份单调律**：原始调用者主体身份与权限集合在跨边界传递、队列缓冲与异步转发中只能精确绑定或单调收窄，绝不可丢失、替换或放大；
- **安全页零延迟退让律（公理 3）**：一旦宿主切入受保护安全界面（支付、密码输入、锁屏、权限撤销），一切兼容覆盖层、离屏合成环与窄门禁通道必须绕过任何防抖延迟，在 $\le 1$ 帧周期内 Fail-Closed 撤显、停帧或阻断输入。

---

## 11.2 身份防伪造与 `bridge_lint.py` Rule 5（`UNEXPECTED_UID`）机械阻断

### 11.2.1 统一三方身份模型（Three-Party Identity Model）

当桥接实现跨越进程边界（对应 4D 坐标 `Y = Y2` 跨进程私有能力链或守护进程 $D_B$，或安全隔离轴 `Z = Z2` 蓝区跨 UID 边界）时，源应用传递的任意应用层参数（如包名字符串、自报 UID、句柄整数 ID）均属**不可信输入**。真正不可伪造的身份源只能来自操作系统内核 IPC 子系统注入的传输凭证（Binder `getCallingUid() / getCallingPid()` 或宿主 IPC `IPCSkeleton::GetCallingUid()`）`[LOCAL_TREE_VERIFIED]`。

为彻底消除跨模块、跨模式（如 `P-07.S1` 跨进程嵌入式窗口、`P-13` 拥有者驻留跨进程同步协调及 `HB-07` 魔数信封私链）的鉴权口径分叉，规范确立**统一三方身份鉴权律**（`spec/03-DESIGN-PATTERNS.md` §4.1）`[LOCAL_TREE_VERIFIED]`：
任何跨进程共享记录必须显式绑定不可变五元组：
$$\iota \;=\; \big(\mathrm{owningUid},\; \mathrm{expectedHostUid},\; \mathrm{userId},\; \mathrm{displayId},\; \mathrm{generation}\big)$$
令内核态实测的调用方凭证为 $(u_{\text{call}}, p_{\text{call}}, \mathrm{usr}_{\text{call}})$，所有控制入口首行必须执行无条件判定谓词 $\Phi_{\text{auth}}$：
$$\Phi_{\text{auth}}(\text{op}, \iota, u_{\text{call}}, \mathrm{usr}_{\text{call}}, g_{\text{tx}}) \;=\; \begin{cases} (u_{\text{call}} = \mathrm{owningUid}) \land (\mathrm{usr}_{\text{call}} = \mathrm{userId}) & \text{if } \text{op} \in \mathcal{O}_{\text{owner}} \\ (u_{\text{call}} = \mathrm{expectedHostUid}) \land (\mathrm{usr}_{\text{call}} = \mathrm{userId}) \land (g_{\text{tx}} = \mathrm{generation}) & \text{if } \text{op} \in \mathcal{O}_{\text{host}} \\ \mathrm{false} & \text{otherwise} \end{cases}$$
凡 $\Phi_{\text{auth}} = \mathrm{false}$（包括任意第三方越权调用 $u_{\text{call}} \notin \{\mathrm{owningUid}, \mathrm{expectedHostUid}\}$、跨用户访问或旧代际重放 $g_{\text{tx}} \neq \mathrm{generation}$），必须确定性抛出 `SecurityException` 且保证宿主与桥态零副作用。单调递增的 `generation` 栅栏同时封堵了 PID/句柄复用引发的跨生命周期重放攻击。

### 11.2.2 `bridge_lint.py` Rule 5（`UNEXPECTED_UID`）无条件强制门禁

仅靠代码评审难以防止个别跨进程控制入口遗漏首行鉴权检查。在 `AOSP 17.0.0_r1` $\leadsto$ `OpenHarmony 7.0.0.39` 的 WMS 红队审计（`W3-03` `CASE-3C`）中，校验器早期因未将 `Z2/Y2` 坐标与越权 UID 注入用例强绑定，曾暴露出“设计卡声明通过但缺失 `callingUid` 鉴权测试”的逃逸缝隙 `[LOCAL_TREE_VERIFIED]`。为此，机械校验器 `tools/bridge_lint.py` 固化了**无条件执行的 Rule 5（`RULE5_CALLING_UID_AUTH`）**：
- **触发集合**：只要证据卡 `proof-card.json` 满足以下任一条件——`Z == Z2`、`Y == Y2`、`arch_patterns` 包含 `P-02 / P-07.S1 / P-12 / P-13` 之一，或 `eng_idioms` 包含 `HB-07`；
- **强制要求**：`G7_FaultInject.fault_cases[]` 中必须存在至少一条 `fault_type == "UNEXPECTED_UID"` 且绑定具体跨 UID 入口 API 的实证用例，同时要求 `fault_observed == true` 与 `resource_residual_zero == true`；
- **防旁路加固（封堵对抗反例 `A01`）**：早期对抗测试发现，若攻击者调用 `bridge_lint.py proof` 时故意省略 `--req` 参数，依赖外键读取的规则可能被跳过。v3.0.0 将 `fault_type` 与 `bound_apis` 自包含嵌入 `proof-card.json`，使 Rule 5 与 `T2` 安全页规则在**无 `--req` 条件下依然无条件拦截**（返回退出码 `31 SCHEMA_VIOLATION`）`[LOCAL_TREE_VERIFIED]`。

---

## 11.3 权限最小衰减模型、MAC 沙箱与安全主权护栏

### 11.3.1 源权限 / AppOps $\leftrightarrow$ 宿主令牌最小衰减模型

源系统（如 Android 的 Runtime Permissions + `AppOpsManager`）与宿主系统（如 OpenHarmony 的 `AccessToken` / ATM 令牌体系）在权限粒度、动态撤权时机与后台可见性策略上存在显著失配。为确保权限跨界传递严格服从**最小权限单调衰减定理**，定义权限投影函数 $\pi_{\text{perm}}: 2^{\mathcal{P}_{\mathcal{X}}} \to 2^{\mathcal{P}_{\mathcal{Y}}}$ 必须满足 `[AXIOMATIC_PROOF]`：
$$\forall p \in \mathcal{P}_{\mathcal{X}},\quad \mathrm{EffPriv}_{\mathcal{Y}}\big(\pi_{\text{perm}}(p)\big) \;\subseteq\; \mathrm{EffPriv}_{\mathcal{X}}(p) \;\cap\; \mathrm{Grant}_{\mathcal{Y}}(\text{uid}, t)$$
即宿主实际授予该应用的能力永远不超过“源侧请求权限”与“宿主当前时刻真实授权状态 $\mathrm{Grant}_{\mathcal{Y}}(\text{uid}, t)$”之交集。若不存在一一对应的宿主细粒度权限（粗粒度覆盖风险），不得自动升级申请更宽权限，而必须收缩为受限子集或转入显式拒收。

这一原则在模式体系中由三类模式协同落地 `[LOCAL_TREE_VERIFIED]`：
1. **`P-02`（安装期白名单 ACL 与可见性门控）**：在应用安装期固化签名与清单过滤规则（如 `<queries>` 包可见性白名单），运行期只读；跨 UID 查询由权威侧按白名单代查，未命中者返回空对象或 `SecurityException`，阻断恶意应用枚举设备上已安装的敏感金融或政务软件。
2. **`P-11`（跨子系统官方 ATM 外交转译）**：桥接层 0 宿主补丁对接宿主官方权限令牌服务（ATM），宿主保持唯一事实权威；当用户在宿主系统设置中动态撤销相机、定位或剪贴板权限时，桥接层不得保留陈旧“已授权”缓存（同步触发 `G7 PERMISSION_REVOKE` 验证）。
3. **`P-09`（声明式子集翻译与静态快照降级）**：面向跨进程桌面微件/卡片或外部宿主渲染入口，仅将受审计的安全声明式子集翻译至宿主卡片框架，**严禁向原生桌面或系统进程注入第三方可执行代码**；超出安全子集的动态视图降级为带 `STALE` / `staleSince` 标记的静态快照，且点击事件严格携带原始创建者身份与最小衰减令牌，杜绝借原生桌面进程代执行提权操作。

### 11.3.2 强制访问控制（MAC）、SELinux 域边界与进程沙箱

用户态自主权限不足以抵御被攻陷源应用通过内存破坏漏洞发起的底层逃逸，因此必须与操作系统内核级 MAC（SELinux 域标签、Seccomp 过滤器、文件命名空间沙箱）形成纵深防御。跨五十年历史范式与当代实践的对比清晰展示了隔离边界的演进谱系：

| 系统架构 | 证据分级 | 隔离与 MAC 机制锚点 | 信任边界特征与攻击面控制 |
|---|---|---|---|
| **gVisor** | `[UPSTREAM_PUBLIC_REPO_VERIFIED]` | `pkg/sentry/`（Go 用户态独立内核拦截系统调用）+ `pkg/gofer/`（独立 9P 文件代理进程）+ `runsc/` | 以双重隔离切断客体与宿主机内核直接接触；文件访问经 Gofer 代理限制在声明目录内，缩减宿主机内核漏洞暴露面 |
| **ChromeOS ARCVM** | `[UPSTREAM_PUBLIC_REPO_VERIFIED]` | `crosvm`（Rust 每设备独立沙箱进程 + Minijail / Seccomp 策略）+ `virtio-wl` | 将半虚拟化设备拆分为细粒度隔离进程，单个外设解析漏洞被约束在最小权限沙箱内，避免拖垮宿主机 |
| **Android 17 $\leadsto$ OH 7.0.0.39（范式 VI）** | `[LOCAL_TREE_VERIFIED]` | `V-APP-BRIDGE` 驻留于目标应用同 UID 沙箱 + 宿主 SELinux/应用沙箱 + 五大安全主权护栏 `SG-1..SG-5` | 无需运行第二套内核；原生零触碰绿区（`Z1`）不增任何新提权边；跨进程与窄门禁（`Z2`）受 `Rule 5`、`Kill-Switch` 与 `T2` 安全页退让多重锁死 |

其中，五大安全主权护栏 **`SG-1..SG-5`**（`spec/02-BRIDGE-LANGUAGE.md` §2）将关键高敏场景固化为独立于业务模块的横切守卫：`SG-1` 锁屏通讯门（禁静默撤锁与锁屏越权展示）、`SG-2` 无障碍最小能力门、`SG-3` 虚拟屏逐帧安全检查门、`SG-4` 后台提示来源不可伪造门（对应 `P-06`）、`SG-5` 浮窗与媒体层安全页同步撤回门（对应 `P-03 / P-04.S1 / P-12`）`[LOCAL_TREE_VERIFIED]`。

---

## 11.4 `Z3/X3` 宪法级显式拒收定理与 `P-08` / `P-12` 精确分界

并非所有源系统接口都允许通过工程技巧“桥接跑通”。当源系统调用直接要求接管宿主操作系统的根信任锚、全局策略仲裁权或跨用户隔离边界时，任何试图通过软件模拟或宿主豁免绕过的方式都将从根本上瓦解宿主系统的安全主权。

### 定理 11.1（`Z3/X3` 宪法级显式拒收定理 / Constitutional Sovereignty Refusal Theorem）
在四轴工程坐标 $(X, Y, Z, T)$ 的 108 格全分区中，凡触及宿主不可让渡安全主权红线（$Z = Z_3$）的任意请求，其桥接状态轴**必然且唯一**坍缩至显式拒收态（$X = X_3$），对应全部 24 个 $(X \in \{X_1, X_2\}, Y \in \{Y_1..Y_4\}, Z = Z_3, T \in \{T_0..T_2\})$ 坐标格为**永久非法禁区**（`bridge_lint.py` 硬拒收退出码 `31`）`[AXIOMATIC_PROOF]` `[LOCAL_TREE_VERIFIED]`：
$$\forall \sigma \in \Sigma_{\mathcal{X}}|_{\Omega},\quad \big(Z(\sigma) = Z_3\big) \;\Longrightarrow\; \Big(X(\sigma) = X_3 \;\land\; \mathrm{disposition}(\sigma) = \mathrm{REJECTED} \;\land\; \mathrm{refusal\_kind}(\sigma) = \mathrm{SECURITY\_SOVEREIGNTY}\Big)$$

```mermaid
flowchart TD
    REQ["源系统敏感调用请求 x"] --> GATE1{"Step 1: 是否触及宿主不可让渡主权红线 Z3?"}
    GATE1 -- "是: TEE/DeviceOwner/跨用户/静默撤锁" --> Z3["主模式 P-08 + P-10.S1 / TEMPLATE_F (X3, Y1/Y3, Z3, T0)"]
    Z3 --> REFUSE["确定性短路拒收: SecurityException 或安全空值 (宿主态零变更)"]
    GATE1 -- "否: 可在 Z2 受控蓝区承接" --> GATE2{"需复用宿主既有引擎窄门禁?"}
    GATE2 -- "是" --> P12["P-12 窄门禁复用 + P-02 白名单 ACL (X2, Y3/Y4, Z2, T2)"]
    P12 --> CHK["Rule 5 三方 UID 鉴权 + T2 安全页零延迟退让 + Kill-Switch"]
    GATE2 -- "否" --> P11["P-11 官方 SA 外交转译 / P-09 声明式子集降级"]
    CHK -- "任一守卫失败" --> REFUSE
```

**严密辨析 `P-08` 与 `P-12` 的边界**：
- **宪法级主权拒收（`Z3 / X3`，主模式 `P-08` + `P-10.S1`，`TEMPLATE_F`）**：覆盖硬件信任根与不可导出密钥背书（TEE / StrongBox / 硬件 Keystore 密钥证明，严禁以软件密钥库冒充硬件安全芯片背书）、企业级设备管理员（`DeviceOwner` / MDM 全局策略接管）、多用户跨空间越权数据访问、默认桌面强行接管、以及锁屏界面静默撤锁（如 `W3-06` 静默绕过密码锁屏）与未授权全局系统诊断接口（`W3-10`）。此类接口一律协议级显式拒收并产出机读诊断标签，且在验证期必须经 `HB-12` 纯安卓负例探针实测通过 `G5`，方能从设计期前置证伪态 `DESIGN_FALSIFIED`（`E1`）晋升为实证负空间终态 `FALSIFIED_UNSUPPORTED`（`E5`）`[LOCAL_TREE_VERIFIED]`。
- **底座既有引擎窄门禁复用（`Z2 / X2`，主模式 `P-12` + `P-02`，`TEMPLATE_E`）**：仅适用于**非宪法主权红线**、宿主底层已有安全引擎且原生流量零路径触碰的受控租户场景；必须同时满足安装期白名单 ACL（`P-02`）、三方 UID 鉴权（Rule 5）、强制时间轴 `T2` 与 `SECURITY_PAGE_SWITCH` 零延迟退让、以及 `Kill-Switch` 瞬时熔断四重铁律。任何将 `Z3` 红线伪装为 `P-12` 窄门禁企图放行的设计，均被架构审图（`G3`）与安全 owner 双签直接否决 `[LOCAL_TREE_VERIFIED]`。

---

## 11.5 `G3 ↔ G7` 越权注入闭环与量化度量表

维度 $\mathcal{Q}_2$ 的安全性严禁以静态文字承诺自证，必须建立设计期威胁模型（`G3`）到真机对抗故障注入（`G7`）的**多对多强制覆盖矩阵**：每一条登记的安全威胁必须至少绑定一条可复现的 `G7` 对抗注入用例，且实测记录必须证实故障/攻击确已触达被测入口（`fault_observed == true`），防止“测试脚本没打中目标接口却报拦截成功”的虚妄绿灯 `[LOCAL_TREE_VERIFIED]`。

| 度量符号 | 指标名称 | 形式化判据 | 硬门禁阈值 | 校验载体 |
|---|---|---|---|---|
| $S_{\text{inj}}$ | `G3 ↔ G7` 越权注入拦截率 | 实测抛出 `SecurityException`/安全空值且零副作用的 `UNEXPECTED_UID` / `PERMISSION_REVOKE` / `SECURITY_PAGE_SWITCH` 用例占比 | $= 100\%$ | `G7` 独立对抗注入套件（要求 `fault_observed = true`） |
| $S_{\text{esc}}$ | 宿主新增提权边数 | 兼容分支引入的绕过原生权限/SELinux/`exported` 校验路径总数 | $= 0$ | `G3` 静态控制流审图 + `HB-10` 补丁专项审计 |
| $S_{\text{rule5}}$ | 静态安全门禁绕过数 | 缺失 Rule 5 `UNEXPECTED_UID`、非法 `Z3` 组合或 `P-03/P-04.S1/P-05/P-12` 降格逃避 `T2` 的放行卡数 | $= 0$ | `bridge_lint.py` 机械硬阻断（含 `A01` 无 `--req` 防护） |
| $S_{\text{secpage}}$ | 安全页切入退让帧滞后 | 切入支付/密码/锁屏页至兼容覆盖层完全撤显或离屏环输出黑帧的帧数差 | $\le 1$ 帧（零防抖延迟） | `G7 SECURITY_PAGE_SWITCH` 外部合成截屏取证 |

---

## 11.6 构造性反例与失效边界分析

### 反例 11.1：`W3-03` 跨进程嵌入式窗口缺失 `callingUid` 校验的困惑代理人劫持 `[LOCAL_TREE_VERIFIED]`
- **前置条件**：在 `AOSP 17.0.0_r1` $\leadsto$ `OpenHarmony 7.0.0.39` 的跨进程嵌入式窗口桥接（`P-07.S1` + `P-13` + `HB-07`）中，`EmbeddedWindowExport` 与 `SurfaceSyncGroupController` 通过私有 Binder 暴露 `attachHost`、`setRootHidden` 与 `ParkedTransaction.apply` 控制接口，但早期实现仅校验魔数头 `'OSCP'`/`'OTXP'` 与句柄存在性，未在入口首行校验内核态 `Binder.getCallingUid()`；同时校验器尚未引入 Rule 5。
- **破坏点**：同机任意低权限第三方恶意应用（`uid_rogue ∉ {owningUid, expectedHostUid}`）一旦获取或猜测令牌句柄，即可直接调用 `setRootHidden(true)` 隐藏受害应用的关键确认按钮，或向 `ParkedTransaction` 注入伪造合成事务，实施点击劫持与跨应用界面篡改；更严重的是，在 `CASE-3C` 检验中，旧版校验器未能识别该缺失并给出了虚假 `SPEC_APPROVED`。
- **观测症状**：第三方恶意进程调用控制接口未抛出 `SecurityException`，目标窗口层级被非法修改，违反身份单调律与困惑代理人防护原则。
- **修复定理**：在所有跨进程控制入口首行强制植入统一三方身份谓词 $\Phi_{\text{auth}}$（强检 `owningUid / expectedHostUid / callingUid / userId / generation`），同时将 `bridge_lint.py` 升级固化无条件执行的 **Rule 5（`UNEXPECTED_UID`）**，从静态门禁与真机 `FLT-W303-ROGUE-UID` 注入两端彻底封死逃逸口。

### 反例 11.2：将安全页状态切换纳入 `P-05` 迟滞防抖窗口导致的敏感界面窥探与覆盖劫持 `[AXIOMATIC_PROOF]` `[LOCAL_TREE_VERIFIED]`
- **前置条件**：某悬浮窗或负 `z-order` 媒体/离屏合成桥接（`P-03 / P-04.S1`）为抑制窗口频繁切态闪烁，对全部宿主窗口状态事件统一施加 `300 ms` 的迟滞防抖器（`P-05`），且在证据卡中将其时间轴误标为 `T1` 而非 `T2`。
- **破坏点**：当用户从普通兼容应用点击跳转至银行支付密码页或系统锁屏界面时，防抖器将 `EnterSecurityPage` 事件延迟 `300 ms` 处理；在该时间窗内，兼容浮窗或离屏缓冲区最后一帧仍残留在屏幕顶层或持续捕获触控焦点，形成典型的视觉遮挡与输入窃听窗口（TOCTOU 语义竞态）。
- **观测症状**：`G7 SECURITY_PAGE_SWITCH` 外部合成截屏在切入安全页后第 2–15 帧仍捕获到兼容浮窗像素或旧纹理画面，$S_{\text{secpage}} > 1$。
- **修复定理**：依据模式驱动最小时间轴 `T2` 强制律，凡涉及 `P-03 / P-03.S1 / P-04.S1 / P-05 / P-12` 的切片均强制声明 `T = T2` 并配备 `SECURITY_PAGE_SWITCH` 实证；装饰性状态允许防抖，但全部安全态事件必须走最高优先级旁路通道零延迟直达，在 $\le 1$ 帧内同步执行 `detach` 并清空帧缓冲为黑帧。

### 反例 11.3：借窄补丁（`HB-10`）跳过宿主系统权限检查时连带绕过 `exported` 与声明权限 `[LOCAL_TREE_VERIFIED]`
- **前置条件**：为使兼容应用在无完整 `system_server` 条件下通过宿主组件拉起通道（`P-12` + `HB-10`），开发者在宿主 AMS/BMS 补丁中对 `APP_ANDROID` 租户添加早退分支 `if (isAndroidTenant) return ERR_OK;`，试图绕过某项宿主专属系统签名校验。
- **破坏点**：该早退分支位于组件 `exported=false` 检查与自定义声明权限校验之前，导致宿主系统直接跳过全部后续访问控制检查。结果任何第三方应用均可无条件拉起原本私有的非导出组件，直接在宿主底座制造出一条高危提权边（$S_{\text{esc}} > 0$）。
- **观测症状**：未声明必需权限的探测应用成功启动目标私有组件并读取敏感状态。
- **修复定理**：严格执行 `HB-10` 红队护栏与公理 2 最小权限约束——任何 `P-12` 窄门禁旁路仅允许作用于经过必要性证明的精确单点检查，必须保留 `exported`、调用方身份与全部声明权限校验链条，强制进入 `TRACK_C` 串行精工车道，并由具名人类安全 owner 双签与 `G7` 越权注入验证后方可准出。

---

## 11.7 工程校验规则与本章小结

维度 $\mathcal{Q}_2$ 通过以下四层机械与组织防线确保宿主主权不可侵蚀 `[LOCAL_TREE_VERIFIED]`：
1. **108 格红区静态阻断（`G3`）**：`bridge_lint.py` 硬拒绝全部 24 个 `Z3 ∧ X∈{X1,X2}` 非法格，强制主权红线走向 `P-08 + TEMPLATE_F` 并绑定 `SECURITY_SOVEREIGNTY`。
2. **Rule 5 与 `T2` 无条件联锁（`G3`）**：无论是否传入 `--req`，凡涉及 `Z2 / Y2 / P-02 / P-07.S1 / P-12 / P-13 / HB-07` 均强制绑定 `UNEXPECTED_UID`；凡涉及 `P-03 / P-03.S1 / P-04.S1 / P-05 / P-12` 均强制 `T2` 与 `SECURITY_PAGE_SWITCH`。
3. **四角色零信任分权（Phase 0–6）**：编码内环不持有门禁签名密钥、不可修改受保护安全断言、不可自签晋级；`TRACK_C` 高敏切片强制独占列车并由人类安全 owner 具名签收。
4. **实证负空间闭环（`G5 + G7`）**：负空间拒收能力须经纯安卓 `HB-12` 探针真机实证方得 `FALSIFIED_UNSUPPORTED`；全部威胁条目须经 `fault_observed = true` 的 `G7` 对抗注入证实 100% 拦截。

**小结**：维度 $\mathcal{Q}_2$ 为跨操作系统桥接划定了不可交易的宪法底线。唯有以内核级不可伪造凭证与 **Rule 5** 终结困惑代理人、以最小衰减同步与 **`P-09`/`P-02`** 锁死权限与沙箱边界、以 **`Z3/X3` 显式拒收定理**守住硬件信任根与系统主权、并以 **`G3 ↔ G7`** 实证闭环持续对抗检验，桥接体系才能在承接庞大异构应用生态的同时，使宿主操作系统的安全边界丝毫不减损。
