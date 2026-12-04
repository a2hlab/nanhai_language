# 第 23 章　子系统 $\mathcal{S}_5$：水平系统服务、多媒体与设备外设

> **对应 3D 绿色粉笔黑板彩版**：主版 **`Plate 14`**（《水平服务批产与硬件分流：`HW-Agnostic` 列车与 `HW-Sensitive` 逐芯剥离》）与 **`Plate 15`**（《69 项跨系统差异全域地形图：WMS 15 / AMS 10 / PMS 12 / Sys 20 / Media 12 五域分布全景》）；张量坐标与安全防线联映 **`Plate 08`** 与 **`Plate 12`**。
> **卷属与正交边界**：第五卷（纵切五大正交子系统端到端实证 · Android 17 $\leadsto$ OpenHarmony 7.0.0.39）第五专章，对应子系统 $\mathcal{S}_5$。本章承接全局 69 项差异总账 $D_{69}$ 中除 WMS（15 项）、AMS（10 项）、PMS（12 项）之外的全部 **32 项水平系统服务、桌面交互、多媒体与设备外设差异**（`S-01..S-10`、`N-01..N-10`、`M-01..M-12`），并纳入音频焦点、硬件编解码、蓝牙、连接性、电源唤醒锁与 WebView 等关键跨界能力。本章以第三卷六大正交维度（$\mathcal{Q}_1$–$\mathcal{Q}_6$）与四重完备性定理（$\mathbf{R}/\mathbf{D}/\mathbf{I}/\mathbf{V}$，即 SRS、SDS、实现、验证）完成端到端剖析。
> **证据单调性声明**：本章全部源码路径、需求卡（`s03-clipboard.req.yaml`、`w305-displayhash.req.yaml`）与证明卡（`s03-clipboard.proof.json`、`w305-displayhash.proof.json`）均经本地只读核验并标注 `[LOCAL_TREE_VERIFIED]`、`[UPSTREAM_PUBLIC_REPO_VERIFIED]` 或 `[AXIOMATIC_PROOF]`。截至当前冻结基线，`S-03` 处于 `SPEC_APPROVED`（`G1..G3 = PASS`，`G4A..G7 = UNKNOWN`），`W3-05` 处于 `DESIGN_FALSIFIED`，其余 31 项 $\mathcal{S}_5$ 差异处于 `CATALOGED_SOURCE_ONLY`，本工作区独立实证级别统一为 `evidence_level: source_only`、`verification_state: UNVERIFIED`；外部基线报告中的 IPC 覆盖百分比仅作只读反例对照，不替代真机证明。

---

## 23.1 核心命题、32 项水平差异图谱与“高完成度 ≠ 语义打通”陷阱

如果说 $\mathcal{S}_1$–$\mathcal{S}_4$ 构成了操作系统的纵向骨架（底座、窗口、生命周期、包管理），那么子系统 $\mathcal{S}_5$ 则是横跨用户交互、后台调度、多媒体管线与物理外设的**水平系统服务矩阵**。在 `AOSP 17.0.0_r1 ⇝ OpenHarmony 7.0.0.39` 的全集 69 项差异中，$\mathcal{S}_5$ 占据了近半数规模（$32/69 \approx 46.4\%$），涵盖三个高度异构的服务域 `[LOCAL_TREE_VERIFIED]`：

1. **桌面组件、剪贴板与分享域（`WIDGET_CLIP_SHARE` · `S-01..S-10`，10 项）**：涵盖 `RemoteViews` / `AppWidgetManager` 小组件渲染与固定（`S-01/02`）、`IClipboard` 跨进程读写与监听（`S-03/04`）、`ShortcutManager` 快捷方式落桌（`S-05/06`）、`LauncherApps` 跨包变更监听（`S-07`）、壁纸读取与禁写（`S-08`）、Slice 与拼写检查（`S-09`）、以及 `UiModeManager` 配置投影（`S-10`）；
2. **通知、定时调度与数据同步域（`NOTIF_SCHED_DATA` · `N-01..N-10`，10 项）**：涵盖 `INotificationManager` 通知发布与 DND 勿扰状态（`N-01/02`）、后台文本 Toast 降级（`N-03`，与 `W3-01` 同源）、`JobScheduler`（`N-04`）、`IAlarmManager`（`N-05`）、Doze 省电白名单（`N-06`）、`ContentResolver` 跨进程数据观察者（`N-07`）、`SyncAdapter` 同步框架（`N-08`）、`AccountManager` 账户隔离（`N-09`）与 `UsageStatsManager` 使用统计（`N-10`）；
3. **媒体、网络、存储、电源与外设域（`MEDIA_NET_STORAGE` · `M-01..M-12`，12 项）**：涵盖定位（`M-01`）、Wi-Fi（`M-02`）、媒体播控卡片 `AVSession`（`M-03`）、传感器阵列（`M-04`）、蜂窝与 RIL（`M-05`）、相机拍照/录像管线（`M-06`）、点按与空间音效（`M-07`）、省电策略与唤醒锁（`M-08`）、VPN 与流量计数（`M-09`）、存储单卷隔离（`M-10`）、电池明细（`M-11`）与热管理明细（`M-12`），并自然延伸至音频焦点仲裁、硬件编解码（`MediaCodec`）、蓝牙外设及 WebView 混合媒体管线。

对外部基线增量报告（`hanbing-wms15-and-69-delta.md`）的静态审计揭示了 $\mathcal{S}_5$ 工程实践中最具欺骗性的系统级陷阱——**“高 IPC 完成度 ≠ 跨进程语义打通”** `[LOCAL_TREE_VERIFIED]`：
- 剪贴板服务（`S-03`）在静态统计中显示 IPC 覆盖率高达 **100%（10/8 方法）**，但由于其实现停留在**应用进程内内存对象**，未与宿主 `PasteboardService` 打通，导致跨 Android 应用及 Android $\leftrightarrow$ OH 原生应用复制粘贴彻底失效；
- 通知服务（`N-01`）在静态统计中显示 IPC 覆盖率达 **83%（82/53 方法）**，但通知渠道与发布对象仅滞留于进程内未接入宿主 `AdvancedNotificationService`（ANS），导致系统通知栏完全静默；
  > *口径注记*：上述括号内 `10/8` 与 `82/53` 系原外部基线报告采用的自定义“已实现方法数 / 核心必选方法基线”跨版本列位记数（故出现分子大于分母之写法），此处仅原样转引以揭示“高静态方法报表数字 $\neq$ 跨进程真实打通”之工程现象。
