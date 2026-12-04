# 第 20 章（子系统 $\mathcal{S}_2$）　窗口管理、图形合成与输入交互（WMS）

> **对应 3D 绿色粉笔黑板彩版**：主版 **`Plate 02`**（《范式 VI 单栈原生共享 Surface 消除双合成器税与零补丁窗口树剖面》）与 **`Plate 08`**（《$\mathcal{Q}_6 \otimes \mathcal{S}_5$ 30 格正交张量魔方：$\mathcal{S}_2$ 纵切全检锚点》）；安全主权红线与 `SG-1..SG-5` 防线联映 **`Plate 12`**。
> **卷属与正交边界**：第五卷（纵切五大正交子系统端到端实证：`AOSP 17.0.0_r1` $\leadsto$ `OpenHarmony 7.0.0.39`）核心工程示范章。本章严格以 $\mathcal{Q}_1$–$\mathcal{Q}_6$ 六大正交维度与四重完备性锁链（$\mathbf{R} \to \mathbf{D} \to \mathbf{I} \to \mathbf{V}$）解剖窗口管理、图形合成与输入交互子系统 $\mathcal{S}_2$，完整呈现 WMS 15 项语义差异（$W_{15} \subset D_{69}$）从 `v2.0.0` 盲区暴露到 `v3.0.0` 机械 `15/15 FULL_FIT` 的完整演进实证。本章聚焦窗口树、渲染合成管线、输入/焦点/IME 路由与硬件驱动岛边界，进程任务调度与跨应用生命周期留待第 21 章（AMS），包可见性与签名策略留待第 22 章（PMS）。
> **证据分级与诚实边界声明**：本章对离线静态校验器 `bridge_lint.py` 执行的 7 组正反例抽检（`CASE-1A`–`CASE-3C`）及 `v3.0.0` 15/15（19 切片）全量回归（`POS-08`、`NEG-17`）与 12 组对抗反例（`A01`–`A12`）标注为 **`verified`** `[LOCAL_TREE_VERIFIED]`；本章所涉全部源码路径、结构体、实现锚点与历史进度登记均严格标注为 **`evidence_level: source_only`、`verification_state: UNVERIFIED`** `[LOCAL_TREE_VERIFIED]`，绝不将参考实现的自述正例或离线静态通过误报为本工作区的真机验收结论（`HOST_VERIFIED` / `DEVICE_VERIFIED`）；一切未实测的帧率、时延与功耗指标均标为**待实机标定项（Measurement Slot）**。

---

## 20.1 核心命题、双系统本体对照与零 WMS 补丁宪章

在跨操作系统桥接的全部五大子系统中，窗口管理、图形合成与输入交互（$\mathcal{S}_2$）既是用户体验最敏感的前台枢纽，也是最容易诱发架构师破坏宿主稳定性的高危诱惑区。历史上的范式 IV（Anbox/Waydroid）与范式 V（WSLg/ARCVM）通过完整运行第二套 Android `SurfaceFlinger` + `WMS` 规避了窗口接口翻译，却付出了**双合成器帧拷贝/管线延迟税、双份显存缓冲占用以及割裂的跨生态窗口层序与焦点体验**（参见第二卷第 9 章图形零拷贝分水岭律与双合成器时延功耗税）。

范式 VI 在 `AOSP 17.0.0_r1 ⇝ OpenHarmony 7.0.0.39` 上确立了一条近乎苛刻的架构铁律——**零 OHOS WMS 补丁宪章**：对宿主 `foundation/window/`（涵盖 `window_manager` 与 `SceneBoard` 核心 `SceneSessionManager`）坚持 **0 行源码修改** `[LOCAL_TREE_VERIFIED]`。这一宪章并非保守妥协，而是基于第一性原理的精确推演：一方面，OpenHarmony 7.0 已彻底退役旧式 `libwms` 路径并全面演进至 `SceneBoard`，修改其公共会话主循环（`Y4`）将使宿主原生桌面、多窗口、支付安全页隔离与未来版本演进承受灾难性回归成本；另一方面，通过对 AOSP `WMS` 全部 15 项核心失配（$W_{15}$）进行形式化切分，可以证明：**全部 15 项差异均可通过 `app-bridge`（`V-APP-BRIDGE`）、官方 NDK/SA 外交边界（`V-OH-KIT`）、应用间私有能力链（`Y2`）与设备专属渲染层（`V-GPU-MALI` / `V-GPU-ADRENO`）完成零宿主 WMS 补丁的边界闭合，其中不可让渡的主权红线与硬件信任根缺口则通过 `TEMPLATE_F` 显式拒收** `[LOCAL_TREE_VERIFIED]` `[AXIOMATIC_PROOF]`。

### 20.1.1 双系统 $\mathcal{S}_2$ 本体结构对照表

| 能力域 | 源系统 $\mathcal{X}$：`AOSP 17.0.0_r1`（API 37） | 宿主系统 $\mathcal{Y}$：`OpenHarmony 7.0.0.39`（SceneBoard） | 主导失配维度 | 零补丁桥接落位与关键约束 |
|---|---|---|---|---|
| **窗口会话与层序树** | `IWindowManager` / `IWindowSession` / `WindowState`（全局单一 `WMS` 仲裁主窗、子窗、系统浮窗、Toast 及负 `z-order` 媒体子窗） | `SceneSessionManager` / `SystemSession`（主/子会话强绑定；`WINDOW_TYPE_FLOAT` 需 `system_basic` 权限；无公共负 `z-order` 子窗语义） | `2D` 生命周期 + `3D` 权限主权 + `4D` 层序拓扑 | `foundation/window/` 0 补丁；常规子窗映射 OH 子会话；负 `z-order` 媒体子窗下沉至父窗私有 RS 子树（`P-03.S1`）；系统特权浮窗按 `SG-1`/`SG-5` 拆分窄门与拒收 |
| **图形合成与缓冲管线** | `SurfaceFlinger` + `SurfaceControl` + `BLASTBufferQueue`（`BBQ`）+ EGL/Vulkan + `SurfaceSyncGroup` 跨进程原子帧同步 | `RenderService`（`Rosen`）`SurfaceNode` / `CanvasNode` + `OH_NativeWindow` + GPU 驱动岛（Mali / Mesa-Adreno）；跨进程帧提交非全局原子 | `1D` 图层原语 + `4D` 合成管线与 GPU 栈 | 原生共享 `Surface` 直通 `RenderService`（`oh_layer_node` / `oh_layer_submit_buffer`），彻底消除第二合成器；`W4-03`、`W4-04`、`W3-05` 显式标注 `hardware_sensitive: true` |
| **输入、焦点、热区与边缘手势** | `InputDispatcher` 全局命中测试 + `InputChannel` socketpair + 任意 `touchableRegion` / `tapExcludeRegion` + 局部矩形 `setSystemGestureExclusionRects` | `MMI`（多模输入）+ `SetTouchHotAreas`（上限 `OH_MAX_HOT_AREAS = 50`）+ 整窗异步 `SetGestureBackEnabled`（无局部矩形排除 API） | `1D` 几何/热区 + `2D` 焦点与异步恢复 | 超 50 热区采用前 49 保留 + 末位外接并集折叠；跨进程嵌入采用宿主侧 `OHInputBridge` 私有命中转发；边缘手势降级为焦点绑定限时租约（`P-04`/`P-12`） |
| **锁屏、安全页与显示哈希** | `KeyguardManager`（查询、`requestDismissKeyguard`、历史 `disableKeyguard`）、`FLAG_SECURE`、`ITrustedPresentationListener`、`DisplayHashManager` | `ScreenLock`（SA 3704）、`HideNonSecureFloatingWindows`（注意 `IsPcWindow()` 分支旁路）、无硬件背书帧哈希原语与可信可见性证明原语 | `3D` 安全主权与硬件信任根 | 五条全局护栏 `SG-1..SG-5` 恒高于兼容性；`disableKeyguard`、`DisplayHash`、`TrustedPresentation`、桌面接管强制 `TEMPLATE_F` 显式拒收 |

