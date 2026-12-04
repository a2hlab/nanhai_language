# 第 6 章　范式 I & II 源码解剖：FreeBSD Linuxulator、Wine/Proton、Darling、Cygwin

> **对应 3D 绿色粉笔黑板彩版**：`Plate 06`（《范式 I 内核人格与范式 II 用户态中心代理源码剖面：Linuxulator、Wine/ntsync、Darling/duct_tape、Cygwin/fork》）
> **卷属与正交边界**：第二卷第 6 章。本章对跨越范式 I（内核态多 ABI 人格）与范式 II（用户态运行库与中心代理服务器）的四大经典开源项目——FreeBSD Linuxulator、Wine/Proton、Darling 与 Cygwin——进行上游公开代码仓模块级解剖，将其核心机制严格投影至第一卷的 108 格派生坐标 $(X, Y, Z, T)$、九式规范算子及 `1D`–`4D` 本体失配维度。
> **证据分级声明**：本章所有源码目录、文件名与机制均经上游公开开源仓库核验，统一标注 `[UPSTREAM_PUBLIC_REPO_VERIFIED]`；抽象模型与定理推导标注 `[AXIOMATIC_PROOF]`；任何未经同机构建复测的性能量化对比均明确标为待实机标定项（Measurement Slot），绝不编造虚假函数行号或未核实基准跑分。

---

## 6.1 核心命题与范式 I / II 统一形式化模型

范式 I（内核态多 ABI 人格）与范式 II（用户态运行库 + 中心代理服务器）共同构成了跨操作系统桥接史上最古老、源码演进跨度最长（均超过 20–30 年）的两大分支。二者共享同一个核心工程赌注：**拒绝运行第二套源操作系统完整内核（$R_{\text{dup}}^{\text{kernel}} = 0$），直接将源系统二进制程序暴露在宿主进程调度器与虚拟内存子系统之下** `[AXIOMATIC_PROOF]`。

然而，二者在截断切面 $\Pi_{\mathcal{B}}$ 与权威状态落点 $Y$ 上存在本质分叉：

- **范式 I（$L_2$ 内核截断，$Y = Y_4$）**：源系统二进制直接执行 CPU `syscall` 指令陷入宿主内核；宿主内核依据进程绑定的 ABI 向量表（如 FreeBSD 的 `sysentvec`）将系统调用分发至内核态翻译例程，直接读写宿主进程描述符与内核同步对象。
- **范式 II（$L_3$ 用户态截断，$Y \in \{Y_1, Y_2\}$）**：源系统二进制的绝大多数调用在抵达内核前即被替换后的用户态系统库（如 `ntdll.dll`、`libsystem_kernel.dylib`、`cygwin1.dll`）拦截；本地可解算的语义经 `ADAPT`/`PORT` 算子就地转为宿主原生系统调用，而跨越单进程边界的全局句柄、对象表、进程/线程同步原语与安全上下文，则不得不委托给**用户态中心代理服务器**（`wineserver`、`darlingserver`）或**跨进程复制影子堆**（`cygheap`）。

据此建立**范式 I / II 跨边界热路径代价方程** `[AXIOMATIC_PROOF]`：对于任意源系统调用或基础库原语 $op \in \Sigma_{\mathcal{X}}$，其在宿主上的单次执行时间成本可分解为：

$$C(op) \;=\; \underbrace{C_{\text{trap}}(\Pi_{\mathcal{B}})}_{\text{陷入/拦截开销}} \;+\; \underbrace{C_{\text{translate}}(\mathcal{M}_{1D,2D}(op))}_{\text{参数/结构/错误码转译税}} \;+\; \underbrace{\mathbb{I}_{\text{remote}}(op) \cdot \big(2 C_{\text{ipc}} + W_{\text{queue}}(\lambda)\big)}_{\text{中心代理跨进程往返与排队等待税}} \tag{6.1}$$

其中 $\mathbb{I}_{\text{remote}}(op) \in \{0, 1\}$ 指示该操作是否必须向中心用户态服务器发起同步 RPC，$W_{\text{queue}}(\lambda)$ 为在并发到达率 $\lambda$ 下单点代理事件循环的排队等待时延。这一简洁公式精准预言了本章四大开源项目长达数十年的全部演化轨迹：FreeBSD Linuxulator 令 $\mathbb{I}_{\text{remote}} = 0$ 但背负 $Y_4$ 内核维护债；Wine/Proton 在三十年的性能长征中核心攻关目标正是将同步热路径的 $\mathbb{I}_{\text{remote}}$ 从 $1$ 降回 $0$（最终催生 Linux 6.14 主线 `ntsync`）；Darling 在遭遇树外内核模块崩塌后主动接受 $\mathbb{I}_{\text{remote}} = 1$ 以换取内核脱耦；而 Cygwin 则因 Windows NT 缺失原生 `fork()` 原语而在 $C_{\text{translate}}$ 项支付了极端的语义失配税。