- 闹钟服务（`N-05`）与账户服务（`N-09`）则在 `D2.6-05` 缺陷中直接返回 `null` 句柄。

这一实证教训直接印证了第一卷双神谕裁决论的核心判据：**任何水平系统服务的验收只能以宿主外部独立可观测事实（如宿主 `hidumper` 剪贴板槽位、系统通知中心记录、宿主提醒队列、音视频真实输出）为判据，严禁以适配器内部方法覆盖率或桥层日志自证** `[AXIOMATIC_PROOF]`。

---

## 23.2 示范水平服务深剖与 Batch Train `[S1..S7]` 首列批产（`N-05 / S-03 / N-01`）

由于 $\mathcal{S}_5$ 中绝大多数逻辑服务均可走**跨子系统原生能力外交转译（`P-11`）**或**受控单向文本投递（`P-06`）**，且无需修改宿主内核或公共服务主循环（`ZERO_PATCH`），$\mathcal{S}_5$ 是验证第四卷 **Batch Train `[S1..S7]` 批量开发列车**与**公理 4（有界正交组合准入准则）**的首选演兵场。本节选取 **`S-03`（剪贴板）、`N-05`（闹钟）与 `N-01`（通知）**三项最具代表性的高频水平服务，完整展示从契约卡片到首列合装的端到端架构。

### 23.2.1 示范标杆 `S-03`：剪贴板跨进程桥接（`REQ-CLIPBOARD-S03`）

`S-03` 是当前规范仓中已完成完整 Phase I（`G1 ∧ G2 ∧ G3 = PASS`）审图闭环并获得 `SPEC_APPROVED` 认证态的示范切片（`s03-clipboard.req.yaml` + `s03-clipboard.proof.json`）`[LOCAL_TREE_VERIFIED]`：
- **精确锚点与 4D 坐标**：源侧锁定 `frameworks/base/core/java/android/content/IClipboard.aidl`（`setPrimaryClip` / `getPrimaryClip`），宿主侧锁定 `foundation/distributeddatamgr/pasteboard/interfaces/kits/ndk/include/oh_pasteboard.h`（`OH_Pasteboard_SetData` / `OH_Pasteboard_GetData`）。派生 4D 坐标为 **`(X2, Y3, Z2, T1)`（`TEMPLATE_B`）**，`disposition: SUPPORTED`，`refusal_kind: NONE`，`hardware_sensitive: false`，`track: TRACK_B`；
- **模式、惯用法与载具闭环**：选用 **`P-11`（跨子系统外交转译）+ `P-10.S1`（机读分级标签）**，配对源码惯用法 **`HB-01`（无 `system_server` 进程内路由）+ `HB-02`（分级日志与零明文 PII 脱敏）+ `HB-04`（`DeathRecipient` 死亡清理）+ `HB-06`（运行时 `dlopen` 消费版本化 NDK ABI，零双世界头文件静态链接）+ `HB-09`（MIME 类型查表）** 与独立验证床 **`HB-12`**，部署载具为 `V-APP-BRIDGE + V-OH-KIT`，`host_patch_tier: ZERO_PATCH`，独立熔断开关 `persist.bridge.s03.clipboard.enabled`；
- **非功能预算与三大硬断言**：预设非功能阈值 `clip_set_get_latency_ms`（p95 $\le 15\,\text{ms}$，样本 $\ge 30$）、`adapter_pss_delta_kb`（p95 $\le 2048\,\text{KB}$）、`idle_wakeup_delta_per_min`（max $= 0$）、60 分钟烤机零崩溃零 ANR、故障恢复 $\le 2000\,\text{ms}$ 且残留资源 $= 0$；绑定正向断言 `AST-CLIP-TEXT-ROUNDTRIP`、负向权限断言 `AST-CLIP-BG-DENY`（映射到 `G7` `FLT-CLIP-BG-UID` `UNEXPECTED_UID`）与资源回收断言 `AST-CLIP-LISTENER-RECLAIM`（映射到 `G7` `FLT-CLIP-KILL-SUB` `PROCESS_KILL`）；
- **显式 `non_claims` 与防篡改摘要**：诚实排除跨设备分布式剪贴板同步、`ContentProvider` URI 跨死亡授权持久化及 PC/平板/多屏形态，同时声明 `Pixel 9 (Android 15)` 参照机与 `AOSP 17 (API 37)` 的跨版本残差边界，并锁定 `realization_digest` 与 `context_digest` SHA-256 摘要。

### 23.2.2 示范伙伴 `N-05`（闹钟）与 `N-01`（通知）

1. **`N-05`（闹钟进程死亡失效 · `P-11` · `TEMPLATE_B (X2,Y3,Z1,T1)`）** `[LOCAL_TREE_VERIFIED]`：
   - **矛盾根源**：无 `system_server` 常驻 `AlarmManagerService` 时，若在应用进程内用定时器模拟 `AlarmManager`，进程一旦被回收闹钟即彻底静默；
   - **外交转译落法**：以 0 宿主补丁桥接至宿主官方 `ReminderRequestAlarm` 与 `ReminderDataManager` 系统进程托管原语，由宿主系统服务在应用死亡后继续维持提醒触发并经受控 `WantAgent` 回调唤醒；
   - **显式残差与配额约束**：严守宿主提醒槽位硬配额与最小精度约束，不向应用承诺“无限制精确秒级后台唤醒”，所有跨时区/重启/一次性去重状态绑定 `installGeneration`。

