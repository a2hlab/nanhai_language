# 安卓-鸿蒙 WMS 窗口管理桥接设计说明书（SDS）

> **文档编号**：`NH-SDS-WMS-15-v3.0` ｜ **规范依据**：IEEE/ISO/IEC 1016 & `nanhai_language v3.0.0`（`spec/02-BRIDGE-LANGUAGE.md`、`spec/03-DESIGN-PATTERNS.md`、`tools/bridge_lint.py`）  
> **需求追溯正本**：《安卓-鸿蒙 WMS 窗口管理桥接需求规格说明书（SRS）》（`NH-SRS-WMS-15-v3.0`，对应 `REQ-WMS-W4-01A`–`REQ-WMS-W3-10`）  
> **参考实现基线**：`nanhaiplus` (`1ad4a6bd`) / `hanbing` (`66e25bf9`) / AOSP 17 (`android-17.0.0_r1`) / OpenHarmony 7.0.0.39 (`SceneBoard`)  
> **证据边界声明**：  
> 1. 正文 15 项设计方案与参考源码锚点基于只读静态审计（**`evidence_level: source_only`, `verification_state: UNVERIFIED`**），用于指导编码与 Phase II 实验，不代表真机已验收；  
> 2. 第 4 章对 `nanhai_language v2.0.0` 定义的 7 组 `bridge_lint.py` 正反例抽检已在离线校验器上逐条实测执行（**`verified`**）。

---

## 第 1 章 · 总体桥接架构与四维形式化映射总表

### 1.1 设计原则与物理运行载具约束
1. **零 OHOS WMS 补丁铁律**：`foundation/window/`（`window_manager` / `SceneSessionManager`）坚持 **0 行源码补丁**。全部设计优先落位于进程内适配层（`app-bridge`）、公开/版本化 NDK 边界（`oh-kit`）、设备隔离图形合成层（`gpu-mali` / `gpu-adreno`）或应用进程间私有能力链（`Y2`）；确需触及非 WMS 宿主窄门禁（`Y4`）时强制进入串行精工车道 **`TRACK_C`**，严禁混入 `TRACK_B` 批量列车。
2. **统一 6 类资源联合死亡回收契约**：所有 `T1/T2` 生命周期与抢占退让切片共享统一回收清单——① Java 会话/静态 Map；② Binder `DeathRecipient`；③ `InputChannel`；④ RenderService 节点（`oh_layer_node`）；⑤ GPU Buffer / Release Fence；⑥ `SurfaceSyncGroup`。所有延迟挂载队列严格遵守 `HB-11` **锁外排空回放**，杜绝跨进程同步重入死锁。
3. **证据与物理载具隔离**：`gpu-mali`（如 D600 / `uis7885`）与 `gpu-adreno`（如 OnePlus 6 / `sdm845`）严格按机型隔离归档，严禁跨 GPU 栈继承真机证据。

### 1.2 15 项 WMS 设计总表（双向追溯 `REQ-WMS-*`）

> **诚实标注规则**：若某需求在语义上存在「允许面 + 拒收面」双面分裂而 v2.0.0 单卡单坐标无法无损表达，标为 `FORCED_FIT`；若其真实坐标落于 v2.0.0 既有 6 套标准模板（A–F）之外，标为 `UNCOVERED`；并在第 4 章汇总为可执行的 v2.1.0 定义补齐清单。