```mermaid
flowchart LR
    subgraph P1["范式 I: FreeBSD Linuxulator (Y4 内核态)"]
        LApp["Linux ELF 进程"] -->|"原生 syscall 陷入"| Sysvec["sys/amd64/linux/linux_sysvec.c\nexecsw 与 ABI 向量表"]
        Sysvec --> Emul["sys/compat/linux/linux_emul.c\nPID/TID 与 emuldata 生命周期"]
        Emul --> FreeBSDK["FreeBSD 内核子系统\n(VFS / VM / 调度器)"]
    end

    subgraph P2A["范式 II: Wine / Proton (Y2 -> Y4 混合破壁)"]
        WApp["Win32/Win64 PE 进程"] --> Ntdll["dlls/ntdll/ & dlls/win32u/"]
        Ntdll -->|"全局句柄/元数据 RPC\nserver/protocol.def"| WineSrv["server/ wineserver\n(单进程状态权威)"]
        Ntdll -->|"Linux 6.14 热路径旁路\n/dev/ntsync ioctl"| Ntsync["Linux 内核 ntsync 驱动\n(零中心排队同步)"]
        Ntdll -->|"D3D -> Vulkan 翻译"| DXVK["DXVK / VKD3D"]
    end

    subgraph P2B["范式 II: 现代 Darling (Y2 胶带化 XNU)"]
        DApp["macOS Mach-O 进程"] --> LibSys["src/kernel/emulation/linux/\n(mach / process / stat / xattr)"]
        LibSys -->|"UNIX Socket RPC"| DSrv["src/external/darlingserver/\nlibdarlingserver_duct_tape.a\n(用户态 XNU 微线程核)"]
    end
```

---

## 6.2 FreeBSD Linuxulator：树内内核人格的工程极致（范式 I）

**证据分级**：`[UPSTREAM_PUBLIC_REPO_VERIFIED]`（FreeBSD 上游源码树 `sys/amd64/linux/` 与 `sys/compat/linux/`）。

FreeBSD Linuxulator 是五十年操作系统史上**唯一在生产环境持续存活近三十年而未因“内核侵入衰变律”崩塌的范式 I 标杆**。深入其上游源码目录结构，可发现它之所以能避免 Darling 早期 LKM 或 WSL1 的宿命，源于两大架构前提：第一，FreeBSD 与 Linux 同属 POSIX/Unix 血缘，进程模型、VFS 语义、信号机制与虚拟内存抽象在 `1D`/`2D` 上存在高度结构同构，失配集合 $|\mathcal{M}(\text{Linux}, \text{FreeBSD})|$ 远小于 Linux$\leadsto$NT；第二，Linuxulator 是**FreeBSD 源码树内一等公民（In-Tree First-Class Subsystem）**，其数据结构的任何变更都与 FreeBSD 内核主线同步原子提交，而非树外寄生模块。

### 6.2.1 架构分层与关键源码模块解剖

FreeBSD 将 Linuxulator 严格拆分为**架构相关层（Machine-Dependent, MD）**与**架构无关核心层（Machine-Independent, MI）** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：

1. **`sys/amd64/linux/linux_sysvec.c`（MD 执行载体与系统调用向量表）**：
   - **二进制识别与装载（`execsw`）**：向 FreeBSD 内核注册 64 位 Linux ELF 可执行文件的 `execsw` 句柄与品牌标识（ELF Branding），在 `execve` 路径自动识别 Linux ABI 二进制程序，无需修改可执行文件本身。
   - **地址空间与初始栈构造**：为新装载的 Linux 进程构造符合 Linux x86_64 ABI 约定的初始进程地址空间、用户栈布局、环境变量、参数区以及辅助向量（`auxv`，包括 vDSO 映射信息），确保 glibc/musl 动态链接器在第一条用户指令即观测到与原生 Linux 同构的初始态。
   - **陷阱入口、寄存器约定与信号帧（Signal Frame）**：接管 x86_64 架构下的 `syscall` 寄存器传递语义（Linux 与 FreeBSD 的寄存器约定与错误码返回方式不同——Linux 通过返回值 `[-4095, -1]` 传递负 `errno`，FreeBSD 通过进位标志与正值返回），并在异步信号投递与 `rt_sigreturn` 恢复路径上精确构造 Linux 格式的信号帧上下文。
2. **`sys/compat/linux/linux_emul.c`（MI 进程模拟生命周期管理）**：
   - **进程/线程模拟状态挂接（`emuldata`）**：在 FreeBSD 原生进程/线程控制块上挂接专用的 Linux 模拟扩展结构（`emuldata`），实现两套线程模型的双向对齐。
   - **PID/TID 与 NPTL `clone()` 语义映射**：Linux 的线程本质上是通过 `clone()` 创建、共享内存空间但各自拥有独立全局线程 ID（TID）的轻量级任务，而 FreeBSD 线程模型采用进程（`proc`）与内核线程（`thread`）双层结构。`linux_emul.c` 维护 Linux 侧期望的 PID/TID 视图、`set_tid_address` 与 `clear_child_tid` 退出唤醒钩子（对 glibc NPTL 的 `pthread_join` 与锁清理至关重要），并在进程退出或脱离时保证 `emuldata` 零泄漏对称回收。