2. **`N-01`（通知全静默 · `P-06` · `TEMPLATE_E (X2,Y3,Z2,T2)`）** `[LOCAL_TREE_VERIFIED]`：
   - **矛盾根源**：仅在进程内维护 `NotificationChannel` 无法驱动宿主状态栏与锁屏提示；
   - **受控投递落法**：桥接至宿主官方 `AdvancedNotificationService`（`base/notification/distributed_notification_service/services/ans/src/advanced_notification_service.cpp`），将 Android 通知渠道映射为宿主通知 Slot，普通文本与标准操作直接投递，超出宿主原语能力的自定义 `RemoteViews` 复杂样式显式降级为标准富文本通知并标注 `[PARTIAL]`；
   - **安全与频控护栏（`SG-4`）**：强制附带不可伪造来源包标签、包级频控桶（防止如 989 款高频提示类应用引发通知栏洪泛）、锁屏敏感内容脱敏以及用户通知权限实时撤销响应（`T2`）。

### 23.2.3 Batch Train `[S1..S7]` 首列批产与公理 4 非干涉验证

将 `{N-05, S-03, N-01}` 编入不可变批量列车（Batch Train 首列，`N = 3`，遵循渐进规模上限 `1 → 3 → 10`），须逐项通过第四卷公理 4 的五条有界正交组合准入准则 `[AXIOMATIC_PROOF]` `[LOCAL_TREE_VERIFIED]`：

1. **声明式唯一集成**：三切片分别在独立 worktree 提交 `src/framework/app-bridge/{alarm,clipboard,notification}/` 与各自声明片段 `deploy/fragments/REQ-*.tsv`，由独立控制器按拓扑+字典序确定性合成总清单，静态写路径交集为空：$\text{Path}(N\text{-}05) \cap \text{Path}(S\text{-}03) \cap \text{Path}(N\text{-}01) = \varnothing$；
2. **三图闭合**：`requires` 依赖图、`build_domain` 构建域图与 `co_change` 部署闭包均闭合且无循环依赖；
3. **无共享宿主可变状态**：三切片触及的宿主权威写槽位两两严格正交：
   $$\mathcal{W}_{\text{host}}(N\text{-}05) = \{\text{oh.reminder.alarm\_slot}\}, \quad \mathcal{W}_{\text{host}}(S\text{-}03) = \{\text{oh.pasteboard.primary\_clip\_slot}\}, \quad \mathcal{W}_{\text{host}}(N\text{-}01) = \{\text{oh.ans.notification\_slot}\}$$
   满足 $\mathcal{W}_{\text{host}}(i) \cap \mathcal{W}_{\text{host}}(j) = \varnothing \; (\forall i \neq j)$；
4. **无共享宿主配额争用**：需显式核查隐藏耦合边界——由于宿主 `ReminderDataManager` 触发提醒后会向 `ANS` 投递可见提醒通知，列车合装前必须在配额预算表中证明 `Reminder` 提醒配额与 `N-01` 普通通知频控桶之和严格低于宿主单包并发通知上限（若未隔离将触发反例 23.2 所述共振）；
5. **零 `Y4` 与零 `R3` 混装**：三切片均满足 `host_patch_tier == ZERO_PATCH`（`Y = Y3`）与低风险级（`R1`），全员合资格进入 `TRACK_B`。

```mermaid
flowchart LR
    subgraph TrainFreeze["Phase 4 前置封列: 批量切片成员 [S1..S7] 与公理 4 准入"]
        C1["N-05 闹钟\n(P-11, Y3, Reminder槽位)"]
        C2["S-03 剪贴板\n(P-11, Y3, Pasteboard槽位)"]
        C3["N-01 通知\n(P-06, Y3, ANS通知槽位)"]
        AX4["公理 4 机械准入检核\n写集正交 + 配额总和 < 硬顶 + 0补丁"]
        C1 --> AX4
        C2 --> AX4
        C3 --> AX4
    end

    subgraph TrainGates["Phase 4-6 门禁流水线: 构建、真机门禁与故障侧线"]
        G4A["Phase 4 构建门: G4A 双干净重建\n+ 外部变异 + SBOM"]
        G57["Phase 5 真机门: G4B 部署回滚 +\nG5 双神谕 + G6 3x3 + G7 注入"]
        BISECT["Bisect 侧线 (ddmin)\n双元必做单切片 [Sk] 复现实验"]
        PROMOTE["Phase 6 签收晋级: 不可变双签\nCERTIFIED_WITHIN_SCOPE"]
    end

    AX4 -->|"封列冻结 train_id"| G4A
    G4A -->|"G4A PASS (E3)"| G57
    G57 -->|"全绿"| PROMOTE
    G57 -->|"任一失败指纹 FP"| BISECT
    BISECT -->|"隔离单因 SINGLE_CAUSE 或\n交互集 INTERACTION_SET"| AX4
```

当整列在 Phase 5 真机门禁（`G4B–G7`）出现任一确定性失败指纹 `FP` 时，绝不允许直接重试洗绿或把未出错切片草率标记为 `CLEAN`：控制器将调度至专用二分设备，执行交互感知自动二分（`Auto-Bisect`），并在缩小至双切片区间（如 `{N-05, N-01}`）时**强制执行单切片隔离复现 `[N-05]` 与 `[N-01]`**（注：此处 `[S1..S7]` 严格指代第 18 章 §18.4 定义的列车切片成员编号，绝非七个固定流程阶段），从而在机械层面精确区分单因故障（`SINGLE_CAUSE`）与隐藏宿主交互故障（`INTERACTION_SET`）`[LOCAL_TREE_VERIFIED]`。

---

## 23.3 硬件无关服务 vs. `hardware_sensitive: true` 多媒体与外设严格分流

依据第一卷公设 B3（`system_server` 条件硬件可移植性）与第三卷维度 $\mathcal{Q}_6$，子系统 $\mathcal{S}_5$ 内部存在一道必须以钢刀切开的架构分水岭：**纯逻辑/协议转译的硬件无关服务（`hardware_sensitive: false`）** 与 **直连芯片驱动、射频基带、ISP、硬件编解码器或物理传感器的硬件敏感服务（`hardware_sensitive: true`）** `[AXIOMATIC_PROOF]` `[LOCAL_TREE_VERIFIED]`。

### 23.3.1 严格分流全景矩阵