| 追溯需求 ID | 宏观错位类型 | 最小维度与精确 `(X,Y,Z,T)` 坐标 | 命中模板（v2.0.0） | 九式算子序列 | 架构模式 (`P-*`) | 工程惯用法 (`HB-*`) | 车道与补丁层级 | 核心物理载具 | v2.0.0 覆盖度裁决 |
|---|---|---|---|---|---|---|---|---|---|
| **`REQ-WMS-W4-01A`** | 类型 III + IV | **4D**：`(X2, Y3\|Y4, Z2, T2)` | `TEMPLATE_E` | `垫片->适配->冲突仲裁->空对象` | `P-12, P-02, P-05` | `HB-01, HB-02, HB-04, HB-10, HB-12` | `TRACK_C`（`ZERO_PATCH` 优先 / `Y4` 禁批量） | `app-bridge`, `oh-kit` | **`FULL_FIT`** |
| **`REQ-WMS-W4-01B`** | 类型 I + IV | **双切片**：允许 **4D** `(X2, Y3, Z2, T2)` ＋ 拒收 **3D** `(X3, Y1, Z3, T0)` | `FORCED_FIT`（需拆 `E` + `F`） | 允：`适配->读投影->桥代行->冲突仲裁`；拒：`冲突仲裁->空对象` | `P-11, P-12, P-06, P-08, P-10.S1` | `HB-02, HB-04, HB-06, HB-12` | `TRACK_C`（`ZERO_PATCH`） | `app-bridge`, `oh-kit` | **`PARTIAL_FIT`** |
| **`REQ-WMS-W4-02`** | 类型 I + IV | **三切片**：桌面/撤锁 `(X3,Y1,Z3,T0)` ＋ 无障碍 `(X2,Y3,Z2,T2)` ＋ 锁屏上显 `(X3,Y1,Z3,T0)` | `FORCED_FIT`（需拆 3 卡：`F+E+F`） | 拒：`冲突仲裁->空对象`；允：`垫片->适配->冲突仲裁` | `P-08, P-10.S1, P-11, P-12, P-04` | `HB-02, HB-04, HB-06, HB-12` | `TRACK_C`（`ZERO_PATCH`） | `app-bridge`, `oh-kit` | **`PARTIAL_FIT`** |
| **`REQ-WMS-W4-03`** | 类型 III | **4D**：基础 `(X2, Y1, Z1, T1)`；含安全页停帧为 **`(X2, Y1, Z1, T2)`** | `TEMPLATE_C`（仅 `T1`；`T2` 报错） | `适配->桥生->桥代行` | `P-03, P-03.S1, P-04.S1` | `HB-03, HB-08, HB-12` | `TRACK_B`（`ZERO_PATCH`） | `app-bridge`, `gpu-mali`/`gpu-adreno` | **`PARTIAL_FIT`** |
| **`REQ-WMS-W4-04`** | 类型 III + IV | **4D**：`(X2, Y3\|Y4, Z2, T2)` | `TEMPLATE_E` | `垫片->适配->桥生->桥代行->冲突仲裁` | `P-12, P-04.S1, P-08` | `HB-04, HB-06, HB-08, HB-12` | `TRACK_C`（`ZERO_PATCH` 优先） | `app-bridge`, `oh-kit`, `gpu-*` | **`FULL_FIT`** |
| **`REQ-WMS-W3-01`** | 类型 IV | **4D**：`(X2, Y3, Z2, T2)`（或 `T1`） | `TEMPLATE_E`（推荐） / `TEMPLATE_B` | `适配->桥代行->冲突仲裁->空对象` | `P-06, P-11, P-10.S1` | `HB-02, HB-04, HB-06, HB-12` | `TRACK_B`（`ZERO_PATCH`） | `app-bridge`, `oh-kit` | **`FULL_FIT`** |
| **`REQ-WMS-W3-02`** | 类型 III | **2D/3D**：**`(X3, Y1, Z1, T0)`**（非安全红线的显式差异接受） | **`UNCOVERED`**（`F` 锁死 `Z3`） | `冲突仲裁->空对象->读投影` | `P-06, P-10.S1` | `HB-02, HB-12` | 残差契约路径（`ZERO_PATCH`） | `app-bridge` | **`DEFINITION_GAP`** |
| **`REQ-WMS-W3-03`** | 类型 II + III | **4D**：`(X2, Y2, Z2, T2)` | `TEMPLATE_D` | `桥生->桥代行->读投影->适配->冲突仲裁` | `P-07.S1, P-13, P-01` | `HB-03, HB-04, HB-07, HB-08, HB-11, HB-12` | `TRACK_C`（`ZERO_PATCH`） | `app-bridge`, `gpu-*` | **`PARTIAL_FIT`**（`lint` 漏拦 `callingUid`） |
| **`REQ-WMS-W3-04`** | 类型 I + III | **双切片**：拒收可信证明 `(X3,Y1,Z3,T0)` ＋ 可选近似估计 `(X2,Y3,Z1,T1)` | `FORCED_FIT`（`F` + `B`） | 拒：`冲突仲裁->空对象`；近：`读投影->适配->空对象` | `P-08, P-10.S1, P-04, P-05` | `HB-02, HB-04, HB-12` | 拒收路径 / `TRACK_B`（`ZERO_PATCH`） | `app-bridge` | **`PARTIAL_FIT`** |
| **`REQ-WMS-W3-05`** | 类型 I | **3D**：`(X3, Y1, Z3, T0)` | `TEMPLATE_F` | `冲突仲裁->空对象->读投影` | `P-08, P-10.S1` | `HB-02, HB-12` | 拒收路径（`FALSIFIED_UNSUPPORTED`） | `app-bridge` | **`FULL_FIT`** |
| **`REQ-WMS-W3-06`** | 类型 I + IV | **双切片**：窄门 `(X2,Y3,Z2,T2)` ＋ 撤锁拒收 `(X3,Y1,Z3,T0)` | `FORCED_FIT`（需拆 `E` + `F`） | 窄：`读投影->适配->冲突仲裁`；拒：`冲突仲裁->空对象` | `P-05, P-11, P-08, P-10.S1` | `HB-02, HB-06, HB-12` | `TRACK_C`（`ZERO_PATCH`） | `app-bridge`, `oh-kit` | **`PARTIAL_FIT`** |
| **`REQ-WMS-W3-07`** | 类型 III | **4D**：`(X2, Y3, Z2, T2)` | `TEMPLATE_E` | `垫片->适配->读投影->桥代行->冲突仲裁` | `P-12, P-04` | `HB-02, HB-04, HB-11, HB-12` | `TRACK_B`（`ZERO_PATCH`） | `app-bridge`, `oh-kit` | **`FULL_FIT`** |
| **`REQ-WMS-W3-08`** | 类型 III | **双切片**：应用内投影 `(X2,Y1,Z1,T1)` ＋ 系统壁纸拒收 `(X3,Y1,Z1,T0)` | `TEMPLATE_C` + **`UNCOVERED`** | `适配->桥生->空对象` | `P-04, P-03, P-10.S1` | `HB-02, HB-08, HB-12` | `TRACK_B`（`ZERO_PATCH`） | `app-bridge` | **`PARTIAL_FIT`** |
| **`REQ-WMS-W3-09`** | 类型 III | **双切片**：任务内含安全快照退让 `(X2,Y1,Z1,T2)` ＋ 跨任务接受 `(X3,Y1,Z1,T0)` | **双重 `UNCOVERED`** | `适配->桥代行->冲突仲裁->空对象` | `P-03, P-11, P-10.S1` | `HB-02, HB-08, HB-11, HB-12` | `TRACK_B`（`ZERO_PATCH`） | `app-bridge` | **`DEFINITION_GAP`** |
| **`REQ-WMS-W3-10`** | 类型 I + III | **双切片**：系统拒收 `(X3,Y1,Z3,T0)` ＋ 应用内面板 `(X1\|X2,Y1,Z1,T0\|T1)` | `TEMPLATE_F` + `TEMPLATE_C`/`UNCOVERED` | `冲突仲裁->空对象->读投影` | `P-08, P-10.S1, P-03, P-11` | `HB-02, HB-12` | 拒收路径 / `TRACK_B`（`ZERO_PATCH`） | `app-bridge` | **`PARTIAL_FIT`** |

---

## 第 2 章 · 15 项 WMS 逐项详细设计（可直接指导编码与验证）

---

### 2.1 追溯 `REQ-WMS-W4-01A` · 常规悬浮窗设计
- **参考源码锚点**：`hanbing` `src/framework/app-bridge/window/java/WindowSessionAdapter.java:2010-2098`（当前恒拒收 `ADD_PERMISSION_DENIED`，`D3.3-05` 待设计）；OH `foundation/window/window_manager/wmserver/src/scene_session_manager.cpp:17671-17674`（`HideNonSecureFloatingWindows` 在 `IsPcWindow()` 直接 `return`）。
- **4D 坐标与选型**：`(X2, Y3|Y4, Z2, T2)` / `TEMPLATE_E` / `TRACK_C` ｜ 九式：`垫片->适配->冲突仲裁->空对象` ｜ 模式：`P-12, P-02, P-05` ｜ 惯用法：`HB-01, HB-02, HB-04, HB-10, HB-12`。
- **模块落点与核心状态机**：
  - `src/framework/app-bridge/window/java/WindowSessionAdapter.java`、`OverlayConsentLedger.java`（新增）、`src/framework/app-bridge/window/jni/oh_scene_session_client.cpp`；
  - 状态机 `OverlayLeaseRecord { uid, pkg, token, ohSessionId, generation, ttlMs, state: REVOKED|GRANTED|ACTIVE|SUSPENDED_SECURE }`；安全页回调必须绕过迟滞防抖窗口同步触发 `ACTIVE → SUSPENDED_SECURE`，同步关闭可见性与输入命中；失焦/超时/`TokenDeathRecipient` 触发 `→ REVOKED` 并释放会话；
  - 0 OHOS WMS 补丁优先；Kill-Switch：`persist.bridge.w401a.float.enabled`；`PC` 形态未单独通过安全退让反例前强写 `non_claims` 并运行期禁用。
