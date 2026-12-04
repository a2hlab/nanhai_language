# 第 21 章（子系统 $\mathcal{S}_3$）　活动、进程与组件生命周期（AMS）

> **对应 3D 绿色粉笔黑板彩版**：主版 **`Plate 02`**（《范式 VI 同栈组件编排与极窄门禁拓扑》）与 **`Plate 08`**（《$\mathcal{Q}_6 \otimes \mathcal{S}_5$ 30 格正交张量魔方：$\mathcal{S}_3$ 纵切全检锚点》）；安全主权红线与三支柱准入防线联映 **`Plate 12`**。
> **卷属与正交边界**：第五卷（纵切五大正交子系统端到端实证：`AOSP 17.0.0_r1` $\leadsto$ `OpenHarmony 7.0.0.39`）第三章。本章以第三卷六大正交维度（$\mathcal{Q}_1$–$\mathcal{Q}_6$）与第一卷四重完备性定理（$\mathbf{R} \to \mathbf{D} \to \mathbf{I} \to \mathbf{V}$）解剖活动、进程与组件生命周期编排子系统 $\mathcal{S}_3$，完整覆盖全局差异账本中的全部 **10 项 AMS 核心差异（`A-01`–`A-10`）**。本章聚焦 `Intent` $\leftrightarrow$ `Want` 状态机、`IsAndroidServiceTarget` 极窄门禁必要性与可撤回性、跨进程 `DeathRecipient` 死亡联合回收，以及外部 Activity 拉起时的 **PMS $\to$ AMS $\to$ WMS** 严格权威顺序证明；窗口图形渲染见第 20 章，包安装与签名可见性策略见第 22 章。
> **证据分级与诚实边界声明**：本章所有数学证明与三支柱权威顺序定理标注 `[AXIOMATIC_PROOF]`；全部源码路径、`ability_manager_service.cpp.patch` 逐行核验、`PendingIntentController` / `ActivityManagerAdapter` 静态事实、`differences-69.json` 规范坐标与 `D_B` 协议规约均标注 `[LOCAL_TREE_VERIFIED]`，并严格维持 **`evidence_level: source_only`、`verification_state: UNVERIFIED`**。凡参考实现文档中登记的“已上机”（如同任务内 `for-result` 或任务归属）均仅作为静态转述线索，绝不宣称为本工作区独立复验通过（`HOST_VERIFIED` / `DEVICE_VERIFIED`）；一切未实测冷启动耗时与 OOM 内存指标均标为**待实机标定项（Measurement Slot）**。

---

## 21.1 核心命题、双系统本体对照与 `system_server` 缺位重构

在经典 Android 架构中，`ActivityManagerService`（AMS）与 `ActivityTaskManagerService`（ATMS）驻留于拥有全局上帝视角的中心特权进程 `system_server` 之内，统一掌控四大组件路由、任务栈（Task/Document）拓扑、`startActivityForResult` 一次性结果回传、`Service` 按需拉起与绑定、有序/粘性广播队列、`PendingIntent` 跨死亡持久化以及 `OomAdjuster` 进程优先级调度 `[UPSTREAM_PUBLIC_REPO_VERIFIED]`。

在范式 VI（原生共存全框架桥）的 `AOSP 17.0.0_r1 ⇝ OpenHarmony 7.0.0.39` 落地中，系统不再运行独立的 Android `system_server`，而是将组件编排直接映射到 OpenHarmony 原生的 `AbilityManagerService`（OH AMS）、`AppMgrService`（OH AppMS）、`CommonEventService` 与 `WantAgent` 底座之上 `[LOCAL_TREE_VERIFIED]`。由此产生的核心科学矛盾在于：**进程内 Java 适配层（`V-APP-BRIDGE`）只能观察单一应用进程的局部记忆，既无法跨越进程死亡保存 `resultTo` / `PendingIntent` 权威，又会遭遇宿主 OH AMS 对普通应用启动 `SERVICE ExtensionAbility` 的 `CHECK_CALLER_IS_SYSTEM_APP` 权限拦截；但若盲目在宿主重建第二个全功能 `system_server`，又会破坏单栈架构、导致 TCB 失控与内核/宿主侵入度崩塌** `[AXIOMATIC_PROOF]` `[LOCAL_TREE_VERIFIED]`。

本章给出这一矛盾的正交工程解：① **轻量化最小 TCB 账本 `D_B`（`P-01`）**——一期严格收敛为仅承载 `ResultEvent` 与 `PendingIntentRecord` 两个固定 Schema 对象，配合 `CP0..CP6` WAL 提交点，绝不演化为第二套全局内核；② **唯一极窄宿主门禁 `IsAndroidServiceTarget`（`P-12` / `HB-10`）**——仅 3 个 hunk、不足 60 行 C++，严格限定 `BundleType::APP_ANDROID` 的 `SERVICE` 扩展并 100% 保留可见性与权限校验，对原生 OH 流量零触碰且可一键回退；③ **PMS $\to$ AMS $\to$ WMS 严格权威顺序律**与**跨三支柱幂等死亡联合回收事务** `[LOCAL_TREE_VERIFIED]` `[AXIOMATIC_PROOF]`。

### 21.1.1 双系统 $\mathcal{S}_3$ 本体结构对照表

