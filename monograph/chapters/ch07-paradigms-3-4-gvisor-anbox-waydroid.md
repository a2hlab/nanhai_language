# 第 7 章　范式 III & IV 源码解剖：gVisor、Anbox 与 Waydroid

> **对应 3D 绿色粉笔黑板彩版**：`Plate 07`（《范式 III 影子内核 gVisor（Sentry+Gofer）纵深防御拓扑与范式 IV 容器合成桥（Anbox emugl vs. Waydroid DMA-BUF）演进剖面》）
> **卷属与正交边界**：第二卷第 7 章。本章深入解剖范式 III（用户态影子内核）的代表系统 **gVisor**，以及范式 IV（共享内核容器 + 图形合成器桥）的代际对照双璧 **Anbox** 与 **Waydroid**。通过核验三者上游公开代码仓的核心模块目录与数据流路径，本章揭示安全攻击面压缩（`3D` 主权维度）与图形缓冲区零拷贝传递（`4D` 资源与图形管线维度）两大分水岭的源码级机理。
> **证据分级声明**：本章所有源码目录、文件名、协议扩展名与模块交互机制均经上游公开开源仓库核验，显式标注 `[UPSTREAM_PUBLIC_REPO_VERIFIED]`；形式化抽象与定理标注 `[AXIOMATIC_PROOF]`；任何运行期时延或吞吐倍数对比均标为待实机标定项（Measurement Slot），绝不编造未经复测的基准数字。

---

## 7.1 核心命题：截断攻击面 vs. 跨越容器零拷贝分水岭

范式 III 与范式 IV 均部署于**宿主操作系统已为同源或兼容 Linux 内核**的场景下，但在架构目标函数上走向了截然相反的两极 `[AXIOMATIC_PROOF]`：

- **范式 III（gVisor）求解“最小宿主内核暴露面”极值问题**：即使源系统与宿主系统同为 Linux ABI（$\mathcal{X} = \text{Linux},\; \mathcal{Y} = \text{Linux}$），共享宿主内核的传统容器仍将数百个复杂系统调用与驱动 ioctl 直接暴露给不可信工作负载。gVisor 通过在用户态重实现内存安全的应用内核（Sentry），人为在同构 ABI 之间插入一道**主权隔离断层**，将不可信代码可触达的宿主内核系统调用集合 $\Sigma_{\mathcal{Y}}^{\text{exposed}}$ 压缩至极窄白名单，令：
  $$|\Sigma_{\mathcal{Y}}^{\text{exposed}}(\text{gVisor})| \;\ll\; |\Sigma_{\mathcal{Y}}^{\text{full}}(\text{Native Container})|$$
- **范式 IV（Anbox $\to$ Waydroid）求解“共享内核下的富图形生态融合”极值问题**：当源系统为完整 Android 用户态框架、宿主为 Linux 桌面/移动发行版时，二者共享底层 Linux 内核（含 `binderfs` 与共享内存），但 Android 上层的 `SurfaceFlinger`、HAL、`system_server` 与宿主的 Wayland/X11 桌面完全割裂。Anbox 与 Waydroid 的代际更替揭示了一个普适的图形桥接不等式 `[AXIOMATIC_PROOF]`：令每帧渲染包含 $K$ 条图形 API 绘制指令、帧缓冲大小为 $B_{\text{frame}}$，则跨容器边界的图形数据面传输开销满足：
  $$C_{\text{gfx}}^{\text{cmd-stream}}(K) \;=\; \Theta\big(K \cdot c_{\text{marshal}} + c_{\text{decode}}\big) \quad \text{vs.} \quad C_{\text{gfx}}^{\text{dmabuf}}(B_{\text{frame}}) \;=\; \Theta(1)_{\text{fd-pass}} + C_{\text{fence}}$$
  指令流重编码（Anbox `android-emugl`）的 CPU 开销随绘制复杂度 $K$ 线性膨胀，而 DMA-BUF 零拷贝句柄传递（Waydroid `wayland-hwc.cpp` + `zwp_linux_dmabuf_v1`）将跨界数据面成本压低至与帧分辨率和绘制调用数无关的常数级文件描述符传递与同步栅栏协商。