3. **`sys/compat/linux/` 跨架构翻译子集**：
   - 围绕 `linux_emul.c`，同目录下协同实现了跨架构 VFS 路径前缀重定向（将 `/compat/linux` 优先叠加在宿主根文件系统之上，实现动态库隔离）、Linux `futex` 到 FreeBSD `umtx` 原语映射、以及 `epoll` 到 FreeBSD `kqueue` 的事件多路复用桥接 `[UPSTREAM_PUBLIC_REPO_VERIFIED]`。

### 6.2.2 108 格坐标与模式投影

- **派生坐标**：核心路径落于 $(X_2, Y_4, Z_2, T_1/T_2)$——属于典型的受控内核态扩展（`Y4`），依托有界 `emuldata` 状态（`X2`）与进程退出钩子（`T1`）保持隔离，不破坏 FreeBSD 原生进程执行路径（满足公理 2 的 `ControlPath(Native_Y) ∩ CompatBranch = ∅` 分发隔离）。
- **核心算子映射**：以 `SHIM`（ELF 品牌分发）+ `ADAPT`（寄存器/错误码/`epoll->kqueue` 翻译）+ `SPAWN/PROXY`（`emuldata` 生命周期绑定）为主轴。
- **结构边界**：尽管 Linuxulator 保持极低的陷入延迟（$\mathbb{I}_{\text{remote}} = 0$），但每当 Linux 引入深度耦合内核子系统的新特性（如 `io_uring`、全新 `bpf` 验证器语义或专有 GPU DRM/KMS 扩展），FreeBSD 仍须面对显著的 `Q5` 追赶滞后。

---

## 6.3 Wine / Proton：用户态中心代理与 `ntsync` 热路径破壁（范式 II）

**证据分级**：`[UPSTREAM_PUBLIC_REPO_VERIFIED]`（WineHQ 上游源码树 `server/`、`dlls/ntdll/`、`dlls/win32u/`；Linux 6.14 主线 `ntsync` 驱动集成；DXVK / VKD3D 图形编译层）。

Wine（以及 Valve 基于其深度演进的 Proton）是跨操作系统桥接史上将**范式 II（用户态运行库 + 中心代理服务器）**推向工程极限的教科书级项目。与 Linuxulator 截然不同，Wine 桥接的是两套本体截然异构的操作系统——**Windows NT $\leadsto$ POSIX/Linux**：二者在可执行格式（PE vs. ELF）、句柄命名空间与对象管理器（NT Object Manager vs. POSIX fd）、注册表配置树、窗口消息泵（HWND/GDI/USER32 vs. X11/Wayland）、以及图形 API（Direct3D 9/10/11/12 vs. Vulkan/OpenGL）上全面失配。

### 6.3.1 核心源码模块解剖

1. **`dlls/ntdll/`（NT 系统调用截断面与 PE/Unix 分界线）** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：
   - 在现代 Wine 架构中，`ntdll` 被明确划分为面向 Windows PE 世界接口的 PE 侧与面向宿主 POSIX/Linux 的 Unix 库侧（`ntdll.so`）。
   - Windows 应用程序（以及上层 `kernel32.dll` / `kernelbase.dll`）发起的所有 NT 级系统服务请求（如 `NtCreateFile`、`NtAllocateVirtualMemory`、`NtWaitForMultipleObjects`）首先汇集于 `dlls/ntdll/`。
   - 对于纯粹单进程本地可完成的内存或基础计算，直接由 Unix 侧转为 Linux 原生 `mmap` / `mprotect` 等调用；对于涉及跨进程句柄继承、命名对象、同步等待或进程调试状态的请求，则编码为固定二进制请求包发送给中心服务器 `wineserver`。
2. **`server/` 与 `server/protocol.def`（中心状态权威 `wineserver`）** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：
   - `wineserver` 是每个 `WINEPREFIX` 会话内常驻的单进程中心守护进程，扮演着**用户态 NT 内核对象管理器**的角色（精确对应第四卷跨进程权威账本模式 `P-01` 的极端放大形态）。
   - `server/protocol.def` 以声明式 IDL 严格定义了客户端（`ntdll`、`win32u` 等）与 `wineserver` 之间的全部线协议请求结构体（Request/Reply）、句柄传递语义与错误码。
   - `wineserver` 维护全局进程表、线程表、窗口句柄树、共享句柄引用计数、安全描述符以及注册表 hive 持久化，从而在零宿主内核改动的前提下，精确复现了 Windows NT 的跨进程句柄复制（`DuplicateHandle`）与命名内核对象语义。
3. **`dlls/win32u/`（图形与窗口子系统下沉核心）** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：
   - 遵循 Windows 近代内核将 `win32k` 与用户态分离的架构演进，现代 Wine 将核心 USER32 与 GDI32 底层窗口管理、消息队列同步、字体与显示驱动分发统一收拢至 `dlls/win32u/`，向上承接 `user32.dll` / `gdi32.dll`，向下通过驱动接口对接 `winex11.drv` 或 `winewayland.drv`，大幅减少了历史上跨 DLL 重复转换与状态分裂。
