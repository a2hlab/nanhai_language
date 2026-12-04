# 卷 5 · 当代工程实例剖面：`AOSP 17.0.0_r1 ⇝ OpenHarmony 7.0.0.39`（Part III · 第 8 章，v5.0.0）

> **文档角色**：第三编（当代工业实例研究）第 8 章——将第一编永恒理论与第二编正向流程实例化到当代生产基线 **`AOSP 17.0.0_r1 (API 37) ⇝ OpenHarmony 7.0.0.39 (SceneBoard, arm64)`**。  
> **版本隔离原则**：当未来操作系统演进至新版本（如 AOSP 19 或其他宿主 OS）时，只需新增平行实例剖面文件，第一编永恒理论核心（`spec/01`–`04`）无需重写。

---

## 1. 三元边界公设（Tripartite Boundary Postulate）

本实例剖面的所有需求、设计与实验结论严格受限于以下三道边界：

### 1.1 版本边界（Version Boundary）
- **源系统实例 $\mathcal{X}$**：`AOSP 17.0.0_r1`（API 37，`frameworks/base` 与 `frameworks/native` 锁定源码树）；
- **宿主系统实例 $\mathcal{Y}$**：`OpenHarmony 7.0.0.39`（SceneBoard 窗口模型与官方 SA/NDK 体系，arm64 锁定源码树）；
- **差异全集与子集关系**：69 项全局系统差异记作 $D_{69}$（机器索引见 [`examples/differences-69.json`](../examples/differences-69.json)），其中 15 项 WMS 语义差异为其子集 $W_{15} \subset D_{69}$。为消除编号冲突，PMS 12 项差异统一采用 **`PMS-01..PMS-12`**（严禁与架构模式 `P-01..P-13` 混用）。

### 1.2 契约泛化与抽样边界（Contract Generalization & Sampling Boundary）
- **面向接口与场景契约**：每一条需求通过五层一手真源管道（`process/01-SRS-EXTRACTION-METHOD.md`）绑定具体 AIDL/SDK/NDK 签名、CTS 断言、锁定参照机实测基线与宿主源码锚点；
- **未测形态显式排外**：未实测设备形态（如 `PC`、`TABLET`、`MULTI_DISPLAY`、`FOLDABLE`）与未测商业应用路径强制写入 `non_claims`，严禁默认继承。

### 1.3 硬件敏感性边界（Hardware-Sensitivity Boundary）
- **硬件无关切片（`hardware_sensitive: false`）**：纯 Java/框架层协议转译、IPC 权限门控、状态机调度与跨子系统官方 SA 适配，在相同版本边界下具备跨机型复用性；
- **硬件敏感切片（`hardware_sensitive: true`）**：凡触及渲染管线、EGL/Vulkan、硬件挖洞、GPU 缓存环、视频编解码、虚拟屏或硬件信任根（如 `W4-03`、`W4-04`、`W3-05`），必须按物理芯片与 GPU 驱动栈（如 `V-GPU-MALI` vs `V-GPU-ADRENO`）独立构建、独立取证、独立归档，严禁跨驱动栈继承真机证明。

---

## 2. 69 项全局差异分域总览（$D_{69}$）

| 子系统域 | 差异 ID 前缀 | 数量 | 核心矛盾与桥接主力方向 |
|---|---|---:|---|
| **WMS 窗口管理** | `W4-01a..W4-04`, `W3-01..W3-10` | **15** | 零 OHOS WMS 补丁铁律；父窗局部渲染下沉、跨进程私有链与安全页零延迟退让（见 `examples/wms/`） |
| **AMS 应用与进程管理** | `A-01..A-10` | **10** | 无 `system_server` 下多进程生命周期、结果回传与组件路由收敛（`P-01 / P-11 / P-12`） |
| **PMS 包管理与安装可见性** | **`PMS-01..PMS-12`** | **12** | 安装期 `<queries>` 白名单 ACL（`P-02`）、签名校验与声明式元信息映射（`P-11`） |
| **媒体、剪贴板、通知、定位与跨子系统服务** | `S-*`, `N-*`, `M-*`, `L-*`, `C-*`, `B-*` 等 | **32** | 跨子系统官方 NDK/SA 外交转译（`P-11`）为主力批量车道 `TRACK_B` |
| **全集总计** | `examples/differences-69.json` | **69** | 全部采用 4D 精确坐标与 7 套标准模板编目，经 `bridge_lint.py differences` 机械验证 |