```mermaid
flowchart TB
    subgraph GVisor["范式 III: gVisor 双进程纵深隔离 (Y2/Z2)"]
        AppG["不可信容器应用"] -->|"CPU Trap (Systrap / KVM / ptrace)"| SysTbl["pkg/sentry/syscalls/linux/linux64.go"]
        SysTbl --> SKern["pkg/sentry/{kernel,mm,vfs,socket}"]
        SKern -->|"纯用户态解决绝大多数 syscall\n(Netstack / 内存 / 调度)"| AppG
        SKern -->|"9P 隔离协议通道\n(严禁 Sentry 直触宿主文件)"| Gofer["pkg/gofer/ 文件代理进程"]
        Gofer -->|"严格 seccomp 白名单"| HostK1["宿主机 Linux 内核"]
    end

    subgraph WaydroidG["范式 IV: Waydroid 零拷贝合成与 Binder 桥"]
        AApp["容器内 Android 应用"] --> SF["容器内 SurfaceFlinger"]
        SF --> HWC["hwcomposer/wayland-hwc.cpp\n+ gralloc/"]
        HWC -->|"zwp_linux_dmabuf_v1\nDMA-BUF fd 零拷贝直传"| HostComp["宿主 Wayland 合成器"]
        ASys["容器内 Android 系统服务"] <-->|"libgbinder / binderfs"| WTools["tools/services/\n(hardware/clipboard/user/notification)_manager.py"]
        WTools <-->|"D-Bus / pyclip"| HostDesk["宿主桌面服务"]
    end
```

---

## 7.2 gVisor：内存安全用户态影子内核的纵深防御架构（范式 III）

**证据分级**：`[UPSTREAM_PUBLIC_REPO_VERIFIED]`（Google gVisor 上游公开仓库 `runsc/`、`pkg/sentry/`、`pkg/gofer/`）。

gVisor 由 Google 开源并广泛应用于多租户云原生与无服务器沙箱场景。与传统操作系统桥接为了“跨异构生态跑旧软件”不同，gVisor 的桥接对象是**高风险不可信 Linux 容器 $\leadsto$ 宿主机受信任 Linux 内核**：它在逻辑上完全符合第一卷的桥接定义 $\mathcal{B}: \mathcal{X} \leadsto \mathcal{Y}$，其核心失配维度并非 `1D` API 缺失，而是 **`3D` 信任与主权边界失配**（宿主不信任源容器直接触碰宿主内核庞大的 C 语言攻击面）。

### 7.2.1 源码树三大核心模块解剖

1. **`runsc/`（OCI 运行时编排与沙箱装配器）** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：
   - `runsc` 严格实现 Open Container Initiative（OCI）运行时规范，可无缝替换 Docker 或 `containerd` 底层的 `runc`。
   - 当启动容器时，`runsc/` 解析 OCI `config.json` 与容器根文件系统配置，负责编排并拉起**相互隔离的双核心守护进程**：承载用户态内核的 **Sentry**，以及专司宿主文件系统访问代理的 **Gofer**。
   - 在交出控制权之前，`runsc/` 为 Sentry 施加极度严苛的 Linux `seccomp-bpf` 系统调用白名单、独立命名空间与 `cgroups` 配额限制，使 Sentry 进程即便被彻底攻破，也无法直接对宿主机文件系统发起任意 `openat` 或加载驱动 `[UPSTREAM_PUBLIC_REPO_VERIFIED]`。