| 能力域与差异 ID | 源侧核心接口（Android 17） | 宿主侧承接原语（OH 7.0.0.39） | 4D 坐标与主模式 | `hardware_sensitive` | 分流治理制度与关键工程约束 |
|---|---|---|---|---|---|
| **桌面组件 / 剪贴板 / 快捷方式 / UI 模式**<br>(`S-01..S-07, S-09..S-10`) | `AppWidgetManager`, `IClipboard`, `ShortcutManager`, `LauncherApps`, `UiModeManager` | `FormKit` (`form_render_record.cpp`), `PasteboardService`, `BundleManager` ShortcutInfo | `TEMPLATE_B / E / G` (`P-09 / P-11 / P-12 / P-10`) | **`false`** | **跨芯片免改复用**（满足 `oh_wire_contract` 即可）；`S-01` 仅译声明式安全子集，超集降级带 `staleSince` 静态卡 |
| **通知 / 勿扰 / 后台调度 / 观察者**<br>(`N-01..N-08, N-10`) | `INotificationManager`, `JobScheduler`, `IAlarmManager`, `ContentResolver`, `UsageStatsManager` | `ANS`, `WorkScheduler`, `ReminderDataManager`, `DataShare`, `BundleActiveService` | `TEMPLATE_B / D / E` (`P-06 / P-11 / P-01 / P-12`) | **`false`** | **跨芯片免改复用**；`N-04` 需 `D_B` 代收 `ExtensionAbility` 转发；`N-08` SyncAdapter 严禁后台伪造同步成功 |
| **Audio 焦点仲裁与播控卡片**<br>(`M-03, M-07` + `AudioManager`) | `AudioManager.requestAudioFocus`, `MediaSession` (`ISessionManager`) | 宿主 `AudioPolicy` 焦点仲裁通道 + `AVSessionManager` (`avsession_service.cpp`) | `TEMPLATE_B / G` (`P-11 / P-10`) | **`false`**（控制面）；音频 HAL 路由为 **`true`** | 控制面与焦点状态机硬件无关；进程 `SIGKILL` 后经 `HB-04` 立即归还音频焦点，严禁出现“僵尸静音锁死”；空间音效缺失时依 `P-10` 诚实披露 |
| **Power / WakeLock 与省电策略**<br>(`M-08` + `IPowerManager`) | `PowerManager.WakeLock`, `isPowerSaveMode` | `PowerMgrClient` 与宿主 `RunningLock` 策略接口 | `TEMPLATE_B` (`P-11`) | **`false`**（策略投影） | 只读投影宿主省电模式，严禁普通应用反写全局省电策略；`WakeLock` 强制绑定最大租约 TTL + 进程死亡自动释放（防后台唤醒锁泄漏导致待机功耗失控） |
| **Connectivity / 网络状态与存储卷**<br>(`M-09` 普通状态, `M-10`) | `ConnectivityManager`, `StorageManager` | `NetConnClient`, `StorageDaemon` / FUSE 沙箱目录 | `TEMPLATE_E` (`P-12`) | **`false`**（逻辑路由） | 严格隔离应用私有沙箱目录与系统存储卷挂载特权；单 UID 自身网络状态可读，全局路由与特权 VPN 走 `Z3` 拒收 |
| **WebView 控制面 vs. 媒体解码合成** | `android.webkit.WebView`, `SurfaceTexture` | Chromium/Web 渲染内核 + 宿主 `Rosen` / `NativeWindow` | 混合切片（`P-03 / P-11`） | 控制面 **`false`**；硬件加速视频合成 **`true`** | 文本排版、JS 桥与网络请求硬件无关；但如增量记录 `R-ADP-067`（WebView 视频 `MediaCodec` 拷贝至 `Surface`）与叠加层（`D3.8-01`）触及 GPU 纹理导入与栅栏同步，须按 `V-GPU-MALI` / `V-GPU-ADRENO` 逐芯独立取证 |
| **硬件编解码 Codec (`MediaCodec`)**<br>(关联 `M-06`, `R-ADP-067`) | `MediaCodec`, `MediaCodecList`, `ImageReader` | 宿主 `AVCodec` NDK / 硬件编解码器服务与 DMA-BUF 缓冲区 | `TEMPLATE_B / C` (`P-11 / P-04.S1`) | **`true`** | **逐芯片独立取证**；强制校验色彩格式、步长对齐（stride/sliceHeight）与 `Surface` 零拷贝释放围栏；无硬件解码器时按 `P-10` 降级软件解码或诚实申报 |
| **Camera 相机管线**<br>(`M-06`) | `CameraManager`, `CameraCaptureSession` | `HCameraService` (`hcamera_service.cpp`), `PhotoOutput`, `VideoOutput` | `TEMPLATE_B` (`P-11`) | **`true`** | **逐芯片 ISP 独立取证**；完整映射预览/拍照/录像状态机，强制 `DeathRecipient` 在应用崩溃时释放物理相机独占锁与缓冲队列 |
| **Bluetooth / Wi-Fi / 蜂窝 / GNSS 定位**<br>(`M-01, M-02, M-05` + `BluetoothAdapter`) | `LocationManager`, `WifiManager`, `TelephonyManager`, `BluetoothManager` | `Locator` (`locator_impl.cpp`), `WifiServiceManager`, `Telephony/RIL`, OH Bluetooth SA | `TEMPLATE_B / E` (`P-11 / P-12`) | **`true`** | **逐射频/基带模组独立取证**；绝不允许伪造经纬度坐标、虚假 Wi-Fi SSID 或假蓝牙扫描结果填充通过率；`M-05` 严禁越权读取 IMEI/IMSI |
| **传感器 / 电池与热硬件明细**<br>(`M-04, M-11, M-12`) | `SensorManager`, `BatteryManager`, `ThermalService` | `SubscribeSensor`, `BatterySrvClient`, `ThermalMgrClient` | `TEMPLATE_B` (`P-11`) | **`true`** | **逐芯片传感阵列独立取证**；严格遵守 `HB-03`/`HB-09` 反混叠律——内部桥态以 `std::optional` / `UNMAPPED` 严格隔离未设态，仅在对外投影 Android `BatteryManager` 公开 API 契约时按其规范常量返回显式 `UNKNOWN`（如 `-1` 或 `UNSUPPORTED`），严禁静默映射为 `0` 造成 `0%` 假电量事故 |

