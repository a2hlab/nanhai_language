# 第 19 章（子系统 $\mathcal{S}_1$）　运行时底座、IPC 总线与文件系统

> **对应 3D 绿色粉笔黑板彩版**：主版 **`Plate 13`**（《$\mathcal{S}_1$ 执行底座双 ABI 隔离、Binder$\leftrightarrow$OH IPC 凭证单调链与 VFS 沙箱边界剖面》）；全景正交张量坐标锚点见 **`Plate 08`**（《$\mathcal{Q}_6 \otimes \mathcal{S}_5$ 30 格正交张量魔方》），跨边界安全主权防线联映 **`Plate 12`**（《安全主权红线与 `UID Check / AccessToken` 窄门防线》）。
> **卷属与正交边界**：第五卷（纵切五大正交子系统端到端实证：`AOSP 17.0.0_r1` $\leadsto$ `OpenHarmony 7.0.0.39`）首章。本章以第三卷建立的六大正交科学维度（$\mathcal{Q}_1$–$\mathcal{Q}_6$）与第一卷四重完备性定理（$\mathbf{R} \to \mathbf{D} \to \mathbf{I} \to \mathbf{V}$）为解剖刀，纵切剖析跨操作系统桥接最底层的运行底座 $\mathcal{S}_1$（进程孵化与运行时 ABI、跨进程通信总线、文件系统与沙箱，以及 `oh_wire_contract` 平台基线探针）。本章仅涵盖通用底层运行机制与传输契约，不越界重复第 20 章（WMS 窗口图形）、第 21 章（AMS 生命周期编排）或第 22 章（PMS 安装与包签名策略）的上层子系统逻辑。
> **证据分级与诚实边界声明**：本章全部源码路径、补丁清单与结构化契约严格按 `[AXIOMATIC_PROOF]`、`[LOCAL_TREE_VERIFIED]`、`[UPSTREAM_PUBLIC_REPO_VERIFIED]` 分级标注。凡源自静态源码审计与补丁清单核验的工程结论，均严格维持 `evidence_level: source_only`、`verification_state: UNVERIFIED`；凡尚未完成同机三组控制实验的运行时延、内存增量与 I/O 吞吐指标，均明确标为**待实机标定项（Measurement Slot）**，绝不以静默估算冒充真机实测结果。

---

## 19.1 核心命题、双系统本体对照与三元边界约束

在范式 VI（原生共存全框架桥）架构下，源系统应用不再运行于独立微虚拟机（范式 V）或隔离 `init` 容器（范式 IV）之中，而是直接作为宿主操作系统原生进程调度器与强制访问控制（MAC）体系下的一等公民执行。这种“单内核、单底座、双生态共存”的架构选择消除了双内核内存重叠税，却将最尖锐的底层二进制与语义冲突集中在子系统 $\mathcal{S}_1$：当遵循 AOSP 17（API 37）ABI 规范编译的原生共享库、ART 虚拟机与 Binder 客户端代码，被直接加载进基于 `musl` libc、OpenHarmony IPC/`SAMGR` 与 `AppSpawn` 沙箱的 OpenHarmony 7.0.0.39（arm64）用户态进程空间时，任何微小的结构体布局偏移、线程局部存储（TLS）碰撞、文件描述符（FD）传递越界或凭证校验缺口，都会在毫秒级演变为静默内存破坏、进程崩溃或跨租户安全越权 `[AXIOMATIC_PROOF]`。

依据三元边界公设 $\Omega = \langle (\mathcal{X}_v, \mathcal{Y}_w), \mathcal{C}_{\mathrm{contract}}, \mathcal{H}_{\mathrm{wire}} \rangle$，子系统 $\mathcal{S}_1$ 在第五卷中承担双重的基石职能：一方面，它为上层 $\mathcal{S}_2$–$\mathcal{S}_5$ 提供可组合、零污染的执行环境与通信信道；另一方面，它通过底层的线协议契约探针集合（`oh_wire_contract`）将硬件平台与宿主固件差异收敛于 $\mathcal{H}_{\mathrm{wire}}$ 边界之下，从而成为公设 B3（`system_server` 逻辑层条件硬件可移植性）成立的物理前提 `[LOCAL_TREE_VERIFIED]`。

### 19.1.1 双系统 $\mathcal{S}_1$ 本体结构对照表

下表从 `1D`（原语机制）、`2D`（状态机与生命周期）、`3D`（权限与信任主权）、`4D`（并发与拓扑耦合）四个本体维度，精确对照 AOSP 17 与 OpenHarmony 7.0.0.39 的底座差异 `[UPSTREAM_PUBLIC_REPO_VERIFIED]` `[LOCAL_TREE_VERIFIED]`：