2. **`pkg/sentry/`（Go 语言用户态应用内核）** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：
   - **平台拦截层（Platform：Systrap / KVM / ptrace）**：容器内未修改的 Linux 二进制程序发起系统调用时，不会落入宿主机内核，而是由平台拦截机制（现代生产环境优先使用低开销的 `systrap` 或硬件辅助 `KVM` 平台）捕获并移交至 Sentry。
   - **`pkg/sentry/syscalls/linux/linux64.go`（系统调用路由总表）**：定义 64 位架构（AMD64 / ARM64）的完整 Linux 系统调用分发表，将原始系统调用号与寄存器参数解码并路由至模块化处理文件（如 `sys_read.go`、`sys_write.go` 等），最终按 Linux ABI 规范回填返回值与 `errno` `[UPSTREAM_PUBLIC_REPO_VERIFIED]`。
   - **`pkg/sentry/kernel/`（任务、线程、信号与调度内核）**：在用户态以 Go 协程与内部状态结构完整维护容器内的 PID 命名空间、进程组、线程生命周期、信号队列、定时器与 `futex` 同步语义。诸如 `getpid()`、进程内同步、信号屏蔽等大量系统调用在 Sentry 内部即可闭环完成，**零次触碰宿主机内核** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`。
   - **`pkg/sentry/mm/`（用户态虚拟内存管理器）**：独立跟踪容器进程的虚拟内存区域（VMA）、内存映射权限与写时复制/按需缺页逻辑，严格防止恶意容器借由异常内存映射探测或攻击宿主内核页表管理路径。
   - **`pkg/sentry/vfs/`（独立虚拟文件系统层）**：在 Sentry 内部实现完整的 Linux VFS 语义——涵盖挂载点、目录项（dentry）缓存、inode 元数据、文件描述符表与文件锁。容器内临时文件系统（`tmpfs`）、`/proc`、`/sys` 均由 Sentry 在用户态凭空合成；唯有真正落盘至宿主机挂载卷的 I/O 请求，才经由 VFS 抽象转发给外部 Gofer 进程 `[UPSTREAM_PUBLIC_REPO_VERIFIED]`。
   - **`pkg/sentry/socket/`（Netstack 内存安全网络栈）**：内置完全用 Go 编写的用户态 TCP/IP 协议栈（**Netstack**）以及 Unix 域套接字（`pkg/sentry/socket/unix`）与 netlink 模拟 `[UPSTREAM_PUBLIC_REPO_VERIFIED]`。所有来自不可信应用的畸形数据包构造、复杂 `setsockopt` 与原始套接字操作全部终结在内存安全的 Go 协议栈中，宿主机内核 TCP/IP 栈仅面对经受控封装的原始帧或极窄套接字通道，从而免疫大量历史上高危的内核网络栈零日漏洞。
3. **`pkg/gofer/`（权限剥离的独立文件系统代理）** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：
   - 为贯彻纵深防御（Defense-in-Depth），Sentry 自身被剥夺了直接访问宿主机文件系统的权限；所有宿主机挂载目录的文件打开、读写与元数据查询，必须通过隔离套接字/共享内存通道，采用 **9P 协议**（及演进中的 LISAFS 优化协议）委托给独立进程 **Gofer** 代为执行 `[UPSTREAM_PUBLIC_REPO_VERIFIED]`。
   - Gofer 进程严格校验路径边界，防止符号链接穿越（Symlink Escape）跳出容器授权挂载根，并将验证通过后的宿主文件描述符或数据安全回传 Sentry。

### 7.2.2 108 格坐标与安全主权投影

- **派生坐标**：整体落于 $(X_2, Y_2, Z_2, T_2)$（`TEMPLATE_D` 安全强化形态）——宿主内核零修改（无 `Y4` 侵入），由双进程用户态沙箱（`Y2`）承担完整有界内核影子态（`X2`），通过严格 `seccomp` 与 Gofer 边界守卫宿主主权（`Z2`），并支持容器级强杀与资源彻底回收（`T2`）。
- **九式算子映射**：gVisor 是 **`PORT`（行为重建）+ `ARB`（安全边界仲裁）+ `PROXY`（Gofer 代理）** 的组合典范。对未实现或高危内核特性（如任意内核模块加载、部分危险 `ioctl`），直接通过 `NULL` / `ENOSYS` 实现 Fail-Closed 拒收。

---

## 7.3 Anbox vs. Waydroid：范式 IV 容器合成桥的源码代际解剖

在将完整 Android 生态桥接至 Linux 宿主系统的工程探索中，**Anbox** 与 **Waydroid** 同属**范式 IV（共享内核 LXC 容器 + 图形合成器与系统服务桥）**，二者共享底层 Linux 内核、在容器内运行完整 AOSP 用户态（`init`、`servicemanager`、`system_server`、`SurfaceFlinger`），但在**图形数据面**与**IPC/系统服务控制面**上的源码设计构成了极具教学价值的代际分水岭。

### 7.3.1 Anbox 源码解剖：指令流重编码的历史局限

**证据分级**：`[UPSTREAM_PUBLIC_REPO_VERIFIED]`（Anbox 上游公开仓库 `src/anbox/bridge/`、`src/anbox/graphics/layer_composer.cpp`、`external/android-emugl/`）。

1. **`external/android-emugl/`（继承自模拟器的 OpenGL ES 指令代理栈）** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：
   - Anbox 早期面临的核心难题是：容器内 Android 应用期望通过 Android 的 EGL/OpenGL ES 驱动栈渲染，而宿主 Linux 桌面运行的是标准的 Mesa/专有 X11/Wayland 驱动。
   - Anbox 复用了 Google Android 模拟器中的 **`android-emugl`** 子系统（包含 Guest 侧编码器与 Host 侧 `RenderControl` / EGL 解码器）：容器内 Android 应用发出的 OpenGL ES API 调用被截获并序列化为自定义二进制指令流，通过跨容器 UNIX 域套接字发送给宿主机上的 Anbox 会话管理进程，再由宿主机侧解码并重放至宿主机 OpenGL/SDL 渲染上下文 `[UPSTREAM_PUBLIC_REPO_VERIFIED]`。
2. **`src/anbox/graphics/layer_composer.cpp`（宿主侧图层再合成器）** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：
   - 容器内的 `SurfaceFlinger` 将应用窗口图层信息与渲染标识传递至宿主机侧的 `layer_composer.cpp`，由后者驱动宿主窗口系统（早期基于 SDL2）将容器内各应用窗口拆解或合成到宿主桌面窗口之中。
3. **`src/anbox/bridge/`（控制面与平台服务套接字桥）** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：
   - 负责维护容器内外平台集成所需的控制信道（如应用列表查询、窗口状态通知、传感器/剪贴板基础代理），需自建私有协议编解码器，难以直接复用 Android 原生 Binder 生态接口。
4. **结构性瓶颈诊断**：`android-emugl` 的指令流重编码机制带来了三重难以根治的代价——(1) CPU 侧指令序列化与跨套接字拷贝开销随场景绘制调用数 $K$ 线性增长；(2) 新版 OpenGL ES 扩展与现代 Vulkan API 难以在模拟器重编码层同步跟进；(3) 容器侧与应用侧之间隔着多层转换，导致输入同步、窗口缩放与硬件视频解码零拷贝极为困难。

### 7.3.2 Waydroid 源码解剖：DMA-BUF 零拷贝与 `libgbinder` 原生直连

**证据分级**：`[UPSTREAM_PUBLIC_REPO_VERIFIED]`（Waydroid 上游公开仓库 `tools/services/`、`tools/interfaces/`、`hwcomposer/wayland-hwc.cpp`、`gralloc/` 及依赖库 `libgbinder`）。

Waydroid 吸取了 Anbox 的全部经验教训，在保留“LXC 容器 + 宿主共享 Linux 内核（原生 `binderfs`）”底座的同时，对图形数据面与服务控制面实施了彻底重构：

1. **`hwcomposer/wayland-hwc.cpp` + `gralloc/` + `zwp_linux_dmabuf_v1`（零拷贝图形合成桥）** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：
   - **消除指令重编码**：容器内不再运行模拟器式 OpenGL ES 指令拦截代理，而是直接使用适配 Linux DRM/Mesa（如 `minigbm` / `gralloc`）的真实硬件渲染驱动，由容器内 Android 应用直接向底层共享 GPU 硬件提交渲染命令并输出到显存缓冲区。
   - **HWC 即原生 Wayland 客户端**：`hwcomposer/wayland-hwc.cpp` 实现了 Android 的 `android.hardware.graphics.composer`（Hardware Composer HAL）标准接口 `[UPSTREAM_PUBLIC_REPO_VERIFIED]`。当容器内 `SurfaceFlinger` 完成图层编排并向 HWC 提交帧时，`wayland-hwc.cpp` 直接将每个 Android 应用窗口（多窗口模式）或整屏图层映射为宿主机 Wayland 合成器上的原生 `wl_surface` / `xdg_toplevel` 窗口。
   - **零拷贝 DMA-BUF 直通**：借助 Wayland 标准协议扩展 **`zwp_linux_dmabuf_v1`**，`wayland-hwc.cpp` 将容器内 `gralloc/` 分配的 GPU 显存缓冲区句柄以 **Linux DMA-BUF 文件描述符（fd）** 的形式跨容器 UNIX 套接字直接移交给宿主 Wayland 合成器（如 GNOME Mutter、KDE KWin、Sway）`[UPSTREAM_PUBLIC_REPO_VERIFIED]`。宿主机合成器直接将同一块物理显存纹理采样上屏，彻底消除了整帧像素拷贝与 OpenGL 指令重编码开销。
2. **`tools/interfaces/` 与 `tools/services/` + `libgbinder`（轻量级原生 Binder 控制面桥）** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：
   - **抽象契约分离（`tools/interfaces/`）**：以清晰的接口契约（如 `IClipboard`、`IHardware`、`IUserMonitor`、`INotifications` 等基类）定义宿主会话工具与容器 Android 服务之间的双向协议，避免了协议散落与耦合。
   - **`libgbinder` 零 AOSP 依赖直连**：借助最初由 Jolla/Mer 社区开发的纯 C/GLib 用户态库 **`libgbinder`**，Waydroid 的宿主机 Python 服务可直接打开宿主机与容器共享的 `binderfs` 设备节点，无需引入庞大的 AOSP `libbinder` 构建树即可直接充当 Android Binder 服务端或客户端，与容器内的 Android `system_server` 及定制系统组件双向通信 `[UPSTREAM_PUBLIC_REPO_VERIFIED]`。
   - **四大核心会话桥接服务（`tools/services/`）** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：
     - `hardware_manager.py`：桥接宿主机硬件能力与电源/系统状态控制接口；
     - `clipboard_manager.py`：实现 `IClipboard` 契约，依托 `pyclip` 或 Wayland 剪贴板工具在宿主桌面与容器 Android 之间双向同步文本数据；
     - `user_manager.py`：监听容器内 Android 应用安装、卸载与包状态变更，自动在宿主 Linux 桌面生成或清理 `.desktop` 启动图标入口；
     - `notification_manager.py`：截获容器内 Android 系统通知并通过宿主机 D-Bus 桌面通知守护进程原生弹出显示。

### 7.3.3 范式 IV 的终极结构性天花板

尽管 Waydroid 在 Linux 桌面端实现了令人惊艳的零拷贝图形加速与桌面集成，但其源码架构仍然暴露出范式 IV 无法自行逾越的两重物理与安全边界 `[AXIOMATIC_PROOF]` `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：