---

## 20.2 WMS 15 项全量实证矩阵（$W_{15}$：`v2.0.0` 盲区暴露 $\to$ `v3.0.0` `15/15 FULL_FIT`）

在 `nanhai_language` 从 `v2.0.0` 演进至 `v3.0.0` 的实证闭环中，WMS 15 项差异（`NH-SRS-WMS-15-v3.0` 与 `NH-SDS-WMS-15-v3.0`，零删项）充当了检验形式化桥接语言与 `bridge_lint.py` 机械校验器的第一块“试金石”。

静态审计显示：在 `v2.0.0` 规范下，15 项中仅有 5 项（`33.3%`）一次性 `FULL_FIT`，8 项（`53.3%`）为 `PARTIAL_FIT`，2 项（`13.3%`：`W3-02`、`W3-09`）遭遇 `DEFINITION_GAP`，并由 7 组 `bridge_lint.py` 实测抽检直接戳穿了三项 P0 级定义/工具盲区（缺非安全 `X3/Z1` 模板 `TEMPLATE_G`；`TEMPLATE_C` 锁死 `T1` 阻断 `W4-03` 声明 `T2` 安全页退让；`CASE-3C` 证实 `bridge_lint.py` 漏拦 `W3-03` 缺失 `callingUid` 鉴权） `[LOCAL_TREE_VERIFIED]`。

按盲区清单完成 `v3.0.0` 升级（新增 `TEMPLATE_G`、扩展 `TEMPLATE_C` 支持 `T1|T2` 与 `TEMPLATE_A` 支持 `Y1|Y3`、独立升格 `P-13` 并封禁历史弃用别名、落地 Rule 5 `RULE5_CALLING_UID_AUTH`、新增 `slice_group` 与 `hardware_sensitive` 字段及 12 组对抗反例 `A01..A12`）后，经 `bridge_lint.py --selftest` 复检，全部 15 项（展开为 19 个允许/拒收切片）达到 **100% `FULL_FIT`（`POS-08 PASS` / `NEG-17 PASS`）** `[LOCAL_TREE_VERIFIED]`。

### 20.2.1 WMS 15 项四维坐标、护栏与状态总账（零删项）

> **全局安全主权护栏说明**：下表绑定 `SG-1`（锁屏通讯用途门）、`SG-2`（无障碍最小能力门）、`SG-3`（虚拟屏逐帧授权门）、`SG-4`（提示代理来源门）、`SG-5`（浮窗安全页同步撤销与多形态门），严格独立于验证层 7 道门禁 `G1..G7`。下表“静态契约状态”对应 `bridge_lint.py v3.0.0` 机检结果；“真机状态”严格遵循证据单调性，维持 `UNVERIFIED`（参考实现自述正例仅作静态索引，不冒充独立复验）。

| 差异 ID / SRS 编号 | 场景名称 | `v3.0.0` 精确 `(X,Y,Z,T)` 与模板（含混合切片拆分） | 主导模式 (`P-*`) 与惯用法 (`HB-*`) | 硬件敏感性 (`hardware_sensitive`) | 绑定护栏 | 静态契约 / 真机状态 |
|---|---|---|---|---|---|---|
| `W4-01a` / `REQ-WMS-W4-01A` | 常规悬浮窗 | `(X2, Y3\|Y4, Z2, T2)` · `TEMPLATE_E`（`TRACK_C`） | `P-12, P-02, P-05` · `HB-01,02,04,10,12` | `false` | `SG-5` | `FULL_FIT` (`verified`) / `UNVERIFIED` |
| `W4-01b` / `REQ-WMS-W4-01B` | 特权后台悬浮窗 | 双切片：允 `(X2,Y3,Z2,T2)` `TEMPLATE_E` ＋ 拒 `(X3,Y1,Z3,T0)` `TEMPLATE_F` | `P-11, P-12, P-06, P-08, P-10.S1` · `HB-02,04,06,12` | `false` | `SG-1, SG-4, SG-5` | `FULL_FIT` (`verified`) / `UNVERIFIED` |
| `W4-02` / `REQ-WMS-W4-02` | 桌面 / 锁屏接管 | 三切片：桌面撤锁 `F` ＋ 锁屏上显 `F` ＋ 无障碍窄门 `(X2,Y3,Z2,T2)` `E` | `P-08, P-10.S1, P-11, P-12, P-04` · `HB-02,04,06,12` | `false` | `SG-1, SG-2` | `FULL_FIT` (`verified`) / `UNVERIFIED` |
| `W4-03` / `REQ-WMS-W4-03` | 媒体子窗层级反转 | **`(X2, Y1, Z1, T2)`** · `TEMPLATE_C`（`TRACK_B`，0 补丁） | **`P-03.S1`**, `P-03, P-04.S1` · `HB-03,08,12` | **`true`** | `SG-5`, 资源回收 | `FULL_FIT` (`verified`) / `UNVERIFIED` |
| `W4-04` / `REQ-WMS-W4-04` | 虚拟屏投屏 | `(X2, Y3\|Y4, Z2, T2)` · `TEMPLATE_E`（`TRACK_C`） | `P-12, P-04.S1, P-08` · `HB-04,06,08,12` | **`true`** | `SG-3` | `FULL_FIT` (`verified`) / `UNVERIFIED` |
| `W3-01` / `REQ-WMS-W3-01` | 后台文字 Toast 丢失 | `(X2, Y3, Z2, T2)` · `TEMPLATE_E`（`TRACK_B`） | `P-06, P-11, P-10.S1` · `HB-02,04,06,12` | `false` | `SG-4` | `FULL_FIT` (`verified`) / `UNVERIFIED` |
| `W3-02` / `REQ-WMS-W3-02` | 切走应用 Toast 消失 | `(X3, Y1, Z1, T0)` · `TEMPLATE_G`（显式差异接受） | `P-10.S1, P-06` · `HB-02,12` | `false` | `SG-4` | `FULL_FIT` (`verified`) / `UNVERIFIED` |
| `W3-03` / `REQ-WMS-W3-03` | 脱离主窗挂窗 / 嵌入式窗口 | `(X2, Y2, Z2, T2)` · `TEMPLATE_D`（`TRACK_C`，0 补丁） | **`P-07.S1`, `P-13`**, `P-01` · `HB-03,04,07,08,11,12` | `false` | `SG-2, SG-3, SG-5` | `FULL_FIT` (`verified`) / `UNVERIFIED` |
| `W3-04` / `REQ-WMS-W3-04` | 可信可见性证明 | 双切片：拒 `(X3,Y1,Z3,T0)` `F` ＋ 近似 `(X2,Y3,Z1,T1)` `B` | `P-08, P-10.S1, P-04, P-05` · `HB-02,04,12` | `false` | 防伪造背书 | `FULL_FIT` (`verified`) / `UNVERIFIED` |
| `W3-05` / `REQ-WMS-W3-05` | 防篡改指纹认证 / DisplayHash | `(X3, Y1, Z3, T0)` · `TEMPLATE_F`（前置证伪） | `P-08, P-10.S1` · `HB-02,12` | **`true`** | 硬件信任根 | `FULL_FIT` (`verified`) / `UNVERIFIED` |
| `W3-06` / `REQ-WMS-W3-06` | 锁屏编程解锁 | 双切片：窄门 `(X2,Y3,Z2,T2)` `E` ＋ 撤锁拒收 `(X3,Y1,Z3,T0)` `F` | `P-11, P-05, P-08, P-10.S1` · `HB-02,06,12` | `false` | `SG-1` | `FULL_FIT` (`verified`) / `UNVERIFIED` |
| `W3-07` / `REQ-WMS-W3-07` | 边缘手势排除区 | `(X2, Y3, Z2, T2)` · `TEMPLATE_E`（`TRACK_B`） | `P-12, P-04` · `HB-02,04,11,12` | `false` | 返回可达性 | `FULL_FIT` (`verified`) / `UNVERIFIED` |
| `W3-08` / `REQ-WMS-W3-08` | 壁纸视差动效 | 双切片：应用内 `(X2,Y1,Z1,T1)` `C` ＋ 系统拒收 `(X3,Y1,Z1,T0)` `G` | `P-04, P-03, P-10.S1` · `HB-02,08,12` | `false` | 桌面零污染 | `FULL_FIT` (`verified`) / `UNVERIFIED` |
| `W3-09` / `REQ-WMS-W3-09` | 跨任务自定义转场 | 双切片：任务内 `(X2,Y1,Z1,T2)` `C` ＋ 跨任务接受 `(X3,Y1,Z1,T0)` `G` | `P-03, P-11, P-10.S1` · `HB-02,08,11,12` | `false` | 敏感快照防泄 | `FULL_FIT` (`verified`) / `UNVERIFIED` |
| `W3-10` / `REQ-WMS-W3-10` | 快捷键与窗口诊断 | 双切片：系统拒收 `(X3,Y1,Z3,T0)` `F` ＋ 自诊断 `(X1,Y1,Z1,T0)` `A` | `P-08, P-10.S1, P-03, P-11` · `HB-02,12` | `false` | 系统输入主权 | `FULL_FIT` (`verified`) / `UNVERIFIED` |