| 能力域 | 源系统 $\mathcal{X}$：`AOSP 17.0.0_r1`（API 37） | 宿主系统 $\mathcal{Y}$：`OpenHarmony 7.0.0.39` | 主导失配维度 | 桥接架构落位与约束 |
|---|---|---|---|---|
| **页面、任务与文档栈** | `Activity` / `Task` / `ATMS`（`launchMode`、文档任务多实例恢复、`navigateUpTo` 父链） | `UIAbility` / `Mission` / `SceneBoard` 任务会话（跨任务调度由宿主主权控制） | `2D` 任务状态机 + `4D` 拓扑归属 | 0 改 `SceneBoard` 主循环；同任务路由在适配层闭合，跨冷启动文档归属交 `D_B` 持久键 + `task lease` 分离管理（`A-01`、`A-09`） |
| **路由载荷与延迟令牌** | `Intent`（显式/隐式、`ComponentName`、标志位、Parcelable/Binder `extras`）+ `PendingIntent`（`ONE_SHOT` 原子消费、fill-in 合并、跨进程死亡存续） | `Want`（`bundleName`/`abilityName`/`parameters` 键值映射，原生不支持透明透传任意 Android Binder `extras`）+ `WantAgent` / `PendingWantManager` | `1D` 序列化模型 + `2D` 持久化生存期 | 构建显式 `Intent` $\leftrightarrow$ `Want` 规范投影状态机；Binder `extras` 无法 JSON 替代时必须显式声明残差；`PendingIntent` 采用 `D_B` 元数据 + 受信 `WantAgent` 镜像（`A-08`） |
| **后台服务与跨进程绑定** | `Service`（`startService` / `bindService` / `stopService` / `startForeground` 持续后台与通知绑定） | `ExtensionAbility`（`SERVICE` 扩展默认受 `CHECK_CALLER_IS_SYSTEM_APP` 拦截，普通三方应用禁止直接启停）；持续任务受 `BackgroundTasks` 与能效预算约束 | `3D` 系统调用门禁 + `2D` 服务连接租约 | 仅在 `ability_manager_service.cpp` 开设极窄 `IsAndroidServiceTarget` 门禁（`Y4` / `TRACK_C`），业务 Binder 仍在目标应用进程直连执行（`A-04`）；`startForeground` 外交转译为宿主持续任务与通知预算，不承诺无限存活（`A-05`） |
| **广播与事件总线** | `BroadcastQueue`（系统隐式广播、静态接收者冷唤醒、粘性广播、有序广播 `resultTo` 与 `abortBroadcast` 链） | `CommonEventService`（系统公共事件发布/订阅，默认不直接投递至 Android 静态清单接收者，无跨进程 Android 有序结果链） | `2D` 有序中止链 + `3D` 系统粘性权限 | 建立 `androidAction -> CommonEvent` 白名单窄映射（`A-06`）；有序广播跨进程结果与中止链由 `D_B` `ordered result ledger` 承接（`A-07`） |
| **进程管理与后台启动限制** | 后台启动 Activity 10 秒宽限豁免；`clearApplicationUserData` / `killBackgroundProcesses` / 诊断接口 | 严格前台页面启动检查（无 10 秒宽限）；应用数据清理与强杀受高敏管理权限门禁保护 | `3D` 后台/管理主权 | 后台启动收窄为白名单 `route` 预检（`A-02`）；禁止以“假成功返回 `true`”掩盖未执行管理调用，强制绑定宿主 `effect receipt` 或 `UNSUPPORTED`（`A-10`） |

---

## 21.2 AMS 10 项全景规格与四维坐标账本（`A-01`–`A-10`）

严格对齐 `differences-69.json`（`v3.0.0` 冻结坐标与模板）并综合 `ams-pms-22-bridge-architecture.md` 的纯 WHAT SRS、纯 HOW SDS 与 G3$\leftrightarrow$G7 注入点，完整列出全部 10 项 AMS 差异（零删项，且全部标注 **`hardware_sensitive: false`**） `[LOCAL_TREE_VERIFIED]`：