---

## 3. 源码级工程实现 Cookbook（`HB-01..HB-11`）

> **证据声明**：本节参考锚点源自 `hanbing/src/` 只读静态审计（`evidence_level: source_only`, `verification_state: UNVERIFIED`）。其中 **`HB-02`、`HB-09`、`HB-10`** 为复合工程实践包（涵盖日志/编译/查表或补丁护栏的关联组合），阅读时按「触发症状 → 标准落法 → 致命反模式与红队护栏」查用即可。

| ID | 性质 | 触发症状（何时查本条） | 落位语言 | 标准代码落法 | 致命反模式与红队护栏 |
|---|---|---|---|---|---|
| **HB-01** | 单一惯用法 | 无 `system_server` 时 `ServiceManager` 返回 null，或 `@EnforcePermission` `Stub()` 触发栈溢出递归 | Java + Native | 进程内反射路由 + `ThreadLocal<Boolean>` 切断自举递归；无 `PermissionEnforcer` 时用 `extends Binder implements IXxx` + `attachInterface`。 | **反模式**：严禁将进程内单态误当跨进程共享权威（跨进程必须升格至 `P-01` 或 `P-07.S1/P-13`）。 |
| **HB-02** | 复合工程包 | 需要机读分级日志，且 Zygote fork 期间可能出现 FD 审计失败 | Java + C++ 宏 | `#ifndef LOG_TAG` + `[BRIDGED]/[PARTIAL]/[NO-EQUIV]/[DEFERRED]` 分级标签 + 弱符号 `oh_log_is_zygote` 跳过 Zygote 内参数句柄创建。 | **反模式**：原生库未就绪不可永久粘性关闭日志初始化；禁调 `@Deprecated stub()`；禁打明文 PII。 |
| **HB-03** | 单一惯用法 | 双端主键互不推导且会话字段散落在多个 Map 引发悬挂泄漏，或魔数哨兵与合法零值碰撞 | Java / C++ 状态层 | 双键令牌注册表（`IBinder ↔ ohHandle`）+ 单实体原子 `*SessionRecord` 单点清理 + **显式状态枚举**（`enum State { UNBOUND, VISIBLE, HIDDEN }`）或 `std::optional<T>` 表达未绑定态。 | **致命反模式（严禁）**：**绝不可用裸整型哨兵 `UNSET = -1` 混装状态与值**（易与合法零值 `View.VISIBLE == 0` 或错误码 `-1` 发生静默语义混淆）；必须同步保护 Native 回调签名。 |
| **HB-04** | 单一惯用法 | 高频读引发 IPC 风暴，或对端崩溃后残留僵尸监听 | C++ JNI ↔ Java | 带失效 `Nonce` 的旁路退化快照 + `linkToDeath`/`DeathRecipient` 联合清理。 | **反模式**：`linkToDeath` 抛 `RemoteException` 必须同步全量清理；JNI 回调线程挂 `pthread_key_create` 自动 `DetachCurrentThread`。 |
| **HB-05** | 单一惯用法 | AOSP 版本升级导致 1 个 JNI 签名漂移并拖垮整组注册 | C++ JNI | 逐方法 `RegisterNatives(cls, &m, 1)`，单条失败 `ExceptionClear()` 保留原实现，末行严格返回 `0`。 | **反模式**：严禁返回成功计数 `ok` 冒充 `JNI_OK`；必须在原生注册之后覆写。 |
| **HB-06** | 单一惯用法 | AOSP Soong 与 OHOS 套件存在双编译世界 ABI 与 C++ 标准库冲突 | C/C++ 动态边界 | 版本化 C 函数指针表（强检 `version` 与 `size`）或 `dlopen(..., RTLD_NOLOAD)` 弱探测，零跨世界头文件静态链接。 | **反模式**：替换 `namespace android` C++ 符号严禁加 `extern "C"`。 |
| **HB-06.S1** | HB-06 平台安全特化 | 动态装载路径在 ABI 校验前需限制于受信任系统库前缀 | C/C++ 动态边界 | 生产仅允许 `/system/lib64/`、`/vendor/lib64/`、`/odm/lib64/` 的合法绝对路径；拒绝空串、相对路径、控制字符、反斜杠、`..`、重复/末尾分隔符与前缀碰撞。测试态使用 `BRIDGE_HOST_TEST_TMP_PREFIX` 注入专属子目录，必须以 `/` 结尾且严禁为 `/tmp/`。 | **反模式**：`dlopen` 前不校验、把 `/system/lib64-evil/` 当前缀合法、将路径拒绝与缺失库混为同码。路径拒绝为参数无效；合法候选的库/符号装载失败为后端不可用。路径合法不证明库签名或行为可信。 |

