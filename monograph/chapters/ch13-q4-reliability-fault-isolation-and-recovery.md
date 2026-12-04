# 第 13 章（维度 $\mathcal{Q}_4$）　可靠性、故障隔离与恢复维度（Reliability, Fault Isolation & Recovery）

> **对应教学彩版**：主版 **`Plate 11`**（《双神谕裁决台、同机 3×3 零回归矩阵与 `G3↔G7` 故障注入实验台》）；辅版 **`Plate 08`**（《$\mathcal{Q}_6 \otimes \mathcal{S}_5$ 30 格正交张量魔方》之 $\mathcal{Q}_4$ 可靠性、故障隔离与恢复切片）  
> **所属卷次**：第三卷 · 横切六大正交维度专论（$\mathcal{Q}_1 \perp \mathcal{Q}_2 \perp \mathcal{Q}_3 \perp \mathcal{Q}_4 \perp \mathcal{Q}_5 \perp \mathcal{Q}_6$）  
> **核心科学命题**：当源应用骤死（`SIGKILL`）、宿主服务重启、异步事务永久失联、跨边界回调重入或安装落盘遭遇断电时，跨操作系统桥接 $\mathcal{B}:\mathcal{X}\leadsto\mathcal{Y}$ **崩不崩、漏不漏、会不会拖垮宿主**——即如何以数学拓扑闭合与机械故障注入确保 Fail-Closed 恢复、六类资源归零与宿主原生零回归？

---

## 13.1 维度正交边界声明与可靠性第一性原理

在六维正交体系中，维度 $\mathcal{Q}_4$ 严格聚焦于**非正常路径与灾难故障条件下的系统韧性、资源对称回收、并发活性与爆炸半径收敛** `[AXIOMATIC_PROOF]`。本维度与其他五维严格解耦：
- **正交于 $\mathcal{Q}_1$（正常语义保真）**：$\mathcal{Q}_1$ 保证正常执行与协议级预期错误的行为一致；$\mathcal{Q}_4$ 专门攻克进程骤死、对端失联、内存越界、断电中断、异步死锁等**故障世界（Fault World）**下的系统收敛性。
- **正交于 $\mathcal{Q}_2$（安全主权）**：恶意越权与权限提权归 $\mathcal{Q}_2$；$\mathcal{Q}_4$ 假定故障源于意外崩溃、时序竞态或资源耗尽，考察系统是否满足 Fail-Closed 退出、无孤儿残留且绝不破坏宿主可用性（两者在“安全页故障窗口不得滞留画面”处通过公理 3 协同，但归因独立）。
- **正交于 $\mathcal{Q}_3$（性能资源）**：常态吞吐与帧率归 $\mathcal{Q}_3$；$\mathcal{Q}_4$ 关注的是异常退出后的**资源回收收敛度**（残留数 $= 0$）与**恢复上限时间（RTO）**，确保偶发故障绝不演化为累积性内存/句柄/渲染节点泄漏。
- **正交于 $\mathcal{Q}_5$（演进侵入度）**与 **$\mathcal{Q}_6$（可移植性）**：版本升级冲突归 $\mathcal{Q}_5$，新芯片适配归 $\mathcal{Q}_6$；$\mathcal{Q}_4$ 定义任意运行期故障发生后桥接层与宿主系统共同遵守的生死契约。

从分布式与操作系统可靠性第一性原理出发，跨操作系统桥接的本质可靠性难题在于**双端状态生命周期的天然异步失耦**：源应用进程、桥接代理进程与宿主系统服务（如 `WindowManager`、`RenderService`、`AbilityManagerService`、`BundleManagerService`）运行在彼此独立的地址空间与调度域中，任何一方都可能在任意两条机器指令之间被内核 OOM Killer 或用户强制 `SIGKILL`，从而永远无法执行常规析构函数或关闭 RPC。若桥接层仅在“正常关闭路径”释放资源，必然在真实生产环境中迅速堆积僵尸窗口、悬挂 `InputChannel`、永久占用 GPU 围栏与全局死锁。

---

## 13.2 跨进程死亡联合回收拓扑闭合与双编译世界 ABI 异常隔离

### 13.2.1 六类资源统一死亡回收契约与 `DeathRecipient` 双向拓扑闭合