---

## 20.3 五大核心技术切面源码级深剖

### 20.3.1 `W3-03` 跨进程嵌入式窗口：`callingUid` Rule 5 硬门与 `SurfaceSyncGroup` TTL 闭合

在缺失 AOSP `system_server`（WMS + SurfaceFlinger + InputDispatcher）全局视角下，Android 应用通过 `SurfaceControlViewHost` / `SurfacePackage` 与 `SurfaceSyncGroup` 实现的跨进程嵌入式视图（如输入法候选区、广告/卡片远程渲染、跨进程 Web/媒体嵌入）无法依赖宿主 `SceneBoard` 直接完成跨 UID 子窗收养。源码审计核实，参考实现通过 **拥有方（Owner）与宿主方（Host）之间的私有双向 Binder 协作**（`P-07.S1` + `P-13` + `HB-07`）在不修改任何 OH WMS 代码的前提下完成了正向链路 `[LOCAL_TREE_VERIFIED]`：

1. **魔数信封导出与 RS 跨进程节点收养**：
   - 拥有方侧 `surfacecontrol_bridge.cpp` 的 `ExportRootLocked` 要求导出根满足 `!l->isWindow && l->parent == nullptr`，创建 `OH_LAYER_NODE_GROUP` 节点，并在 `SC_nativeWriteToParcel` 中写入 32 位定界魔数 `'OSCP'`（`0x4F534350`）、版本 `1`、RS `nodeId` 与 `EmbeddedWindowExport` Binder 令牌；
   - 宿主方 `SC_nativeReadFromParcel` 校验魔数（失配立即回退 `Parcel` 游标防错位），构造 `LayerType::kRemote` 图层，在 `EnsureNode` 中建立外层裁剪壳 `OH_LAYER_NODE_CLIP_GROUP` 与内层分组，调用 `oh_layer_set_foreign_child` $\to$ `oh_shim::OhRsAddChild` 跨 PID 挂载拥有方节点；
   - 跨进程停放事务 `SurfaceControl.Transaction` 通过 `SC_nativeWriteTransactionToParcel` 写入魔数 `'OTXP'`（`0x4F545850`）与 `ParkedTransaction` 令牌，由宿主合并 `apply()` 时回调拥有方 `EX_nativeApplyParked` 执行；输入则由 `EmbeddedWindowExport.grantInputChannel` 创建本地 `InputChannel` socketpair，交由宿主 `EmbeddedWindowHost`（分配起始于 `0x40000000` 的独立 `embId` 空间）在 `OHInputBridge::hitEmbeddedLocked` 中按裁剪框与热区命中并平移坐标转发 `[LOCAL_TREE_VERIFIED]`。
2. **红队独立审计戳穿的两项阻断级安全/可靠性缺陷**：
   - **阻断缺陷 1（缺失 `callingUid` 三方身份鉴权）**：静态源码审查发现，`EmbeddedWindowExport.java` 中的 `attachHost` / `setRootHidden` 以及 `ParkedTransaction` 的 `TRANSACTION_apply` / `discard` 仅校验了 Binder 接口描述符与一次性清零，**未执行 `Binder.getCallingUid()` 与归属关系校验**！此外，在 `nanhai_language v2.0.0` 下执行 `bridge_lint.py` 抽检 `CASE-3C`（刻意删掉 `UNEXPECTED_UID` 测试且 `permissions: []`），校验器竟然返回 `rc=0` 漏拦放行 `[LOCAL_TREE_VERIFIED]`；
   - **阻断缺陷 2（`SurfaceSyncGroupController.sGroups` 缺超时与死亡回收）**：虽然 `markSyncGroupReady` 正确校验了 `d.owningUid == Binder.getCallingUid()`，但 `sGroups` 仅在 `markSyncGroupReady` 正常到达路径调用 `remove`，**既无有限 TTL 超时回收，也无拥有方/宿主方/完成监听者的 `linkToDeath` 清理**；同时 OH 宿主侧 `scene_session_manager.cpp:4730-4732` 对跨进程子会话父销毁仅发 `Notify` 不执行 `Destroy` `[LOCAL_TREE_VERIFIED]`。