| 差异 ID | 场景名称 | `v3.0.0` 精确 `(X,Y,Z,T)` 与模板 | 主导模式 (`P-*`) 与关键惯用法 | 核心状态机与 G3（越权）/ G7（回收）对偶注入点 | 当前静态源码基准与诚实状态 |
|---|---|---|---|---|---|
| **`A-01`** | 文档任务 / 多实例恢复 | `(X2, Y2, Z2, T2)` · `TEMPLATE_D` | `P-01`（`D_B` 文档账本）· `HB-03,04,12` | `UNSEEN -> MAPPED -> ACTIVE -> SUSPENDED -> RESTORED \| EXPIRED \| REJECTED`；G3：跨包冒领/伪 `generation`；G7：强杀/卸载（仅清临时 lease，重签即 `EXPIRED`） | 任务归属 `R-ADP-070` 已有局部进展，文档持久账本未闭合（`source_only`, `UNVERIFIED`） |
| **`A-02`** | 后台 / 非页面启动拦截 | `(X2, Y3, Z2, T2)` · `TEMPLATE_E` | `P-12`（白名单窄路由）· `HB-02,04,12` | `REQUESTED -> PRECHECK -> ALLOWED \| DEFERRED \| REJECTED -> LAUNCHED \| EXPIRED`；G3：后台强弹/伪前台 token/缺 route；G7：失焦/宿主重启撤临时 token | OH 缺 10s 豁免且抛 `SecurityException`（`D2.1-13` 待排期，`source_only`, `UNVERIFIED`） |
| **`A-03`** | 跨应用结果 / 状态丢失 | `(X2, Y2, Z2, T2)` · `TEMPLATE_D` | `P-01`（`D_B` 结果账本）· `HB-03,04,12` | `ABSENT -> ACCEPTED -> CLAIMED -> DELIVERED`（异常 `EXPIRED \| RETRYABLE \| REVOKED`）；G3：错 owner/重复消费/伪跨 UID 句柄；G7：双端强杀记 `DROPPED` | 同任务 `for-result`（`R-ADP-069`）局部闭合，跨任务跨应用（`D2.3-02`）待闭合（`source_only`, `UNVERIFIED`） |
| **`A-04`** | 跨进程服务启动 / 绑定缺失 | `(X2, Y2, Z2, T2)` · `TEMPLATE_D`（启用窄门时 `Y4`/`P-12` 入 `TRACK_C`） | `P-01, P-12`（`IsAndroidServiceTarget`）· `HB-04,10,12` | `DECLARED -> ELIGIBLE -> STARTING -> BOUND -> DISCONNECTED -> REBINDING \| EXPIRED \| REJECTED`；G3：未声明 route/越权非 `APP_ANDROID`；G7：服务进程骤死联清 lease 与 pending result | `ability_manager_service.cpp.patch` 已有窄门；`REMOTE_ANDROID` 数据面与 Binder extras（`D2.7-14`）待设计（`source_only`, `UNVERIFIED`） |
| **`A-05`** | 前台服务 / 持续后台语义差异 | `(X2, Y3, Z1, T1)` · `TEMPLATE_B`（启用撤权预算升 `Z2/T2`） | `P-11`（持续任务+通知投影）· `HB-02,04,06,12` | `REQUESTED -> CLASSIFIED -> NOTIFIED -> RUNNING -> THROTTLED -> STOPPED`；G3：无通知/未授权类型；G7：通知撤销/能效耗尽/强杀停机清理 | `startForeground` 当前无效果（`D2.7-05` 待排期，`source_only`, `UNVERIFIED`） |
| **`A-06`** | 系统广播 / 粘性 / 唤醒覆盖 | `(X2, Y3, Z1, T1)` · `TEMPLATE_B`（粘性白名单门升 `Z2/T2`） | `P-11, P-05`（`CommonEvent` 白名单映射）· `HB-02,04,09,12` | `REGISTERED -> MATCHED -> DISPATCHED -> ACKED \| DROPPED \| EXPIRED`；G3：非白名单 action/伪系统 sticky；G7：接收者死亡/SA 重启撤订阅 | 粘性降级（`R-ADP-048`）已有进展；静态接收者未投递（`D2.6-20` 待排期，`source_only`, `UNVERIFIED`） |
| **`A-07`** | 有序广播结果 / 中止链不完整 | `(X2, Y2, Z2, T2)` · `TEMPLATE_D` | `P-01`（有序结果账本）· `HB-03,04,12` | `QUEUED -> DELIVERING(i) -> FINISHED(i) -> NEXT \| ABORTED -> FINALIZED`；G3：伪优先级/重复中止/伪 extras；G7：中间接收者死亡标记不完整链路 | 广播 Binder extras 跨进程丢失（`D2.3-05` 待排期，`source_only`, `UNVERIFIED`） |
| **`A-08`** | `PendingIntent` 外部触发与持久性 | `(X2, Y3, Z1, T1)` · `TEMPLATE_B`（叠加 `D_B` 账本为 `Y2/Z2/T2`） | `P-11, P-01`（`D_B` 元数据 + 受信 `WantAgent` 镜像）· `HB-03,04,06,12` | `ABSENT -> LIVE -> CONSUMED(ONE_SHOT) \| CANCELED \| EXPIRED`；G3：错 creator/重放已消费/跨代触发；G7：卸载/重启/owner 死后置 `tombstone` | 现行 `PendingIntentController.java` 为进程内弱引用权威，`D_B` 持久化待实施（`source_only`, `UNVERIFIED`） |
| **`A-09`** | 任务导航 / 跨应用路由差异 | `(X2, Y1, Z1, T1)` · `TEMPLATE_C` | `P-07`（任务来源本地账本）· `HB-03,12` | `ROUTABLE -> NAVIGATING -> ARRIVED \| FALLBACK \| REJECTED`；G3：无真实 parent 伪报成功/伪来源；G7：父任务死亡或代际失效清 parent lease | `navigateUpTo` 当前恒失败（`D2.7-02` 待排期，`source_only`, `UNVERIFIED`） |
| **`A-10`** | 清理数据 / 进程管理假成功 | `(X2, Y3, Z2, T2)` · `TEMPLATE_E` | `P-12, P-10.S1`（真实管理路由 + `effect receipt` 审计）· `HB-02,06,12` | `REQUESTED -> AUTHORIZED -> EXECUTING -> EFFECT_CONFIRMED \| UNSUPPORTED \| DENIED \| FAILED`；G3：无管理资格/伪 `true`；G7：操作超时/宿主重启落未完成审计 | 进程管理无效（`D2.7-11`）且新增 `CreateModalUIExtension`/`DataAbility` 伪成功缺陷（`D2.7-23`，`source_only`, `UNVERIFIED`） |

---

## 21.3 四大核心机理形式化与源码级深剖

### 21.3.1 `Intent` $\leftrightarrow$ `Want` 状态机与 `D_B` 最小 TCB 持久化协议

Android `Intent` 与 OpenHarmony `Want` 在结构形态上高度相似（均包含目标组件、Action、URI、MIME Type 与键值对），但在三个深层语义面上存在不可忽略的失配 `[LOCAL_TREE_VERIFIED]`：

1. **载荷与句柄语义失配（`Binder` / `Parcelable` `extras`）**：Android 应用频繁在 `Intent` 附加跨进程 `IBinder` 回调、自定义 `Parcelable` 或临时 URI 授权标志（`FLAG_GRANT_READ_URI_PERMISSION`）。OpenHarmony `Want.parameters` 面向序列化基础类型，无法透明搬运任意 Android `IBinder` 对象（静态审计已记录 `D2.7-14` 与 `D2.3-05` 两项跨进程 `Binder extras` 丢失缺陷）。因此，规范状态机必须显式区分**可无损投影子集**（纯标量、规范 URI 字符串、显式组件名）与**非可投影对象**：凡遇不可序列化句柄或无 `grantReceipt` 证明的 URI 标志，严禁静默丢弃并冒充完整投递，必须返回显式 `UNAVAILABLE` / `DENY_INVALID` 或走受控 `D_B` 协议句柄 `[LOCAL_TREE_VERIFIED]`。
2. **一次性结果与 `PendingIntent` 跨死亡原子性（`D_B` 一期双对象收敛）**：
   - 静态核查显示，既有 `PendingIntentController.java`（L7–L23, L252–L363）虽实现了进程内 `ONE_SHOT` 原子取消（L603–L609）与 `sendInner` fill-in 规则（L611–L639），但其权威表驻留于单应用 Java 进程内存，进程被 `SIGKILL` 杀掉即瞬间蒸发 `[LOCAL_TREE_VERIFIED]`；
   - 为避免 `D_B` 膨胀为第二个无边界 `system_server`，一期 TCB 经两轮红队收敛严格限定仅承接 **`ResultEvent`**（`A-03`）与 **`PendingIntentRecord`**（`A-08`）两个固定 Schema 对象，明确排除 `URI grant`、`Provider CRUD`、`Toast`、`Widget` 与任意业务 `Intent` 执行；
   - `D_B` 的单写者 WAL 事务严格执行七级提交点 **`CP0_BEGIN` $\to$ `CP1_JOURNAL_DURABLE` $\to$ `CP2_INDEX_DURABLE` $\to$ `CP3_SNAPSHOT_RENAMED` $\to$ `CP4_COMMIT_DURABLE` $\to$ `CP5_DELIVERY_CLAIM` $\to$ `CP6_ACK_DURABLE`**（每条记录含长度、Schema 版本、前序哈希、载荷哈希、设备绑定 MAC 与 CRC）：在 `CP4` 之前遭遇 `kill -9` 绝不对外返回 `accepted`；`ONE_SHOT` 消费必须在 `CP5` 经 journal 内原子 CAS（Compare-and-Swap）锁定唯一 `deliveryId`，且仅当目标 Android 适配层实际解析 `ResultInfo`、核验 `taskGeneration` 与 `activityInstanceId`、入队主线程并返回 `RESULT_ACK(accepted)` 落盘 `CP6` 后，方才认定送达完成——**绝不将 OH `StartAbility` 返回码单方面冒充为 Android 端投递成功** `[LOCAL_TREE_VERIFIED]`。