针对 `T = T1`（异步回调/句柄绑定）与 `T = T2`（动态抢占与故障自愈）的全部跨边界有状态切片，规范强制确立**六类资源统一死亡回收契约**（`examples/wms/WMS-SDS.md`、`process/02-FORWARD-DEV-PIPELINE.md` G7）`[LOCAL_TREE_VERIFIED]`：
$$\mathcal{R}_{\text{6-class}} \;=\; \big\{\,\text{Java 会话/静态 Map},\; \text{Binder DeathRecipient},\; \text{InputChannel},\; \text{RenderService 节点},\; \text{GPU Buffer / Release Fence},\; \text{SurfaceSyncGroup}\,\big\}$$
令任意存活跨界会话记为 $h$，其关联的跨进程依赖图记为有向图 $G_{\text{life}} = (V_{\text{proc}}, E_{\text{watch}})$，其中节点 $V_{\text{proc}}$ 包含源应用拥有者进程（`Owner`）、宿主渲染/承接进程（`Host`）以及可能存在的桥接代理或监听进程（`Observer`）。

**定理 13.1（死亡回收拓扑闭合定理 / Death-Reclamation Topological Closure）** `[AXIOMATIC_PROOF]`：
当且仅当满足以下三条不变量时，任意进程子集 $V_{\text{dead}} \subset V_{\text{proc}}$ 在任意时刻遭遇 `SIGKILL` 骤死后，系统在有限恢复时间 $T_{\text{reclaim}} \le T_{\max}$ 内必然收敛至 $\forall r \in \mathcal{R}_{\text{6-class}},\ \text{Residual}(r) = 0$：
1. **对称监听闭合**：每一条持有跨进程句柄的边 $(u, v)$ 必须在两端对称注册内核级死亡通知（Binder `linkToDeath / DeathRecipient` 或宿主 IPC `DeathRecipient`），不得仅做单向监听；
2. **登记竞态原子消除**：注册 `linkToDeath` 时若对端恰在注册前瞬间已死亡而抛出 `RemoteException`，调用方必须在该 `catch` 分支内**立即同步执行完整六类资源清理**，绝不可吞掉异常或留待下次超时；
3. **单实体原子销毁与线程安全退出**：依据 `HB-03` 单实体 `*SessionRecord` 单点清理原则，清理函数必须幂等（同一会话遭遇“正常关闭 + 死亡回调 + 超时回调”三路并发触发时不发生二次释放或崩溃）；且依据 **`HB-04`**（在冻结的 `spec/05-AOSP17-OH70-PROFILE.md` v3.0.0 规范编号中，`linkToDeath / DeathRecipient` 联合清理与回调线程自动分离定编为 `HB-04`），所有由 Native 死亡回调拉起的 JNI 线程必须绑定 `pthread_key_create` 析构器自动调用 `DetachCurrentThread`，杜绝 JVM 线程表泄漏 `[LOCAL_TREE_VERIFIED]`。

### 13.2.2 `HB-06` 双编译世界 ABI 与 `-fno-exceptions` 异常边界隔离

在跨 OS 原生共存架构中，另一类极其隐蔽且致命的可靠性崩溃源于**二进制 ABI 与 C++ 异常模型冲突**：源侧运行时（如 AOSP Soong 构建世界）与宿主侧框架（如 OpenHarmony NDK/SA 构建世界）通常链接不同版本的 C++ 标准库、采用不同的 RTTI/异常编译开关（宿主系统组件普遍开启 `-fno-exceptions`），一旦跨边界直接链接 C++ 类模板或让未捕获 C++ 异常穿透至宿主进程，将直接触发 `std::terminate()` / `abort()` 导致进程硬崩溃 `[LOCAL_TREE_VERIFIED]`。

为此，工程惯用法 **`HB-06`**（`spec/05-AOSP17-OH70-PROFILE.md` §3）在二进制可靠性层构筑了正交于 `HB-04` 的第二道隔离墙：
- 严禁跨编译世界静态链接 C++ 头文件与虚函数表；
- 统一经由**显式版本化的纯 C 函数指针表**（强校验 `struct_version` 与 `struct_size`）或 `dlopen(..., RTLD_NOLOAD)` 弱符号探测跨越边界；
- 全部跨界入口外层包裹不可穿透的异常捕获围栏，将内部错误折叠为确定性整数错误码与结构化状态返回，彻底消灭 `-fno-exceptions` 进程 `abort()`；
- *(术语编号校注：在冻结的 `spec/05` v3.0.0 体系中，跨进程 `DeathRecipient` 死亡联合回收定编为 `HB-04`，双编译世界版本化 C ABI 故障隔离定编为 `HB-06`；二者在 $\mathcal{Q}_4$ 维度上分别守卫“运行期跨进程生命拓扑闭合”与“二进制异常/ABI 崩溃隔离”两大正交切面。)* `[LOCAL_TREE_VERIFIED]`