4. **DXVK 与 VKD3D-Proton（图形 API 无缝直译层）** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：
   - 面对 Windows 游戏生态的核心壁垒——Direct3D 9/10/11 与 Direct3D 12，Wine/Proton 并未在 CPU 侧做软件光栅化或重编码指令代理，而是分别借助 **DXVK**（将 D3D8/9/10/11 直接编译翻译为宿主原生 Vulkan API 与 SPIR-V 着色器）与 **VKD3D / VKD3D-Proton**（将 D3D12 低开销命令列表直接映射至 Vulkan 管线），直接在宿主 GPU 驱动之上执行硬件渲染，彻底绕开了跨进程图形序列化税。
5. **从 `wineserver` 到 `esync`/`fsync` 再到 `ntsync` 的热路径演进** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：
   - **原始瓶颈**：在经典 Wine 中，每一次 `WaitForMultipleObjects`、`SetEvent`、`ReleaseSemaphore` 或 `ReleaseMutex` 都必须经 UNIX 套接字向单线程事件循环的 `wineserver` 发起同步 RPC（$\mathbb{I}_{\text{remote}} = 1$）。对于动辄数十个工作线程高频竞争锁的现代多线程 Windows 游戏与生产力软件，这一单点序列化通信成为压倒性的性能瓶颈。
   - **过渡方案（`esync` / `fsync`）**：社区先后尝试在用户态结合 Linux `eventfd`（`esync`，受限于文件描述符数量上限与语义边界）以及 `futex2` / `futex_waitv`（`fsync`，需非标准或较新内核支持）在进程间绕过 `wineserver` 实现同步，但均难以在单次原子等待中 100% 精确表达 Windows NT 独有的 `WaitForMultipleObjects(..., bWaitAll=TRUE)` 与被遗弃互斥量（`WAIT_ABANDONED`）等微妙边缘语义。
   - **终极破壁（Linux 6.14 主线 `ntsync`）**：Linux 6.14 内核正式合入了专用字符设备驱动 `/dev/ntsync`（`ntsync`） `[UPSTREAM_PUBLIC_REPO_VERIFIED]`。Wine 在 `server/protocol.def` 与 `dlls/ntdll/` 中对接 `/dev/ntsync` 后：`wineserver` 退居控制面，仅在对象创建与跨进程句柄分发时介入，将对应的内核同步对象文件描述符分发给客户端；此后，所有高频 `wait`/`signal`/`pulse` 热路径操作均由应用线程通过直接针对 `/dev/ntsync` 的内核 `ioctl` 完成，**完全绕过 `wineserver` 单线程事件循环（$\mathbb{I}_{\text{remote}}: 1 \to 0$），同时在内核态原生保证 `WAIT_ALL` 原子性与遗弃互斥量语义的 100% 保真** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`。

### 6.3.2 108 格坐标投影与架构启示

- **派生坐标演化**：经典 Wine 属于纯范式 II 的 $(X_2, Y_2, Z_1, T_1/T_2)$（`TEMPLATE_D` 跨进程私有账本，`Z1` 宿主内核零补丁）；接入 `/dev/ntsync` 后的现代 Wine/Proton 则演进为 **“控制面 `Y2`（`wineserver`）+ 同步热路径官方主线驱动 `Y3`（`/dev/ntsync`）”** 的混合最优解。
- **架构启示**：这一演进用铁一般的源码史实证明了——当中心用户态代理承担全局同步热路径时，单纯依靠用户态优化存在不可逾越的序列化天花板；唯有**将低频控制面留在用户态（避免内核膨胀），同时以极窄、正交、可上游化的原语卸载高频同步热路径**，才能兼顾可维护性与原生级吞吐。

---

## 6.4 Darling：从树外内核模块到“胶带化 XNU”用户态服务器的活化石（范式 I $\to$ II）

**证据分级**：`[UPSTREAM_PUBLIC_REPO_VERIFIED]`（Darling 上游公开仓 `src/kernel/emulation/linux/` 与 `src/external/darlingserver/`）。

Darling 试图在 Linux 之上运行未修改的 macOS（Darwin/XNU）二进制程序。macOS 的系统架构对桥接构成了双重挑战：XNU 内核是 **Mach 微内核层（Mach Traps、Mach Ports、Mach IPC 消息权能传递）**与 **BSD 层（POSIX 系统调用、扩充属性 `xattr`、特定 `stat` 布局）**的混合体。

### 6.4.1 源码树核心解剖

1. **`src/kernel/emulation/linux/{mach,process,stat,xattr}/`（用户态系统调用拦截与分流层）** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：
   - Darling 通过替换 macOS 应用链接的底层系统库（`libsystem_kernel.dylib`）拦截 Mach Traps 与 BSD 系统调用，将其路由至 `src/kernel/emulation/linux/` 下的分类翻译模块：
     - `mach/`：拦截 Mach IPC、端口权能操作与任务/线程原语；
     - `process/`：处理 Darwin 特有的进程创建（`posix_spawn`、`fork` 语义对齐）、凭证与线程状态同步；
     - `stat/` 与 `xattr/`：解决 macOS `struct stat` 字段布局（如 `st_birthtime`、标志位 `st_flags`）以及 HFS+/APFS 扩展属性命名空间与 Linux `ext4`/`btrfs` 的 `1D` 签名与语义失配。
2. **`src/external/darlingserver/` 与 `libdarlingserver_duct_tape.a`（用户态 XNU 内核复用引擎）** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：
   - 如第 5 章所述，Darling 早期因维护树外 Linux 内核模块 `darling-mach` 而在 Linux 内部 ABI 漂移与内核崩溃半径面前宣告破产，彻底重构为中心用户态服务器 `darlingserver`。
   - 面对重新从零用 C++ 手写整套 Mach IPC、Port Rights 引用计数、Wait Queue 与信号调度状态机的天量语义失配工作量，Darling 工程团队创造性地采取了**“源码级胶带粘合（Duct-Taped XNU）”**策略：直接拉取苹果开源的 XNU 内核真实 C 源码子集，编译为静态库 `libdarlingserver_duct_tape.a` 链接进用户态进程 `darlingserver` 之中 `[UPSTREAM_PUBLIC_REPO_VERIFIED]`。
   - **胶带层核心机制** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：
     - **C-to-C++ 边界钩子（Hooks）**：为 XNU 内部原本调用底层内核内存分配、页映射或调度原语的函数提供粘合桩，将其桥接至 `darlingserver` 的 C++ 宿主管理逻辑与 Linux `mmap`/文件操作接口；
     - **微线程感知锁（Microthread-Aware Locks）**：真实 XNU 内核代码在等待 Mach 消息或互斥锁时会直接让当前内核线程进入休眠；若将其不加改造地跑在用户态线程池中，极易耗尽 OS 线程或导致死锁。胶带层将 XNU 的睡眠锁改写为**协作式用户态微线程（Fiber/Microthread）让出机制**——当 XNU 内部代码尝试阻塞等锁时，仅挂起当前用户态微线程上下文，而不阻塞底层真实的 Linux 操作系统线程 `[UPSTREAM_PUBLIC_REPO_VERIFIED]`。

### 6.4.2 108 格坐标与模式投影

- **派生坐标迁徙**：早期 `darling-mach` 位于极高维护风险的 $(X_2, Y_4, Z_2, T_2)$；重构为 `darlingserver` 后回归安全可控的 $(X_2, Y_2, Z_2, T_1/T_2)$（`TEMPLATE_D`）。
- **算子特征**：`libdarlingserver_duct_tape.a` 是第一卷九式算子中 **`PORT`（行为重建）**算子的极致工程实例——当某套源系统内核子系统（Mach IPC 权能状态机）与宿主内核完全不存在等价原语、且重写成本高到无法保证弱双模拟等价时，直接将源系统开源核逻辑隔离移植至用户态受控沙箱中执行，是消除 `2D` 状态机偏差的最有效手段之一。

---

## 6.5 Cygwin：语义失配税的定量范本（范式 II 极端边界）

**证据分级**：`[UPSTREAM_PUBLIC_REPO_VERIFIED]`（Cygwin 上游源码树 `winsup/cygwin/` 下的 `fork.cc`、`cygheap.cc`、`fhandler/`、`sigproc.cc`、`path.cc`）。

如果说 FreeBSD Linuxulator 展示了“近亲系统间低失配”的理想极点，那么 **Cygwin**（通过 `cygwin1.dll` 在 Windows Win32 之上完整提供 POSIX 编程与运行环境）则构成了整个跨操作系统桥接史上**最纯粹的“高语义失配税（Semantic Mismatch Tax）”解剖标本**。注意：Cygwin 在分类上横跨源码重编译（POSIX 应用针对 `cygwin1.dll` 重新编译为 PE 二进制）与运行时系统调用桥接（在运行期将全部 POSIX 语义动态翻译为 Win32/NT API）的临界带，其运行时核心 `winsup/cygwin/` 完整展现了当宿主系统缺少源系统最核心的原语时，桥接层必须付出的惊人结构代价。

### 6.5.1 五大核心源码模块解剖

1. **`winsup/cygwin/fork.cc`（无原生 `fork()` 下的用户态地址空间镜像重建）** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：
   - **核心 `1D`/`2D` 失配**：POSIX 进程创建基石 `fork()` 要求以写时复制（Copy-on-Write）方式瞬时克隆当前进程的全部虚拟地址空间（代码段、数据段、堆、栈、已加载共享库地址与打开文件描述符表），在父进程返回子 PID、在子进程返回 `0` 并从同一指令指针继续执行。然而，Win32 仅提供从全新可执行映像冷启动的 `CreateProcess()`，不支持面向用户态的通用地址空间克隆语义。
   - **源码模拟机理**：`fork.cc` 被迫编排一套极其精密且脆弱的“伪 `fork`”流程：以挂起状态调用 Windows `CreateProcess()` 启动同一可执行文件的新子进程 $\to$ 暂停并同步父子进程 $\to$ 逐段将父进程的静态数据段、堆内存、当前调用栈与 `cygheap` 显式跨进程复制（如经 `WriteProcessMemory` 等底层内存操作）至子进程中**完全相同的虚拟内存地址** $\to$ 令子进程在相同基址重新加载所有已加载的 DLL $\to$ 恢复子进程指令上下文使其从 `fork()` 返回 `0` `[UPSTREAM_PUBLIC_REPO_VERIFIED]`。这一过程使 Cygwin 中单次 `fork()` 的代价远高于原生 Unix 写时复制（具体倍数随 Windows 版本、防病毒钩子与 DLL 数量而异，标定为 Measurement Slot）。
2. **`winsup/cygwin/cygheap.cc`（跨 `fork` 持久化专用影子堆）** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：
   - Win32 原生 `HeapAlloc` 管理的内存区域难以被确定性地跨进程镜像复制，因此 Cygwin 在 `cygwin1.dll` 内部单独开辟了受严密控制的私有堆区 **`cygheap`**。
   - 所有必须跨 `fork()` / `exec()` 继承的 POSIX 进程核心状态——包括文件描述符表（`dtable`）、当前工作目录、挂载表、环境变量与 POSIX 用户/组凭证映射——全部集中存放在 `cygheap` 之中，以便 `fork.cc` 在子进程启动时将其作为一个连续受控区块精准拷贝至同一基址 `[UPSTREAM_PUBLIC_REPO_VERIFIED]`。
3. **`winsup/cygwin/fhandler/`（多态 C++ 抽象消解“一切皆文件”失配）** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：
   - POSIX 将常规文件、目录、匿名/命名管道、网络套接字、伪终端（PTY）、控制台与字符设备全部统一为整数文件描述符（`fd`），支持同一套 `read`/`write`/`select`/`poll`/`fcntl` 接口；而 Windows 将这些实体割裂为互不相容的内核句柄、Winsock 套接字、命名管道与 Console API。
   - `winsup/cygwin/fhandler/` 通过庞大的多态 C++ 继承层次（以 `fhandler_base` 为根，派生 `fhandler_disk_file`、`fhandler_socket`、`fhandler_tty`、`fhandler_console`、`fhandler_pipe` 等子类），在用户态构建了一套完整的面向对象虚拟文件系统与 I/O 分发层，逐一弥合多路复用与阻塞/非阻塞语义差异 `[UPSTREAM_PUBLIC_REPO_VERIFIED]`。
4. **`winsup/cygwin/sigproc.cc`（后台线程模拟异步 POSIX 信号）** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：
   - Windows 缺乏 POSIX 异步信号投递与可重入信号掩码模型（仅具备结构化异常处理 SEH 与线程 APC）。
   - `sigproc.cc` 在每个 Cygwin 进程内部常驻一条专职后台监听线程 **`wait_sig`** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`。当外部进程或内部定时/异常逻辑向目标进程发送 `SIGINT`、`SIGTERM` 或 `SIGALRM` 时，信号通过 Windows 同步事件或共享内存通道投递给目标进程的 `wait_sig` 线程，再由该线程检查信号屏蔽字、中断或协作唤醒处于阻塞 Win32 等待态的主线程，最终在安全点触发应用注册的信号处理函数。