3. **阻断“假成功”（`A-10` / `D2.7-23`）**：增量审计在参考实现中捕捉到新增缺陷 `D2.7-23`（`CreateModalUIExtension` / `DataAbility` 方法返回假成功）。为此，`A-10` 强制引入 **`effect receipt` 不变量**：任何数据清理、进程终止或受控组件创建操作，其返回值必须绑定宿主真实执行回执或结构化 `UNSUPPORTED` / `DENIED`，彻底封死适配层自行构造 `return true` 的作弊路径 `[LOCAL_TREE_VERIFIED]`。

```mermaid
stateDiagram-v2
    [*] --> ABSENT
    ABSENT --> ACCEPTED : "RESULT_PUT + CP4_COMMIT_DURABLE"
    ACCEPTED --> CLAIMED : "CP5_DELIVERY_CLAIM (原子 CAS deliveryId)"
    CLAIMED --> DELIVERED : "目标端核验 generation + CP6_ACK_DURABLE"
    CLAIMED --> RETRYABLE : "回调失败 / 对端骤死 / Lease 超时"
    RETRYABLE --> ACCEPTED : "新宿主握手 (禁复用旧 deliveryId)"
    ACCEPTED --> EXPIRED : "TTL 到期或目标永久死亡"
    ACCEPTED --> REVOKED : "卸载 / 重签 / installGeneration 递增"
    CLAIMED --> REVOKED : "安全代际失效"
    DELIVERED --> [*] : "写入 Tombstone (永不重放)"
    EXPIRED --> [*] : "仅留审计摘要 (清除 Payload)"
    REVOKED --> [*] : "Fail-Closed 撤销"
```

### 21.3.2 `IsAndroidServiceTarget`（`Y4` / `P-12` / `HB-10`）窄门禁必要性证明与一键可撤回性

在第五卷前两章坚持“零 WMS 补丁”的背景下，为何在 $\mathcal{S}_3$（AMS）的 `A-04` 跨进程服务路径中允许存在一处触及宿主 `ability_manager_service.cpp` 的 **`Y4` 极窄门禁补丁**？遵循 $\mathcal{Q}_5$ 演进性与侵入度治理律，任何 `Y4` 补丁在获准进入 `TRACK_C` 前，必须同时通过**必要性证明、最小权限边界证明与一键可撤回性证明** `[AXIOMATIC_PROOF]` `[LOCAL_TREE_VERIFIED]`。

1. **源码逐行核验（`ability_manager_service.cpp.patch`，共 3 个 hunk，L12–L59）** `[LOCAL_TREE_VERIFIED]`：
   - **Hunk 1（辅助谓词 `IsAndroidServiceTarget`，L12–L33）**：仅当同时满足三个合取条件——① `extensionType == AppExecFwk::ExtensionAbilityType::SERVICE || extensionType == AppExecFwk::ExtensionAbilityType::UNSPECIFIED`；② `want.GetBundleNameRef()` 非空；③ 经 `BundleManagerHelper` 查询目标 `ApplicationInfo` 确证 `appInfo.bundleType == AppExecFwk::BundleType::APP_ANDROID`——才返回 `true`，其余全部场景（含全部原生 OH HAP/HSP 与非 Service 扩展）恒返回 `false`；
   - **Hunk 2（`AbilityManagerService::StartExtensionAbility`，L35–L46）**：将原对非系统扩展恒传 `true` 的 `checkSystemCaller` 参数改写为 `!IsAndroidServiceTarget(want, GetValidUserId(userId), extensionType)`，**仅豁免系统应用调用方检查，同时完整保留 `CheckOptExtensionAbility` 内部的包可见性、`android:exported` 与声明权限校验**；
   - **Hunk 3（`StopExtensionAbility` 路径，原 L4955 处，patch L49–L59）**：在 `CHECK_CALLER_IS_SYSTEM_APP` 宏条件中追加 `&& !IsAndroidServiceTarget(want, GetValidUserId(userId), extensionType)`，对称放行合法 Android `stopService` 终止语义。
2. **定理 21.1（`IsAndroidServiceTarget` 窄门禁必要性与非干涉定理）** `[AXIOMATIC_PROOF]` `[LOCAL_TREE_VERIFIED]`：
   - **必要性**：OpenHarmony 7.0 将三方应用通过 `StartExtensionAbility` / `StopExtensionAbility` 拉起 `SERVICE` 类型扩展的能力硬编码限制为系统应用（`CHECK_CALLER_IS_SYSTEM_APP`）。若坚持完全 `Y1/Y2` 零补丁，普通 Android 应用无法通过宿主 `AppSpawn` 按需拉起位于独立进程中的目标 Android `<service>`（`ActivityManagerAdapter.java:530-533` 在无该窄门时被迫直接返回 `0` 拒绝 `REMOTE_ANDROID` 服务）；而在用户态另起常驻守护进程越权代拉又会引入更大的高特权常驻 TCB。因此，在宿主已有 `ExtensionAbility` 调度引擎入口开设租户隔离锁孔，是 TCB 最小化的唯一帕累托最优解；
   - **原生零触碰（非干涉性）**：对于一切原生 OpenHarmony 应用（`bundleType != APP_ANDROID`）及一切非 `SERVICE` 扩展类型，`IsAndroidServiceTarget` 确定性求值为 `false`，`!IsAndroidServiceTarget` 退化为恒 `true`，宿主代码执行路径与原生基线逐字节等价；
   - **一键可撤回性与 `TRACK_C` 硬纪律**：该补丁仅修改单个文件、3 个局部 hunk（总计不足 60 行），登记于主补丁清单并通过 `apply_ohos_patches.sh` 双层 `reverse-check` 幂等管理；撤回该单个补丁即令 `abilityms.z.so` 完整回退至宿主原始行为，且须配合 `HB-10`（无异常预检、禁止绕过 `exported` 与声明权限）与串行 `TRACK_C` 独占安全复审 `[LOCAL_TREE_VERIFIED]`。