- **G3↔G7 故障注入与 HB-12 探针**：
  - G7：`FLT-W401A-KILL`（`PROCESS_KILL`）、`FLT-W401A-SECPAGE`（`SECURITY_PAGE_SWITCH`，含 `PC` 分支反例）、`FLT-W401A-REVOKE`（`PERMISSION_REVOKE`）、`FLT-W401A-UID`（`UNEXPECTED_UID`）；
  - HB-12：纯 Android 探针双跑验证默认拒绝 `ADD_PERMISSION_DENIED`、授权后显示、安全页零延迟退让（`hidumper` 不可见 + 触控落至底层安全页）及强杀零残留。
- **覆盖度裁决**：**`FULL_FIT`**（`bridge_lint.py` 实测可拦缺失 `T2` 安全页退让，见 §4.2 `CASE-2B`）。

### 2.2 追溯 `REQ-WMS-W4-01B` · 特权后台悬浮窗设计
- **参考源码锚点**：`hanbing` `WindowSessionAdapter.java:2025-2063`（非授权系统窗打 `[DEFERRED]` 返 `ADD_INVALID_TYPE`）。
- **4D 坐标与双卡拆分**：
  - 允许切片 `REQ-WMS-W4-01B-ALLOW`：`(X2, Y3, Z2, T2)` / `TEMPLATE_E`（`P-11, P-12, P-06`）；
  - 拒收切片 `REQ-WMS-W4-01B-DENY`：`(X3, Y1, Z3, T0)` / `TEMPLATE_F`（`P-08, P-10.S1`）；
  - 单卡判定 **`FORCED_FIT`**，车道 **`TRACK_C`**，0 OHOS WMS 补丁。
- **模块落点与核心状态机**：
  - 入口分流闸口：`WindowSessionAdapter.java`（非白名单系统窗类型直接短路返 `ADD_INVALID_TYPE`）；
  - 允许代理：`src/framework/app-bridge/notification/java/CallLiveViewBridge.java` + `oh-kit` `HB-06` `dlopen` 对接 LiveView / VoIP SA；
  - 数据结构 `CallOverlaySession { callId, callingUid, generation, ringVerified, lockscreenRedacted, expiresAtMs }`，挂断/超时/支付页切入立即撤回；Kill-Switch：`persist.bridge.w401b.callproxy.enabled`。
- **G3↔G7 故障注入与 HB-12 探针**：
  - G7：`FLT-W401B-ROGUE-TYPE`（`UNEXPECTED_UID`）、`FLT-W401B-PAY-RETREAT`（`SECURITY_PAGE_SWITCH`）、`FLT-W401B-CALL-TTL`（`TIMEOUT_TTL` + `PROCESS_KILL`）；
  - HB-12：验证特权窗类型恒返 `ADD_INVALID_TYPE` 且宿主窗口树 0 新增系统窗；合法通讯提示在宿主 LiveView/通知栏携带不可伪造来源包名。
- **覆盖度裁决**：**`PARTIAL_FIT`**（暴露缺口 #4：混合差异需双卡关联原语）。

### 2.3 追溯 `REQ-WMS-W4-02` · 桌面 / 锁屏接管设计
- **参考源码锚点**：`hanbing` `ss_wms_adapter_progress_report_v3.html` §2.6.1（`setShowWhenLocked` 打 `[NO-EQUIV]`，`disableKeyguard` 拒收，桌面主权与无障碍跨应用控制未触碰）。
- **4D 坐标与三卡拆分**：
  - 桌面主权/撤锁拒收：`(X3, Y1, Z3, T0)` / `TEMPLATE_F`；
  - 无障碍最小能力窄门：`(X2, Y3, Z2, T2)` / `TEMPLATE_E`；
  - `setShowWhenLocked` 负空间：`(X3, Y1, Z3, T0)` / `TEMPLATE_F`；
  - 单卡判定 **`FORCED_FIT`**，车道 **`TRACK_C`**，0 OHOS WMS/SceneBoard 补丁。
- **模块落点与核心状态机**：
  - `WindowManagerAdapter.java`（拒收桌面抢占与 `setShowWhenLocked`）、`src/framework/app-bridge/accessibility/java/AccessibilityBridgeAdapter.java`；
  - `A11yCapabilityMask { canReadTree, canReadText, canObserveEvents, canPerformAction, canInjectGesture, passwordRedacted=true }`（五维分离校验，撤权回调立即断链）；Kill-Switch：`persist.bridge.w402.a11y.enabled`。
- **G3↔G7 故障注入与 HB-12 探针**：
  - G7：`FLT-W402-PWD-MASK`（`SECURITY_PAGE_SWITCH`）、`FLT-W402-REVOKE`（`PERMISSION_REVOKE`）、`FLT-W402-KILL`（`PROCESS_KILL`）、`FLT-W402-LAUNCHER`（`UNEXPECTED_UID`）；
  - HB-12：验证原生桌面保持 `com.ohos.sceneboard`，无障碍密码框脱敏与撤权即停。
- **覆盖度裁决**：**`PARTIAL_FIT`**（暴露缺口 #4 三切片关联 + 缺口 #5 `SG-2` 五维分离授权无结构化 Schema）。

### 2.4 追溯 `REQ-WMS-W4-03` · 媒体子窗层级反转设计
- **参考源码锚点**：`hanbing` `window/jni/oh_layer_node.h:37-128`（`OhLayerProps.hwBelow`、`oh_layer_place_under`）、`surface/jni/ndk_composition_pass.cpp:318-660`（`kImportCap=32` 缓存淘汰）；OH `scene_session_manager.cpp:4722-4734`（父窗 `Disconnect` 不清理桥自建合成层）。
- **4D 坐标与选型**：基础 `(X2, Y1, Z1, T1)` 命中 `TEMPLATE_C`；**但加入红队支付/密码页 `oh_layer_detach` 停帧硬护栏后真实坐标为 `(X2, Y1, Z1, T2)`，被 `TEMPLATE_C` 拒收！** ｜ 车道：**`TRACK_B`**（`ZERO_PATCH`，按 `gpu-mali`/`gpu-adreno` 隔离归档） ｜ 九式：`适配->桥生->桥代行` ｜ 模式：`P-03, P-03.S1, P-04.S1` ｜ 惯用法：`HB-03, HB-08, HB-12`。
- **模块落点与核心状态机**：
  - `src/framework/app-bridge/window/jni/oh_layer_node.{h,cpp}`、`src/framework/app-bridge/surface/jni/surfacecontrol_bridge.cpp`、`ndk_composition_pass.cpp`；
  - `OhLayerNode { layerId, parentSessionId, ownerUid, displayId, generation, effectiveZ, hwBelow, state: CREATED|ATTACHED|DETACHED|RELEASED }`；对 `TYPE_APPLICATION_MEDIA && z < 0` 走 `oh_layer_place_under(..., hwBelow=1)`（`SelfDrawingNodeType::XCOM` 硬件挖洞），不建 OH 公共子会话；父窗 `onDisconnect`/销毁/安全页切入同步执行 `oh_layer_detach` + 等待/归还 GPU release fence + `oh_layer_destroy`；Kill-Switch：`persist.bridge.w403.negz.enabled`。