5. **`winsup/cygwin/path.cc`（POSIX 单根路径树到 Win32/NT 命名空间转译）** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：
   - 负责处理 POSIX 单根斜杠路径（`/`）、符号链接、大小写敏感性语义、权限位与 Windows 盘符路径（`C:\...`）、UNC 路径、保留文件名（如 `CON`/`NUL`/`AUX`）及 NT 原生路径前缀（`\??\`）之间的双向无损映射与挂载表解析。

---

## 6.6 四大项目横向结构对照表

| 比较维度 | FreeBSD Linuxulator | Wine / Proton | Darling（现代架构） | Cygwin (`cygwin1.dll`) |
|---|---|---|---|---|
| **所属范式与切面** | 范式 I（$L_2$ 树内内核人格） | 范式 II（$L_3$ 用户态库+中心服务器，热路径下沉 `ntsync`） | 范式 II（由范式 I 迁徙而来，$L_3$ 拦截+用户态 XNU 核） | 范式 II（$L_3$ 进程内重型 POSIX 模拟库） |
| **源 $\leadsto$ 宿主失配度** | 低（Linux $\leadsto$ FreeBSD，同属 Unix 家族） | 极高（Windows NT $\leadsto$ Linux/POSIX） | 高（Darwin/XNU Mach+BSD $\leadsto$ Linux） | 极高（POSIX $\leadsto$ Windows Win32/NT） |
| **关键上游源码锚点** `[UPSTREAM_PUBLIC_REPO_VERIFIED]` | `sys/amd64/linux/linux_sysvec.c`, `sys/compat/linux/linux_emul.c` | `server/protocol.def`, `dlls/ntdll/`, `dlls/win32u/`, `/dev/ntsync` | `src/kernel/emulation/linux/{mach,process,stat,xattr}/`, `src/external/darlingserver/` | `winsup/cygwin/{fork.cc,cygheap.cc,fhandler/,sigproc.cc,path.cc}` |
| **全局权威状态落点** | FreeBSD 内核 `emuldata`（`Y4`） | `wineserver` 单进程（`Y2`）+ `/dev/ntsync`（`Y3`） | `darlingserver` + `libdarlingserver_duct_tape.a`（`Y2`） | 进程内 `cygheap` 跨 `fork` 复制 + 共享内存（`Y1/Y2`） |
| **核心热路径瓶颈** | 新 Linux 内核特性追赶滞后 | 经典版 `wineserver` 同步序列化（已由 `ntsync` 破壁） | 跨进程 Mach IPC 序列化与微线程协作调度 | `fork()` 伪克隆内存拷贝与 DLL 重定位冲突 |
| **108 格主导坐标** | $(X_2, Y_4, Z_2, T_1/T_2)$ | $(X_2, Y_2/Y_3, Z_1, T_1/T_2)$ | $(X_2, Y_2, Z_2, T_1/T_2)$ | $(X_2, Y_1/Y_2, Z_1, T_1/T_2)$ |

---

## 6.7 构造性反例与失效边界分析

### 反例 6.1：中心代理序列化同步风暴——经典 `wineserver` 在高并发多对象等待下的吞吐塌陷与语义悖论

- **前置条件**：考虑一个运行于经典纯用户态 Wine（未启用 `esync`/`fsync`/`ntsync`）下的现代多线程 Windows 应用，包含 $N$ 个工作线程高频调用 `NtWaitForMultipleObjects(..., bWaitAll=TRUE)` 与 `NtSetEvent`，竞争共享同步对象集合。
- **破坏点**：在纯范式 II 架构下，全部 $N$ 个工作线程的每次加锁/等待/唤醒均须经由 UNIX 域套接字串行提交至单线程事件循环的 `wineserver`（公式 6.1 中 $\mathbb{I}_{\text{remote}} = 1$）。若尝试在用户态仅用普通 Linux `futex` 或 `eventfd` 绕过 `wineserver` 自行实现多对象联合等待（`bWaitAll=TRUE`），则会破坏 NT 同步原语的**全局原子性不变量**：线程 A 可能先消费了事件 $E_1$ 而在等待 $E_2$ 时受阻，同时线程 B 先消费了 $E_2$ 而等待 $E_1$，诱发原生 Windows 绝不会出现的活锁/死锁，或漏报句柄持有者骤死时的 `WAIT_ABANDONED` 状态。
- **观测症状**：
  1. 走 `wineserver` 路径时，`wineserver` 单核 CPU 饱和，工作线程排队时延 $W_{\text{queue}}(\lambda)$ 随并发线程数 $N$ 超线性攀升，应用帧率剧烈抖动；
  2. 走粗糙用户态旁路时，高并发边缘路径出现非确定性死锁或错误返回码，违反语义保真维度 $\mathcal{Q}_1$。
- **修复定理（控制面—数据面正交解耦与极窄内核同步原语定理）** `[AXIOMATIC_PROOF]` `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：当跨进程同步原语要求多对象联合原子等待与崩溃遗弃感知时，纯用户态中心代理（`Y2`）无法同时满足零排队吞吐与 100% 原子保真。正交解法并非将整个系统退回范式 I，而是像 Wine + Linux 6.14 `/dev/ntsync` 那样，**保持对象生命周期与安全策略控制面位于用户态代理（`Y2`），仅将最小不可再分的原子同步原语以标准字符设备（`Y3` 官方内核接口）下沉内核执行**。