### 21.3.3 跨进程 `DeathRecipient` 死亡联合回收（`HB-04`）与跨 ABI 重连屏障（`HB-06`）

在冻结规范 `spec/05-AOSP17-OH70-PROFILE.md` v3.0.0 中，`linkToDeath`/`DeathRecipient` 死亡联合清理与失效 `Nonce` 归属 **`HB-04`**，双编译世界 `dlopen`/版本化 C 函数指针表屏障归属 **`HB-06`**；二者职责正交，协同构成跨进程死亡感知与宿主 SA 弱探活/重连闭环 `[LOCAL_TREE_VERIFIED]`。

跨进程组件最隐蔽的可靠性灾难是**部分死亡导致的三支柱状态分裂**：例如宿主进程或远端服务进程被内核 OOM Killer 或用户强杀（`SIGKILL`），若仅清理了 AMS 的服务连接表，而未联动撤销 WMS 挂接的 `SurfacePackage`/焦点与 PMS 登记的临时 URI grant，便会遗留僵尸图层、孤儿 `resultTo` 与过期权限句柄。

为此，定义**三支柱统一死亡联合回收事务（Triad Idempotent Death Reclamation）** `[AXIOMATIC_PROOF]` `[LOCAL_TREE_VERIFIED]`：
- **统一联合主键**：全系统围绕单一不可伪造三元组 $\kappa = (\text{ownerInstance}, \text{installGeneration}, \text{taskGeneration})$ 索引跨支柱租约（其中 `ownerInstance` 为安装期签发的 256 位随机数，绝不裸用可复用的 `PID` 或单一 `UID`）；
- **双向死亡感知**：AOSP 侧经 `IBinder.linkToDeath`（`HB-04`）、OH 侧经 `IRemoteObject::AddDeathRecipient`（已在 `bundle_data_mgr.cpp:6275-6284` 核实原语存在）双向监控目标进程、桥接代理与宿主 SA；若绑定时即抛 `RemoteException`，当场同步触发全量清理；
- **严格反序幂等回收序列**：任一关键进程或宿主 SA 死亡、或包卸载/换签触发代际递增时，按如下固定拓扑序锁外执行（`HB-11` 防重入死锁）：
  1. **WMS 支柱先行摘除可见面**：释放关联 `Surface` / `oh_layer_node`、归还 GPU release fence、撤销输入焦点与 `InputChannel`、清理未就绪 `SurfaceSyncGroup`；
  2. **AMS 支柱结算生命周期与账本**：撤销 `serviceLease`、将未送达 `resultKey` 置为 `EXPIRED`/`DROPPED`、取消/作废失效 `PendingIntent` 与 `CommonEvent` 订阅、释放前台服务通知与能效租约；
  3. **PMS 支柱注销安全凭据**：撤销关联 URI 临时/持久授权、刷新包可见性与签名索引缓存、回滚未提交安装会话；
  4. **写入单一幂等 `death_receipt`**：记录回收时间戳与代际，重复触发的死亡通知命中该回执后直接返回“已完成”，绝不重复释放资源或伪造新的业务成功事件 `[LOCAL_TREE_VERIFIED]`。

### 21.3.4 外部 Activity 拉起与跨 UID 嵌入的严格权威顺序证明（PMS $\to$ AMS $\to$ WMS）

在三支柱协同场景（典型如应用 A 拉起应用 B 的外部 Activity，或应用 A 经跨 UID 嵌入展示应用 B 的 `SurfacePackage`）中，三个子系统之间的调用与裁决顺序绝非可任意交换的工程偏好，而是由安全主权与资源守恒决定的**偏序不变量**。

- **定理 21.2（三支柱严格权威偏序定理：$\text{PMS} \prec \text{AMS} \prec \text{WMS}$）** `[AXIOMATIC_PROOF]`：
  设跨应用启动或跨 UID 嵌入事务 $\tau$ 涉及三个权威支柱：
  - $\mathcal{P}$（PMS/Security）：裁决组件存在性、`<queries>` 包可见性（`PMS-01`）、真实 Android 证书链与 UID 身份（`PMS-03`）、运行时 `AccessToken` 权限（`PMS-04`）及 URI 授权证明（`PMS-02`），并阻断全部 `Z3` 宪法红线；
  - $\mathcal{A}$（AMS）：基于 $\mathcal{P}$ 签发的已验证 `(package, component, ownerInstance, installGeneration)` 裁决后台启动门禁（`A-02`）、任务/文档归属（`A-01`）、`resultTo` 代际（`A-03`）、`IsAndroidServiceTarget` 服务租约（`A-04`）与 `PendingIntent` 合法性（`A-08`）；
  - $\mathcal{W}$（WMS）：基于 $\mathcal{A}$ 签发的有效 `(taskLease, sessionOwner, generation)` 校验真实 `parentId`/宿主归属、安全页退让（`SG-5`）与三方 UID（`P-13` Rule 5），最终分配 `Surface` 与输入焦点。

  则事务 $\tau$ 安全且无泄漏的必要条件是执行顺序严格满足 $\mathcal{P} \prec \mathcal{A} \prec \mathcal{W}$，且具备**短路吸收与误差无损透传性质**：任一前序支柱返回 `DENIED` 或 `UNSUPPORTED`，后续支柱必须零执行且原始拒绝码必须原样向上透传，严禁任何下级支柱补填 `true`。