- **G3↔G7 故障注入与 HB-12 探针**：
  - G7：`FLT-W403-PARENT-KILL`（`PROCESS_KILL`）、`FLT-W403-SECPAGE-DETACH`（`SECURITY_PAGE_SWITCH`）、`FLT-W403-CACHE-PRESSURE`（超 `kImportCap=32` LRU 压测）；
  - HB-12：`NdkScProbe`/`SurfaceViewProbe` 像素校验（底层媒体 + 顶层父按钮）+ 模拟点击命中父按钮 + `hidumper` RS 节点归零。
- **覆盖度裁决**：**`PARTIAL_FIT`**（§4.2 `CASE-1B` 实测戳穿缺口 #2：`TEMPLATE_C` 拒绝 `T2`）。

### 2.5 追溯 `REQ-WMS-W4-04` · 虚拟屏投屏设计
- **参考源码锚点**：`hanbing` §2.5.2（待实现 P8，`createVirtualDisplay` 空实现）；OH `scene_session_manager.cpp:3644`（`CheckVirtualScreenPermission`）与 `:8338`（`ExitCoordination`）。
- **4D 坐标与选型**：`(X2, Y3|Y4, Z2, T2)` / `TEMPLATE_E` / `TRACK_C` ｜ 九式：`垫片->适配->桥生->桥代行->冲突仲裁` ｜ 模式：`P-12, P-04.S1, P-08` ｜ 惯用法：`HB-04, HB-06, HB-08, HB-12`。
- **模块落点与核心状态机**：
  - `src/framework/app-bridge/display/java/VirtualDisplayAdapter.java`、`src/framework/app-bridge/display/jni/oh_virtual_screen_bridge.cpp`；
  - `VirtualDisplaySession { screenId, ownerUid, userId, purpose, generation, maxFps, maxRes, surfaceHandle, state: AUTH_PENDING|ACTIVE|BLANKED_SECURE|RELEASED }`；进入银行/密码/锁屏页立即切 `BLANKED_SECURE` 输出黑帧并停提交，绝不滞留最后一帧；Release 版补齐桥层审计日志；Kill-Switch：`persist.bridge.w404.vdisplay.enabled`。
- **G3↔G7 故障注入与 HB-12 探针**：
  - G7：`FLT-W404-SECPAGE-BLANK`（`SECURITY_PAGE_SWITCH`）、`FLT-W404-KILL`（`PROCESS_KILL` + `SERVICE_RESTART`）、`FLT-W404-UID`（`UNEXPECTED_UID`）；
  - HB-12：投屏建立验证指示器与画面、安全页黑帧哈希、强杀后 `hidumper` 虚拟屏归零。
- **覆盖度裁决**：**`FULL_FIT`**（建议增加 `SG-3` 五元组结构化字段）。

### 2.6 追溯 `REQ-WMS-W3-01` · 后台文字 Toast 丢失设计
- **参考源码锚点**：`hanbing` §2.1.6（差异 `3.3-01`，无前台主窗返 `ADD_BAD_APP_TOKEN` 丢弃）；`notification` 适配器 83% 尚未对接 OH ANS。
- **4D 坐标与选型**：`(X2, Y3, Z2, T2)` / `TEMPLATE_E`（推荐，强化 `SG-4` 频控 TTL + 锁屏脱敏；若仅生命周期为 `TEMPLATE_B`） / `TRACK_B`（`ZERO_PATCH`） ｜ 九式：`适配->桥代行->冲突仲裁->空对象` ｜ 模式：`P-06, P-11, P-10.S1` ｜ 惯用法：`HB-02, HB-04, HB-06, HB-12`。
- **模块落点与核心状态机**：
  - `src/framework/app-bridge/window/java/ToastFallbackRouter.java`、`src/framework/app-bridge/notification/jni/oh_ans_bridge.cpp`（与 `N-03` 统一收口）；
  - `ToastRateBucket { uid, windowStartMs, count, lastTextHash, activeNotifIds }`：单包速率硬顶 + 文本去重 + TTL 自动 `cancelNotification` + 锁屏 `VISIBILITY_PRIVATE`；超限返回 `DROPPED` 显式计数；Kill-Switch：`persist.bridge.w301.toast_ans.enabled`。
- **G3↔G7 故障注入与 HB-12 探针**：
  - G7：`FLT-W301-FLOOD-TTL`（`TIMEOUT_TTL`）、`FLT-W301-LOCKSCREEN`（`SECURITY_PAGE_SWITCH`）、`FLT-W301-KILL`（`PROCESS_KILL`）；
  - HB-12：宿主 ANS 通知转储独立校验来源包名、文本与自动撤回。
- **覆盖度裁决**：**`FULL_FIT`**。

### 2.7 追溯 `REQ-WMS-W3-02` · 切走应用 Toast 消失设计
- **参考源码锚点**：`hanbing` §2.1.6（差异 `3.3-02`，决策接受 `WINDOW_FLAG_IS_TOAST` 子窗随父窗隐藏）。
- **4D 坐标与选型**：**`(X3, Y1, Z1, T0)`**（非安全红线的显式平台差异接受） / **`UNCOVERED`**（v2.0.0 唯一含 `X3` 的 `TEMPLATE_F` 强绑 `Z3`！） / 残差契约路径（`ZERO_PATCH`） ｜ 九式：`冲突仲裁->空对象->读投影` ｜ 模式：`P-06, P-10.S1` ｜ 惯用法：`HB-02, HB-12`。
- **模块落点与实现要点**：
  - `src/framework/app-bridge/window/java/WindowSessionAdapter.java` 维持 `WINDOW_FLAG_IS_TOAST` 子窗映射，打 `HB-02` `[PARTIAL]` 差异审计标签，严禁降级为 `WINDOW_TYPE_FLOAT`。
- **G3↔G7 故障注入与 HB-12 探针**：
  - G7：`FLT-W302-SWITCH-CLEAN`（切走应用 500ms 内宿主窗口树无残影浮窗）；
  - HB-12：前台截屏可见 + 切回桌面 `hidumper` 确认子窗随父隐藏。
- **覆盖度裁决**：**`DEFINITION_GAP`**（戳穿缺口 #1：缺非安全 `X3/Z1` 差异接受模板 `TEMPLATE_G`）。

### 2.8 追溯 `REQ-WMS-W3-03` · 脱离主窗挂窗 / 嵌入式跨进程窗口设计
- **参考源码锚点**：`hanbing` `IEmbeddedWindowLink.java:35-49`、`EmbeddedWindowExport.java:49-237,403-425`、`EmbeddedWindowHost.java:65-181`、`SurfaceSyncGroupController.java:47-145`（`R-ADP-071`）；OH `scene_session_manager.cpp:4730-4732`（跨进程子会话父销毁仅 Notify 不 Destroy）。
- **红队必须先修的两项阻断缺陷**：
  1. `EmbeddedWindowExport.java:191-222`（`attachHost`/`setRootHidden`）与 `:160-185`（`ParkedTransaction`）**缺 `Binder.getCallingUid()` / 归属鉴权**；
  2. `SurfaceSyncGroupController.java:95-125` 的 `sGroups` **缺超时清理与死亡回收**。