### 反例 6.2：地址空间确定性假设破产——Cygwin `fork()` 在 Windows ASLR 与第三方注入 DLL 下的 `cygheap base mismatch` 灾难

- **前置条件**：一个基于 Cygwin 运行的复杂构建脚本（如 `autoconf` / `make`）在开启强制地址空间布局随机化（ASLR）及加载了宿主机安全软件/钩子 DLL 的 Windows 宿主机上连续执行高频 `fork()`。
- **破坏点**：Cygwin `winsup/cygwin/fork.cc` 的伪 `fork` 机制隐含一条极强的前置假设——**子进程必须能够将 `cygwin1.dll`、`cygheap` 以及父进程已加载的所有动态链接库精确映射到与父进程完全一致的虚拟地址区间**，否则父进程栈与堆中保存的绝对指针在复制到子进程后将全部失效。然而，Windows 内核的 ASLR 策略或宿主机第三方杀毒/安全软件在 `CreateProcess()` 初期随机注入的辅助 DLL，可能恰好抢占了父进程原本用于 `cygheap` 或某个依赖 DLL 的虚拟内存空洞 `[UPSTREAM_PUBLIC_REPO_VERIFIED]`。
- **观测症状**：子进程初始化阶段触发经典致命错误 **`cygheap base mismatch detected`** 或 **`unable to remap ... to same address as parent`**，导致 `fork()` 返回失败并中断整个 Unix 构建流水线，用户往往被迫手工执行全局 `rebaseall` 重排全部 DLL 预留基址。
- **修复定理（原语缺席与策略显式降级定理）** `[AXIOMATIC_PROOF]`：当宿主操作系统缺失源系统的核心内存/进程原语（如写时复制地址空间克隆）时，任何在用户态强行模拟底层内存布局一致性的方案都会暴露在宿主安全加固特性（ASLR/CFG/沙箱注入）的持续对抗之下。工程治本路径有二：**其一**，在允许修改应用构建链的场景下，将 `fork()+exec()` 组合替换为语义更弱、无需复制父地址空间的 `posix_spawn()`（对应切面升级与契约收窄）；**其二**，在必须零修改运行海量原生 POSIX 进程树的场景下，放弃范式 II 模拟，迁徙至具备真实 Linux 内核写时复制机制的范式 V（如 WSL2）。