- **反证法证明** `[AXIOMATIC_PROOF]`：
  1. *假设允许 $\mathcal{A} \prec \mathcal{P}$（AMS 先于 PMS 准入）*：则恶意低权限进程可在未通过 `<queries>` 可见性与组件导出/签名校验前，先探测目标应用是否已安装并诱发 AMS 创建冷启动任务或分配 `taskLease`（构成包存在性侧信道泄漏与未授权后台唤醒），且一旦后续 PMS 拒收，AMS 需回滚已孵化的宿主进程，破坏最小爆炸半径；
  2. *假设允许 $\mathcal{W} \prec \mathcal{A}$ 或 $\mathcal{W}$ 越权代替 $\mathcal{P}$ 授信*：则恶意进程可绕过 AMS 后台启动限制（`A-02`）或 PMS 签名校验（`PMS-03`），直接向 WMS 申请窗口会话或挂载远端 `SurfacePackage`，制造出无合法任务归属的“幽灵悬浮窗”或跨 UID 点击劫持表面；
  3. *假设 $\mathcal{P}$ 代替 $\mathcal{W}$ 直接建窗*：将破坏 `SG-5` 安全页隔离与 `SceneBoard` 真实父会话不变量。
  因此，$\mathcal{P} \prec \mathcal{A} \prec \mathcal{W}$ 是跨三支柱零越权、零幽灵资源的唯一严格偏序。证毕。

```mermaid
sequenceDiagram
    participant Caller as "发起方应用 A (UID_A)"
    participant PMS as "支柱 1: PMS / Security (先序准入)"
    participant AMS as "支柱 2: AMS / D_B (生命周期与租约)"
    participant WMS as "支柱 3: WMS / SceneBoard (可见表面)"

    Caller->>PMS: "1. 解析外部 Intent / 跨 UID 嵌入目标"
    PMS->>PMS: "2. 校验 PMS-01 可见性 + PMS-03 证书链/UID + PMS-04 权限 + PMS-02 URI 证明 + Z3 红线"
    alt "PMS 任意校验失败或触发 Z3 红线"
        PMS-->>Caller: "2a. 立即短路拒收 (SecurityException / UNSUPPORTED, AMS/WMS 零执行)"
    else "PMS 签发已验证身份凭证 (ownerInstance + installGeneration)"
        PMS->>AMS: "3. 移交已核准身份与目标组件"
        AMS->>AMS: "4. 校验 A-02 后台门禁 / A-01 文档账本 / A-04 IsAndroidServiceTarget / A-03 resultKey"
        alt "AMS 门禁拒收 (如后台无页面强弹)"
            AMS-->>Caller: "4a. 立即短路拒收 (WMS 零窗口分配)"
        else "AMS 签发 taskLease / serviceLease + generation"
            AMS->>WMS: "5. 携带 owner + parentId + generation 请求承接表面"
            WMS->>WMS: "6. 校验真实 parent / Rule 5 三方 UID / SG-5 安全页退让"
            WMS-->>Caller: "7. 建立 Surface/焦点或透传 UNSUPPORTED (禁补 true)"
        end
    end
```

---

## 21.4 $\mathcal{S}_3$ 六大正交维度检核矩阵（$\mathcal{Q}_1$–$\mathcal{Q}_6$）

| 正交维度 | $\mathcal{S}_3$ 核心检核问题 | 关键桥接机制与源码/规范锚点 | 量化验收判据与证据状态 |
|---|---|---|---|
| **$\mathcal{Q}_1$ 功能与语义保真** | `A-01..A-10` 的 `Intent` $\leftrightarrow$ `Want`、文档任务、结果回传、服务绑定与有序广播是否语义忠实？ | 10 项全量纯 WHAT SRS + 状态机；`D_B` `ResultEvent` 保留 `ResultInfo` 形状与一次性 CAS；`PendingIntent` 剥离 `NO_CREATE/CANCEL_CURRENT/UPDATE_CURRENT` 身份位并保留 `sendInner` fill-in；`A-10` 强制 `effect receipt` 消灭假成功 `[LOCAL_TREE_VERIFIED]` | 10/10 项双神谕行为对照偏差数 $= 0$；假成功（返回 `true` 但宿主无真实效果）$= 0$（`source_only`, `UNVERIFIED`） |
| **$\mathcal{Q}_2$ 安全主权与信任边界** | 跨应用拉起、服务窄门与 `D_B` 账本是否严守主权红线、零提权边？ | 定理 21.2 `PMS -> AMS -> WMS` 严格权威偏序；`IsAndroidServiceTarget` 100% 保留 `CheckOptExtensionAbility`（可见性、`exported`、声明权限）；`D_B` 独立 SELinux 域、`0600` 加密存储、禁收任意 FD、载荷 $\le 1\text{ MiB}$ 且每请求校验内核 UID + `clientNonce` + MAC `[LOCAL_TREE_VERIFIED]` | G3$\leftrightarrow$G7 越权注入（非 `APP_ANDROID` 滥用服务门、后台强弹、伪 `creator`/跨代重放）拦截率 $= 100\%$；宿主新增提权边 $= 0$（`source_only`, `UNVERIFIED`） |
| **$\mathcal{Q}_3$ 性能、资源与功耗** | 冷启动路径、跨进程 `D_B` WAL 落盘与前后台能效预算是否满足移动端要求？ | 同任务路由保留进程内零额外 IPC 快路径；`D_B` 仅承载低频关键事务（`ResultEvent` + `PendingIntentRecord`），业务 Binder 直连目标应用进程不绕经 `D_B`；`A-05` 前台服务服从宿主 `BackgroundTasks` 能效限额与 `THROTTLED` 约束 `[LOCAL_TREE_VERIFIED]` | Activity 冷/热启动时延增量、`D_B` `fsync` P99 事务延迟、后台常驻 RSS 与待机功耗增量均为**待实机标定项（Measurement Slot）** |
| **$\mathcal{Q}_4$ 可靠性、故障隔离与恢复** | `kill -9` 骤死、WAL 截断、时钟回拨或宿主 SA 重启时是否幂等恢复、零泄漏？ | `D_B` `CP0..CP6` 七级提交点防 `ONE_SHOT` 双发与丢确认；三支柱统一 `DeathRecipient`（`HB-04` 死亡联合回收，配 `HB-06` 跨 ABI 重连屏障）反序幂等回收（WMS $\to$ AMS $\to$ PMS）并落单一 `death_receipt`；`HB-11` 锁外派发防重入死锁 `[LOCAL_TREE_VERIFIED]` | 每个 `CP0..CP6` 执行 `kill -9` 20 轮 + 磁盘满/截断/重启故障注入：重复消费数 $= 0$，旧代际复活数 $= 0$，残留 lease/窗口数 $= 0$（`source_only`, `UNVERIFIED`） |
| **$\mathcal{Q}_5$ 演进性、宿主侵入度与维护成本** | OH AMS 补丁是否压到极小？能否独立回退且对原生 OH 零回归？ | 全部 10 项仅 1 处极窄 `Y4` 门禁（`ability_manager_service.cpp.patch` 3 hunks, < 60 行），严格入 `TRACK_C` 与 `apply_ohos_patches.sh` 双层幂等清单；原生 OH 流量（`bundleType != APP_ANDROID`）零路径触碰；`D_B` 一期拒绝膨胀，后续能力须独立 feature flag 准入 `[LOCAL_TREE_VERIFIED]` | `ability_manager_service.cpp` 补丁可 100% 独立 `reverse-check` 回退；原生 OH 应用启动/服务零回归三组实测 `UNVERIFIED` |
| **$\mathcal{Q}_6$ 契约泛化与硬件可移植性** | AMS 逻辑层是否完全硬件无关、零包名特判并可跨芯片移植？ | `differences-69.json` 确认 `A-01..A-10` 全部 `hardware_sensitive: false`；三支柱与 `D_B` 间接口仅使用 `(package, uid, userId, ownerInstance, installGeneration, capability)` 抽象字段，零设备序列号、零芯片分支、零硬编码包名 `[LOCAL_TREE_VERIFIED]` | 硬编码包名数 $= 0$；满足 `oh_wire_contract` 前置条件下跨平台代码复用率 $= 100\%$（静态核验 `LOCAL_TREE_VERIFIED`；留出 APK 队列真机实测 `UNVERIFIED`） |