---

## 13.3 异步事务超时回滚护栏、全局锁序与断电原子性

### 13.3.1 父归属子树清零（`P-07`）与有限 TTL 超时回滚（`P-04` / `P-13`）

在跨进程协作中，对端进程未必会立刻崩溃，却可能陷入死循环、网络阻塞或逻辑缺陷导致“活死（Livelock / Hang）”——此时 `DeathRecipient` 不会触发，若缺乏有限时间上限保护，等待方将永久挂起。桥接模式体系针对三类异步依赖分别设置了互补护栏 `[LOCAL_TREE_VERIFIED]`：
1. **真实父归属级联清零（`P-07` / `P-07.S1`）**：以宿主句柄为键绑定 `owner + parentId + generation`；一旦父实体销毁（无论宿主原生仅发 Notify 而不自动 Destroy 跨进程子会话，如 OH `scene_session_manager` 行为），桥接层立即触发全子树递归注销与资源归零，孤儿句柄的后续访问一律闭合返回空对象。
2. **整窗能力短租约 TTL 自恢复（`P-04`）**：凡向宿主借用排他性交互能力（如边缘手势抑制、局部焦点借用）均须绑定有限 TTL 短租约与前台焦点前提，一旦超时、失焦或崩溃自动撤销租约并归还原生默认行为，杜绝永久性能力劫持。
3. **跨进程停放事务 TTL 回滚（`P-13`）**：面向拥有者驻留跨进程同步协调（如 `SurfaceSyncGroupController` 维护的 `sGroups` 同步组），强制设定有限超时上限（例如 `3000 ms`）与三方（拥有方/宿主方/监听者）`linkToDeath` 联合清理；若远端在 TTL 到期前未能回传 ready 确认，系统自动执行超时回滚、清理 `sGroups` 槽位并提交兜底状态，以显式披露的“至多 1 帧非原子残差”换取系统永久活性。该约束在 `bridge_lint.py` 中受到 `T2` 规则强制机检（缺失 `TIMEOUT_TTL` 即返回 `rc=31`）`[LOCAL_TREE_VERIFIED]`。

```mermaid
stateDiagram-v2
    [*] --> ACTIVE: 创建会话并绑定 owner/generation/三方 DeathRecipient
    ACTIVE --> COMMITTED: 正常完成同步与释放
    ACTIVE --> RECLAIM_DEATH: 任一端 SIGKILL 或 linkToDeath 抛 RemoteException
    ACTIVE --> RECLAIM_TTL: 异步等待超过 TTL 硬上限 (如 3000ms)
    ACTIVE --> RECLAIM_PARENT: 父实体销毁 (P-07 级联清零)
    RECLAIM_DEATH --> ZERO_RESIDUAL: 幂等执行 6 类资源全清零
    RECLAIM_TTL --> ZERO_RESIDUAL: 超时回滚并清空停放事务
    RECLAIM_PARENT --> ZERO_RESIDUAL: 清空全子树并吊销旧 generation
    COMMITTED --> ZERO_RESIDUAL: 对称释放全部句柄
    ZERO_RESIDUAL --> [*]: 外部转储验证 6 类残留 = 0
```

### 13.3.2 跨边界全局锁序与 `HB-11` 锁外排空回放

跨操作系统桥接极易触发跨进程 **AB-BA 双向重入死锁**：线程 1 在源侧持有桥接互斥锁 $L_{\text{bridge}}$ 后发起同步 IPC 调用宿主服务（尝试获取宿主内部锁 $L_{\text{host}}$），与此同时宿主服务持有 $L_{\text{host}}$ 并经双向回调通知桥接层（尝试获取 $L_{\text{bridge}}$），双方在跨进程边界上永久互等 `[AXIOMATIC_PROOF]`。