| 底座切面 | 源系统 $\mathcal{X}$：`AOSP 17.0.0_r1`（API 37） | 宿主系统 $\mathcal{Y}$：`OpenHarmony 7.0.0.39`（arm64） | 主导失配维度 | 桥接核心约束与对应模式/惯用法 |
|---|---|---|---|---|
| **C 运行时与动态链接器** | Bionic libc + `linker64`（命名空间隔离、Android 特有 `errno`/TLS/`__system_property` 布局、`libc++` Soong 世界） | `musl` libc + OH 动态链接器（独立 `libc++` ABI、`-fno-exceptions` 系统库约束、OH 参数系统） | `1D` 符号与 ABI 冲突 | 严禁跨编译世界静态链接 C++ STL 头文件；统一经 `HB-06`（版本化 C 函数指针表 + `dlopen(..., RTLD_NOLOAD)` 弱探测）隔离双 ABI 世界 |
| **托管运行时与进程孵化** | ART（Dalvik/DEX/OAT/JNI `RegisterNatives`）+ `Zygote`（`app_process64` `fork` 预加载、严格 FD 白名单审计） | ArkRuntime + `AppSpawn`（原生应用孵化、SELinux `appspawn_exec` 与 `system-sandbox64.json` 挂载） | `2D` 孵化状态机 + `3D` 域迁移 | `appspawn-x` 窄路由（`appspawn.h` / `appspawn_client.c` / `remote_client_manager.cpp`）；`HB-05` 逐方法 `RegisterNatives` 防签名漂移；`HB-02` 弱符号 `oh_log_is_zygote` 规避 Zygote `fork` 期 FD 审计失败 |
| **IPC 总线与服务发现** | Android Binder 驱动（`Parcel`、`IBinder`、FD 传递、`Ashmem`/`memfd`、`ServiceManager` 全局注册表、PID/UID 内核态附着） | OH IPC 框架（`MessageParcel`、`IRemoteObject`、`IPCSkeleton::GetCallingUid`、`AddDeathRecipient`）+ `SAMGR`（按整型 `SystemAbilityId` 路由，如 SA 3704） | `1D` 线协议 + `2D` 死亡通知 + `3D` 身份主权 | 无 `system_server` 时，进程内服务经 `HB-01` 反射路由 + `ThreadLocal<Boolean>` 断自举递归；跨进程协作采用 `HB-07` 魔数信封（`'OSCP'`/`'OTXP'`）+ Rule 5 强鉴权；官方 SA 经 `P-11` 外交转译；死亡清理走 `HB-04` `linkToDeath`/`DeathRecipient` |
| **文件系统与存储沙箱** | Android 分区存储（Scoped Storage：应用私有目录 `/data/user/0/<pkg>`、MediaStore、OBB/外置卷、`UriGrants` 临时/持久 FD 授权） | OH 应用沙箱（`system-sandbox64.json` 绑定挂载、每包独立命名空间、`hap_domain.te` / `domain.te` MAC 策略、公共目录受限访问） | `3D` 隔离域主权 + `1D` 路径/挂载语义 | 坚持最小挂载集与独立 SELinux 域隔离；严禁通过放宽全局 `domain.te` 或 `ioctl_xperm_whitelist` 换取兼容；跨包文件访问必须经宿主授权收据，绝不将进程内路径穿透冒充全局权限 |
| **底层线协议与固件探针** | AOSP HAL/NDK ABI 冻结基线与 CTS/VTS 运行时契约 | OH 公开 NDK/SA wire 协议与设备驱动栈（Mali / Mesa GPU 栈与系统库符号集合） | `4D` 跨机型拓扑耦合 | 引入 `oh_wire_contract` L1.2 探针集，运行前机械校验 7 项宿主行为契约与固件 ABI 摘要，为上层 `system_server` 逻辑层提供公设 B3 可移植边界 |

---

## 19.2 形式化定义、定理与底座不变量

为使 $\mathcal{S}_1$ 的工程实现脱离经验主义试错，建立以下三条第一性原理不变量 `[AXIOMATIC_PROOF]`。

### 19.2.1 双编译世界 ABI 严格隔离不变量

令 $\mathcal{W}_{\text{AOSP}} = (\Sigma_{\text{Bionic}}, \mathcal{T}_{\text{Soong-STL}}, \mathcal{M}_{\text{ART}})$ 表示 AOSP 17 编译工具链所生成的符号与内存分配器世界，令 $\mathcal{W}_{\text{OH}} = (\Sigma_{\text{musl}}, \mathcal{T}_{\text{OH-STL}}, \mathcal{M}_{\text{OH}})$ 表示 OpenHarmony 7.0.0.39 系统库世界。由于 `std::string`、`std::vector` 的内部布局、C++ 异常表（OH 系统库普遍采用 `-fno-exceptions` 编译）以及 `malloc`/`free` 堆元数据在两套工具链中互不兼容，可得如下定理：

- **定理 19.1（双 ABI 世界跨界传输纯 C 闭合定理）** `[AXIOMATIC_PROOF]`：设跨世界调用接口 $f: \mathcal{W}_{\text{AOSP}} \to \mathcal{W}_{\text{OH}}$，若其参数或返回值包含非平凡布局的 C++ 对象（non-standard-layout）、跨边界释放的堆指针或 C++ 异常传播边，则系统在任意一方工具链小版本升级时必存在不可检测的未定义行为（UB）或即时 `SIGABRT`。保证跨世界安全通信的充分必要边界契约是：
  1. 跨世界调用仅通过**版本化纯 C 函数指针表**（显式携带 `uint32_t version` 与 `uint32_t struct_size`）或 `dlopen(..., RTLD_NOLOAD)` 弱符号探测完成（对应 `HB-06`）；
  2. 任何堆对象严格遵循**同侧分配、同侧释放（Symmetric Ownership）**原则，且跨边界仅传递 POD（Plain Old Data）结构体、标量句柄或内核管理的文件描述符（FD）；
  3. 宿主侧落位 C++ 入口在进入任何非受检解析器（如 JSON/Parcel 解析）前，必须先执行无异常（`-fno-exceptions` 安全）的边界与 Schema 预检（对应 `HB-10` 防护栏）。

### 19.2.2 跨总线凭证单调性与防伪造定理