---

## 21.5 四重完备性证据链（$\mathbf{R} \to \mathbf{D} \to \mathbf{I} \to \mathbf{V}$）

| 完备性支柱 | 核心覆盖与关键产出 | 当前真源锚点 | 证据分级与诚实状态 |
|---|---|---|---|
| **$\mathbf{R}$ 需求完备（SRS）** | 逐项定义 `A-01..A-10` 纯 WHAT 需求规格（正常契约、允许面、拒收面与残差披露），确立三支柱 `PMS -> AMS -> WMS` 顺序约束与 `effect receipt` 反假成功红线 | `ams-pms-22-bridge-architecture.md` §1 & §3、`differences-69.json` (`A-01..A-10`) | `evidence_level: source_only` / `verification_state: UNVERIFIED`（待补齐独立 `req.yaml` 逐卡机检） |
| **$\mathbf{D}$ 设计完备（SDS）** | 逐项绑定 `v3.0.0` 4D 坐标（`TEMPLATE_B/C/D/E`）、状态机、G3$\leftrightarrow$G7 注入点、`D_B` 一期双对象 `CP0..CP6` WAL 协议与 `TPB-01`/`TPB-04` 补丁边界 | `differences-69.json`、`codex-deepdive1-db-protocol-and-tcb.md`、`step2-oh-patch-master-catalog.md` | `evidence_level: source_only` / `verification_state: UNVERIFIED`（Schema 与 `differences` 索引经 `bridge_lint.py` 校验） |
| **$\mathbf{I}$ 实现完备（Impl）** | 静态源码核实 `ability_manager_service.cpp.patch`（`IsAndroidServiceTarget` 3 hunks）、`PendingIntentController.java`、`ActivityManagerAdapter.java`、`remote_client_manager.cpp` 等基础锚点；**同时诚实登记尚未落盘实现项**：`D_B` 守护进程（`TPB-01` 标注新构建目标未实现）、跨任务 `for-result`（`D2.3-02`）、`startForeground`（`D2.7-05`）、静态广播（`D2.6-20`）与 `D2.7-23` 伪成功修复 | `hanbing-wms-code-diff-audit.md` §1.1、`hanbing-wms15-and-69-delta.md` §3、`step2-oh-patch-master-catalog.md` §3 | `evidence_level: source_only` / `verification_state: UNVERIFIED` |
| **$\mathbf{V}$ 验证完备（Verif）** | 已设计 `CP0..CP6` 20 轮 `kill -9` 注入矩阵、`IsAndroidServiceTarget` 越权负测、三支柱死亡联合回收及同机三组零回归方案；**本工作区尚未执行任何 AMS 探针上机复跑、未采集产物哈希与实机数据** | `codex-deepdive1-db-protocol-and-tcb.md` §2.5、`experiment-infra-and-existing-oh-patches.md` §3 | `verification_state: UNVERIFIED`（绝不将参考实现自述“已上机”升级为本工作区验证等级） |

---

## 21.6 构造性反例与失效边界分析

### 反例 21.1：违背 `PMS -> AMS -> WMS` 权威顺序引发的困惑代理人与未授权幽灵表面

- **前置条件**：应用 A 未在清单 `<queries>` 中声明对应用 B 的可见性，且应用 B 的目标 Activity 标记为 `android:exported="false"` 或要求特定签名级权限；此时桥接层错误地允许 AMS 在收到显式 `Intent` 后先行分配 `taskLease` 并拉起目标会话、或允许 WMS 直接为传入的跨进程 `SurfacePackage` 建立可见层，打算事后再补查 PMS 权限 `[AXIOMATIC_PROOF]` `[LOCAL_TREE_VERIFIED]`。
- **破坏点**：违反定理 21.2（三支柱严格权威偏序 $\mathcal{P} \prec \mathcal{A} \prec \mathcal{W}$）与定理 19.2（凭证单调收窄）。
- **观测症状**：（1）即便事后拦截成功，应用 A 仍可通过测量拉起延迟差异或捕获不同错误码实施包安装探测侧信道攻击；（2）若 WMS 在缺乏 PMS 身份证明与 AMS 有效 `taskLease` 时先行建窗，目标进程在竞态窗口内可能渲染出首帧敏感画面或接收一次恶意注入点击，甚至在事后报错退出时遗留无任务归属的僵尸 `Surface`。
- **修复定理与工程护栏**：强制执行 $\mathcal{P} \prec \mathcal{A} \prec \mathcal{W}$ 串行准入管线：PMS 先行完成 `PMS-01/PMS-02/PMS-03/PMS-04` 与 `Z3` 红线核验并签发不可伪造 `(ownerInstance, installGeneration)`；AMS 仅接受已核准身份并在 `A-02` 门禁通过后签发 `taskLease`；WMS 凭有效租约与真实 `parentId` 建窗，任一步失败立即短路透传且零副作用 `[LOCAL_TREE_VERIFIED]`。