为在数学上消灭环路等待，规范确立两条并发活性铁律 `[AXIOMATIC_PROOF]` `[LOCAL_TREE_VERIFIED]`：
1. **严格全局锁序（Global Lock Ordering）**：定义偏序 $L_{\text{local\_state}} \prec_{\text{lock}} \text{No-Lock-Across-IPC}$，**严禁在持有任何进程内互斥锁期间发起跨进程同步 IPC 或执行未知外部回调**；
2. **`HB-11` 延迟挂载与锁外排空回放**：当异步事件早于父实体或主窗口创建到达时，在锁内发放临时凭证并将事件压入有界原子 `pending` 队列；当目标实体就位后，在锁内将队列元素**原子交换（`swap` / 复制）至线程局部栈变量，释放互斥锁后再于锁外顺序排空回放**；若父实体先期死亡，直接在锁内清空队列并丢弃全部陈旧事件（且逆转状态覆盖旧请求，如 `HIDE` 覆盖未回放的 `SHOW`）。

### 13.3.3 包安装与持久状态的断电原子回滚

对于包管理（PMS）安装、覆盖升级、卸载与 `pm clear` 等跨越双边元数据（源侧 APK 索引/DEX 缓存与宿主 `BundleManagerService` 沙箱目录）的持久化事务，若写入中途发生内核崩溃或设备断电，极易产生“宿主已登记而桥接索引残缺”或“卸载失败留下僵尸数据目录”的裂脑态。可靠性设计要求此类写事务必须遵循**预写日志（WAL）+ 临时目录暂存 + 原子重命名切换（Atomic Rename / `fsync` 屏障）**：
- 任何写操作先在隔离暂存区完成完整解压、签名核验与元数据生成并执行目录级 `fsync`；
- 仅在全部前置校验通过后以单一原子提交点切换版本指针；
- 进程重启启动扫描阶段自动检测未完成提交日志并确定性回滚至上一已知一致快照，确保双边持久态满足全有或全无（All-or-Nothing）不变量 `[AXIOMATIC_PROOF]`。

---

## 13.4 爆炸半径隔离与同机三组零回归控制实验

### 13.4.1 爆炸半径收敛定律
在历史系统架构中，**ChromeOS ARCVM** 的 `crosvm` 将每个虚拟设备拆入独立 Rust 进程沙箱 `[UPSTREAM_PUBLIC_REPO_VERIFIED]`，**gVisor** 将客体故障收敛在单个容器的 `Sentry` 用户态内核实例内 `[UPSTREAM_PUBLIC_REPO_VERIFIED]`，其共同目标均为**限制故障爆炸半径（Blast Radius Containment）**。在范式 VI 原生共存架构下，绝大多数桥接逻辑落位于应用同 UID 沙箱 `V-APP-BRIDGE`（`Y1 / Y3`），从而获得天然的进程级故障隔离：任何单个源应用的段错误、死循环、内存耗尽或 JNI 崩溃，其影响范围被严格封锁在该应用自身进程边界内，**宿主核心系统服务（`WindowManager`、`RenderService`、`AMS`、`BMS`）与同机其他原生应用零连带崩溃** `[LOCAL_TREE_VERIFIED]`。

### 13.4.2 `G6` 同机三组零回归实验与 `G7` 脏板隔离门禁

为用无可辩驳的科学实验验证“接入桥接绝不劣化宿主原生可靠性与稳定性”，流程规范确立 **`G6` 同机三配置 × 三套件 + 基线回访 `A'` 控制实验协议**（`process/02-FORWARD-DEV-PIPELINE.md` Phase 4）`[LOCAL_TREE_VERIFIED]`：
- **实验设计**：在同一台锁定物理设备序列号上，按序执行三组严格受控配置，每组均完整运行 `native`（宿主原生系统核心路径）、`apps`（宿主原生商业/系统应用）与 `performance` 三大测试套件（共 9 块齐备）：
  1. **`A_BASELINE`**：未落盘任何桥接代码的冻结纯净宿主基线；
  2. **`B_DISABLED`**：已落盘全部桥接制品，但总控 `Kill-Switch` 处于关闭状态（验证静态落盘零污染与一键退回能力）；
  3. **`C_ENABLED`**：逐字节相同的制品开启兼容桥接开关（验证运行期原生零回归）；
  4. **基线回访 `A'`**：实验末尾触发 `Kill-Switch` 并回滚至基线复测，排除测试期间因设备温升、电池衰减或环境漂移造成的假阳/假阴结论。