### 反例 6.3：用户态内核胶带层的协作微线程阻塞中毒——Darling `libdarlingserver_duct_tape` 的宿主系统调用误阻塞陷阱

- **前置条件**：在 `darlingserver` 中，`libdarlingserver_duct_tape.a` 将原本运行于 XNU 内核态的 C 代码置于用户态协作式微线程调度器之上运行 `[UPSTREAM_PUBLIC_REPO_VERIFIED]`。
- **破坏点**：如果胶带层中的某个 C-to-C++ 钩子或新增宿主适配例程误调用了阻塞型 Linux 系统调用（如未经非阻塞改造的同步网络/磁盘读或普通 `pthread_mutex_lock`）而非微线程感知的挂起原语，则会直接将承载大量微线程的底层 Linux OS 调度线程整个挂起。
- **观测症状**：不仅当前 Mach IPC 请求停滞，共享同一 OS 线程队列的其余无关 macOS 任务与端口通知全部发生级联停顿，严重时触发跨任务相互等待死锁。
- **修复定理（双层调度域隔离不变量）** `[AXIOMATIC_PROOF]`：凡采用用户态微线程承载移植内核逻辑（`PORT` + `Y2`）的中心服务器，必须对一切跨出胶带层的宿主 I/O 与锁原语实施静态符号拦截门禁，强制全部同步阻塞原语经由非阻塞事件循环（`epoll`/`io_uring`）或独立隔离工作线程池卸载，严禁宿主阻塞原语污染微线程执行栈。