在 Android Binder 与 OpenHarmony IPC 交互模型中，调用方身份由内核 IPC 驱动在事务入队时强制写入（AOSP `Binder.getCallingUid()` / OH `IPCSkeleton::GetCallingUid()`），不可由用户态载荷伪造。

- **定理 19.2（IPC 凭证单调收窄定理）** `[AXIOMATIC_PROOF]`：设桥接链路 $\mathcal{C} = (e_1, e_2, \dots, e_k)$ 跨越一个或多个用户态进程边界（如 `App A -> Proxy/D_B -> Host SA`）。记 $\mathrm{Auth}(e_i)$ 为边界 $e_i$ 处由内核态 IPC 驱动背书的真实主权集合（UID、PID、UserId、SELinux 上下文及安装期 `installGeneration`）。则合法桥接变换必须满足单调非增性：
  $$\mathrm{Auth}(e_{i+1}) \;\subseteq\; \mathrm{Auth}(e_i) \quad \forall i \in \{1, \dots, k-1\}$$
  若任一中间节点直接采信 `Parcel` 载荷中由调用方自报的 `packageName`/`uid` 字段作为鉴权依据，或以高权限代理进程的自身身份代替低权限调用方访问宿主 SA 而未执行二次身份衰减校验，则违反单调性定理，必然构成**困惑代理人（Confused Deputy）**漏洞。

### 19.2.3 底座架构与跨总线交互拓扑图

```mermaid
flowchart TB
    subgraph AOSPWorld["AOSP 17 运行时世界 (V-APP-BRIDGE / Bionic + ART)"]
        AppCode["Android App DEX / JNI .so"]
        ShimJava["Java 适配垫片\n(HB-01 反射路由 + ThreadLocal防递归)"]
        JniLayer["逐方法 JNI 覆写层\n(HB-05 RegisterNatives + ExceptionClear)"]
        BinderLocal["本地/私有 Binder 通道\n(HB-07 魔数头 + Rule 5 三方UID校验)"]
    end

    subgraph AbiBarrier["双 ABI 物理隔离屏障 (HB-06 / V-OH-KIT)"]
        CTable["版本化纯 C 函数指针表\n(version + struct_size 强检)"]
        DlProbe["dlopen(RTLD_NOLOAD) 弱探测\n+ oh_wire_contract L1.2 契约探针"]
    end

    subgraph OHWorld["OpenHarmony 7.0.0.39 宿主世界 (musl + OH IPC + Sandbox)"]
        AppSpawnX["AppSpawn / appspawn-x 孵化与挂载\n(system-sandbox64.json + appspawn_exec)"]
        OHIpc["OH IPC / SAMGR\n(IPCSkeleton::GetCallingUid + DeathRecipient)"]
        HostSA["官方宿主 SA 服务\n(BMS / AMS / ANS / ScreenLock SA3704 / RS)"]
        SelinuxMAC["SELinux MAC 隔离域\n(hap_domain.te / domain.te 零全局放宽)"]
    end

    AppCode --> ShimJava
    ShimJava --> JniLayer
    ShimJava --> BinderLocal
    JniLayer --> CTable
    BinderLocal --> CTable
    CTable --> DlProbe
    DlProbe -->|"纯 POD + FD + 凭证校验"| OHIpc
    OHIpc --> HostSA
    AppSpawnX -.->|"最小挂载域 + SELinux 约束"| AOSPWorld
    SelinuxMAC -.->|"强制访问控制"| OHIpc
```

---

## 19.3 核心机制源码级深剖

### 19.3.1 ART/Bionic/ELF Linker 与 OH `musl`/ArkRuntime 共存机制

在无容器、无微虚机的范式 VI 部署下，Android 应用进程通过宿主 `AppSpawn` 的受控扩展通道（`appspawn-x`）孵化。静态源码差分审计核实了以下关键路径与演进收敛事实 `[LOCAL_TREE_VERIFIED]`（`evidence_level: source_only`, `verification_state: UNVERIFIED`）：

1. **孵化链与 SELinux 标签收敛**：
   - OH 主补丁通道在 `startup/appspawn` 与 `ability_runtime/AppMS` 切面保留了极小集合的孵化路由支持（`appspawn.h`、`appspawn_msg.h`、`appspawn_client.{c,h}`、`app_spawn_client.cpp`、`remote_client_manager.{cpp,h}`、`app_mgr_service_inner.cpp`、`app_state_observer_manager.cpp`），使宿主 AMS 能够将 `APP_ANDROID` 租户定向路由至 `appspawn-x` 孵化入口 `[LOCAL_TREE_VERIFIED]`；
   - 在策略收敛迭代中（对比基线与增量审计），原先过渡期引入的 `zz_adapter_zygote` 散落策略文件（`type.te`、`file_contexts`、`zygote_launcher.te`）及高危白名单补丁（`domain_baseline.json.patch`、`ioctl_xperm_whitelist.json.patch`）已被整体清理移除；`/system/bin/zygote` 统一收口标注为 `u:object_r:appspawn_exec:s0`，显著收敛了宿主的 SELinux TCB 攻击面 `[LOCAL_TREE_VERIFIED]`。