- **`G7` 故障注入与脏板熔断**：每轮 `G7` 必须实测注入 `PROCESS_KILL`、`SERVICE_RESTART`、`TIMEOUT_TTL` 等故障，核验 `fault_observed == true` 与六类资源前后计数严格归零；一旦任何清理步骤失败或设备锁（`lockctl`）状态不明，控制器立即将该物理板标记为 `DIRTY`（退出码 `61 DEVICE_DIRTY`）并移出调度池隔离，绝不允许在脏状态设备上继续跑后续切片。

| 度量符号 | 指标名称 | 形式化判据 | 硬门禁阈值 | 验证载体 |
|---|---|---|---|---|
| $R_{\text{leak}}$ | 骤死/超时注入后残留资源数 | $\sum_{r \in \mathcal{R}_{\text{6-class}}} \big(\text{Count}_{\text{after}}(r) - \text{Count}_{\text{before}}(r)\big)$ | $= 0$ | `G7` 外部系统转储前后差分（`resource_residual_zero = true`） |
| $R_{\text{deadlock}}$ | 跨边界死锁 / ANR 发生数 | 并发压测与重入回调注入中的永久阻塞或 ANR 事件数 | $= 0$ | `G7` 并发与超时注入 + 锁序静态审计 |
| $R_{\text{zero\_reg}}$ | 同机三组宿主零回归通过率 | `B_DISABLED` 与 `C_ENABLED` 下宿主原生 `native`/`apps` 套件离散崩溃/功能回归率为零的占比 | $= 100\%$（零容忍） | `G6` 同机 3 配置 × 3 套件 + 基线回访 `A'` |
| $R_{\text{rto}}$ | 故障回收与一键回滚耗时 | 骤死清理完成时间 $T_{\text{reclaim}}$ 及 `G4B` 基线回滚 RTO | 满足 REQ 硬顶（如回收 $\le 2000\text{ ms}$） | `G4B` 部署回滚门 + `G7` 时序探针 |

---

## 13.5 构造性反例与失效边界分析

### 反例 13.1：`W3-03` `SurfaceSyncGroupController` 缺失 `TIMEOUT_TTL` 与死亡回收导致永久挂起 `[LOCAL_TREE_VERIFIED]`
- **前置条件**：在 `AOSP 17.0.0_r1` $\leadsto$ `OpenHarmony 7.0.0.39` 的跨进程窗口同步协调（`P-13`）中，`SurfaceSyncGroupController` 在静态集合 `sGroups` 中维护跨进程停放事务，等待远端嵌入进程回调 `markSyncReady()` 后再合并提交合成帧；但早期实现未对 `sGroups` 条目配置有限超时定时器，也未向远端注册 `DeathRecipient`。
- **破坏点**：当远端嵌入进程在同步事务提交前遭遇 `SIGKILL` 骤死，或因内部逻辑卡死永不发送 `markSyncReady()` 时，拥有者进程的同步组无限期滞留在 `sGroups` 中，既不提交也不释放关联的图形缓冲区和围栏。
- **观测症状**：宿主父窗口画面永久冻结在同步前旧帧，内存与 `SurfaceSyncGroup` 槽位单调泄漏；在 `WMS-SDS.md` 的校验器对抗测试 **`CASE-3B`** 中，删除 `TIMEOUT_TTL` 故障用例后，`bridge_lint.py` 立即返回 `rc=31`（`COORDS_G7_REQUIRED: T2 requires G7 death/restart AND preemption/security-switch/TTL cases`）完成机械拦截。
- **修复定理**：严格落实 `P-13` 与 `T2` 双重不变量——为每个同步组强制绑定有限超时上限（如 `3000 ms`）与拥有方/宿主方/监听者三方 `linkToDeath` 联合回收，超时或任一方骤死立即回滚并归零 `sGroups` 与全部六类资源。

