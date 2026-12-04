# 附录 D　一手源码仓、证据分级与经典参考文献

> **图注锚点**：`Plate 05–07`（五十年历史范式与范式 I–V 一手源码剖面）；联映 `Plate 08`（`6D × 5S` 正交张量与跨项目对照）。
> **收录原则**：上游仓锚点必须能定位公开项目；具体源码事实须继续绑定分支、提交或原始文件。闭源系统仅引用官方文档或明确标注为社区文档，不伪称阅读过源码。全文不包含本机路径、内部主机名或设备标识。
> **快照说明**：下列提交号来自本次只读 `git ls-remote`、公开 API 或原始文件核验。移动分支的后续变化不自动更新本附录，也不反向改变历史证据的适用范围。

## D.1 证据等级与引用规则

| 标签 | 本附录中的精确含义 | 允许支持的陈述 | 不得支持的陈述 |
|---|---|---|---|
| `[LOCAL_TREE_VERIFIED]` | 已逐行读取本地规范、真实校验器或可读源码树 | 当前规范字段、代码规则、已核对的本地事实 | 未执行的真机行为、外部项目内部事实 |
| `[UPSTREAM_PUBLIC_REPO_VERIFIED]` | 已读取公开仓元数据、远端 HEAD、API 条目或原始源码文件 | 仓存在、快照提交、已核路径和已读源码内容 | 未读目录/符号、运行时性能、所有分支一致性 |
| `[DOCUMENTATION_ONLY]` | 仅使用官方文档、出版元数据或明确降级的社区资料 | 文档公开的架构、支持范围、出版信息 | 私有实现细节、未公开符号、源码级证明 |
| `[AXIOMATIC_PROOF]` | 仅用于由显式定义和前提推出的逻辑结论 | 有界形式命题与反例推导 | 历史事实、实测数字或上游代码存在性 |

```mermaid
flowchart LR
  CL["Claim about a system"] --> S{"Source class"}
  S -->|"local readable tree"| L["LOCAL_TREE_VERIFIED"]
  S -->|"public source repository"| U["UPSTREAM_PUBLIC_REPO_VERIFIED"]
  S -->|"official docs or publications"| D["DOCUMENTATION_ONLY"]
  S -->|"deduction from explicit premises"| A["AXIOMATIC_PROOF"]
  L --> B["Bind path, revision and exact claim"]
  U --> B
  D --> B
  A --> B
  B --> C["Reject evidence-grade inflation"]
```

**引用最小单元**：不是“某项目已知”，而是“哪个仓、哪个提交、哪个路径、哪段内容支持哪一句话”。项目主页、目录列表、原始源码和官方文档分别提供不同强度的证据。[AXIOMATIC_PROOF]

## D.2 十二类历史系统的上游与文档锚点

大纲把若干闭源对照与开源项目并列为“十二大项目”。本附录保留十二个比较对象，但不把闭源对象改称“已验证开源仓”。其中九组具有公开源码锚点，WSA、Alien Dalvik/BlackBerry Android Runtime、Rosetta 仅具文档证据。[LOCAL_TREE_VERIFIED]

### D.2.1 FreeBSD Linuxulator