```mermaid
flowchart TB
    REQ["S5 水平服务与外设契约请求 REQ-<ID>"] --> Q1{"是否触及 Z3 不可让渡\n主权/硬件信任根?"}
    Q1 -->|"是"| Z3["TEMPLATE_F (X3,Y1,Z3,T0)\nP-08 宪法级显式拒收\n(TEE/DeviceOwner/IMEI/全局VPN)"]
    Q1 -->|"否"| Q2{"是否直连 GPU/ISP/Codec/\n射频/传感器硬件栈?"}
    Q2 -->|"否: hardware_sensitive=false\n(S5 中 25/32=78.1%, D69 中 58/69=84.1%)"| HW_FREE["硬件无关公共逻辑车道\n(S-01..10, N-01..10, M-03/07/08/09/10)\n通过 oh_wire_contract 即可跨芯片复用"]
    Q2 -->|"是: hardware_sensitive=true\n(S5 中 7/32=21.9%: M-01/02/04/05/06/11/12 + Codec/BT)"| HW_SENS["硬件敏感逐芯独立认证车道\n禁止跨芯片/跨驱动栈继承真机证据"]
    HW_FREE --> BATCH["满足公理 4 -> TRACK_B Batch Train\n单次平台基线验证 + 留出 APK 泛化"]
    HW_SENS --> SOC1["DAYU600 独立构建与取证\n(V-GPU-MALI + 芯片外设栈 A)"]
    HW_SENS --> SOC2["OnePlus 6 独立构建与取证\n(V-GPU-ADRENO + 芯片外设栈 B)"]
```

### 23.3.2 关键多媒体与电源子路径的可靠性设计

- **Audio 焦点与媒体服务骤死恢复**：音频焦点在双系统间存在“宿主原生通话/导航播报”与“Android 媒体播放器”的抢占竞争。桥接层不维护独立的离线焦点表，而是将每次 `requestAudioFocus` 经 `P-11` 映射为宿主 `AudioSession` 焦点租约，并监听宿主抢占回调转换为 `AUDIOFOCUS_LOSS / AUDIOFOCUS_LOSS_TRANSIENT_CAN_DUCK`。当宿主媒体 SA 重启或客体播放器被 `SIGKILL` 强杀时，双向 `DeathRecipient`（`HB-04`）自动触发 `AbandonFocus` 与缓冲释放，避免音频硬件通路被永久占锁 `[LOCAL_TREE_VERIFIED]`。
- **Power / WakeLock 功耗收敛**：增量基线报告（`hanbing-wms15-and-69-delta.md`）指出 `power` 服务历史实现率低且 `WakeLock` 失败仅打日志。规范架构要求：应用持有的 `PARTIAL_WAKE_LOCK` 映射至宿主 `RunningLock` 时，必须附加单调租约计时器与后台冻结联动策略；一旦应用进入后台受限态或超过租约上限，宿主电源管理权威强制回收锁资源并向应用透出可审计状态，确保待机额外唤醒增量满足 $\Delta \text{Wakeup}_{\text{idle}} = 0$。

---

## 23.4 跨服务 `AccessToken` 动态权限同步与 `Z3/X3` 宪法拒收面总清点

### 23.4.1 跨服务 `AccessToken` 动态权限同步机制

在 $\mathcal{S}_5$ 涉及的所有敏感能力（剪贴板后台读取、通知发布、定位、Wi-Fi 扫描、相机、麦克风、蓝牙扫描、身体传感器）中，权限同步必须遵循**单向权威委派律（Single-Authority Delegation）** `[AXIOMATIC_PROOF]` `[LOCAL_TREE_VERIFIED]`：
1. **声明期映射查表（`HB-09`）**：建立确定性、经双侧头文件逐项核验的 `Android Permission → OH AccessToken Permission` 有序静态映射表（例如 `READ_CLIPBOARD_IN_BACKGROUND → ohos.permission.READ_PASTEBOARD`、`CAMERA → ohos.permission.CAMERA`、`ACCESS_FINE_LOCATION → ohos.permission.APPROXIMATELY_LOCATION + LOCATION`），任何在宿主无等价权限项的 Android 特权权限明确标为 `UNMAPPED` 并默认拒绝；
2. **运行期零缓存裁决**：调用方发起敏感能力访问时，桥接层严禁仅依据进程内缓存的“曾经已授予”标志位放行，必须将原始调用身份交由目标宿主 SA 与 `AccessTokenManagerService`（ATM）实时鉴权；
3. **动态撤权与即时中断（`T2`）**：当用户在宿主系统设置中撤销相机、定位或剪贴板权限时，ATM 发出权限变更通知，桥接层须绕过任何迟滞防抖机制（公理 3），于单一控制周期内中止活跃相机采集会话、注销定位/剪贴板监听器并释放对应句柄，防止撤权后继续窃取数据。

### 23.4.2 跨域 `Z3/X3` 宪法级显式拒收面完整清点（`TEMPLATE_F` / `P-08`）

纵观第五卷全书（$\mathcal{S}_2$–$\mathcal{S}_5$），所有触及宿主不可让渡安全主权与缺失硬件信任根的请求统一收束于 **`Z3/X3` 宪法级显式拒收面**。其标准工程范本即已冻结的 **`w305-displayhash.req.yaml` + `w305-displayhash.proof.json`**：在设计期经前置证伪（`G1..G3 = PASS`）授予 **`DESIGN_FALSIFIED`**（`E1: source_only, UNVERIFIED`），待上机执行零私有依赖的 `HB-12` 负例探针确认确定性返回空算法集/`null` 且零崩溃（`G5 = PASS`）并经可信控制器签名后，方可升格为实证终态 **`FALSIFIED_UNSUPPORTED`**（`E5: independent_oracle, VERIFIED`）`[LOCAL_TREE_VERIFIED]`。

下表给出跨域 `Z3/X3` 宪法拒收面完整清点总账，涵盖 TEE/硬件信任根、DeviceOwner/企业策略、多用户与系统主权全部红线 `[LOCAL_TREE_VERIFIED]`：