3. **`v3.0.0` 形式化闭合修复方案（`P-13` 统一三方身份模型 + Rule 5 + 6 类资源联合清理）**：
   - **统一三方身份鉴权律（`P-13` & `P-07.S1`）**：全部跨进程记录强制绑定五元组 `(owningUid, expectedHostUid, userId, displayId, generation)`。拥有者操作（建组/提交/取消）首行强检 `callingUid == owningUid`；宿主委派入口（`attachHost`、`setRootHidden`、`ParkedTransaction.apply`）首行强检 `callingUid == expectedHostUid && callingUserId == userId && txGeneration == currentGeneration`；任何第三方越权调用确定性抛 `SecurityException` 且零副作用，并由 `bridge_lint.py` **Rule 5** 机械拦截（`NEG-17` 实测返回 `rc=31 RULE5_CALLING_UID_AUTH`） `[LOCAL_TREE_VERIFIED]`；
   - **`SurfaceSyncGroup` 3000ms TTL 与 6 类资源联合死亡回收**：为 `SyncGroupRecord { token, owningUid, deadlineMs, deathRecipient }` 强制绑定 `3000 ms` 有限超时上限，并向 owner/host/listener 三方注册 `linkToDeath`；任一方死亡或超时触发 **6 类资源统一联合清理**（① Java 会话/静态 Map；② Binder `DeathRecipient`；③ `InputChannel`；④ RenderService `oh_layer_node`；⑤ GPU Buffer/Release Fence；⑥ `SurfaceSyncGroup`），且全部跨进程回调严格执行 `HB-11` 锁外排空回放防重入死锁 `[LOCAL_TREE_VERIFIED]`；
   - **显式非原子残差披露**：因 `blast_buffer_queue_bridge.cpp` 中 `BBQ_nativeSyncNextTransaction` 恒返 `JNI_FALSE` 且 `relayout` 恒返 `syncSeqId = 0`，跨进程同步回调可正常闭环，但宿主与嵌入窗口帧提交存在**最多 1 帧非原子错位窗口**；必须在契约中显式声明此残差，严禁将其包装为系统级原子帧同步，更绝不可与 `W3-05`（硬件信任根 `DisplayHash`）混淆 `[LOCAL_TREE_VERIFIED]`。

```mermaid
sequenceDiagram
    participant Owner as "拥有方进程 Owner (SurfaceControlViewHost)"
    participant SyncCtl as "SurfaceSyncGroupController (P-13 根同步组)"
    participant Host as "宿主进程 Host (SurfaceView / OHInputBridge)"
    participant Rogue as "恶意第三方进程 Rogue (UID 越权)"

    Owner->>Owner: "1. ExportRootLocked 创建 RS Group + 写入 'OSCP' 魔数 Parcel"
    Owner->>Host: "2. 移交 SurfacePackage (绑定 owningUid/expectedHostUid/generation)"
    Rogue->>Owner: "3. [G3 越权注入] 尝试调用 attachHost / setRootHidden / ParkedTx.apply"
    Owner-->>Rogue: "4. Rule 5 强检 callingUid != expectedHostUid -> SecurityException (零副作用)"
    Host->>Owner: "5. 合法 Host 调用 attachHost (身份与 generation 校验通过)"
    Owner->>SyncCtl: "6. joinLocal 注册 SyncGroupRecord (绑定 3000ms TTL + 三方 linkToDeath)"
    Host->>Owner: "7. apply() 触发 'OTXP' ParkedTransaction 回调 + 宿主输入命中转发"
    alt "3000ms 内完成同步"
        Owner->>SyncCtl: "8a. markSyncGroupReady (校验 callingUid == owningUid)"
        SyncCtl-->>Host: "9a. 锁外派发完成回调 (显式披露 <=1 帧非原子残差)"
    else "TTL 超时 / 任一方 SIGKILL / 切入安全页"
        SyncCtl->>SyncCtl: "8b. 触发超时/死亡回调 -> 原子移除 sGroups"
        SyncCtl-->>Host: "9b. 联合回收 6 类资源 (Map/Binder/InputChannel/RS/Fence/SyncGroup)"
    end
```

### 20.3.2 `W4-03` 媒体子窗负 `z-order` 硬件挖洞、`T2` 安全页摘除与模式正交廓清

Android 音视频播放器、相机预览与游戏常将 `SurfaceView` / `TYPE_APPLICATION_MEDIA` 子窗置于相对父窗 `z-order = -2` 或 `-1` 的位置，使父窗透明区域透出底层视频，而父窗播放按钮与弹幕覆盖其上并正常响应点击。OpenHarmony 7.0 `SceneBoard` 的公共子会话不支持低于父会话的负 `z-order` 排序，且坚持 0 OHOS WMS 补丁意味着绝不修改 Rosen 公共 Z 序规则 `[LOCAL_TREE_VERIFIED]`。

1. **父窗私有渲染树硬件挖洞（`P-03.S1` + `HB-08`）**：
   - 在 `surfacecontrol_bridge.cpp` 的 `Traverse` / `Recompute` 展平管线中，桥接层沿真实父链按 AOSP 层序（`z < 0` 子层 $\to$ 自身内容 $\to$ `z >= 0` 子层）预计算相对层级 `rel = i - self`；当满足 `isWindow && l->type == LayerType::kBuffer && rel < 0` 时，置位 `OhLayerProps.hwBelow = 1`；
   - 在 `oh_scene_session_client.cpp` 的 `oh_layer_place_under` 中，依据 `hwBelow = 1` 调用 `oh_shim::OhRsSetHardwareEnabled(n->nodeId, 1, 2 /* SelfDrawingNodeType::XCOM */)`，通知宿主 `RenderService` 将该缓冲节点作为 XComponent 硬件自绘制层处理，自动在上方父窗内容（`positionZ = 0`）中按矩形边界硬件挖洞，不创建任何 OH 公共子会话，从而完全不触碰公共窗口排序 `[LOCAL_TREE_VERIFIED]`。
2. **由 `CASE-1B` 暴露的 `T2` 安全页与父窗断联同步摘除律**：
   - 宿主源码核查证实：`scene_session_manager.cpp:4722-4734` 的父窗 `Disconnect` 清理路径仅回收 OH 公共子会话，**不会自动清理桥接层直接向 RS 创建的 `oh_layer_node`**；与此同时，当系统切入支付、密码或锁屏等安全页时，若仅凭基础 `(X2, Y1, Z1, T1)` 状态机运行，底层的硬件自绘制媒体层极易残留上一帧画面或延迟释放显存；
   - 在 `v2.0.0` 下，将 `W4-03` 升格至 `(X2, Y1, Z1, T2)` 会触发 `CASE-1B` 报错（`TEMPLATE_MISMATCH`）。`v3.0.0` 将 `TEMPLATE_C` 正式扩展为 `(X2, Y1, Z1, T1|T2)` 并建立**模式驱动最小 `T2` 强制律**：凡选用 `P-03 / P-03.S1 / P-04.S1` 者必须强制声明 `T2` 且配齐 `SECURITY_PAGE_SWITCH` G7 用例。工程状态机 `OhLayerNode { CREATED | ATTACHED | DETACHED | RELEASED }` 在父窗 `onDisconnect`、销毁或安全页切入时，**同步执行 `oh_layer_detach` + 等待并归还 GPU release fence + `oh_layer_destroy`**，并叠加 `HB-08` 资源硬顶（输出环 `kRing = 4`、纹理导入缓存 LRU 硬顶 `kImportCap = 32`） `[LOCAL_TREE_VERIFIED]`。
3. **单进程负 `z-order` 嵌入（`P-03.S1`）与跨进程宿主嵌入协调（`P-13` / `P-07.S1`）的正交界分**：
   - 在架构演进中须严格区分两个正交机制：**单进程父窗内负 `z-order` 媒体挖洞**归属 **`P-03.S1`**（坐标 `(X2, Y1, Z1, T2)`，不跨应用 UID 边界，面向 `W4-03`）；而当媒体或嵌入式图层需要跨越应用进程 UID 边界挂接至宿主进程时，则必须实施正交三模式组合——由 **`P-07.S1`** 负责跨进程父子收养与私链传输、由 **`P-13`** 负责拥有者驻留跨进程事务同步组协调（正式替代已封禁的历史别名，坐标 `(X2, Y2, Z2, T2)`，面向 `W3-03`）、再在拥有者渲染子树内由 **`P-03.S1`** 负责负 `z-order` 硬件挖洞，并强制叠加三方 UID 鉴权（Rule 5）与 `3000 ms` TTL 回收，绝不可将单进程挖洞能力无鉴权外推至跨应用负层级嵌入 `[LOCAL_TREE_VERIFIED]` `[AXIOMATIC_PROOF]`。