1. **双合成器与双完整框架常驻（`4D` 组合开销）**：容器内依然运行完整的 Android `SurfaceFlinger`、`Zygote` 与 `system_server`。即便利用 `zwp_linux_dmabuf_v1` 实现了显存零拷贝，帧生命周期仍须经历 `App -> SurfaceFlinger -> wayland-hwc -> 宿主 Wayland 合成器 -> DRM/KMS` 的两级合成调度链，同时内存中常驻两套完整的窗口管理、包管理与进程调度服务栈。
2. **共享内核隔离脆弱性（`3D` 主权边界）**：容器内任意第三方 Android 原生二进制共享库（`.so`）共享宿主机 Linux 内核（含 `binderfs` 与 GPU DRM 驱动渲染节点 `/dev/dri/renderD128`），无法提供硬件虚拟化级别的强隔离——这正是第 8 章 ChromeOS 从 ARC++ 迁徙至 ARCVM 的直接导火索。

---

## 7.4 三大项目源码结构综合对照表

| 比较维度 | gVisor（范式 III） | Anbox（范式 IV 早期） | Waydroid（范式 IV 现代） |
|---|---|---|---|
| **核心设计目标** | 最小化宿主内核攻击面（多租户安全隔离） | 在 Linux 容器内跑通 Android 图形生态 | 零拷贝原生 Wayland 加速与轻量桌面服务融合 |
| **主截断切面 $\Pi_{\mathcal{B}}$** | $L_2$（CPU Syscall 陷阱拦截 + 用户态重建） | $L_2$（共享内核）+ $L_4$（GL 指令流重编码） | $L_2$（共享内核 `binderfs`）+ $L_4$（HWC/Wayland DMA-BUF） |
| **关键上游源码锚点** `[UPSTREAM_PUBLIC_REPO_VERIFIED]` | `runsc/`, `pkg/sentry/{kernel,mm,vfs,socket,syscalls/linux/linux64.go}`, `pkg/gofer/` | `src/anbox/bridge/`, `src/anbox/graphics/layer_composer.cpp`, `external/android-emugl/` | `tools/interfaces/`, `tools/services/{hardware,clipboard,user,notification}_manager.py`, `libgbinder`, `hwcomposer/wayland-hwc.cpp`, `gralloc/` |
| **数据面跨界协议** | `Sentry <-> Gofer` 9P/LISAFS 通道 | OpenGL ES 指令流经 UNIX 套接字序列化 | `zwp_linux_dmabuf_v1` 零拷贝 DMA-BUF fd 传递 |
| **控制面跨界协议** | OCI 生命周期 + Go 内部状态表 | 私有套接字桥接（`src/anbox/bridge/`） | 原生 `libgbinder` 直连 Android Binder + 宿主 D-Bus |
| **108 格主导坐标** | $(X_2, Y_2, Z_2, T_2)$ | $(X_2, Y_2/Y_4, Z_2, T_1)$ | $(X_2, Y_2/Y_3, Z_2, T_1/T_2)$ |
| **核心结构短板** | 高频宿主 I/O 与小文件元数据跨 Gofer 延迟 | GL 指令序列化 CPU 税与现代图形 API 断代 | 仍常驻完整 Android 框架栈、共享内核/GPU 驱动攻击面 |