---

## 6.8 工程校验规则与本章小结

从范式 I 与范式 II 四大标杆项目的源码解剖中，可提炼四条直接指导现代桥接系统设计与审查的机械校验规则：

1. **热路径远程通信计数门禁（$\mathbb{I}_{\text{remote}}$ 审计）**：凡引入中心用户态代理（`Y2` / `P-01`）的桥接设计，必须在 SDS 中单独列出预期调用频率高于 $10^3\text{ Hz}$ 的热路径接口（如锁同步、图形帧提交、输入事件分发），逐项证明其不经过单线程中心代理排队，或给出明确的卸载/批处理上限。
2. **源码移植胶带边界清单律（`PORT` 隔离审计）**：采用类 Darling `duct_tape` 策略在用户态复用源系统开源核心代码时，必须维护显式的宿主胶带钩子白名单，并机械禁止原生阻塞锁与宿主阻塞 I/O 进入微线程调度域。
3. **底层原语缺席诚实度检查律**：面对类似 Windows 缺乏原生 `fork()` 的根本性 `1D` 原语缺席，设计文档必须显式量化模拟路径对宿主安全特性（ASLR、沙箱、权限模型）的脆弱性假设，并在必要时触发 `PLATFORM_DIFF_ACCEPTED` 或 `CAPABILITY_ABSENT` 残差披露（`TEMPLATE_G`），严禁隐瞒脆弱前置条件。
4. **树内共进 vs. 树外寄生红线律**：仅当桥接层属于宿主内核同仓原子演进的一等组件（如 FreeBSD Linuxulator）且存在稳定隔离 ABI 时，方可讨论内核态人格扩展（`Y4`）；任何树外内核模块形态的跨系统人格在现代高频迭代内核生态中均应视为架构反模式并予以拒收。

本章通过对 FreeBSD Linuxulator、Wine/Proton、Darling 与 Cygwin 的源码级剖析，完整揭示了范式 I 与范式 II 在截断切面、同步热路径瓶颈、内核 ABI 衰变与语义失配税上的真实工程机理。下一章（第 7 章）将进入范式 III 与范式 IV，解剖 gVisor 如何在用户态重塑安全隔离内核，以及 Anbox 到 Waydroid 如何在容器图形合成桥上跨越零拷贝 DMA-BUF 分水岭。