- **4D 坐标与选型**：`(X2, Y2, Z2, T2)` / `TEMPLATE_D` / `TRACK_C`（`ZERO_PATCH`） ｜ 九式：`桥生->桥代行->读投影->适配->冲突仲裁` ｜ 模式：`P-07.S1, P-13, P-01` ｜ 惯用法：`HB-03, HB-04, HB-07, HB-08, HB-11, HB-12`。
- **模块落点与核心状态机**：
  - `src/framework/app-bridge/window/java/{IEmbeddedWindowLink,EmbeddedWindowExport,EmbeddedWindowHost,SurfaceSyncGroupController}.java`、`surface/jni/surfacecontrol_bridge.cpp`；
  - `EmbeddedLinkRecord { rootNodeId, ownerUid, expectedHostUid, userId, displayId, generation, inputChannel, parkedTxNonce }`：统一遵循 `P-13` 三方身份模型（`owningUid / expectedHostUid / callingUid / userId / generation`）：拥有者操作校验 `callingUid == owningUid`；宿主委派入口（`attachHost`/`setRootHidden`/`ParkedTransaction.apply`）首行校验 `callingUid == expectedHostUid && callingUserId == userId && generation == currentGeneration`，第三方越权确定性抛出 `SecurityException`；
  - `SyncGroupRecord { token, owningUid, deadlineMs, deathRecipient }`：增加 3000ms 超时与 owner/host/listener `linkToDeath` 自动 `sGroups.remove`；任一方死亡执行 6 类资源联合清理；锁外派发全部跨进程 RPC（`HB-11`）；Kill-Switch：`persist.bridge.w303.embed.enabled`。
- **G3↔G7 故障注入与 HB-12 探针**：
  - G7：`FLT-W303-ROGUE-UID`（`UNEXPECTED_UID`：第三方 UID 调 `attachHost`/`setRootHidden`/`ParkedTransaction` 必抛 `SecurityException`）、`FLT-W303-SYNC-TTL`（`TIMEOUT_TTL`：永不 ready 超时清理 `sGroups`）、`FLT-W303-KILL-HOST`（`PROCESS_KILL`：6 类资源全回收）、`FLT-W303-SECPAGE`（`SECURITY_PAGE_SWITCH`：安全页同步撤输入与显示）；
  - HB-12：`EmbedProbe` + `RemoteEmbedService` 正向交互 + 独立攻击 APK 越权负测 + 强杀后 `hidumper` 零残留。
- **覆盖度裁决**：**`PARTIAL_FIT`**（§4.2 `CASE-3C` 实测证实 `bridge_lint.py` 漏拦 `callingUid` / `UNEXPECTED_UID` 缺失！）。

### 2.9 追溯 `REQ-WMS-W3-04` · 可信可见性证明设计
- **参考源码锚点**：`hanbing` §3.7（`ITrustedPresentationListener` 仅记 `[NO-EQUIV]`，永不回调）。
- **4D 坐标与双卡拆分**：
  - 可信证明拒收核：`(X3, Y1, Z3, T0)` / `TEMPLATE_F`；
  - 可选近似可见性估计面：`(X2, Y3, Z1, T1)` / `TEMPLATE_B`；
  - 单卡判定 **`FORCED_FIT`**，0 OHOS 补丁。
- **模块落点与实现要点**：`WindowManagerAdapter.java`、`WindowCallbackBridge.java`；拒收核恒打 `[NO-EQUIV]` 且永不回调 `trusted=true`；近似估计仅面向非安全接口且强制附带 `staleSince` 与局限声明。
- **G3↔G7 与 HB-12**：`FLT-W304-OCCLUDE-SPOOF` 验证遮挡切换下零伪造可信回调；HB-12 探针确认零崩溃与 `[NO-EQUIV]`。
- **覆盖度裁决**：**`PARTIAL_FIT`**（缺口 #4 混合态 + 缺口 #6 `P-04` 未关联 `TEMPLATE_B`）。

### 2.10 追溯 `REQ-WMS-W3-05` · 防篡改指纹认证 / DisplayHash 设计
- **参考源码锚点**：`hanbing` `ss_adapter_progress_report_v3.html` §3.17（`DisplayHash` STUB）。
- **4D 坐标与选型**：`(X3, Y1, Z3, T0)` / `TEMPLATE_F` / 拒收负例路径（`FALSIFIED_UNSUPPORTED`，`ZERO_PATCH`） ｜ 九式：`冲突仲裁->空对象->读投影` ｜ 模式：`P-08, P-10.S1` ｜ 惯用法：`HB-02, HB-12`。
- **模块落点与实现要点**：`src/framework/app-bridge/window/java/DisplayHashAdapter.java` 确定性返回 `Collections.emptySet()`、`DISPLAY_HASH_ERROR_UNSUPPORTED_OPERATION` 与 `null`（带 `HB-02` `[NO-EQUIV]`），永不提供开启伪实现的开关。
- **G3↔G7 与 HB-12**：`FLT-W305-VERIFY-REJECT` 传入伪造 `DisplayHash` 恒拒绝；HB-12 探针验证算法集空且零崩溃。
- **覆盖度裁决**：**`FULL_FIT`**（附录补充 `FALSIFIED_UNSUPPORTED ↔ X3` 双向机检）。

### 2.11 追溯 `REQ-WMS-W3-06` · 锁屏编程解锁设计
- **参考源码锚点**：`hanbing` §2.6.1（`R-ADP-051`、`ScreenLockClient` 直连 SA 3704、`disableKeyguard` 差异 `2.7-01` 拒收；锁屏态 dismiss 全链路与 `GetSecure` 凭据覆盖待核实）。
- **4D 坐标与双卡拆分**：
  - 窄门切片（查询 + 受控 `requestDismissKeyguard`）：`(X2, Y3, Z2, T2)` / `TEMPLATE_E`（纯只读查询子集可降为 `(X1,Y3,Z1,T0)` `TEMPLATE_A`）；
  - 撤锁拒收切片（`disableKeyguard`）：`(X3, Y1, Z3, T0)` / `TEMPLATE_F`；
  - 单卡判定 **`FORCED_FIT`**，车道 **`TRACK_C`**，0 OHOS 补丁。