| 红线类别 | 关联差异 ID | 源侧敏感接口 / 能力 | 宿主缺失或不可让渡之主权边界 | 规范处置与 `HB-12` 负例验证判据 |
|---|---|---|---|---|
| **硬件信任根与密码学证明（TEE / StrongBox）** | **`W3-05`**（DisplayHash）<br>**`PMS-06`**（KeyStore 硬件背书） | `DisplayHashManager.verifyDisplayHash`<br>`KeyGenParameterSpec.setIsStrongBoxBacked` / Attestation | 宿主 `RenderService` 缺乏 Android 硬件合成帧签名根；HUKS 不能伪造 Android TEE/StrongBox 证书证明链（均 `hardware_sensitive: true`） | `(X3,Y1,Z3,T0)` `TEMPLATE_F`；返回空算法集 / `null` / `ProviderException` + `[NO-EQUIV]` 审计标签；严禁软件截图哈希或软件密钥冒充 |
| **设备管理员与企业策略主权（DeviceOwner / MDM）** | **`PMS-09`**（设备策略） | `DevicePolicyManager`（`DeviceOwner` / `ProfileOwner` / 远程擦除与锁机） | 宿主 EDM 企业设备管理归属系统级 TCB，绝不允许兼容层为普通 APK 自授管理员身份或跨用户施加策略 | `(X3,Y1,Z3,T0)` `TEMPLATE_F`；仅允许无管理态只读查询，一切管理写操作与提权接口确定性抛 `SecurityException` |
| **多用户与全局身份主权（Multi-User）** | **`PMS-12`**（跨用户写/读越界）<br>**`N-09`**（跨应用共享账户 Token） | `Context.createPackageContextAsUser`、`USER_SYSTEM` 冒充、`AccountManager` 跨应用 Token | 宿主 `os_account` 与 `AppAccount` 实行严格用户与租户隔离，禁止跨用户数据窥探或混淆单用户与 `USER_SYSTEM` | 单用户能力显式披露；跨用户读取、伪造 `USER_SYSTEM` 与读取他人账户 Token 在 ATM/适配层硬拒收 |
| **窗口、锁屏与桌面 Shell 主权** | **`W4-01b`**（特权后台浮窗）<br>**`W4-02`**（桌面/锁屏接管）<br>**`W3-06`**（静默编程撤锁）<br>**`W3-10`**（系统诊断钩子）<br>**`S-08`**（全局写壁纸） | `TYPE_SYSTEM_ERROR`、`AccessibilityService` 越权、`disableKeyguard`、`registerShortcutKey`、`WallpaperManager.setBitmap` | 宿主 `SceneBoard` 桌面、锁屏认证界面、支付安全页与全局输入诊断为不可让渡用户交互 TCB | 全员归入 `P-08 + P-10.S1`；信息提示按 `slice_group` 切分至受控 LiveView/通知降级，特权写与接管一律硬拒收 |
| **设备硬件标识与全局网络主权** | **`M-05`**（IMEI / IMSI 蜂窝指纹）<br>**`M-09`**（特权系统全局 VPN） | `TelephonyManager.getImei/getSubscriberId`<br>系统级 `VpnService` 全局路由接管 | 设备永久硬件标识符与全机网络路由表归属宿主隐私与网络 TCB，普通第三方 APK 无权获取或劫持 | 运营商/网络类型只读子集按权限放行；IMEI/IMSI 返回空/`SecurityException`，严禁伪造随机假标识或劫持全机路由 |

---

## 23.5 $\mathcal{Q}_1$–$\mathcal{Q}_6$ 六大正交维度系统检核矩阵与四重完备性闭环

### 23.5.1 $\mathcal{Q}_1$–$\mathcal{Q}_6$ 六大正交维度检核表

| 正交维度 | 核心科学命题 | $\mathcal{S}_5$ 关键架构不变量与治理约束 | 量化判据与实证状态（含 Measurement Slot） |
|---|---|---|---|
| **$\mathcal{Q}_1$ 功能与语义保真** | 32 项水平服务与多媒体外设是否做到跨进程语义打通与零黑洞？ | 彻底杜绝“进程内 100% 假打通”；所有允许项对接真实宿主 SA（Pasteboard / ANS / Reminder / AVSession / Locator / HCameraService），缺失能力与残差（如高级通知样式、空间音效、无后端 Slice）全部显式分区至 `PARTIAL_RESIDUAL` 或 `REJECTED`。 | 跨进程 `S-03` 文本往返一致率、通知/闹钟外部观察命中率（待实机标定项 `MS-Q1-S5-01`）；未定义灰区 $= 0$ |
| **$\mathcal{Q}_2$ 安全主权与信任边界** | 跨服务 `AccessToken` 鉴权与 `Z3/X3` 宪法拒收是否滴水不漏？ | 全部敏感读写委派宿主 ATM 与目标 SA 实时核验（零客户端自授权限）；严格执行 PII 日志脱敏（如 `S-03` 严禁记录剪贴板明文，仅记字节长度与 MIME）；全部 12 类跨域 `Z3/X3` 红线硬拒收且零软件伪造；全跨 UID 入口绑定 Rule 5 `UNEXPECTED_UID`。 | G7 越权注入拦截率 $= 100\%$（待实机标定项 `MS-Q2-S5-01`）；明文 PII 日志泄漏数 $= 0$；新增提权边数 $= 0$ |
| **$\mathcal{Q}_3$ 性能、资源与功耗** | 音视频通路时延、通知吞吐、PSS 与待机唤醒锁是否达标？ | `S-03` 预注册 p95 $\le 15\,\text{ms}$、PSS $\le 2048\,\text{KB}$、空闲唤醒 $= 0$；`MediaCodec` 与相机通路走零拷贝 `Surface` / DMA-BUF 避免 CPU 像素回拷；`WakeLock` 强制 TTL 与后台回收收敛待机功耗；通知实行包级频控防洪泛。 | `S-03` 读写 p95 时延（`MS-Q3-S5-01`）、音视频首帧与掉帧率（`MS-Q3-S5-02`）、待机额外唤醒增量 $= 0$（`MS-Q3-S5-03`） |
| **$\mathcal{Q}_4$ 可靠性、故障隔离与恢复** | 媒体/剪贴板/相机进程骤死或宿主 SA 重启能否零泄漏自愈？ | 剪贴板订阅者、音频焦点持有者、相机采集会话、传感器监听器全部绑定双向 `DeathRecipient`（`HB-04`），客体 `SIGKILL` 后 $\le 2000\,\text{ms}$ 内回收宿主订阅句柄与硬件独占锁；宿主 SA 重启触发无泄漏重连与代际重建；60 分钟烤机零崩溃零 ANR。 | 骤死注入后残留订阅者/音频焦点/相机锁计数 $= 0$（`MS-Q4-S5-01`）；同机 3×3 宿主原生媒体与通知零回归 $= 100\%$ |
| **$\mathcal{Q}_5$ 演进性、宿主侵入度与维护成本** | 能否以 `ZERO_PATCH` 与 Batch Train 实现低成本规模批产？ | 32 项主力走 `P-11` / `P-06` + `HB-06` 动态 `dlopen` 官方 NDK/SA，保持 `ZERO_PATCH`；依托 Batch Train `[S1..S7]` 与公理 4 实现多切片并行合装，单个切片故障可通过 `Kill-Switch` 一键熔断或 `Bisect` 快速定位，不阻塞整列演进。 | 宿主公共服务补丁行数 $= 0$（`TRACK_B` 首列）；单切片独立回退率 $= 100\%$；`TPB-05..10` 未经 PoC 实证绝不混入主干 |
| **$\mathcal{Q}_6$ 契约泛化与硬件可移植性** | 硬件无关服务与 `hardware_sensitive: true` 外设是否严格分流？ | $\mathcal{S}_5$ 32 项中精确 **`25/32（78.1%）`**（`S-01..10`, `N-01..10`, `M-03/07/08/09/10`）标定 `hardware_sensitive: false` 跨芯片复用，**`7/32（21.9%）`**（`M-01/02/04/05/06/11/12`，并延伸涵盖 Codec/BT/WebView 硬件视频通路）标定 `hardware_sensitive: true`；对应全集 $D_{69}$ 精确 **`58/69（84.1%）`** vs. **`11/69（15.9%）`**（完整 `system_server` 逻辑表面宏观估算约 85–90%，属待全量标定项）；硬件敏感项实行 `DAYU600 (V-GPU-MALI)` 与 `OnePlus 6 (V-GPU-ADRENO)` 独立构建、独立取证、禁止跨芯继承；全代码零商业包名特判。 | 硬编码包名数 $= 0$；硬件敏感项跨芯非法继承数 $= 0$；留出真实 APK 多媒体与服务泛化通过率（`MS-Q6-S5-01`） |