### 20.3.3 `W4-01a/b` 悬浮窗双切片与几何、密度、旋转、热区契约

1. **`W4-01a`（常规悬浮窗）与 `IsPcWindow()` 安全页旁路反例**：
   - 源码核查证实：`WindowSessionAdapter.java:2010-2098` 当前严格复现 AOSP `PhoneWindowManager.checkAddPermission`，但由于 OpenHarmony `WINDOW_TYPE_FLOAT` 需要普通应用不可持有的 `system_basic` 权限 `ohos.permission.SYSTEM_FLOAT_WINDOW`，当前桥接层诚实记录 `[NO-EQUIV]` 并返回 `ADD_PERMISSION_DENIED`（`-8`） `[LOCAL_TREE_VERIFIED]`；
   - 面向未来合法常规悬浮窗窄切片（翻译球/歌词小窗），设计采用 `P-12 + P-02 + P-05`（`(X2, Y3|Y4, Z2, T2)`，`TRACK_C`）：引入适配层 `OverlayConsentLedger` 默认关闭授权与短租约状态机 `OverlayLeaseRecord { REVOKED | GRANTED | ACTIVE | SUSPENDED_SECURE }`。最致命的宿主侧陷阱已被源码实证捕获：OpenHarmony `scene_session_manager.cpp:17671-17674` 中 `HideNonSecureFloatingWindows` 在检测到 `IsPcWindow()` 时**直接 `return`**！因此，依据全局护栏 **SG-5**，常规悬浮窗在未单独完成 PC 形态安全页退让闭环前，必须在 `non_claims` 中显式排除 `PC` 形态并在运行期强制禁用，同时安全页回调必须绕过任何装饰态迟滞防抖窗口零延迟切换至 `SUSPENDED_SECURE` `[LOCAL_TREE_VERIFIED]`。
2. **`W4-01b`（特权后台悬浮窗）严格双切片拆分**：
   - 将真实来电号码提示/锁屏受控接听剥离为允许切片 `REQ-WMS-W4-01B-ALLOW`（`TEMPLATE_E`，经 `CallLiveViewBridge` + `HB-06` 对接宿主 LiveView / VoIP SA，校验 `ringVerified` 与锁屏正文脱敏 `SG-1`/`SG-4`）；将支付遮挡、无归属后台强弹、仿冒系统窗口（`TYPE_SYSTEM_ERROR` / `TYPE_KEYGUARD_DIALOG`）划入永久拒收切片 `REQ-WMS-W4-01B-DENY`（`TEMPLATE_F`，恒返 `ADD_INVALID_TYPE`） `[LOCAL_TREE_VERIFIED]`。
3. **几何、密度、旋转与热区映射契约**：
   - `WindowManagerAdapter` 将 `getInitialDisplaySize/Density` 与 `getBaseDisplaySize/Density` 路由至 `DisplayManagerAdapter` 投影 OH 物理与逻辑参数；对 `setForcedDisplaySize/Density` 等写系统设置的特权接口按 AOSP 语义抛 `SecurityException`（`WRITE_SECURE_SETTINGS`）；
   - 旋转监听 `watchRotation` / `removeRotationWatcher` 维护绑定 `linkToDeath` 的观察者表并由 `onDisplayRotationMaybeChanged` 驱动，而 `registerProposedRotationListener` 诚实标注 `[PARTIAL]`（传感器前瞻旋转未接入前返回已应用旋转）；
   - 输入可触摸区域通过 `WindowSessionAdapter.updateInputTruth` 整合 `touchableInsets` 并扣除 `tapExcludeRegion`；当矩形数超过 OH MMI 硬上限 `OH_MAX_HOT_AREAS = 50` 时，`hotRectsOf` 原样下发前 49 个矩形并将第 50 个及之后全部合并为单个外接并集矩形——遵循“宁可保守多收点击、绝不静默漏点”的交互保真原则 `[LOCAL_TREE_VERIFIED]`。

### 20.3.4 `W3-07` 边缘手势排除区与焦点/IME 交互仲裁

1. **局部矩形排除 vs. 整窗异步开关失配**：
   - AOSP `View.setSystemGestureExclusionRects` 允许视图声明屏幕左右边缘的局部矩形以防游戏摇杆或画板拖动误触系统侧滑返回；源码检索核实 OpenHarmony 全仓无局部矩形手势排除 API，仅在 `window.h:4774` 提供整窗级 `SetGestureBackEnabled`，且 `scene_session_manager.cpp:7040` 显示其为 `PostTask` 异步执行、`:10036` 仅回调系统侧而无应用侧生效确认，仅在窗口 `Disconnect`（`:878-884`）时强制复位 `isEnableGestureBack_ = true` `[LOCAL_TREE_VERIFIED]`；
   - 因此 `W3-07` 的规范设计（`(X2, Y3, Z2, T2)`，`TEMPLATE_E`，`P-12 + P-04`）绝不尝试修改宿主 MMI 全局手势热区，而是构造 `GestureExclusionLeaseManager` 维护 `GestureLease { token, ohSessionId, generation, isFullscreenEligible, expiresAtMs, state: ENABLED | SUPPRESSED_LEASED }`：仅对全屏游戏/专业绘图等明确冲突场景签发焦点绑定的限时短租约，引入单调序号防止 `PostTask` 乱序覆盖，并在失焦、退全屏、租约超时或进程崩溃时由 watchdog 自动恢复系统侧滑（预算 $\le 500\text{ ms}$），同时强制应用保留可见替代返回路径并显式披露非全屏局部矩形近似残差 `[LOCAL_TREE_VERIFIED]`。
2. **焦点仲裁与 IME/避让区边界**：
   - 在跨进程嵌入式窗口与普通子窗并存时，焦点仲裁由 `OHInputBridge::applyEmbeddedFocusLocked` 校验目标 `focusable`（不可聚焦直接拒收夺焦），按序向旧持有者派发 `FocusEvent(false)`、向新持有者派发 `FocusEvent(true)`，并在远端几何尚未就位时暂存 `pendingFocus_` 待 `setRemoteGeometry` 到达后补发（`HB-11` 异步就位排空），按键与 Back 键经 `keyTarget(sessionId)` 精确投递至当前焦点持有者；
   - 对于 `WindowSessionAdapter.setInsets` 中的 `contentInsets`/`visibleInsets` 与 `reportKeepClearAreasChanged`，因 OH 普通应用无法反向为其他系统窗口声明全局避让区，桥接层诚实记录 `[NO-EQUIV]`，由宿主自身 IME 与避让区系统权威驱动软键盘布局 `[LOCAL_TREE_VERIFIED]`。

### 20.3.5 原生共享 `Surface` 消除双合成器税与 GPU 岛 `hardware_sensitive: true` 边界

从 $\mathcal{Q}_3$ 性能第一性原理出发，传统范式 IV/V 的跨 OS 图形管线需经历两轮独立的客户端提交与 VSync 合成：