- **上游仓**：[freebsd/freebsd-src](https://github.com/freebsd/freebsd-src)，快照 `f5c22a92bfbcad347c66a79a456bc522eb4b1f78`。
- **源码锚点**：[`sys/amd64/linux/linux_sysvec.c`](https://github.com/freebsd/freebsd-src/blob/f5c22a92bfbcad347c66a79a456bc522eb4b1f78/sys/amd64/linux/linux_sysvec.c)；另可定位 `sys/compat/linux/` 与 `sys/amd64/linux/`。
- **证据与范围**：`[UPSTREAM_PUBLIC_REPO_VERIFIED]` 已读取原始 `linux_sysvec.c`，可确认 Linux ABI 的 `sysentvec`、信号与错误映射、ELF brand 等内核侧机制。树内演进成本、长期维护结论须另引版本史，不能由单文件推出。

### D.2.2 Wine / Proton

- **Wine 公开镜像**：[wine-mirror/wine](https://github.com/wine-mirror/wine)，快照 `4e9b98f157d13c5a8c86a0eeaf239e1f25553018`；项目 canonical 入口为 [Wine GitLab](https://gitlab.winehq.org/wine/wine)。
- **Wine 源码锚点**：[`server/protocol.def`](https://github.com/wine-mirror/wine/blob/4e9b98f157d13c5a8c86a0eeaf239e1f25553018/server/protocol.def)，已核到请求/响应头、句柄类型和协议定义。
- **Proton 上游仓**：[ValveSoftware/Proton](https://github.com/ValveSoftware/Proton)，快照 `e78e12322b45bb31e95420a98d41e9aa13c2c07f`；[`README.md`](https://github.com/ValveSoftware/Proton/blob/e78e12322b45bb31e95420a98d41e9aa13c2c07f/README.md) 明确 Proton 使用 Wine，并列出 `dxvk` 与 `vkd3d-proton` 子组件。
- **证据与范围**：`[UPSTREAM_PUBLIC_REPO_VERIFIED]` 支持中心服务协议和 Proton 组成关系。具体 `ntsync` 内核版本、性能提升幅度和迁移收益必须另绑定内核源码与独立测量，不能从协议文件或 README 推导。

### D.2.3 Darling 与 darlingserver

- **主仓**：[darlinghq/darling](https://github.com/darlinghq/darling)，快照 `1afb443bc60b6fdcc67ec8afbbdad891d7226462`。
- **子模块事实**：主仓 `src/external/darlingserver` 的公开 API 条目类型为 `submodule`，指向 `darlinghq/darlingserver`，子模块提交为 `659d501cc2563db337174caf99bde96db51e2d8f`。
- **实际服务仓**：[darlinghq/darlingserver](https://github.com/darlinghq/darlingserver)；其 [`README.md`](https://github.com/darlinghq/darlingserver/blob/659d501cc2563db337174caf99bde96db51e2d8f/README.md) 明确该服务提供原本由 XNU 内核提供的服务、复用部分 XNU 源码并采用用户态微线程。
- **证据与范围**：`[UPSTREAM_PUBLIC_REPO_VERIFIED]` 支持用户态 kernel server 和源码复用关系。引用 `src/external/darlingserver` 时必须保留子模块边界，不得把该路径当成主仓普通源码目录，也不得在未读取具体实现时虚构微线程或 RPC 符号。

### D.2.4 Cygwin

- **上游仓**：[cygwin/cygwin](https://github.com/cygwin/cygwin)，快照 `f6937f44e980f07407cfb5044c04370d85138514`。
- **源码锚点**：[`winsup/cygwin/fork.cc`](https://github.com/cygwin/cygwin/blob/f6937f44e980f07407cfb5044c04370d85138514/winsup/cygwin/fork.cc)，已核到父子进程同步、DLL 修复、进程空间复制、错误与清理路径；`cygheap.cc`、`sigproc.cc`、`path.cc` 和 `fhandler/` 可作为后续逐文件审查入口。
- **证据与范围**：`[UPSTREAM_PUBLIC_REPO_VERIFIED]` 支持 `fork()` 在 Win32 环境中的复杂用户态补偿。具体性能税、故障频率和不同 Windows 版本表现必须有独立测量，不能从代码复杂度直接给出百分比。

### D.2.5 gVisor

- **上游仓**：[google/gvisor](https://github.com/google/gvisor)，快照 `34f32c3f349e2a583579bc9d54965e274f98c900`。
- **源码锚点**：[`pkg/sentry/kernel/kernel.go`](https://github.com/google/gvisor/blob/34f32c3f349e2a583579bc9d54965e274f98c900/pkg/sentry/kernel/kernel.go)，文件明确说明其提供 Linux 内核仿真并列出锁序及多个内核子系统引用；`pkg/gofer/` 与 `runsc/` 是独立的文件代理和运行入口审查区域。
- **证据与范围**：`[UPSTREAM_PUBLIC_REPO_VERIFIED]` 支持 Sentry 用户态内核实现与同步约束。I/O 代理开销、隔离强度和不同工作负载性能需要另行基准测试；不能以 Go 语言属性替代完整 TCB 审计。

### D.2.6 Anbox

- **上游仓**：[anbox/anbox](https://github.com/anbox/anbox)，快照 `ddf4c57ebbe3a2e46099087570898ab5c1e1f279`。
- **源码锚点**：[`src/anbox/graphics/layer_composer.cpp`](https://github.com/anbox/anbox/blob/ddf4c57ebbe3a2e46099087570898ab5c1e1f279/src/anbox/graphics/layer_composer.cpp)，已核到图层经策略处理后交给 renderer 绘制；`external/android-emugl/` 是图形指令流机制的独立审查入口。
- **证据与范围**：`[UPSTREAM_PUBLIC_REPO_VERIFIED]` 支持 Anbox 图形合成和渲染分工。不能仅凭 `LayerComposer` 名称推断其所有渲染均发生二次完整像素合成；具体复制次数须沿 renderer 与缓冲实现继续追踪。

### D.2.7 Waydroid

- **上游仓**：[waydroid/waydroid](https://github.com/waydroid/waydroid)，默认分支 `main`，快照 `a1a1936a7ed74e1537deeb3420302997869d8a4d`。
- **仓内容锚点**：公开 API 说明其以容器方式运行完整 Android 系统；根目录已核到 `tools/`、`data/`、`dbus/`、`systemd/` 等目录，其中 `tools/` 可作为服务管理代码的审查入口。
- **证据与范围**：`[UPSTREAM_PUBLIC_REPO_VERIFIED]` 仅覆盖上述仓与已核目录。当前主仓根目录未显示 `hwcomposer/`，因此对 `hwcomposer/wayland-hwc.cpp` 的具体引用必须另给实际仓、提交与 blob；本附录不把该文件路径列为已验证证据，也不以其他项目的同名实现替代。

### D.2.8 WSL2 与 WSLg

- **内核仓**：[microsoft/WSL2-Linux-Kernel](https://github.com/microsoft/WSL2-Linux-Kernel)，快照 `4ee82e228f384c4335f6b2048af72d6956f74c21`；默认分支为 `linux-msft-wsl-6.18.y`，[`README.md`](https://github.com/microsoft/WSL2-Linux-Kernel/blob/linux-msft-wsl-6.18.y/README.md) 明确其包含 WSL2 内核源码与配置。
- **图形栈仓**：[microsoft/wslg](https://github.com/microsoft/wslg)，快照 `6942bb534b537302a7a22617261d9274db3cfa37`。其架构文档说明 WSLGd 启动 Weston、PulseAudio 和 RDP 连接，并区分 RAIL 与 VAIL。
- **证据与范围**：`[UPSTREAM_PUBLIC_REPO_VERIFIED]` 支持真实 Linux 内核来源和 WSLg 用户态图形组成。Hyper-V、`mstsc.exe` 与 Windows 内核侧机制仍属 `[DOCUMENTATION_ONLY]`；WSL1 的内部驱动实现也不得借 WSL2 公开仓反推。

### D.2.9 ChromeOS ARCVM 组成仓

- **VMM 仓**：[google/crosvm](https://github.com/google/crosvm)，快照 `fd7b51fb924df7968e834051382076746cc5e03b`。公开文档说明 crosvm 以 Rust 编写、用于 ChromeOS 的 Linux 与 Android guests，并采用设备进程隔离与 Minijail。
- **Sommelier 仓**：[chromiumos/platform2 `vm_tools/sommelier`](https://chromium.googlesource.com/chromiumos/platform2/+/HEAD/vm_tools/sommelier)，platform2 快照 `9f681c78378c7f6afd5d27d4744b7c45c5453340`。其 README 明确 Sommelier 是委托宿主合成的 Wayland compositor，并描述 VirtWL、DMA-BUF、损伤跟踪与背压边界。
- **Exo 仓**：[chromium/src `components/exo/wayland`](https://chromium.googlesource.com/chromium/src/+/HEAD/components/exo/wayland/)，已核到 Exo 的 Wayland 扩展、协议稳定要求和 `components/exo/wayland/protocol` 路径。
- **证据与范围**：`[UPSTREAM_PUBLIC_REPO_VERIFIED]` 支持各公开组件的机制。ARCVM 的整体安全结论仍需结合产品配置、内核、镜像和部署证据；不能把单个组件属性直接等同于整机安全证明。

### D.2.10 Windows Subsystem for Android（文档对照）

- **官方文档**：[Microsoft Learn：Windows Subsystem for Android](https://learn.microsoft.com/en-us/windows/android/wsa/)。
- **已核事实**：文档说明 Windows 11 设备运行 Amazon Appstore 提供的 Android 应用，并包含虚拟机生命周期、窗口、输入和安全说明；文档同时载明自 **2025-03-05** 起 WSA 与 Amazon Appstore 不再从 Microsoft Store 提供。
- **证据与范围**：`[DOCUMENTATION_ONLY]` 仅支持公开行为和生命周期事实。没有以公开源码核验 Hyper-V 内部实现、合成器内部路径或性能数字，故不把这些内容写成源码级结论。

### D.2.11 Alien Dalvik / BlackBerry Android Runtime（文档对照）

- **社区文档锚点**：[Jolla 官方社区：Android support 调试讨论](https://together.jolla.com/question/204859/how-to-help-debug-android-support/)。
- **已核事实与降级**：该页面以社区回答形式描述 Alien-Dalvik、LXC 容器和日志入口，可支持特定 Sailfish 语境下的有限容器事实；其作者身份与内容不能替代正式架构规范或源代码。
- **证据与范围**：`[DOCUMENTATION_ONLY]`。不据此声称已核验 Myriad 的内部实现、BlackBerry QNX 隔离细节、版本演进成本或商业停产原因。引用 BlackBerry Android Runtime 时必须另配官方产品文档，且仍不得提升为源码证据。

### D.2.12 Apple Rosetta（跨 ISA 正交对照）

- **官方文档**：[Apple Developer：About the Rosetta Translation Environment](https://developer.apple.com/documentation/apple-silicon/about-the-rosetta-translation-environment)。
- **已核事实**：Rosetta 用于在 Apple silicon 上运行含 `x86_64` 指令的应用；系统优先执行 `arm64`；文档明确列出不能翻译内核扩展和虚拟化 x86_64 平台的 VM 应用，并列出部分新向量指令限制。
- **证据与范围**：`[DOCUMENTATION_ONLY]`。该文档不支持“AOT 具体实现”“硬件 TSO 模式”“零 OS 语义失配”或具体性能比例。Rosetta 在此只作为 ISA 翻译与 OS 契约桥接的正交边界案例，不用于证明其他系统机制。

## D.3 历史项目证据使用的反例

### 反例 D-1：仓存在不能证明文件存在

**前置条件**：审稿人仅核对项目主页和 HEAD，就接受正文中的具体文件路径。  
**破坏点**：目标文件可能位于另一仓、子模块、历史提交或完全不同项目。Waydroid 主仓根目录核验即说明，不能先写 `hwcomposer/wayland-hwc.cpp` 再用项目主页兜底。  
**观测症状**：引用返回空响应、路径类型变为 submodule、默认分支改变，或同名文件实际属于其他仓。  
**修复规则**：具体源码论断必须绑定“仓—提交—路径—blob/原始内容”；只能取得仓级证据时，把陈述收窄到仓级事实。[LOCAL_TREE_VERIFIED]

### 反例 D-2：官方文档不能反推私有实现

**前置条件**：官方文档说明一个闭源功能的外部行为，审稿人进一步补写内部算法、硬件特性或性能数字。  
**破坏点**：文档未公开的内容被无证据升级为源码事实。Rosetta 的官方页面仅覆盖翻译用途和限制，不能支持硬件 TSO 或 AOT 内部路径断言。  
**观测症状**：章节出现 `[UPSTREAM_PUBLIC_REPO_VERIFIED]` 但没有公开仓，或 `[DOCUMENTATION_ONLY]` 后接精确私有符号。  
**修复规则**：删除未证细节，或将结论降为“官方文档所述行为”；需要源码级断言时，改用可公开核验的替代实现并明确其非同一产品。[LOCAL_TREE_VERIFIED]

### 反例 D-3：移动 HEAD 使历史引用失去可复现性

**前置条件**：只记录默认分支，不记录提交，随后上游目录或默认分支发生变化。  
**破坏点**：同一 URL 的内容已不同于审稿时内容。  
**观测症状**：旧行号漂移、文件消失、子模块指针改变。  
**修复规则**：书目保存提交号，源码引用优先使用提交永久链接；后续复审重新核对 HEAD，不把新内容静默当成旧证据。[LOCAL_TREE_VERIFIED]

## D.4 经典操作系统与体系结构参考文献

### D.4.1 基础著作与原始论文

以下条目用于操作系统基本原理、虚拟化、定量评估和形式语义。出版年以具体版本元数据为准；不同地区印次不混写年份。[DOCUMENTATION_ONLY]

| 编号 | 文献与稳定标识 | 在本书中的用途 |
|---|---|---|
| **OS-B01** | D. M. Ritchie, K. Thompson, “The UNIX Time-Sharing System,” *Communications of the ACM* 17(7), 365–375, 1974. [DOI](https://doi.org/10.1145/361011.361061) | OS 分层、进程与文件语义的历史基线 |
| **OS-B02** | M. J. Bach, *The Design of the UNIX Operating System*, Prentice Hall, 1986, ISBN 0-13-201757-1；书目信息亦见 [Linux 内核文档索引](https://www.kernel.org/doc/html/v4.19/process/kernel-docs.html) | 内核数据结构、系统调用与 UNIX 实现机制 |
| **OS-B03** | S. J. Leffler, M. K. McKusick, M. J. Karels, J. S. Quarterman, *The Design and Implementation of the 4.3 BSD UNIX Operating System*, Addison-Wesley, 1989, ISBN 0-201-06196-1；同一[索引](https://www.kernel.org/doc/html/v4.19/process/kernel-docs.html) | BSD 内核组织与兼容性实现的背景 |
| **OS-B04** | A. S. Tanenbaum, H. Bos, *Modern Operating Systems*, 4th ed., Pearson Education, ISBN 978-93-325-7577-6；[出版社条目](https://www.pearsoned.co.in/prc/book/andrew-s-tanenbaum-modern-operating-systems-4e--4/9789332575776) | 进程、内存、文件系统、I/O 与虚拟化的通用理论 |
| **OS-B05** | A. Silberschatz, P. B. Galvin, G. Gagne, *Operating System Concepts*, 10th ed., Wiley, April 2018, ISBN 978-1-119-32091-3；[Wiley 条目](https://www.wiley.com/en-us/shop/general-end-user-computing/operating-system-concepts-10th-edition-p-9781119320913) | 同步、死锁、调度、资源管理与安全基础 |
| **OS-B06** | J. L. Hennessy, D. A. Patterson, *Computer Architecture: A Quantitative Approach*, 6th ed., ISBN 978-0-12-811905-1；[Elsevier 条目](https://educate.elsevier.com/book/details/9780128119051) | 以测量、工作负载和成本约束进行架构权衡 |
| **OS-B07** | G. J. Popek, R. P. Goldberg, “Formal Requirements for Virtualizable Third Generation Architectures,” *Communications of the ACM* 17(7), 412–421, 1974. [DOI](https://doi.org/10.1145/361011.361073) | 虚拟化边界与敏感指令分析 |
| **OS-B08** | P. Barham et al., “Xen and the Art of Virtualization,” *Proceedings of the Nineteenth ACM Symposium on Operating Systems Principles*, 164–177, 2003. [DOI](https://doi.org/10.1145/945445.945462) | 半虚拟化、隔离与系统软件协同设计 |
| **OS-B09** | R. Milner, *Communication and Concurrency*, Prentice Hall, 1989 | 迁移系统、模拟与弱双模拟的形式背景；本条仅作书目信息引用，不替代对原书命题的逐条证明 |
| **OS-B10** | J. H. Saltzer, M. D. Schroeder, “The Protection of Information in Computer Systems,” *Proceedings of the IEEE* 63(9), 1975 | 最小权限、保护域与信任边界的理论背景 |

### D.4.2 适配、架构失配与拦截安全文献

以下元数据与本地形式化规范的参考文献表一致，标记为 `[LOCAL_TREE_VERIFIED]`；该标签表示已核对规范中的条目，不表示本次逐页复读全部论文。

| 编号 | 文献 | 与本书的对应关系 |
|---|---|---|
| **ADP-R1** | S. Becker et al. (2006), *Towards an Engineering Approach to Component Adaptation*, Springer LNCS 3938 | 接口失配分类与适配方法 |
| **ADP-R2** | C. Canal, P. Poizat, G. Salaün (2008), *Model-Based Adaptation of Behavioural Mismatching Components*, IEEE TSE 34(4):546–563 | LTS 行为失配与适配契约 |
| **ADP-R3** | D. M. Yellin, R. E. Strom (1997), *Protocol Specifications and Component Adaptors*, ACM TOPLAS 19(2):292–333 | 有限状态协议适配与可适配性边界 |
| **ADP-R4** | D. Garlan, R. Allen, J. Ockerbloom (1995), *Architectural Mismatch: Why Reuse Is So Hard*, ICSE / IEEE Software | 复用中的隐含架构假设 |
| **ADP-R5** | S. Kell (2008), *A Survey of Practical Software Adaptation Techniques*, J.UCS 14(13):2110–2157 | Adaptor 与 Edit 的侵入性取舍 |
| **ADP-R6** | D. E. Porter et al. (2011), *Rethinking the Library OS from the Top Down (Drawbridge)*, ACM ASPLOS | 窄 ABI 与隔离边界的工程代价 |
| **ADP-R7** | J. Andrus et al. (2014), *Cider: Native Execution of iOS Apps on Android*, ACM ASPLOS | 跨框架函数与线程人格隔离 |
| **ADP-R8** | T. Garfinkel (2003), *Traps and Pitfalls: Practical Problems in System Call Interposition Based Security Tools*, NDSS；T. Garfinkel, B. Pfaff, M. Rosenblum (2004), *Ostia: A Delegating Architecture for Secure System Call Interposition*, NDSS | 拦截层的状态失步、语义鸿沟、TOCTOU、拒收副作用和委派式最小权限 |

## D.5 证据分级的出版审稿规则

1. **先定陈述类型，再选来源**：源码结构用公开仓，外部行为用官方文档，数学命题用定义和推导；三者不可互换。
2. **先锁提交，再引用路径和行号**：默认分支与项目主页不构成稳定源码锚点。
3. **子模块独立建账**：父仓路径只证明引用关系，实际实现须进入子模块仓并记录子模块提交。
4. **闭源对照不补写内部机制**：官方文档未披露的信息保持非主张，不能用合理想象补齐。
5. **版本和印次分开**：经典著作的版次、地区印次、ISBN 与版权年分别记录，避免把不同版本合并成虚假出版信息。
6. **历史归纳不得超过最低证据等级**：跨项目铁律是条件化理论解释，不是由项目数量自动产生的普遍定理。
7. **数值必须有测量来源**：没有独立基准的时延、内存、功耗、通过率和复杂度倍数不进入书目证据区。
8. **读者可按链接复查**：每条关键源码陈述都应能回到永久链接；无法形成稳定锚点的陈述必须收窄或移除。

按上述规则，附录 D 同时充当来源目录与反伪造约束：它不仅告诉读者“读什么”，也明确每类来源最多能证明什么。[AXIOMATIC_PROOF]