### 23.5.2 四重完备性闭环状态（SRS / SDS / 实现 / 验证）

- **SRS（需求完备 · $\mathbf{R}$）**：`S-03` 已冻结完整机器可读 `s03-clipboard.req.yaml`（双签批准、含 NFR、威胁模型、依赖图、断言与 `non_claims`）；`W3-05` 已冻结 `w305-displayhash.req.yaml`；其余 31 项已完成 `differences-69.json` 差异条目与主模式锚定，正按 `TRACK_B` 批量流水线逐批展开为正式 `REQ.yaml` `[LOCAL_TREE_VERIFIED]`。
- **SDS（设计完备 · $\mathbf{D}$）**：`S-03` 与 `W3-05` 均已通过 `bridge_lint.py proof --req` 的 `G1/G2/G3` 全部静态门禁与摘要绑定（`realization_digest` / `context_digest`），无非法坐标与 `Serves(HB, P)` 漏项。
- **实现（实现完备 · $\mathbf{I}$）**：所有 `TRACK_B` 切片必须落位于隔离 `src/framework/app-bridge/<service>/` 目录，严禁触碰受保护宿主路径，内置 `Kill-Switch`、零明文 PII 脱敏日志与全路径资源对称释放；绝不允许将仅在进程内空转的伪实现宣称为完成。
- **验证（验证完备 · $\mathbf{V}$）**：截至本冻结基线，`S-03` 为 `SPEC_APPROVED`（`G4A..G7 = UNKNOWN`），`W3-05` 为 `DESIGN_FALSIFIED`（待上机执行 `HB-12` 负例探针方可转 `FALSIFIED_UNSUPPORTED`），其余 31 项为 `CATALOGED_SOURCE_ONLY`，全部保持诚实的 `evidence_level: source_only`、`verification_state: UNVERIFIED` 状态。

---

## 23.6 构造性反例与失效边界

### 反例 23.1：“IPC 100% 假绿灯”陷阱——进程内剪贴板与无 ANS 通知的语义空转

- **前置条件**：开发团队按 AIDL 接口列表逐方法补齐了 `IClipboard` 的全部 10 个方法与 `INotificationManager` 的 82 个方法，进程内自测脚本在单个 Android 应用内部执行 `setPrimaryClip("abc")` 紧接着调用 `getPrimaryClip()` 得到 `"abc"`，且调用 `notify()` 未抛出异常。
- **破坏点**：实现方将剪贴板对象存储于进程内静态变量而非经 `HB-06` 调用宿主 `OH_Pasteboard_SetData`；通知管理器仅在本地 HashMap 记录渠道与通知对象而未对接宿主 `AdvancedNotificationService`；测试套件未启用双进程独立观察者与宿主 `hidumper` 外部判据。
- **观测症状**：静态报表呈现出“clipboard 100%、notification 83%”的虚高数字；但在真实用户场景中，用户在 Android 应用 A 复制验证码后切换至 OH 原生浏览器或 Android 应用 B 粘贴为空白，且系统通知栏对即时通讯消息保持绝对静默。
- **修复定理与不变量**：**定理 23.1（外部独立神谕不可替代律）**——跨进程系统服务的正交等价性只能由跨进程独立读者（Process A 写 $\to$ 宿主 `hidumper` 观测 $\to$ Process B 读）与宿主系统外部状态转储共同裁定。`s03-clipboard.req.yaml` 强制将 `bridge_log_only_allowed` 设为 `false`，并绑定 `oh_pasteboard_hidumper_and_independent_reader_app` 作为唯一验收信号，从机制上封死进程内空转假绿灯。