$$T_{\text{dual-comp}} \;=\; T_{\text{app\_render}} + T_{\text{guest\_SF\_comp}} + T_{\text{bridge\_copy/enc}} + T_{\text{host\_comp}} + \Delta_{\text{vsync\_phase}}$$

其中 $T_{\text{guest\_SF\_comp}} + \Delta_{\text{vsync\_phase}}$ 引入至少 1–2 个额外帧周期的端到端触控—显示延迟（Motion-to-Photon Latency）以及双倍帧缓冲显存与 GPU 带宽功耗 `[AXIOMATIC_PROOF]`。

在范式 VI 中，`SurfaceControl` / `BLASTBufferQueue` 直接映射为 OpenHarmony `RenderService` 的原生 `SurfaceNode` 缓冲队列（`oh_layer_submit_buffer` 队列深度 `kNdkQueueSize = 8`，首次提交先 `producer->Connect()` 建立 `connectedPid_` 并注册 `OnReleaseFuncWithSequenceAndFence`，随后以 `bufferId` 缓存 `SurfaceBuffer` 执行 `AttachAndFlushBuffer` / `FlushBuffer` 零拷贝提交 `dmabuf`、色域 `SetSurfaceBufferColorGamut` 与 HDR 静态元数据），将上述链路压缩为单合成器直通路径 $T_{\text{single-comp}} = T_{\text{app\_render}} + T_{\text{host\_RS\_comp}}$，从物理结构上消除第二套 `SurfaceFlinger` 进程与二次合成带宽税 `[LOCAL_TREE_VERIFIED]` `[AXIOMATIC_PROOF]`。

与此同时，针对宿主 `RenderService` 缺失的逐层 LUT（`ASurfaceTransaction_setLuts`，最多 `kMaxLuts = 4`）与扩展亮度转 BT.2020 PQ，桥接层在 `ndk_composition_pass.cpp` 中构建了专用离屏补齐线程 `oh-ndk-compose`：运行时经 `HB-06` `dlopen("libEGL.so")` / `libGLESv2.so` 导入 `'OHGB'` 缓冲，以 ES 3.0 着色器完成转换并写入 `kRing = 4` 输出环；若 GL/导入不可用，安全回退至原始缓冲提交而不崩溃。也正因该链路强耦合于 `EGL_NATIVE_BUFFER_OHOS`、硬件自绘制 `XCOM` 挖洞、GPU 缓存环与厂商驱动栈（`V-GPU-MALI` vs. `V-GPU-ADRENO`），三元边界公设 B3 强制要求将 **`W4-03`、`W4-04`、`W3-05`** 明确标记为 **`hardware_sensitive: true`**，实行“按物理芯片与 GPU 驱动栈独立构建、独立取证、独立归档，严禁跨驱动栈继承真机证明”的铁律 `[LOCAL_TREE_VERIFIED]`。

```mermaid
flowchart TB
    subgraph LogicPlane["硬件无关窗口逻辑与安全契约层 (hardware_sensitive: false, 12/15 项)"]
        WSA["WindowSessionAdapter / WindowManagerAdapter\n(0 OHOS WMS 补丁 / SG-1..SG-5 守卫)"]
        W303["W3-03 跨进程嵌入\n(P-07.S1 + P-13 三方UID + 3000ms TTL)"]
        W307["W3-07 手势限时租约\n(GestureExclusionLeaseManager)"]
        W401["W4-01a/b & W3-06 门禁\n(OverlayLease + ScreenLock SA3704)"]
        Refuse["W3-04 / W3-05 / W4-02 负空间\n(TEMPLATE_F / TEMPLATE_G 显式拒收)"]
    end

    subgraph RenderPlane["原生共享 Surface 直通与硬件敏感 GPU 岛 (hardware_sensitive: true: W4-03/W4-04/W3-05)"]
        SCBridge["surfacecontrol_bridge.cpp\n(展平层树 + 相对 Z 归一化)"]
        OhLayer["oh_layer_node / oh_layer_submit_buffer\n(kNdkQueueSize=8 / XCOM 负Z挖洞 / T2 同步摘除)"]
        NdkPass["ndk_composition_pass.cpp\n(kRing=4 / kImportCap=32 LRU / LUT+HDR 补齐)"]
        GPUIsland["设备专属 GPU 驱动岛\n(V-GPU-MALI / V-GPU-ADRENO 独立取证)"]
    end

    subgraph HostOH["OpenHarmony 7.0.0.39 原生底座 (0 源码补丁)"]
        SceneBoard["SceneBoard / SceneSessionManager"]
        Rosen["RenderService (单合成器直通)"]
        MMI["MMI 输入子系统 (<=50 热区折叠)"]
    end

    WSA --> W303
    WSA --> W307
    WSA --> W401
    WSA --> Refuse
    W303 --> SCBridge
    SCBridge --> OhLayer
    OhLayer --> NdkPass
    NdkPass --> GPUIsland
    OhLayer -->|"dmabuf 零拷贝 + Release Fence"| Rosen
    WSA -->|"官方客户端契约"| SceneBoard
    W307 -->|"SetGestureBackEnabled + Watchdog"| SceneBoard
    W303 -->|"OHInputBridge 命中转发"| MMI
```

---

## 20.4 $\mathcal{S}_2$ 六大正交维度检核矩阵（$\mathcal{Q}_1$–$\mathcal{Q}_6$）