2. **Zygote `fork` 期间的 FD 审计与日志自举防护（`HB-02`）**：
   - Android `Zygote` 在 `fork()` 创建应用进程前会执行严格的文件描述符表审计（`FileDescriptorTable::Create`），任何意外打开的系统参数句柄或未登记日志套接字都会触发致命中止；
   - 工程实践通过弱符号 `oh_log_is_zygote` 在 Zygote 预加载阶段跳过 OH 参数句柄与原生日志通道的提前创建，同时确保原生库未就绪时**绝不永久粘性关闭**日志初始化，待子进程完成 `fork` 并脱离 Zygote 上下文后再惰性激活 `[BRIDGED]/[PARTIAL]/[NO-EQUIV]/[DEFERRED]` 分级机读日志（`HB-02`） `[LOCAL_TREE_VERIFIED]`。
3. **JNI 签名漂移韧性与反射防递归（`HB-05` & `HB-01`）**：
   - 当源系统由 AOSP 14 演进至 AOSP 17 时，Framework JNI 签名极易出现单方法参数增删。若沿用传统的整表 `RegisterNatives(cls, methods, N)`，单条签名失配便会令整组覆写失败并拖垮整个子系统。因此底层统一采用 `HB-05` 惯用法：在原生注册完成后，逐方法执行 `RegisterNatives(cls, &m, 1)`，单条失败立即 `ExceptionClear()` 保留原实现并记录诊断日志，且注册入口末行严格返回 `0`（严禁误返成功方法计数 `ok` 冒充 `JNI_OK`） `[LOCAL_TREE_VERIFIED]`；
   - 在无完整 AOSP `system_server` 的进程内启动阶段，调用 `ServiceManager.getService()` 或触发 `@EnforcePermission` 的 `Stub()` 构造器极易引发自举栈溢出递归。通过 `HB-01` 惯用法引入进程内反射路由与 `ThreadLocal<Boolean>` 重入护栏切断自举环路，并在缺失 `PermissionEnforcer` 时改用 `extends Binder implements IXxx` 配合 `attachInterface` 安全构造本地服务端对象 `[LOCAL_TREE_VERIFIED]`。

### 19.3.2 Binder（`Parcel`/`fd`/`Ashmem`/`ServiceManager`）与 OH IPC/`SAMGR`

Binder 与 OH IPC 在内核传输层均源于 Linux Binder 家族设计，但在用户态序列化格式、服务寻址空间与对象生存期管理上存在本质分叉 `[UPSTREAM_PUBLIC_REPO_VERIFIED]` `[LOCAL_TREE_VERIFIED]`：

1. **服务寻址空间分离（字符串名 vs. 整型 `SystemAbilityId`）**：
   - AOSP `ServiceManager` 以字符串描述符（如 `"window"`、`"activity"`、`"display"`）索引全局服务；OpenHarmony `SAMGR` 则通过整型 `SystemAbilityId`（如 `3704` 对应 `ScreenLock` 服务）分发代理对象。桥接层不得篡改 `SAMGR` 公共注册表，而是由 `V-OH-KIT` 内的轻量原生客户端（如 `oh_screenlock_client.cpp`、`oh_scene_session_client.cpp`）经 `HB-06` 边界按需绑定官方 SA，并把 `IPCSkeleton::GetCallingUid()` 作为内核级调用方真实身份原语 `[LOCAL_TREE_VERIFIED]`。
2. **`Parcel` 线格式防错位与私有能力信封（`HB-07`）**：
   - 当跨进程对象（如 `SurfaceControl` 或停放事务 `SurfaceControl.Transaction`）需穿越标准 Android `Parcel` 到达另一 Android 应用进程时，由于缺失全局 `SurfaceFlinger` / `WMS` 中转，桥接层采用 `HB-07` 魔数信封协议：写入 32 位定界魔数（如 `'OSCP'` = `0x4F534350` 或 `'OTXP'` = `0x4F545850`）、显式版本号与固定字段序列；读端若未匹配魔数，必须精确回退 `Parcel` 读游标（`setDataPosition`）再交回默认路径，彻底防止外围序列化字段错位 `[LOCAL_TREE_VERIFIED]`；
   - 更关键的是，魔数头仅保证线格式边界，**绝不等价于安全授权**。`HB-07` 经 `nanhai_language v3.0.0` 红队硬化后，强制绑定 Rule 5：凡通过私有 Binder 暴露控制入口者，首行必须校验三方身份（`owningUid / expectedHostUid / callingUid` + `generation`），任何非预期 UID 确定性抛出 `SecurityException` `[LOCAL_TREE_VERIFIED]`。
3. **跨进程共享内存与 `fd` 零拷贝约束**：
   - 在图形与媒体热路径中，跨进程缓冲句柄（如解码自 `'OHGB'` handle 的 `dmabuf` 与 `reserve` FD、同步围栏 `fence fd`）严禁退化为用户态字节数组拷贝，必须通过内核 FD 传递机制完成零拷贝移交，并在 `BuildSurfaceBuffer` 等边界严查 `AllocateBufferHandle(reserveFds, reserveInts)` 的参数顺序与 FD 所有权归属，杜绝 FD 泄漏或双重 `close()` `[LOCAL_TREE_VERIFIED]`；
   - 对于持久化账本进程 `D_B`（一期仅收窄为 `ResultEvent` 与 `PendingIntentRecord`），其 `DbIpc` 协议明确规定**禁止接收任意不可信 FD**，载荷硬上限 $\le 1\text{ MiB}$，并由内核调用身份叠加 `clientNonce` 与设备绑定 MAC 认证，彻底阻断通过 FD 走私扩大 TCB 攻击面 `[LOCAL_TREE_VERIFIED]`。