- **模块落点与核心状态机**：`KeyguardAdapter.java`、`oh_screenlock_client.cpp`（`HB-06` 对接 SA 3704）；`isDeviceSecure` 显式核实 PIN/密码/图案/生物识别全集且禁走过期缓存；`requestDismissKeyguard` 仅前台或 `SG-1` 合法 `callId` 允许调用，回调绑 `generation` + 超时；`disableKeyguard` 永拒；Kill-Switch：`persist.bridge.w306.keyguard_dismiss.enabled`。
- **G3↔G7 与 HB-12**：`FLT-W306-SILENT-UNLOCK`（`UNEXPECTED_UID`）、`FLT-W306-LOCK-DISMISS`（`SECURITY_PAGE_SWITCH` + `TIMEOUT_TTL`）、`FLT-W306-KILL`（`PROCESS_KILL`）；扩展 `KeyguardProbe` 在真实设密锁屏态实测。
- **覆盖度裁决**：**`PARTIAL_FIT`**（暴露缺口 #4 混合双切片）。

### 2.12 追溯 `REQ-WMS-W3-07` · 边缘手势排除区设计
- **参考源码锚点**：`hanbing` §2.3.2（差异 `2.4-02`，已接整窗开关 `R-ADP-057`）；OH `scene_session_manager.cpp:7040`（`SetGestureBackEnabled` `PostTask` 异步）、`:10036`（无应用侧回调）、`:878-884`（`Disconnect` 强制恢复 `true`）。
- **4D 坐标与选型**：`(X2, Y3, Z2, T2)` / `TEMPLATE_E` / `TRACK_B`（`ZERO_PATCH`） ｜ 九式：`垫片->适配->读投影->桥代行->冲突仲裁` ｜ 模式：`P-12, P-04` ｜ 惯用法：`HB-02, HB-04, HB-11, HB-12`。
- **模块落点与核心状态机**：`GestureExclusionLeaseManager.java`（新增）、`WindowSessionAdapter.java`；`GestureLease { token, ohSessionId, generation, isFullscreenEligible, expiresAtMs, state: ENABLED|SUPPRESSED_LEASED }`；超时 watchdog 自动恢复 `true`，失焦/退全屏/强杀同步恢复，单调序号防 `PostTask` 乱序覆盖；Kill-Switch：`persist.bridge.w307.gesture_lease.enabled`。
- **G3↔G7 与 HB-12**：`FLT-W307-TTL-RECOVER`（`TIMEOUT_TTL`）、`FLT-W307-FOCUS-LOST`（`SECURITY_PAGE_SWITCH`）、`FLT-W307-KILL`（`PROCESS_KILL`）；HB-12 结合外部侧滑手势注入验证返回恢复。
- **覆盖度裁决**：**`FULL_FIT`**。

### 2.13 追溯 `REQ-WMS-W3-08` · 壁纸视差动效设计
- **参考源码锚点**：`hanbing` §3.5 / §3.26（壁纸无路由、`dispatchWallpaperOffsets` 不驱动）。
- **4D 坐标与双卡拆分**：
  - 应用内容器投影：`(X2, Y1, Z1, T1)` / `TEMPLATE_C`；
  - 系统壁纸显式不支持：`(X3, Y1, Z1, T0)` / **`UNCOVERED`**（非安全 `Z1` 拒收）；
  - 车道：**`TRACK_B`**（`ZERO_PATCH`） ｜ 九式：`适配->桥生->空对象` ｜ 模式：`P-04, P-03, P-10.S1` ｜ 惯用法：`HB-02, HB-08, HB-12`。
- **模块落点与实现要点**：`WallpaperAdapter.java` 只读返回规范空/占位并打 `[NO-EQUIV]`；视差动效仅限应用自有视图/RS 节点，退出即释放；Kill-Switch：`persist.bridge.w308.wallpaper_local.enabled`。
- **G3↔G7 与 HB-12**：`FLT-W308-EXIT-RESTORE`（`PROCESS_KILL`）验证宿主壁纸哈希与桌面零变化；HB-12 探针验证零崩溃。
- **覆盖度裁决**：**`PARTIAL_FIT`**（缺口 #1 非安全 `X3/Z1` 模板 + 缺口 #6 `P-04` 在 `Z1` 落位）。

### 2.14 追溯 `REQ-WMS-W3-09` · 跨任务自定义转场设计
- **参考源码锚点**：`hanbing` §2.4.3（差异 `3.5-01` 接受跨任务 SceneBoard 转场；任务内过渡排期 P9、`D3.5-02`）。
- **4D 坐标与双卡拆分**：
  - 任务内过渡（含 `FLAG_SECURE` 敏感快照退让）：`(X2, Y1, Z1, T2)` / **`UNCOVERED`**（`TEMPLATE_C` 锁死 `T1`）；
  - 跨任务接受 SceneBoard 转场：`(X3, Y1, Z1, T0)` / **`UNCOVERED`**（无非安全差异接受模板）；
  - 车道：**`TRACK_B`**（`ZERO_PATCH`） ｜ 九式：`适配->桥代行->冲突仲裁->空对象` ｜ 模式：`P-03, P-11, P-10.S1` ｜ 惯用法：`HB-02, HB-08, HB-11, HB-12`。
- **模块落点与实现要点**：`TaskTransitionController.java`、`ActivityTaskAdapter.java`；同 `taskId` 在父窗 RS 子树内播放过渡（检测 `FLAG_SECURE` 禁用明文帧快照，切安全页/后台立即丢弃缓冲）；跨 `taskId` 直接交宿主 SceneBoard 并记 `[PARTIAL]`；Kill-Switch：`persist.bridge.w309.intratask_anim.enabled`。
- **G3↔G7 与 HB-12**：`FLT-W309-SECURE-NOSNAP`（`SECURITY_PAGE_SWITCH`）、`FLT-W309-KILL`（`PROCESS_KILL`）；HB-12 验证同任务无崩溃、敏感页无快照残留、跨任务原生平滑。
- **覆盖度裁决**：**`DEFINITION_GAP`**（同时撞穿缺口 #1 与缺口 #2）。

### 2.15 追溯 `REQ-WMS-W3-10` · 快捷键与窗口诊断设计
- **参考源码锚点**：`hanbing` §3.1（`registerShortcutKey`/`isViewServerRunning`/`isWindowTraceEnabled` 及 6 个系统输入观察者全部按 AOSP 拒收；`SysRefuseProbe`/`GeomRefuseProbe`）。
- **4D 坐标与双卡拆分**：
  - 系统特权钩子/诊断拒收面：`(X3, Y1, Z3, T0)` / `TEMPLATE_F`；
  - 应用内自诊断/帮助面板：`(X1|X2, Y1, Z1, T0|T1)`（`T1` 落 `TEMPLATE_C`；纯无状态进程内 `(X1,Y1,Z1,T0)` 则 **`UNCOVERED`**，`TEMPLATE_A` 限 `Y3`）；
  - 车道：拒收路径 / `TRACK_B`（`ZERO_PATCH`） ｜ 九式：`冲突仲裁->空对象->读投影` ｜ 模式：`P-08, P-10.S1, P-03, P-11` ｜ 惯用法：`HB-02, HB-12`。