| **HB-07** | 单一惯用法 | 孤岛进程间需经标准 Parcel 传递私有图层或停放事务 | C++ Parcel + Binder | `'OSCP'` / `'OTXP'` 魔数头 + 固定字段数防外围错位 + 私有双向 Binder。 | **反模式（Rule 5 硬拦截）**：所有控制入口首行必须执行统一三方 UID 鉴权（`owningUid / expectedHostUid / callingUid` + `generation`），失配抛 `SecurityException`。 |
| **HB-08** | 单一惯用法 | 需处理负 `z-order` 媒体层、局部拖拽覆盖或 NDK 离屏合成 | C++ RS + GL/EGL | 设 `hwBelow=1` (`XCOM`) 父窗硬件挖洞 + 固定输出环（`kRing=4`）与纹理 LRU 硬顶（`kImportCap=32`）。 | **反模式**：父窗断联或切入安全页必须立即 `oh_layer_detach` 并归还 GPU release fence，严禁滞留上一帧。 |
| **HB-09** | 复合工程包 | 跨平台位掩码/枚举易猜错，且核心规则需脱离真机进行宿主侧单测 | C++ `constexpr` + 纯 Java | 逐名核对双侧真实头文件生成有序 `constexpr` 查表（未映射显式返回 `std::nullopt` 或显式 `UNMAPPED` 枚举）+ 零 `android.*` 依赖纯逻辑核。 | **反模式**：未知值严禁静默映射为 `0`（如未知电量严禁伪报 `0%`）。 |
| **HB-10** | 复合工程包 | 确需极窄非 WMS 宿主补丁且宿主 `-fno-exceptions` 易触发 `abort()` | OHOS C++ 补丁 | `foundation/window/` 坚持 0 补丁；AMS/BMS 仅对 `APP_ANDROID` 租户开极窄旁路 + 入口全量无异常 JSON Schema 预检。 | **反模式**：跳过系统检查不得连带绕过 `exported` 与声明权限；凡启用 `HB-10` 强制入 `TRACK_C`。 |
| **HB-11** | 单一惯用法 | 异步回调早于父实体或主窗创建到达导致事件丢失或锁重入死锁 | Java + C++ 队列 | 发放负数临时凭证并扣留可见标记，事件入原子 `pending` 队列，就位后复制至局部变量**锁外排空回放**。 | **反模式**：严禁持锁执行跨进程或回调派发；父亡清空队列；逆转状态覆盖旧请求。 |

---

## 4. 独立验证测试床（`HB-12`）