4. **双总线死亡通知联动（`HB-04`）**：
   - AOSP `IBinder.linkToDeath` 与 OH `IRemoteObject::AddDeathRecipient`（已在 `bundle_data_mgr.cpp` 等宿主服务源码中核实其原生可用性）共同构成跨总线故障感知底座。凡注册跨进程回调或持有远端句柄者，必须同步挂接死亡回调；若 `linkToDeath` 当场抛出 `RemoteException`（对端在绑定竞态窗口内已死亡），必须就地执行全量同步清理而非静默忽略；JNI 原生回调线程必须通过 `pthread_key_create` 析构器保证线程退出前自动 `DetachCurrentThread`，避免 ART 线程表泄漏 `[LOCAL_TREE_VERIFIED]`。

```mermaid
sequenceDiagram
    participant Caller as "Android 应用进程 A (Bionic/ART)"
    participant Bridge as "桥接适配与 HB-06 屏障 (V-OH-KIT)"
    participant OHIpc as "OH IPC 内核驱动 + SAMGR"
    participant HostSA as "宿主官方 SA (musl/-fno-exceptions)"

    Caller->>Bridge: "1. 发起标准 AOSP API 调用 (附 Parcel/句柄)"
    Bridge->>Bridge: "2. HB-06 版本/尺寸校验 + HB-09 枚举查表 (未知值禁静默映射0)"
    Bridge->>OHIpc: "3. 纯 C/POD 封装并经官方客户端发起 IPC 事务"
    OHIpc->>HostSA: "4. 内核态注入真实 CallingUid/Pid (定理19.2)"
    HostSA->>HostSA: "5. 无异常 Schema 预检 + 权限与沙箱校验"
    alt "合法调用且宿主服务存活"
        HostSA-->>OHIpc: "6a. 返回结果或注册 AddDeathRecipient"
        OHIpc-->>Bridge: "7a. 返回状态码与受控句柄/FD"
        Bridge-->>Caller: "8a. HB-04 绑定 Nonce 与死亡清理后回传"
    else "对端骤死 (SIGKILL) 或越权"
        OHIpc-->>Bridge: "6b. 触发 OnRemoteDied / SecurityException"
        Bridge->>Bridge: "7b. 锁外排空回收 (HB-11) + 置零本地映射 (HB-03)"
        Bridge-->>Caller: "8b. Fail-Closed 返回确定性异常 (禁伪成功)"
    end
```

### 19.3.3 Android 分区存储与 OpenHarmony 应用沙箱

Android 17 延续并强化了分区存储模型（Scoped Storage），要求应用默认仅读写自身私有沙箱与 MediaStore 声明的媒体集合，跨包文件共享依赖 `ContentProvider` 临时/持久 URI 授权（对应 `PMS-02`）；OpenHarmony 7.0.0.39 则在进程孵化期由 `init`/`appspawn` 依据 `base/startup/init/services/sandbox/system-sandbox64.json` 为每个应用构建独立的挂载命名空间（mount namespace），并叠加 `hap_domain.te` 与 `domain.te` SELinux 策略实施强制隔离 `[LOCAL_TREE_VERIFIED]`。

- **存储卷映射与单卷边界（对应全局差异 `M-10`）**：
  - 应用私有数据目录直接落位于宿主沙箱隔离路径下，天然复用 OH 命名空间隔离；
  - 对于 Android 物理卷统计、可合并存储（Adoptable Storage）、OBB 目录与跨卷挂载写侧（`M-10`），静态审计显示 `mount` 适配已完成基础查询映射，但严禁为了兼容旧式全盘存储请求而在 `system-sandbox64.json` 中打开宿主根文件系统或跨应用公共目录的直通写挂载 `[LOCAL_TREE_VERIFIED]`；
  - 跨包 URI 持久访问在未闭合宿主的 `grantReceipt` 权威代验、所有权与 `installGeneration` 撤销表之前，必须坚持 Fail-Closed（如 `UriGrantsManagerAdapter.java` 一期维持 `UNKNOWN/DENY` 边界），杜绝“检查恒返回已授权”的安全退化 `[LOCAL_TREE_VERIFIED]`。

### 19.3.4 `oh_wire_contract` 底层线协议探针集（公设 B3 基线守门人）

在多硬件平台推进 `AOSP 17.0.0_r1 ⇝ OpenHarmony 7.0.0.39` 桥接验证时（例如采用 Mali GPU 栈与采用 Mesa/Adreno GPU 栈的不同物理终端），最隐蔽的工程陷阱是**将底层固件 ABI 漂移误判为上层 `system_server` 逻辑缺陷**。`westlake-harness` 公开验证框架在 L1.2 层引入了 `probes/oh_wire_contract.py` 线协议契约探针集，并与 `probes/bionic-conformance/`、`probes/libcore-conformance/`、`probes/security-isolation/` 协同构成底座验真设施 `[UPSTREAM_PUBLIC_REPO_VERIFIED]` `[LOCAL_TREE_VERIFIED]`：