- **模块落点与实现要点**：`WindowManagerAdapter.java`、`InputManagerAdapter.java` 统一经 `HB-02` 异常工厂拒收 9 类系统入口；应用内帮助/诊断仅遍历本进程 `ViewRootImpl`。
- **G3↔G7 与 HB-12**：`FLT-W310-PRIV-DENY`（`UNEXPECTED_UID`）；HB-12 跑 `SysRefuseProbe` + `GeomRefuseProbe` 验证精确异常/返回值与宿主零全局钩子。
- **覆盖度裁决**：**`PARTIAL_FIT`**。

---

## 第 3 章 · 工程实施波次与验证排期

1. **波次 1（止血红队阻断项 + 固化负空间）**：优先修复 `REQ-WMS-W3-03` 的 `EmbeddedWindowExport` `callingUid` 鉴权与 `SurfaceSyncGroup` 超时/死亡清理；同步固化 `W3-05`/`W3-04`/`W3-02`/`W3-10` 的 `HB-12` 负空间探针。
2. **波次 2（A 类零补丁高收益消解，`TRACK_B`）**：落地 `REQ-WMS-W4-03`（负 `z-order` 挖洞 + 断联/安全页回收）、`REQ-WMS-W3-01`（后台 Toast → ANS 降级 + `SG-4` 频控）、`REQ-WMS-W3-07`（边缘手势限时租约）及 `W3-08`/`W3-09`。
3. **波次 3（B 类高敏窄切片，串行 `TRACK_C`）**：逐项闭环 `REQ-WMS-W4-01A`（常规浮窗 + `SG-5` 安全页/PC 反例）、`REQ-WMS-W3-06`（设密锁屏全链路）、`REQ-WMS-W4-04`（虚拟屏 + `SG-3` 逐帧授权）、`REQ-WMS-W4-01B` 与 `REQ-WMS-W4-02`。

---

## 第 4 章 · 以 WMS 15 项对 `nanhai_language v2.0.0` 定义的诚实覆盖度检验与盲区清单

### 4.1 15/15 覆盖度统计（不强行凑合）

| 覆盖度裁决 | 数量 | 占比 | 对应项 | 说明 |
|---|---:|---:|---|---|
| **`FULL_FIT`** | **5** | **33.3%** | `W4-01a`, `W4-04`, `W3-01`, `W3-05`, `W3-07` | 4D 坐标、6 套模板、九式算子、模式/惯用法与 `bridge_lint.py` 机械规则均干净对齐 |
| **`PARTIAL_FIT`** | **8** | **53.3%** | `W4-01b`, `W4-02`, `W4-03`, `W3-03`, `W3-04`, `W3-06`, `W3-08`, `W3-10` | 架构思想能指导编码，但存在混合切片无关联原语、`TEMPLATE_C` 拒 `T2` 或 `bridge_lint.py` 漏拦 `callingUid` 等定义/工具盲区 |
| **`DEFINITION_GAP`** | **2** | **13.3%** | `W3-02`, `W3-09` | 合法真实坐标落于 6 套模板之外（缺非安全 `X3/Z1` 差异接受模板；`W3-09` 双面落空） |
| **合计** | **15** | **100.0%** | 全部 15 项 | **结论：设计方法论扎实，但模板矩阵与 `bridge_lint.py` 尚缺 6 处补丁** |

### 4.2 `bridge_lint.py` 实测抽检证据（7 组正反例，证据等级：`verified`）

对 `W4-03`、`W4-01a`、`W3-03` 分别构造符合 `schemas/req-card.schema.json` 与 `schemas/proof-card.schema.json` 的真实示范卡，执行 `python3 nanhai_language/tools/bridge_lint.py proof <proof.json> --req <req.json>`，原样结果如下：

| 抽检编号 | 场景与坐标 | 实测返回码与原样输出 | 裁决结论 |
|---|---|---|---|
| **CASE-1A** | `W4-03` `(X2,Y1,Z1,T1)` `TEMPLATE_C`（含 `PROCESS_KILL`） | `rc=0`：`PASS req_id=REQ-WMS-W4-03 status=SPEC_APPROVED evidence=source_only` | 通过 |
| **CASE-1B** | `W4-03` 升级 `T2` 以强制支付/密码页 `oh_layer_detach`：`(X2,Y1,Z1,T2)` `TEMPLATE_C` | **`rc=31`**：`ERROR [31 SCHEMA_VIOLATION]: TEMPLATE_MISMATCH: (X2,Y1,Z1,T2) is not valid for TEMPLATE_C` | **实证盲区 #2**：`TEMPLATE_C` 锁死 `T1`，阻碍 `Y1` 渲染层开启 `T2` 安全页退让机检 |
| **CASE-2A** | `W4-01a` `(X2,Y3,Z2,T2)` `TEMPLATE_E`（含 `KILL`+`SECPAGE`+`REVOKE`） | `rc=0`：`PASS req_id=REQ-WMS-W4-01A status=SPEC_APPROVED evidence=source_only` | 通过 |
| **CASE-2B** | `W4-01a` **删掉 `T2` 安全页退让用例**（仅留 `PROCESS_KILL`） | **`rc=31`**：`ERROR [31 SCHEMA_VIOLATION]: COORDS_G7_REQUIRED: T2 requires G7 death/restart AND preemption/security-switch/TTL cases` | **成功拦截！** 证明 `T2` 抢占退让规则有效 |
| **CASE-3A** | `W3-03` `(X2,Y2,Z2,T2)` `TEMPLATE_D`（含 `KILL`+`TIMEOUT_TTL`+`UNEXPECTED_UID`） | `rc=0`：`PASS req_id=REQ-WMS-W3-03 status=SPEC_APPROVED evidence=source_only` | 通过 |
| **CASE-3B** | `W3-03` **复现红队缺陷 1**：删掉 `SurfaceSyncGroup` 的 `TIMEOUT_TTL` | **`rc=31`**：`ERROR [31 SCHEMA_VIOLATION]: COORDS_G7_REQUIRED: T2 requires G7 death/restart AND preemption/security-switch/TTL cases` | **成功拦截！** 证明 `SurfaceSyncGroup` 缺超时清理可被拦截 |
| **CASE-3C** | `W3-03` **复现红队缺陷 2**：删掉 `EmbeddedWindowExport` 的 `UNEXPECTED_UID` 且 `permissions: []`（仅留 `KILL`+`TTL`） | **`rc=0`（放行漏拦!!）**：`PASS req_id=REQ-WMS-W3-03 status=SPEC_APPROVED evidence=source_only` | **实证盲区 #3**：`bridge_lint.py` **无法拦截红队头号 `callingUid` 缺失缺陷！** |

### 4.3 暴露出的 6 项 v2.0.0 定义盲区与 v2.1.0 补齐清单