| 正交维度 | $\mathcal{S}_2$ 核心检核问题 | 关键桥接机制与源码/规范锚点 | 量化验收判据与证据状态 |
|---|---|---|---|
| **$\mathcal{Q}_1$ 功能与语义保真** | 15 项 WMS 差异的允许面、降级残差与拒收面是否全分区零黑洞？ | 15/15 项（19 切片）全覆盖 `WMS-SRS` $\leftrightarrow$ `WMS-SDS`；`W4-01a/b` 常规与特权悬浮窗双切片、`WindowManager` 几何/密度/旋转与 50 热区并集折叠；`W3-07` 边缘手势排除区整窗限时抑制 + 替代返回；`W3-02`/`W3-09` 显式 `TEMPLATE_G` 差异接受；显式披露 `W3-03` $\le 1$ 帧非原子残差 `[LOCAL_TREE_VERIFIED]` | `bridge_lint.py` 15/15 `FULL_FIT`（`verified`）；双神谕真机像素/输入/行为偏差数（`HB-12` `EmbedProbe` / `NdkScProbe` / `SysRefuseProbe` / `KeyguardProbe`）：`source_only`, `UNVERIFIED` |
| **$\mathcal{Q}_2$ 安全主权与信任边界** | 跨窗口越权、安全页遮挡、锁屏撤锁与硬件信任根伪造是否 100% 阻断？ | 五条全局护栏 `SG-1..SG-5`；`W3-03` `P-13` 三方身份模型 + Rule 5（`NEG-17` `rc=31` 硬拦截）；`W3-05` `DisplayHash` 与 `W3-04` `TrustedPresentation` 及 `W4-02` 桌面接管恒走 `TEMPLATE_F`；`W4-01a` `non_claims` 显式排除 `PC` 形态 `[LOCAL_TREE_VERIFIED]` | G3$\leftrightarrow$G7 越权注入拦截率 $= 100\%$；`SG-5` 安全页退让延迟预算 $\le 50\text{ ms}$；`W3-05`/`W3-10` 拒收响应 $\le 10\text{ ms}$；宿主新增提权边 $= 0$（静态 `verified`，真机注入 `UNVERIFIED`） |
| **$\mathcal{Q}_3$ 性能、资源与功耗** | 单合成器直通是否消除双合成器税？显存与帧提交是否受硬上限约束？ | 原生共享 `Surface` 直通 `RenderService`（`kNdkQueueSize=8` 零拷贝 `dmabuf`）；`HB-08` 硬上限（输出环 `kRing=4`、纹理导入 LRU `kImportCap=32`）；拒绝槽位耗尽静默覆盖（返回 `-1`）；`BLASTBufferQueue` 按帧合并事务 `[LOCAL_TREE_VERIFIED]` | 60/120Hz 掉帧率（Jank）、P99 触控—显示延迟、GPU 显存稳态增量与单窗 PSS 均为**待实机标定项（Measurement Slot）**，须同机三组对照标定 |
| **$\mathcal{Q}_4$ 可靠性、故障隔离与恢复** | 父窗断联、拥有方/宿主方骤死、同步永不就绪或安全页切换是否零泄漏、零僵尸窗？ | 统一 **6 类资源联合死亡回收**（Java Map / Binder / `InputChannel` / RS 节点 / GPU Fence / `SurfaceSyncGroup`）；`W3-03` `3000 ms` TTL；`W4-03` `T2` 同步 `oh_layer_detach` + 归还 release fence；`W3-07` 失焦/超时 watchdog 恢复；`HB-11` 锁外派发防重入死锁 `[LOCAL_TREE_VERIFIED]` | `SIGKILL` 后宿主窗口树/显示列表/RS 节点残留 $= 0$（回收预算 $\le 2000\text{ ms}$）；崩溃率 $= 0$、ANR 率 $= 0$；`W4-04` 敏感页黑帧停帧 $\le 1$ 帧周期（`source_only`, `UNVERIFIED`） |
| **$\mathcal{Q}_5$ 演进性、宿主侵入度与维护成本** | 宿主 `foundation/window/` 是否真正保持 0 补丁？新特性是否具备 Kill-Switch？ | 全仓补丁审计核实 `window_manager` / `SceneBoard` 补丁数 $= 0$（旧 `libwms` 补丁已整体退役）；15 项关键窄切片均设计独立 `persist.bridge.*` Kill-Switch；所有 `Y1/Y3` 零补丁切片可直接编入 `TRACK_B` 批量列车 `[LOCAL_TREE_VERIFIED]` | `foundation/window/` 补丁行数 $= 0$（源码树审计 `LOCAL_TREE_VERIFIED`）；各切片独立回退率 $= 100\%$；原生桌面零回归三组实测 `UNVERIFIED` |
| **$\mathcal{Q}_6$ 契约泛化与硬件可移植性** | 12 项硬件无关窗口逻辑与 3 项 GPU 硬件敏感切面是否清晰剥离？ | 零包名特判；12/15 项标记 `hardware_sensitive: false` 满足条件硬件可移植；`W4-03`、`W4-04`、`W3-05` 显式标记 `hardware_sensitive: true`，按 `V-GPU-MALI` 与 `V-GPU-ADRENO` 独立构建、独立取证、禁止跨栈继承证明 `[LOCAL_TREE_VERIFIED]` | 硬编码包名数 $= 0$；跨驱动栈独立取证合规率 $= 100\%$（Schema 校验 `verified`；双芯留出 APK 队列实测 `UNVERIFIED`） |

---

## 20.5 四重完备性证据链（$\mathbf{R} \to \mathbf{D} \to \mathbf{I} \to \mathbf{V}$）

| 完备性支柱 | 核心覆盖与关键产出 | 当前真源锚点 | 证据分级与诚实状态 |
|---|---|---|---|
| **$\mathbf{R}$ 需求完备（SRS）** | 完整定义 `REQ-WMS-W4-01A` 至 `REQ-WMS-W3-10` 共 15 项纯 WHAT 规格，零实现污染；固化 `SG-1..SG-5` 五条全局安全护栏、NFR 硬预算及三元边界与 `hardware_sensitive` 显式剥离 | `examples/wms/WMS-SRS.md`（`NH-SRS-WMS-15-v3.0`） | `evidence_level: source_only` / `verification_state: UNVERIFIED`（规格已冻结闭合） |
| **$\mathbf{D}$ 设计完备（SDS）** | 15/15 项（19 切片）双向追溯 `REQ-WMS-*`，精确落位 108 格坐标、7 套模板、九式算子、模式/惯用法（含 `P-03.S1`、`P-07.S1`、`P-13`）、状态机、Kill-Switch 与 G3$\leftrightarrow$G7 用例 | `examples/wms/WMS-SDS.md`（`NH-SDS-WMS-15-v3.0`）+ `bridge_lint.py --selftest`（`POS-08`/`NEG-17`/`A01..A12`） | 静态语言/规则契约 **`verified`**；设计工程实效维持 `source_only` / `UNVERIFIED` |
| **$\mathbf{I}$ 实现完备（Impl）** | 静态差分审计核实 `app-bridge/window` 与 `surface` 中 `WindowSessionAdapter`、`WindowManagerAdapter`、`EmbeddedWindowExport/Host`、`SurfaceSyncGroupController`、`oh_layer_node`、`ndk_composition_pass` 等基础实现（`IWindowManager` 72/90、`IWindowSession` 34/42、`IDisplayManager` 30/39）；**同时明确列出待修复红队阻断项**（`W3-03` `callingUid` 与 `sGroups` TTL、`W4-03` `T2` 安全页摘除、`W4-04` 虚拟屏、`W3-01` ANS 对接） | `hanbing-wms-code-diff-audit.md`、`hanbing-wms-redteam-audit.md`、`hanbing-wms15-and-69-delta.md` | `evidence_level: source_only` / `verification_state: UNVERIFIED`（IPC 绝对数可比，高完成度不等于红队安全闭合） |
| **$\mathbf{V}$ 验证完备（Verif）** | 已具备纯标准 Android `HB-12` 探针源码（`EmbedProbe`、`RemoteEmbedService`、`NdkScProbe`、`SurfaceViewProbe`、`DragProbe`、`KeyguardProbe`、`SysRefuseProbe`、`GeomRefuseProbe`）；**本工作区尚未在锁定参照机与目标 OH 设备上复跑探针、未完成同机三组零回归与 G3$\leftrightarrow$G7 动态故障注入** | `WMS-SDS.md` §3 波次计划 + `hanbing-wms-redteam-audit.md` §10 最小验证包 | `verification_state: UNVERIFIED`（严禁将参考实现历史正例登记改写为本工作区已验收） |

---

## 20.6 构造性反例与失效边界分析

### 反例 20.1：`IsPcWindow()` 提前 `return` 导致的浮窗安全页退让失效（`W4-01a` / `SG-5`）