1. **宿主 Wire 契约探活与 7 项行为契约**：在执行任何上层应用或框架测试前，探针独立核查宿主系统库符号表、IPC/SAMGR 可达性、基础运行时行为契约（共 7 项核心线协议契约）以及固件级 ABI 指纹快照；
2. **跨芯片驱动栈显式差分**：探针支持按芯片与 GPU 栈（如 Mali 与 Mesa OH 7.0 基线）独立采集与比对固件 ABI 摘要，将平台无关的系统契约与设备专属的图形/编解码符号变化机械剥离；
3. **验证前置门禁作用**：唯有当目标设备首先通过 `oh_wire_contract` L1.2 探活与 `bionic/libcore/security-isolation` 基础一致性契约后，上层第 20–23 章的 WMS/AMS/PMS/系统服务对照实验才具备因果归因有效性；否则一切失败归类为“底座环境/线协议不满足（`INFRA_WIRE_FAIL`）”，严禁污染应用兼容率统计 `[LOCAL_TREE_VERIFIED]`。

---

## 19.4 $\mathcal{S}_1$ 六大正交维度检核矩阵（$\mathcal{Q}_1$–$\mathcal{Q}_6$）

依据全书正交张量框架 $\mathbf{\mathcal{U}}_{\text{Bridge}} = (\mathcal{Q}_1 \perp \dots \perp \mathcal{Q}_6) \otimes (\mathcal{S}_1 \perp \dots \perp \mathcal{S}_5)$，对子系统 $\mathcal{S}_1$ 执行六维全检：

| 正交维度 | $\mathcal{S}_1$ 核心检核问题 | 关键桥接机制与源码/规范锚点 | 量化验收判据与证据状态 |
|---|---|---|---|
| **$\mathcal{Q}_1$ 功能与语义保真** | Bionic/ART 语义、JNI 覆写、POSIX 路径与枚举映射是否无静默失真？ | `HB-05` 逐方法 `RegisterNatives`；`HB-09` `constexpr` 枚举/位掩码有序查表（未知值显式返回 `std::nullopt`/`UNMAPPED`，禁静默映射为 `0`）；`HB-03` 显式状态枚举消除 `UNSET=-1` 哨兵混叠 `[LOCAL_TREE_VERIFIED]` | `bionic-conformance` & `libcore-conformance` 探针双神谕偏差数 $= 0$；未定义灰区 $= 0$（当前状态：`source_only`, `UNVERIFIED`） |
| **$\mathcal{Q}_2$ 安全主权与信任边界** | 跨总线 `uid/pid` 凭证是否不可篡改？SELinux 沙箱是否零逃逸？ | 定理 19.2 凭证单调律；`IPCSkeleton::GetCallingUid` 内核凭证锚点；`HB-07` + Rule 5 `UNEXPECTED_UID` 硬拦截；移除 `domain_baseline` / `ioctl_xperm_whitelist` 宽泛补丁；`D_B` 禁收任意 FD 且文件权限 `0600` `[LOCAL_TREE_VERIFIED]` | G3$\leftrightarrow$G7 越权 UID/伪造 Parcel/沙箱逃逸注入拦截率 $= 100\%$；宿主新增提权边数 $= 0$（`bridge_lint.py` 静态 Rule 5 `verified`；真机动态注入 `UNVERIFIED`） |
| **$\mathcal{Q}_3$ 性能、资源与功耗** | 双 ABI 跨界开销、共享内存零拷贝与进程冷启动延迟是否受控？ | `HB-06` 零拷贝 POD/FD 传递（`dmabuf`/fence FD）；`HB-04` 带失效 `Nonce` 的旁路快照抑制高频只读 IPC 风暴；`appspawn-x` 预热复用降低冷启动开销 `[LOCAL_TREE_VERIFIED]` | 跨总线 P50/P99 IPC 往返税、单进程基线 RSS 增量、冷启动耗时与待机功耗均为**待实机标定项（Measurement Slot）**，须同机三组对照验收 |
| **$\mathcal{Q}_4$ 可靠性、故障隔离与恢复** | 对端骤死、SA 重启或 Zygote `fork` 异常时是否零泄漏、零拖垮宿主？ | `HB-04` `linkToDeath`/`AddDeathRecipient` 联合回收（含 `RemoteException` 当场同步清理与 `pthread_key_create` 线程自动 `Detach`）；`HB-10` 宿主侧 `-fno-exceptions` 入口无异常预检防 `abort()`；`HB-02` `oh_log_is_zygote` 防 FD 审计中止 `[LOCAL_TREE_VERIFIED]` | `SIGKILL` 骤死与宿主 SA 重启注入后残留 FD/Binder 引用/线程数 $= 0$；宿主原生进程崩溃率增量为 $0$（`source_only`, `UNVERIFIED`） |
| **$\mathcal{Q}_5$ 演进性、宿主侵入度与维护成本** | AOSP 与 OH 双侧升级时，补丁面与 ABI 耦合是否收敛可控？ | `src/ohos_patches/` 持续收敛（对比基线净减 10 个文件，SELinux 整文件减半）；`HB-06` 零跨世界头文件静态链接；`HB-05` 单条 JNI 漂移不拖垮整组；`apply_ohos_patches.sh` 双层幂等校验与原子部署回滚清单 `[LOCAL_TREE_VERIFIED]` | 宿主底座补丁文件数严格登记于主清单，无未登记覆盖文件；单补丁 reverse-check 100% 可回退（构建产物与真机回滚演练 `UNVERIFIED`） |
| **$\mathcal{Q}_6$ 契约泛化与硬件可移植性** | 更换未知 APK 或切换 Mali/Mesa 芯片平台时，底座契约是否可判定复用？ | `probes/oh_wire_contract.py` L1.2 线协议探针（7 项行为契约 + 固件 ABI 差分）；严格隔离 `V-OH-KIT`（通用逻辑边界）与 `V-GPU-MALI`/`V-GPU-ADRENO`（`hardware_sensitive: true` 物理驱动栈）；零包名特判 `[UPSTREAM_PUBLIC_REPO_VERIFIED]` `[LOCAL_TREE_VERIFIED]` | 代码中硬编码包名数 $= 0$；换芯前必须先过 `oh_wire_contract` 门禁（工具链代码核实 `LOCAL_TREE_VERIFIED`；双芯全量真机回归 `UNVERIFIED`） |