---

## 7.5 构造性反例与失效边界分析

### 反例 7.1：强隔离的 I/O 协议墙——gVisor 在高频宿主文件元数据操作下的 `Sentry <-> Gofer` 延迟放大失效

- **前置条件**：将一个执行大规模源码编译、密集 `git status` 或高频小文件随机读写的构建容器部署在 gVisor（`runsc`）之上，且源码树挂载自宿主机卷（Host Bind Mount），而非容器内部内存盘 `tmpfs`。
- **破坏点**：容器内应用的每一次 `openat`、`stat`、`lstat` 与目录遍历，均无法直接命中宿主机 Linux 内核的页缓存与 `dentry` 缓存；它们必须经历四段式完整往返路径：**应用触发系统调用陷入 $\to$ Platform 路由至 `pkg/sentry/syscalls/linux/linux64.go` $\to$ `pkg/sentry/vfs/` 封装为 9P/LISAFS 请求经跨进程通道发往 `pkg/gofer/` $\to$ Gofer 校验路径并向宿主机内核发起系统调用后逐层回传** `[UPSTREAM_PUBLIC_REPO_VERIFIED]`。
- **观测症状**：尽管容器内纯计算密集型负载（CPU-bound）在 gVisor 下的性能衰减极小，但高频宿主机挂载卷元数据操作（Metadata-intensive I/O）的端到端延迟出现量级抬升，系统吞吐受限于 Sentry 与 Gofer 之间的进程切换与序列化带宽（具体倍数随内核版本、`systrap`/LISAFS 配置与磁盘类型而异，标定为 Measurement Slot）。
- **修复定理（边界局部性与敏感数据分流定理）** `[AXIOMATIC_PROOF]`：用户态影子内核（范式 III）的纵深防御红利必然以跨代理边界的同步往返税为代价。工程缓解遵循两条正交准则：(1) 将无需持久化至宿主的临时/中间构建产物置于 Sentry 内部 `tmpfs`（消除跨 Gofer 往返，使 I/O 在 `pkg/sentry/vfs/` 内部闭环）；(2) 对必须跨越 Gofer 的高频元数据路径启用批处理协议（如 LISAFS 替代传统逐跳 9P 路径漫步）与受控缓存策略，但在安全敏感路径严格遵循公理 3，禁止以陈旧缓存破坏路径防穿越不变量。