### 反例 23.2：隐式宿主配额共振打破 Batch Train 公理 4 非干涉前提

- **前置条件**：Batch Train 首列同时合装了 `N-05`（闹钟，映射至宿主 `ReminderDataManager`）与 `N-01`（通知，映射至宿主 `AdvancedNotificationService`）。在静态代码审计中，二者源码目录、Java 类与直接调用的宿主 SA 名称均互不重叠，通过了静态写集正交检查。
- **破坏点**：未建模宿主内部的**二阶联动资源配额**——OpenHarmony 的 `ReminderDataManager` 在闹钟到期触发时会向同一宿主的 `ANS` 通道发布提醒卡片，从而与 `N-01` 共享同一个每包活跃通知槽位硬顶（Notification Slot Quota）。当高频推送应用在 `N-01` 侧打满通知频控桶时，同包名下由 `N-05` 托管的关键定时闹钟因无法在 `ANS` 分配展示槽位而被静默丢弃。
- **观测症状**：单跑 `[N-05]` 与单跑 `[N-01]` 均 `G5 PASS`，但二者合装进同一 Batch Train 并在高并发通知负载下运行时，闹钟触发用例偶发失败，表现为典型的非单调交互故障（Interaction Failure）。
- **修复定理与不变量**：**定理 23.2（配额预留分离与 `ddmin` 交互兜底律）**——公理 4 中的“无共享宿主配额争用”必须穿透至宿主内部二阶依赖资源（提醒槽位、通知槽位、GPU 纹理导入顶与 Binder 线程池）。在设计期须为 `N-05` 闹钟提醒在 `N-01` 的包级频控桶之外保留独立配额余量；一旦真机合装暴露未建模交互，Auto-Bisect 必须在双元区间执行单切片复现 `[N-05]` 与 `[N-01]`，明确裁定为 `INTERACTION_SET({N-05, N-01})` 并拆列隔离，绝不允许误判为偶发抖动。

### 反例 23.3：`hardware_sensitive: true` 跨芯片证明非法继承与 `HB-09` 未知字段伪报零值

- **前置条件**：工程团队在采用 Mali GPU 与特定电池驱动的 `DAYU600` 平台上完成了 `M-06`（相机拍照）与 `M-11`（电池明细）的真机测试并录得全绿，随后在将同一份适配层二进制部署至采用 Adreno GPU 与另一套电源管理 IC 的 `OnePlus 6` 平台时，直接复用了 `DAYU600` 的 `proof-card.json`；同时在 `M-11` 中，对于新硬件未导出的“剩余充电时间”与“电池温度”字段，桥接层使用了 C++ 结构体零初始化默认值 `0`。
- **破坏点**：违背了三元边界公设 B3 对 `hardware_sensitive: true` 切片“禁止跨驱动栈继承证明”的硬规，并触犯了 `HB-09` “严禁将未知硬件字段静默映射为 `0`”的反模式红线。
- **观测症状**：在 `OnePlus 6` 上，相机预览因 Adreno 平台步长对齐与硬件图像格式差异发生花屏或 `HCameraService` 崩溃；而在电池接口中，系统向第三方健康监控应用谎报电池电量/剩余时间为 `0` 或温度 `0℃`，触发业务侧误报低温保护与自动关机逻辑。
- **修复定理与不变量**：**定理 23.3（硬件敏感逐芯绑定与显式未知态律）**——`proof-card.json` 中的 `context_digest` 强制绑定 `device_profiles` 与 `hardware_sensitive` 字段，凡 `hardware_sensitive: true` 切片跨设备迁移时校验器自动判 `42 CONTEXT_DRIFT` 强制重测；一切硬件传感字段查表必须使用 `std::optional<T>` 或显式 `UNMAPPED / UNKNOWN` 枚举（对齐 `HB-03` 与 `HB-09`），宿主缺数时诚实透出未定义态，绝不以 `0` 填补空白。

---

## 23.7 工程校验规则与本章小结

面向批量开发与硬件分流，子系统 $\mathcal{S}_5$ 确立五条机械校验硬规则 `[LOCAL_TREE_VERIFIED]`：
1. **外部观测强制律**：`REQ.yaml` 中 `observability.bridge_log_only_allowed` 恒为 `false`，`G5` 断言必须绑定至少一项宿主侧外部事实（`hidumper` / 通知记录 / 硬件输出）；
2. **公理 4 封列前置检核**：进入 `TRACK_B` Batch Train 的切片必须满足 `host_patch_tier == ZERO_PATCH`、零 `Y4`/零 `R3`、写路径与宿主槽位正交且总配额低于宿主硬顶；
3. **硬件敏感硬隔离**：凡 `M-01/02/04/05/06/11/12`、`W3-05`、`W4-03`、`W4-04`、`PMS-06`、硬件 Codec 与 WebView 视频合成均锁定 `hardware_sensitive: true`，跨机型复用证明直接由 `context_digest` 拦截；
4. **隐私与脱敏审计**：涉及剪贴板、通知、定位与账户的切片强制 `raw_pii_allowed: false`，静态日志扫描器阻断一切载荷明文打印；
5. **负空间实证两段律**：`Z3/X3` 红线项设计通过仅记 `DESIGN_FALSIFIED`，必须经实机 `HB-12` 负例探针 `G5 PASS` 与可信控制器签名后方可转入 `FALSIFIED_UNSUPPORTED`。

**本章小结**：子系统 $\mathcal{S}_5$ 完成了第五卷五大纵切子系统（$\mathcal{S}_1$–$\mathcal{S}_5$）的最后一块拼图。通过以 `S-03 / N-05 / N-01` 验证零补丁外交转译与 Batch Train 规模化批产、以 `hardware_sensitive` 钢刀严格切分跨芯复用逻辑层与逐芯验证外设层、并以 `AccessToken` 单向权威委派和 `Z3/X3` 宪法拒收面兜底安全底线，整个 `AOSP 17.0.0_r1 ⇝ OpenHarmony 7.0.0.39` 工程蓝图已实现全维度闭合。下一章将作为全书终章，汇集 $6 \times 5 = 30$ 格全域张量验证总账，并面向未来五十年提出跨操作系统桥接领域的十大开放研究问题。