---

## 19.5 四重完备性证据链（$\mathbf{R} \to \mathbf{D} \to \mathbf{I} \to \mathbf{V}$）

依据第一卷定理 I–IV，汇总 $\mathcal{S}_1$ 当前所处的精确工程完备性状态，严格杜绝证据级别虚报 `[LOCAL_TREE_VERIFIED]`：

| 完备性支柱 | 核心要求与覆盖内容 | 当前真实资产锚点 | 证据分级与验证状态 |
|---|---|---|---|
| **$\mathbf{R}$ 需求完备（SRS）** | 覆盖双 ABI 隔离、进程孵化域迁移、IPC 凭证不可伪造、沙箱最小挂载、`oh_wire_contract` 7 项线协议契约及 `M-10` 存储边界的纯 WHAT 规格与显式负空间（禁全盘写挂载、禁 FD 走私） | `spec/05-AOSP17-OH70-PROFILE.md`、`differences-69.json` (`M-10`)、`oh_wire_contract` 契约清单 | `evidence_level: source_only` / `verification_state: UNVERIFIED`（规格边界已显式闭合） |
| **$\mathbf{D}$ 设计完备（SDS）** | 明确 `HB-01..HB-11` 底层惯用法与 `V-APP-BRIDGE`/`V-OH-KIT`/`V-ZYGOTE-BOOT`/`V-BRIDGE-DAEMON` 载具边界；明确 `D_B` `DbIpc` 协议头、`CP0..CP6` WAL 落盘与 `appspawn-x` 窄补丁设计 | `spec/05-AOSP17-OH70-PROFILE.md` §3 & §6、`step2-oh-patch-master-catalog.md` (`TPB-01`)、`codex-deepdive1-db-protocol-and-tcb.md` | `evidence_level: source_only` / `verification_state: UNVERIFIED`（静态 `bridge_lint.py` 规则 `verified`） |
| **$\mathbf{I}$ 实现完备（Impl）** | `src/ohos_patches/` 主清单（含 `appspawn`/`startup` 7 项与 SELinux 收敛项）、`src/framework/oh-kit/` 客户端封装、`RegisterNatives` 逐方法覆写与 `oh_log_is_zygote` 弱符号实现；部署清单与原子回滚 SOP 就绪 | 静态只读源码差分审计报告与补丁清单核验（0 缺失文件） | `evidence_level: source_only` / `verification_state: UNVERIFIED`（未在当前节点触发重新编译与产物哈希采集） |
| **$\mathbf{V}$ 验证完备（Verif）** | 具备 `oh_wire_contract.py`、`bionic-conformance`、`libcore-conformance`、`security-isolation` 探针资产及 `DEPLOY_SOP.md` 三方 MD5 回滚流程；**尚未在本工作区执行锁定设备上的同机三组零回归、FD/崩溃故障注入与双芯对比实测** | `westlake-harness` 探针集（资产就绪）+ 最小对照实验矩阵（待执行） | `verification_state: UNVERIFIED`（严禁将探针源码存在或历史容器跑测误报为 `HOST_VERIFIED` 或 `DEVICE_VERIFIED`） |

---

## 19.6 构造性反例与失效边界分析

### 反例 19.1：跨 Bionic/`musl` 边界直接传递 `std::string` 或 C++ 异常引发的静默堆破坏与宿主 `abort()`

- **前置条件**：工程师为图省事，在 `V-APP-BRIDGE`（Soong/Bionic 工具链编译）与 `V-OH-KIT`（OHOS/`musl` 工具链编译，开启 `-fno-exceptions`）之间直接共享 C++ 头文件，以 `std::string` 传递包名或窗口参数，或在宿主侧补丁入口直接调用可能抛出 `nlohmann::json::parse_error` 的解析函数 `[LOCAL_TREE_VERIFIED]`。
- **破坏点**：违反定理 19.1（双 ABI 世界纯 C 闭合定理）。两侧 `libc++` 的短字符串优化（SSO）内存布局与底层堆分配器（Scudo/jemalloc vs. `musl` malloc）不一致；当一侧分配的 `std::string` 缓冲区在另一侧析构释放时，直接踩踏对方堆元数据；而在 `-fno-exceptions` 编译的宿主服务（如 BMS/AMS 进程）中，任意未拦截的异常路径或畸形清单 JSON 会绕过栈展开直接触发 `std::terminate()` $\to$ `SIGABRT`。
- **观测症状**：应用冷启动或跨进程查询时出现非确定性 `SIGSEGV`/`SIGABRT`，堆栈停在 `free()` 或 `abort()`，甚至拖垮宿主系统服务进程导致同机零回归失败。
- **修复定理与工程护栏**：强制执行 `HB-06`（版本化纯 C 函数指针表 + `version`/`struct_size` 校验，POD 与 FD 跨界，同侧分配同侧释放）与 `HB-10`（宿主侧所有 C++ 入口前置无异常 Schema 与长度边界预检）；替换 `namespace android` 内部 C++ 符号时严禁误加 `extern "C"` 破坏名称修饰 `[LOCAL_TREE_VERIFIED]`。