### 反例 21.2：`IsAndroidServiceTarget` 窄门禁扩张导致的原生 OpenHarmony 服务提权逃逸

- **前置条件**：开发者为简化 `ability_manager_service.cpp.patch` 实现，在 `StartExtensionAbility` / `StopExtensionAbility` 中将 `CHECK_CALLER_IS_SYSTEM_APP` 直接注释掉，或者在 `IsAndroidServiceTarget` 中漏判 `appInfo.bundleType == BundleType::APP_ANDROID`，或者一并绕过了 `CheckOptExtensionAbility` 内部的可见性与权限检查 `[LOCAL_TREE_VERIFIED]`。
- **破坏点**：违反 `P-12` 底座窄门禁复用不变量与 `HB-10` 红队护栏（禁止连带绕过 `exported` 与声明权限，原生流量必须零路径触碰）。
- **观测症状**：任意普通第三方 Android APK（甚至任意普通原生三方 OH 应用）可直接拉起或强行停止宿主系统级 `ServiceExtensionAbility`（例如系统同步、设备管理或专有后台服务），瞬间击穿 OpenHarmony 整个系统调用方隔离边界，造成严重提权漏洞与原生系统回归。
- **修复定理与工程护栏**：强制锁死 `IsAndroidServiceTarget` 的三重窄合取谓词（`SERVICE | UNSPECIFIED` $\land$ 非空 `bundleName` $\land$ `BundleType::APP_ANDROID`），100% 保留 `CheckOptExtensionAbility` 的导出与权限校验；在 `G3` 对抗测试中必须包含“Android 应用尝试启停原生系统 `ServiceExtensionAbility` 必被拒”与“Android 应用尝试启停未导出 Android `<service>` 必被拒”两条强制负例 `[LOCAL_TREE_VERIFIED]`。

### 反例 21.3：缺少 `CP0..CP6` 原子 CAS 与 `effect receipt` 导致的 `ONE_SHOT` 双重触发与 `A-10` 假成功欺骗

- **前置条件**：（场景 A）`PendingIntent`（带 `FLAG_ONE_SHOT`）采用“先发 OH `StartAbility` 回调、成功后再删除本地记录”的非原子实现，并在回调发出后、删记录落盘前遭遇 `kill -9`；（场景 B）应用调用 `clearApplicationUserData` 或 `CreateModalUIExtension`（参考实现缺陷 `D2.7-23`），桥接层在宿主未实际执行或无权限的情况下为防调用方崩溃而直接 `return true` `[LOCAL_TREE_VERIFIED]`。
- **破坏点**：场景 A 违反 `D_B` `CP5_DELIVERY_CLAIM` 原子 CAS 与单次消费不变量；场景 B 违反 `A-10` 真实效果证明律与证据诚实边界（将 `UNSUPPORTED` 伪装为成功）。
- **观测症状**：场景 A 中，`D_B` 重启恢复后旧记录仍处于 `LIVE` 态，导致支付确认或一次性通知动作被**二次重放执行**（严重资金/业务一致性事故）；场景 B 中，企业清理或隐私擦除流程误以为敏感数据已清除，实际上本地残留明文数据仍可被后续进程读取。
- **修复定理与工程护栏**：场景 A 强制执行 `CP5` journal 内原子 CAS 先锁定唯一 `deliveryId` 并落盘后再派发，`CP6` 确认后转为永久 `tombstone` 绝不复活；场景 B 强制所有破坏性与管理类操作绑定宿主 `effect receipt`，宿主不支持或拒收时确定性返回 `UNSUPPORTED` / `DENIED` 并记录审计事件，彻底消灭假成功路径 `[LOCAL_TREE_VERIFIED]`。

---

## 21.7 工程校验规则与本章小结

子系统 $\mathcal{S}_3$ 确立了四条面向工业级演进的硬性验收门禁：
1. **三支柱偏序门禁**：任何涉及外部 Activity 拉起或跨 UID 嵌入的 SRS/SDS 卡片与代码路径，必须显式声明并静态/动态验证 `PMS -> AMS -> WMS` 的授权顺序与短路点；
2. **`TRACK_C` 窄门独审门禁**：涉及 `ability_manager_service.cpp.patch`（`IsAndroidServiceTarget`）或 `D_B` 守护进程（`TPB-01`/`TPB-04`）的变更禁止混入 `TRACK_B` 批量列车，必须过独立安全复审、原生零触碰负测与一键回退演练；
3. **双轨崩溃恢复门禁**：`D_B` 必须通过 `CP0..CP6` 逐点 `kill -9`（20 轮/点）+ 截断/满盘/卸载重装压测；跨进程组件必须通过三支柱反序死亡联合回收（单一 `death_receipt` 幂等验证）；
4. **反假成功与纯逻辑移植门禁**：所有管理与跨进程投递接口须绑定真实 `effect receipt` 或 `RESULT_ACK`，严禁将宿主 `StartAbility` 返回码或空桩 `return true` 冒充完成；同时维持 `A-01..A-10` 全量 `hardware_sensitive: false`，确保逻辑层跨芯片平台无缝复用。

本章论证了在无 Android `system_server` 的单栈原生共存架构下，通过 **`D_B` 一期双对象极简 WAL 账本、`IsAndroidServiceTarget` 极窄可撤回门禁、`HB-04` 三支柱死亡联合回收（配 `HB-06` 跨 ABI 屏障）以及 `PMS -> AMS -> WMS` 严格权威偏序定理**，能够将 10 项复杂的 AMS 生命周期失配全部收束于可证伪、可审计、硬件无关的形式化边界之内，为第 22 章（PMS 包管理与安装安全）奠定完整的运行时协同上下文。