### 反例 7.2：零拷贝图形桥的驱动岛孤立与双合成器时序断层——Waydroid 在非标准 GPU 驱动与安全页抢占下的双重失效

- **前置条件**：将 Waydroid 部署于两类真实边缘环境之一：**场景 A**——搭载闭源专有 GPU 驱动（缺乏标准开源 Mesa GBM 与统一 `zwp_linux_dmabuf_v1` 格式修饰符协商支持）的硬件平台，或传统 X11 桌面环境；**场景 B**——需要严格安全页抢占（例如宿主系统弹出高敏感指纹/支付密码输入层，要求 $\le 1$ 帧周期内确保第三方覆盖层彻底让位）的多窗口交互环境。
- **破坏点**：
  - 在 **场景 A** 中，`hwcomposer/wayland-hwc.cpp` 与 `gralloc/` 无法与宿主合成器就同一物理显存缓冲的线性/平铺布局（DRM Format Modifiers）达成零拷贝 DMA-BUF 协议握手 `[UPSTREAM_PUBLIC_REPO_VERIFIED]`，迫使管线退化为 `swiftshader` 软件光栅化或基于共享内存（`wl_shm`）的逐帧 CPU 像素拷贝，图形性能瞬间雪崩。
  - 在 **场景 B** 中，由于容器内运行独立的 `SurfaceFlinger` 与 Android `WindowManagerService`，宿主桌面合成器并不知道容器内哪个子图层属于弹窗、悬浮窗或敏感输入区；当宿主切入锁屏或系统级安全认证页时，两套互不隶属的窗口栈缺乏原子级同步协议，容易产生容器应用继续离屏提交帧、抢夺输入焦点或剪贴板后台守护（`clipboard_manager.py`）在安全态期间越界读取宿主剪贴板的 `T2`/`Z3` 越权风险。