### 反例 19.2：跨进程 `Parcel` 缺魔数回退与自报 UID 导致的数据流错位与困惑代理人越权

- **前置条件**：跨进程通信模块在标准 Android `Parcel` 中夹带私有扩展字段（如跨进程图层或服务句柄），但未写入定界魔数头，或在接收端未先核对内核提供的 `callingUid` 而直接采信 `Parcel` 内 `String callingPackage` 字段执行权限判定 `[LOCAL_TREE_VERIFIED]`。
- **破坏点**：违反定理 19.2（IPC 凭证单调收窄定理）与 `HB-07` 线协议边界。若对端未升级或发送原生标准 `Parcel`，无魔数回退会错读后续 4 字节为对象指针或句柄 ID，造成跨进程反序列化崩溃；若恶意第三方 APK 伪造 `callingPackage` 并直接向暴露的私有 Binder 端点发起事务，代理服务将错把攻击者当作合法宿主或拥有者，触发未授权控制或句柄劫持。
- **观测症状**：恶意进程在无系统权限的情况下，成功修改受害者进程的私有状态或消费其一次性令牌；或合法进程在遇到非扩展 `Parcel` 时触发 `BadParcelableException` / 原生空指针解引用。
- **修复定理与工程护栏**：强制落位 `HB-07`（写入 `'OSCP'`/`'OTXP'` 类 32 位定界魔数与显式版本，失配立即 `setDataPosition` 回退游标）并由 `bridge_lint.py` **Rule 5** 机械强制：凡坐标落入 `Y2` 或 `Z2` 的跨进程入口，必须以内核 `Binder.getCallingUid()` / `IPCSkeleton::GetCallingUid()` 为唯一身份根，并配对编写 `G7` `UNEXPECTED_UID` 负向注入测试 `[LOCAL_TREE_VERIFIED]`。

### 反例 19.3：Zygote `fork` 期隐式泄漏 OH 参数句柄与沙箱白名单过宽引发的启动崩溃与域逃逸

- **前置条件**：（场景 A）日志初始化模块在 Zygote 预加载阶段急切创建了指向 OH 参数服务或日志守护进程的打开 FD，未检测当前是否处于 Zygote 上下文；（场景 B）为快速打通旧式 Android 应用的外置存储或驱动 `ioctl` 报错，直接修改 `system-sandbox64.json` 挂载宿主系统目录，或在 `ioctl_xperm_whitelist.json` 中全局放开敏感设备 `ioctl` `[LOCAL_TREE_VERIFIED]`。
- **破坏点**：场景 A 触犯 ART Zygote 孵化前 FD 洁净度不变量——若子进程继承了指向共享系统句柄的 FD，多个隔离应用将共享同一底层通道状态，导致 ART 启动自检直接终止进程；场景 B 触犯 $\mathcal{Q}_2$ 强制访问控制最小权限原则，使任意第三方 APK 获得突破应用沙箱探测宿主系统状态的提权边。
- **观测症状**：场景 A 导致应用孵化阶段出现 `FileDescriptorTable` 审计致命中止；场景 B 虽然看似消除个别应用报错，却在 `security-isolation` 探针与 SELinux 静态审计中暴露出跨租户信息泄漏或提权通道。
- **修复定理与工程护栏**：场景 A 强制执行 `HB-02`（以弱符号 `oh_log_is_zygote` 屏蔽 Zygote 阶段原生句柄初始化，并在原生库未就绪时禁止设置永久粘性关闭位）；场景 B 严格禁止全局放宽 `domain_baseline.json` 与 `ioctl_xperm_whitelist.json`（增量审计已核实移除这两项冗余补丁），所有沙箱挂载增量必须按包隔离、可静态审计并在 `security-isolation` 探针下保持零逃逸 `[LOCAL_TREE_VERIFIED]`。

---

## 19.7 工程校验规则与本章小结

子系统 $\mathcal{S}_1$ 的工程验收严格遵循“底座先于框架、线协议先于业务”的分层门禁顺序：

1. **静态与构建门禁**：核对 `src/ohos_patches/` 主清单零未登记篡改、`bridge_lint.py` 针对 `Y2/Z2` 条目的 Rule 5 全拦截，以及跨 ABI 边界零 C++ STL 头文件交叉引用；
2. **L1.2 线协议前置门禁**：在任何目标物理终端执行上层测试前，先行运行 `oh_wire_contract.py` 验证 7 项宿主行为契约与固件 ABI 摘要，再运行 `bionic-conformance`、`libcore-conformance` 与 `security-isolation` 探针确立底座基线；
3. **动态故障与零回归门禁**：待进入真机实证阶段，必须按同机三组配置（原生基线 / 兼容关闭 / 兼容开启）补齐 $\mathcal{Q}_3$ 待标定性能项与 $\mathcal{Q}_4$ 骤死/SA 重启 FD 零泄漏实证。

本章证明：在范式 VI 原生共存桥接中，$\mathcal{S}_1$ 并非简单地“让二进制跑起来”，而是通过 **双 ABI 纯 C 隔离（`HB-06`）、IPC 凭证单调收窄（定理 19.2 + Rule 5）、最小沙箱域收敛与 `oh_wire_contract` 线协议探针** 四根支柱，把异构内核态与用户态的底层物理失配封锁在确定性契约边界之内，从而为第 20 章（WMS）与第 21 章（AMS）实现零宿主窗口补丁与极窄可控演进奠定了可验证底座。