### 反例 13.2：持锁执行跨进程同步回调触发 AB-BA 死锁 `[AXIOMATIC_PROOF]` `[LOCAL_TREE_VERIFIED]`
- **前置条件**：某窗口挂载适配器在 `synchronized (mLock)` 临界区内直接调用宿主同步 IPC 创建子表面；而宿主服务在创建回调中立即同步通知桥接层更新焦点状态，该回调入口同样尝试获取 `mLock`。
- **破坏点**：当宿主服务恰好由另一条并发线程触发状态反向推送时，线程 A 持 `mLock` 等待宿主线程锁 $L_{\text{host}}$，宿主线程持 $L_{\text{host}}$ 等待桥接层 `mLock`，在进程边界两侧形成不可自解的循环等待环。
- **观测症状**：应用界面触发 ANR，同时宿主服务线程池工作线程被持续占用耗尽，引发跨进程雪崩式卡顿。
- **修复定理**：强制遵循全局锁序与 **`HB-11` 锁外排空回放**——仅在锁内修改本地状态表与交换 `pending` 队列，退出临界区后再执行跨进程 IPC 与外部回调派发，从结构上切断跨界循环等待链。

### 反例 13.3：`linkToDeath` 登记竞态窗口吞掉 `RemoteException` 引发永久孤儿渲染节点 `[AXIOMATIC_PROOF]` `[LOCAL_TREE_VERIFIED]`
- **前置条件**：桥接层在收到远端 Binder 令牌后，先在宿主 RenderService 创建 `oh_layer_node` 并将句柄插入本地表，再调用 `remoteBinder.linkToDeath(recipient, 0)`；由于开发者认为 `RemoteException` 属罕见异常，仅在 `catch` 块中打印一条警告日志便直接返回。
- **破坏点**：在并发高负载场景下，远端进程恰好在令牌传递完成之后、`linkToDeath` 系统调用进入内核之前被 `SIGKILL` 杀掉。内核向 `linkToDeath` 抛出 `DeadObjectException`（`RemoteException` 子类），并且**此后永远不会再投递 `binderDied()` 回调**。
- **观测症状**：本地记录与宿主 `oh_layer_node` 成为永生孤儿节点，屏幕上残留一块无法点击也无法关闭的僵尸图层，破坏 `G7` 六类资源归零判据（$R_{\text{leak}} > 0$）。
- **修复定理**：落实定理 13.1 第二款（登记竞态原子消除）与 `HB-04` 护栏——`linkToDeath` 抛出 `RemoteException` 等价于已收到同步死亡事件，必须在 `catch` 块内立即执行与 `binderDied()` 完全相同的幂等全量六类资源清理路径，且优先于外部可见挂载或以事务回滚撤销已建节点。

---

## 13.6 工程校验规则与本章小结

维度 $\mathcal{Q}_4$ 通过四道严密机械门禁保证故障世界的可控收敛 `[LOCAL_TREE_VERIFIED]`：
1. **时序轴与故障用例强绑定（`G3`）**：`bridge_lint.py` 强制 `T1` 必含 `PROCESS_KILL | SERVICE_RESTART`，`T2` 必含死亡/重启**且**含 `SECURITY_PAGE_SWITCH | PERMISSION_REVOKE | TIMEOUT_TTL`；禁止 `X2 ∧ T0` 状态—时序矛盾组合（永久拒绝 8 格）。
2. **静态并发与 ABI 防护（`G4A`）**：经由 `HB-06` 版本化 C ABI 隔绝 `-fno-exceptions` 崩溃；经由 ASan/UBSan 动态分析与主机单测检验 `HB-11` 锁外排空与幂等销毁逻辑。
3. **部署回滚与同机零回归（`G4B + G6`）**：部署门验证一键回滚至冻结基线零残留；`G6` 同机三配置 × 三套件 + 基线回访 `A'` 以零容忍标准守护宿主原生可靠性。
4. **真机六类资源归零与脏板熔断（`G7`）**：强制实证 `fault_observed = true` 与六类资源前后计数严格相等，任何异常残留即刻判 `61 DEVICE_DIRTY` 隔离设备。

**小结**：维度 $\mathcal{Q}_4$ 赋予了跨操作系统桥接在真实恶劣生产环境中长期存续的工业级韧性。以 **`HB-04` 死亡拓扑闭合**与 **`HB-06` ABI 异常隔离**兜底骤死崩溃，以 **`P-07` 父归属级联清零与 `P-04`/`P-13` 有限 TTL 护栏**消解孤儿节点与活死挂起，以 **`HB-11` 锁外排空**根治跨界死锁，并以 **`G6` 同机三组零回归**与 **`G7` 六类资源归零**完成客观证伪，确保客体应用的每一次意外失败都如外科手术般收敛于自身沙箱之内，宿主系统安然无恙。