- **观测症状**：场景 A 表现为帧率暴跌、CPU 满载与视频播放掉帧；场景 B 表现为窗口焦点撕裂、安全页遮挡态下后台输入泄漏风险或剪贴板数据跨边界越权同步。
- **修复定理（硬件敏感切面剥离与单权威合成主权定理）** `[AXIOMATIC_PROOF]`：
  1. 凡依赖零拷贝 DMA-BUF 显存共享的图形桥接切片，必须按第一卷公设 B3 显式标记 `hardware_sensitive: true`，实行“逐芯片驱动栈独立实证”，严禁将开源 Mesa 平台上的零拷贝结论未经核验推广至专有闭源 GPU 驱动岛；
  2. 在对安全页零延迟退让（`T2`）与单栈交互一致性有硬性要求的消费级终端上，必须在架构上收敛为**宿主单一合成主权**（对应范式 VI 的 `P-03`/`P-04.S1`/`P-12` 窄门禁与 `SECURITY_PAGE_SWITCH` 强制门禁），切断双合成器之间的异步权威分裂。

---

## 7.6 工程校验规则与本章小结

结合 gVisor、Anbox 与 Waydroid 的源码剖析，形成以下四条可机检的跨系统工程设计规则：

1. **权限剥离双进程审计律（Sentry/Gofer 范式）**：当桥接守护进程处理不可信源二进制的复杂解析逻辑（如畸形 APK、未知原生 `.so` 或复杂网络协议）时，严禁赋予解析进程直接访问宿主敏感目录与高权限系统服务的凭据，应参考 `Sentry + Gofer` 实施职责与权限解耦。
2. **图形通道零拷贝强制声明律**：任何新立项的图形桥接子系统，必须明确声明其跨界帧传递机制属于“零拷贝缓冲区句柄直通（DMA-BUF / 共享 `Surface`）”、“受控有界离屏环（`P-04.S1`）”或“指令流重编码”，其中最后一项除硬件完全无能力且显式标注残差外一律否决。
3. **跨容器 IPC 身份不可伪造律**：类似 Waydroid 经 `libgbinder` 在宿主与容器间建立双向服务桥接（通知、剪贴板、硬件控制）时，宿主机侧服务端必须强制核验调用来源的真实进程凭据与安全态状态（对应 Rule 5 `UNEXPECTED_UID` 与 `SG-1..SG-5` 安全护栏），防止容器内任意低权限第三方应用冒充系统服务向宿主注入伪造通知或窃取宿主剪贴板。
4. **硬件敏感度边界诚实标注律**：基于 `zwp_linux_dmabuf_v1`、`gralloc` 或特定 DRM 驱动特性的桥接实现，必须与纯逻辑控制面（如 `tools/services/`）物理分离，前者强制逐芯片实证，后者保留跨平台条件可移植性。

本章通过源码级解剖 gVisor 揭示了范式 III 如何以用户态应用内核与双进程代理重构安全主权边界，又通过对比 Anbox 与 Waydroid 清晰呈现了范式 IV 跨越零拷贝 DMA-BUF 分水岭的源码机理及其双合成器/共享内核天花板。下一章（第 8 章）将解剖范式 V（WSL2+WSLg 与 ChromeOS ARCVM）的硬件虚拟化与无缝协议翻译壳，并严格按 `[DOCUMENTATION_ONLY]` 口径完成闭源历史标杆与跨 ISA 正交系统的系统对照。