- **`HB-12`（纯标准 Android 独立探针与负空间拒收测试床）**：归属**验证设施**（不计入源码实现惯用法 `HB-01..HB-11`）。要求零 `adapter.*` 私有导入，确保同一 SHA-256 探针 APK 在锁定 `<ANDROID_REF_DEVICE>` 与 `<OH_TARGET_DEVICE>` 原样双跑；同时压测正向允许面契约与负空间拒收面，以宿主外部独立可观测事实（`hidumper`、窗口树、通知记录、合成截屏像素、系统安全审计）作为唯一判据，严禁桥层日志自证。

---

## 5. 双向机检 `P ↔ HB` 服务关系矩阵（`Serves(HB, P)`）

为彻底封堵“仅填一个无关 `HB` 或仅填 `HB-12` 逃避覆盖检查”的漏洞（`A08`、`A11`），`tools/bridge_lint.py` 强制执行**双向覆盖法则**：
1. **每个实现惯用法均有服务对象**：$\forall h \in \text{eng\_idioms} \setminus \{\text{HB-12}\},\ \exists p \in \text{arch\_patterns}: \text{Serves}(h, p)$（无模式纯查表仅允许 `HB-09` 与 `HB-02`）；
2. **每个选定架构模式均有落地惯用法支撑**：$\forall p \in \text{arch\_patterns},\ \exists h \in \text{eng\_idioms} \setminus \{\text{HB-12}\}: \text{Serves}(h, p)$。

| 工程惯用法 | 正式服务的规范架构模式集合 `Serves(HB, P)`（零弃用别名） |
|---|---|
| `HB-01` | `P-01, P-06, P-07, P-10, P-11, P-12` |
| `HB-02` | `P-02, P-04, P-05, P-06, P-08, P-10, P-10.S1, P-11, P-12` |
| `HB-03` | `P-01, P-03, P-03.S1, P-03.S2, P-04, P-04.S1, P-07, P-07.S1, P-13` |
| `HB-04` | `P-01, P-02, P-04, P-05, P-06, P-07, P-07.S1, P-11, P-12, P-13` |
| `HB-05` | `P-03, P-10, P-11, P-12` |
| `HB-06` | `P-04, P-04.S1, P-06, P-09, P-10, P-11, P-12` |
| `HB-07` | `P-07.S1, P-13` |
| `HB-08` | `P-03, P-03.S1, P-03.S2, P-04, P-04.S1, P-07.S1` |
| `HB-09` | `P-02, P-05, P-09, P-10, P-11` *(亦可用于无模式纯查表)* |
| `HB-10` | `P-02, P-12` |
| `HB-11` | `P-01, P-03, P-04, P-05, P-06, P-07, P-07.S1, P-11, P-12, P-13` |

---

## 6. 物理部署载具目录（`V-*`，归属实现部署层）

| 载具唯一 ID | 部署边界与信任域 | 默认硬件敏感性 | 车道与风险约束 |
|---|---|---|---|
| **`V-APP-BRIDGE`** | 目标 Android 应用进程沙箱内（与调用方同 UID） | `false` | 满足 0 宿主补丁与公理 4 时可入 `TRACK_B`（`R0/R1`） |
| **`V-OH-KIT`** | 宿主公开/版本化 NDK/SA ABI 消费边界 | 视目标子系统而定 | 经 `HB-06` 弱耦合消费，`TRACK_B` 首选（`R1`） |
| **`V-GPU-MALI`** / **`V-GPU-ADRENO`** | 设备专属图形合成、EGL 与驱动栈 | **`true`（强敏感）** | 按机型独立构建归档，严禁跨驱动栈继承真机证据 |
| **`V-ZYGOTE-BOOT`** | 孵化器与 `boot_image` 全局引导镜像 | `false`（高爆炸半径） | 强制 `TRACK_C`（`R2/R3`），整组构建、整组校验 |
| **`V-BRIDGE-DAEMON`** | 跨 UID 极简系统守护进程 `D_B` 或窄补丁 | `false`（高 TCB） | 强制 `TRACK_C`（`R3`），独占列车、独立安全复审与人工 GO |