| 编号 | 优先级 | 暴露出的真实盲区 | 触发项 | v2.1.0 精确补齐方案 |
|---|---|---|---|---|
| **GAP-1** | **P0** | **缺「非安全红线的显式差异接受 / 能力负空间」模板**：`X3` 被硬绑死在 `Z3`（`TEMPLATE_F`），普通行为差异被迫错标为安全红线或无模板可用 | `W3-02`, `W3-08`, `W3-09` | 新增 **`TEMPLATE_G: (X3, Y1\|Y3, Z1\|Z2, T0)`**，与 `TEMPLATE_F`（`Z3` 主权宪法红线）严格区分 |
| **GAP-2** | **P0** | **`TEMPLATE_C` 锁死 `T1`、`TEMPLATE_A` 锁死 `Y3`**：`Y1` 进程内渲染层无法声明 `T2` 安全页退让；无状态进程内查表 `(X1,Y1,Z1,T0)` 无模板 | `W4-03`, `W3-09`, `W3-10` | `TEMPLATE_C` 扩展为 **`(X2, Y1, Z1, T1\|T2)`**；`TEMPLATE_A` 扩展为 **`(X1, Y1\|Y3, Z1, T0)`** |
| **GAP-3** | **P0** | **`bridge_lint.py` 漏拦 `Z2 / Y2 / HB-07` 缺失 `callingUid` (`UNEXPECTED_UID`) 鉴权用例**（`CASE-3C` 实测放行） | `W3-03`（及所有 `Y2/Z2` 跨进程入口） | 在 `bridge_lint.py` 新增 **Rule 5**：当 `Z=="Z2"` 或 `Y=="Y2"` 或含 `P-02`/`P-07.S1`/`P-12`/`HB-07` 时，强制要求 `g7_cases` 至少含一条 `UNEXPECTED_UID` 用例 |
| **GAP-4** | **P1** | **缺乏混合差异「多切片成对路由」Schema 原语**：7/15 项差异（46.7%）需拆「允许面 + 拒收面」双卡/三卡，单卡模型易漏写拒收面 | `W4-01b`, `W4-02`, `W3-04`, `W3-06`, `W3-08`, `W3-09`, `W3-10` | 在 `req-card.schema.json` 增加可选 `slice_group: { parent_gap_id, slice_role, companion_req_ids }` 并在批量校验中检查成对闭合 |
| **GAP-5** | **P1** | **缺 `FALSIFIED_UNSUPPORTED ↔ X3` 双向机检，以及 PC 形态旁路 / `SG-2` 五维授权 / `SG-3` 逐帧五元组结构化约束** | `W3-05`, `W4-01a`, `W4-02`, `W4-04` | 增补 `FALSIFIED_UNSUPPORTED ↔ X3` 双向校验，并要求 `Z2` 窗管类卡片对 `PC` 形态要么纳入实测、要么显式写入 `non_claims` |
| **GAP-6** | **P2** | **`P-04` 在 `BRIDGE_PATTERNS_CANONICAL.md` §0.1 中仅挂接 `TEMPLATE_E`（`Z2, T2`）**，漏掉 `Z1` 下的非安全近似投影 | `W3-04`, `W3-08` | 在 `TEMPLATE_B` 与 `TEMPLATE_C` 映射列同步增补 `P-04` |

### 4.4 总结裁决
- **能否直接指导开发？** **可以**：九式算子、12 项架构模式（含 6 项精确变体）与 `HB-01..HB-12` 惯用法已足以把全部 15 项 WMS 差异无损落地为 0 OHOS WMS 补丁的工程模块、状态机与验证用例；
- **当前 v2.0.0 机械覆盖度**：`5/15 (33.3%)` 一次性 `FULL_FIT`，`8/15 (53.3%)` `PARTIAL_FIT`，`2/15 (13.3%)` `DEFINITION_GAP`；
- **演进闭环**：按 §4.3 补齐前 4 项核心改动（`GAP-1` 至 `GAP-4`）发布 `nanhai_language v3.0.0` 后，15/15 WMS 差异即可达到 **100% `FULL_FIT`**，且红队抓出的 `callingUid` 缺失与 `SurfaceSyncGroup` 超时两类真实高危缺陷均可在卡片与设计契约层由 `bridge_lint.py` 静态门禁强制拦截（具体代码实现仍须配合 G4A/G7 动态验证闭环）。

---

### 4.5 `nanhai_language v3.0.0` 升级复检结论（`5/15 → 15/15 FULL_FIT`，`verified`）

按 §4.3 盲区清单完成 `nanhai_language v3.0.0` 升级后（新增 `TEMPLATE_G`、扩展 `TEMPLATE_C` 支持 `T1|T2` 与 `TEMPLATE_A` 支持 `Y1|Y3`、独立升格 `P-13`、落地 `Rule 5` 跨进程 `UNEXPECTED_UID` 强制拦截、新增 `slice_group` 与 `hardware_sensitive` 字段），通过 `python3 tools/bridge_lint.py --selftest` 对全部 15 项 WMS 差异（共 19 个允许/拒收切片）与红队负例执行复检，实测结果如下：

| 复检验证项 | v2.0.0 原状态 | v2.1.0 实测结果 | 机检证据 |
|---|---|---|---|
| **WMS-15 全量 15/15 项（19 切片）模板与规则覆盖** | `5/15 FULL_FIT`（8 `PARTIAL_FIT` + 2 `DEFINITION_GAP`） | **`15/15 (100%) FULL_FIT`** | `POS-08` PASS（含 `W4-03` `TEMPLATE_C+T2`、`W3-02/08/09` `TEMPLATE_G`、`W3-10` `TEMPLATE_A+Y1`、`W3-03` `P-13+TEMPLATE_D`） |
| **红队缺陷 `CASE-3C`（`W3-03` 删掉 `UNEXPECTED_UID`）** | `rc=0` 漏拦（高危盲区） | **`rc=31` 硬拦截！** | `NEG-17` PASS：`RULE5_CALLING_UID_AUTH` 机械拒收 |
| **物理载具与命名空间净化** | 混用 `L` 与 `Z` | 统一 `V-APP-BRIDGE / V-OH-KIT / V-GPU-MALI / V-GPU-ADRENO`、`z-order` 与 `hardware_sensitive: true` | 全仓 Schema 强制校验 |

### 4.6 `nanhai_language v3.0.0` 对抗硬化复检结论（`verified`）

在 `v3.0.0` 中针对 Round 2 学术与读者评审进一步补齐了 **12 组对抗反例（`A01..A12`）** 拦截、统一 `SG-1..SG-5` 全局护栏命名（消除与 7 门 `G1..G7` 碰撞）、统一 `P-13` 三方身份模型与模式驱动最小 `T2` 强制律，并新增独立实测负空间卡 `examples/w305-displayhash.{req.yaml,proof.json}`；经 `python3 tools/bridge_lint.py --selftest` 全量复检通过。