- **前置条件**：工程团队仅在手机形态上为 `W4-01a` 常规悬浮窗放行白名单，并假定 OpenHarmony 宿主 `SceneBoard` 原生自带的 `HideNonSecureFloatingWindows` 机制能够在所有设备形态下自动保护支付/密码安全页；随后直接将同一套悬浮窗配置继承至平板/PC 自由多窗形态 `[LOCAL_TREE_VERIFIED]`。
- **破坏点**：违反全局护栏 **SG-5** 与契约抽样边界（公设 B2）。源码审计证实，OpenHarmony `scene_session_manager.cpp:17671-17674` 中的 `HideNonSecureFloatingWindows` 在判定 `IsPcWindow()` 为真时**直接执行 `return`**，跳过全部非安全悬浮窗隐藏逻辑。
- **观测症状**：在 PC/桌面多窗形态下，当用户切入银行支付页或系统密码键盘时，第三方 Android 悬浮窗仍停留在安全页面之上并可拦截或诱导触控，造成点击劫持（Tapjacking）高危安全事故。
- **修复定理与工程护栏**：强制执行两层闭环——① 在 `REQ` 卡片的 `non_claims` 中显式排除未经实测的 `PC` / `TABLET` / `MULTI_DISPLAY` 形态，并在桥接层运行期按形态检测硬禁用；② 凡启用 `W4-01a` 的形态，必须由桥接层独立监听安全页事件，绕过 `P-05` 装饰态防抖窗口同步触发 `ACTIVE -> SUSPENDED_SECURE` 关闭可见性与输入热区，且以包含 `PC` 分支反例的 `FLT-W401A-SECPAGE` 动态验证通过为唯一上线前提 `[LOCAL_TREE_VERIFIED]`。

### 反例 20.2：`W3-03` 跨进程嵌入缺失 `callingUid` 鉴权与 `SurfaceSyncGroup` 永不就绪泄漏

- **前置条件**：应用 A（拥有方）通过 `SurfaceControlViewHost` 导出嵌入根图层，应用 B（合法宿主）挂载该 `SurfacePackage`；此时存在恶意第三方进程 C（`callingUid != expectedHostUid`）获取到导出 Binder 引用，或合法拥有方因网络卡顿/崩溃导致 `SurfaceSyncGroup` 永不调用 `markSyncGroupReady` `[LOCAL_TREE_VERIFIED]`。
- **破坏点**：在未修复的参考实现中，`EmbeddedWindowExport.attachHost` / `setRootHidden` 与 `ParkedTransaction` 缺乏 `Binder.getCallingUid()` 校验（且 `v2.0.0` `bridge_lint.py` `CASE-3C` 漏拦该缺口），而 `SurfaceSyncGroupController.sGroups` 缺乏超时清理与三方 `linkToDeath` 回收。
- **观测症状**：（1）攻击者 C 可冒充宿主调用 `attachHost` 窃取 `InputChannel` 服务端端，或调用 `setRootHidden(true)` 对应用 A 实施拒绝服务，或抢先消费一次性 `ParkedTransaction` 破坏帧状态；（2）同步组永不 ready 时，`sGroups` 静态映射表持续持有回调与同步对象引用造成永久内存泄漏，且跨进程子窗在父窗销毁后因 OH 仅 `Notify` 不 `Destroy` 滞留为僵尸图层。
- **修复定理与工程护栏**：严格落实 `P-13` 统一三方身份模型（每入口首行核验 `callingUid`、`userId` 与 `generation`，第三方恒抛 `SecurityException`）并由 `bridge_lint.py` Rule 5（`NEG-17`）在卡片阶段硬拦截；同步为 `SyncGroupRecord` 强制绑定 `3000 ms` TTL 与三方 `linkToDeath`，超时或骤死立即执行 6 类资源锁外联合清理 `[LOCAL_TREE_VERIFIED]`。

### 反例 20.3：`W4-03` 父窗 `Disconnect` 遗留孤儿 RS 硬件层与 GPU Release Fence 滞留

- **前置条件**：视频应用采用 `W4-03` 方案（`P-03.S1` + `HB-08`），通过 `oh_layer_place_under(..., hwBelow = 1)` 将底层视频 `SurfaceNode` 设为 `SelfDrawingNodeType::XCOM` 硬件挖洞层并持续向 8 槽位队列提交 `dmabuf`；随后父窗口异常断联（`Disconnect`）或用户瞬间切入银行密码页 `[LOCAL_TREE_VERIFIED]`。
- **破坏点**：OpenHarmony `scene_session_manager.cpp:4722-4734` 的父窗断开清理仅覆盖宿主公共子会话，**不清理桥接层直接创建的 RS `oh_layer_node`**；若设计错误地沿用 `v2.0.0` 的 `T1` 模板而未注册安全页抢占回调，且在未等待/归还 GPU release fence 的情况下直接丢弃缓冲引用，将同时触发安全残留与显存泄漏。
- **观测症状**：父窗消失或切入支付页后，屏幕上仍滞留最后一帧视频画面残影，且宿主 `hidumper` 可观测到未归零的 RS 节点与持续增长的 GPU 缓冲槽位占用（最终触及 `kNdkQueueSize = 8` 拒绝提交返回 `-1` 或耗尽设备显存）。
- **修复定理与工程护栏**：执行模式驱动最小 `T2` 强制律（`P-03.S1` 强制升级至 `(X2, Y1, Z1, T2)`，由 `TEMPLATE_C` 机械强检 `SECURITY_PAGE_SWITCH`）；在父窗 `onDisconnect`、销毁及安全页切入三条路径上统一同步调用 `oh_layer_detach` $\to$ 等待并归还 GPU release fence $\to$ `oh_layer_destroy`，并经 `FLT-W403-PARENT-KILL`、`FLT-W403-SECPAGE-DETACH` 与超 `kImportCap = 32` LRU 压力测试逐芯片栈独立验真 `[LOCAL_TREE_VERIFIED]`。

---

## 20.7 工程校验规则与本章小结

子系统 $\mathcal{S}_2$ 确立了五条不可绕过的工程放行律：
1. **零补丁底线**：`foundation/window/` 修改行数恒为 `0`，一切尝试修改 `SceneSessionManager` 公共主循环的方案必须先经独立架构仲裁；
2. **三波次有序推进**：波次 1 优先止血 `W3-03` 的 `callingUid` 与 `SurfaceSyncGroup` TTL 阻断项并固化 `W3-05`/`W3-04`/`W3-02`/`W3-10` 负空间探针；波次 2 经 `TRACK_B` 零补丁消解 `W4-03`/`W3-01`/`W3-07`/`W3-08`/`W3-09`；波次 3 经串行 `TRACK_C` 逐项攻坚 `W4-01a`/`W3-06`/`W4-04`/`W4-01b`/`W4-02`；
3. **Rule 5 与最小 `T2` 机械门禁**：任何未通过 `bridge_lint.py v3.0.0` 的 WMS 切片禁止进入编码与合入；
4. **独立外部判据**：验收必须以 `hidumper` 窗口树、外部像素采样、模拟触控命中与 RS 节点归零计数为唯一客观神谕，严禁以桥接层自打日志自证；
5. **逐芯隔离取证**：`W4-03`、`W4-04`、`W3-05` 必须按 `V-GPU-MALI` 与 `V-GPU-ADRENO` 独立构建归档。

本章完整证明：即便在高度异构的 `AOSP 17 WMS` 与 `OpenHarmony 7.0 SceneBoard` 之间，通过**严格契约全分区、单合成器原生共享 `Surface` 直通、私有跨进程能力链（`P-07.S1`/`P-13`）+ 父窗负 `z-order` 挖洞（`P-03.S1`）、Rule 5 身份硬门以及 `SG-1..SG-5` 主权红线退让**，可以在保持宿主窗口引擎 0 补丁的前提下实现全部 15 项 WMS 差异的形式化闭合，并将高危安全与资源缺陷拦截在代码合入之前。
