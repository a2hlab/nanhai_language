# 第 22 章　子系统 $\mathcal{S}_4$：包管理、安装分发与组件解析（PMS）

> **对应 3D 绿色粉笔黑板彩版**：主版 **`Plate 02`**（《范式 VI 单栈原生共存：PMS $\to$ AMS $\to$ WMS 三域立体协同与信任链锚定》）与 **`Plate 08`**（《$\mathcal{Q}_6 \otimes \mathcal{S}_5$ 30 格正交张量魔方：$\mathcal{S}_4$ 纵切全检锚点》）；安全主权红线（`PMS-06/09/12` `Z3` 拒收与 `AccessToken` 防线）联映 **`Plate 12`**。
> **卷属与正交边界**：第五卷（纵切五大正交子系统端到端实证 · Android 17 $\leadsto$ OpenHarmony 7.0.0.39）第四专章，对应子系统 $\mathcal{S}_4$。本章严格沿用第三卷确立的六大正交维度（$\mathcal{Q}_1$–$\mathcal{Q}_6$）作为统一解剖刀，并以第一卷的四重完备性定理（$\mathbf{R}/\mathbf{D}/\mathbf{I}/\mathbf{V}$，即 SRS、SDS、实现、验证）完成 `PMS-01..PMS-12` 十二项差异的闭环建模。本章仅处理包安装分发、签名谱系、组件解析、包可见性、运行时权限/AppOps 投影与多用户/设备策略边界，不越界重复第 20 章的窗口渲染与第 21 章的进程调度机制。
> **命名空间与证据单调性声明**：为彻底消除跨层编号碰撞，本章严格遵循规范命名空间：包管理与安全子系统 12 项差异统一记为 **`PMS-01..PMS-12`**，架构模式统一记为 **`P-01..P-13`**，工程惯用法统一记为 **`HB-01..HB-12`**。本章所有源码路径、符号与现状增量均标注 `[LOCAL_TREE_VERIFIED]`、`[UPSTREAM_PUBLIC_REPO_VERIFIED]` 或 `[AXIOMATIC_PROOF]`；截至当前冻结基线，本工作区对 `PMS-01..PMS-12` 的独立实证级别为 `evidence_level: source_only`、`verification_state: UNVERIFIED`，所引用的外部增量进度报告（如寒冰基线 `66e25bf9` 的 R 编号记录）仅作为只读文本转述对照，不构成独立真机验收证明；一切运行期时延与内存开销均以“待实机标定项（Measurement Slot）”呈现。

---

## 22.1 核心命题、双系统本体对照与三支柱权威序

在跨操作系统原生共存架构（范式 VI）中，包管理子系统 $\mathcal{S}_4$ 是整条信任链与生命周期链的**第一入口与静态权威根** `[AXIOMATIC_PROOF]`。无论是窗口系统 $\mathcal{S}_2$（WMS）判断某进程是否有权挂载跨进程子窗，还是活动管理子系统 $\mathcal{S}_3$（AMS）裁决某 `Intent` 能否拉起目标 `Activity` 或绑定远端 `Service`，其前提均依赖于 $\mathcal{S}_4$ 给出的四项不可伪造事实：（1）目标包与组件是否真实存在且处于当前合法安装代际（`installGeneration`）；（2）调用方在包可见性规则下是否有权感知目标包；（3）双方的加密签名证书谱系（`SigningDetails` / lineage）是否匹配；（4）宿主系统是否已向调用方真实授予所需权限与 URI 读写回执。

### 22.1.1 Android 17 PMS 与 OpenHarmony 7.0.0.39 BMS 本体结构对照

尽管 Android 17（`AOSP 17.0.0_r1`，API 37）的 `PackageManagerService`（PMS）与 OpenHarmony 7.0.0.39 的 `BundleManagerService`（BMS）均承担“应用包安装、元数据索引、组件解析与身份签发”的宏观职能，二者在打包单元、签名载体、可见性策略与安全主权归属四个本体层面存在深刻的结构失配 `[LOCAL_TREE_VERIFIED]` `[UPSTREAM_PUBLIC_REPO_VERIFIED]`：

| 本体切面 | 源系统 $\mathcal{X}$：Android 17 `PackageManagerService` | 宿主系统 $\mathcal{Y}$：OpenHarmony 7.0.0.39 `BundleManagerService` | 主导本体失配维度（`1D`–`4D`） |
|---|---|---|---|
| **打包与拆分单元** | 单体 APK 或 **Split APK**（Base + ABI/DPI/Feature 分包），由 `PackageParser2` 解析 `AndroidManifest.xml` 与 `resources.arsc` | **HAP**（Entry/Feature）+ **HSP**（动态共享包），由 `base_bundle_installer.cpp` 解析 `module.json5` 与 `pack.info` | `1D`（打包结构）+ `2D`（多包原子安装态） |
| **签名与防降级谱系** | APK Signature Scheme **v2 / v3（支持证书轮转 Proof-of-Rotation lineage）/ v4（增量）**，X.509 证书链作为同签名互信与 `sharedUserId` 依据 | OH 应用签名证书与 `appIdentifier` / fingerprint，服务于宿主安装校验与 `AccessToken` 签发，**不等价于** Android X.509 证书谱系 | `1D`（凭证模型）+ `3D`（信任边界） |
| **组件声明与路由解析** | 四大组件（Activity/Service/Receiver/Provider）配合 `<intent-filter>` 隐式匹配、`ComponentResolver` 与 `PackageInstaller` 会话 | `UIAbility` / `ExtensionAbility` 配合 `skills` 匹配，核心路由实现于 `foundation/bundlemanager/bundle_framework/services/bundlemgr/src/bundle_mgr_host_impl.cpp` | `1D`（描述符）+ `2D`（会话状态机） |
| **包可见性与枚举隔离** | Android 11+ 引入 `<queries>` 声明式包可见性白名单；未声明且无 `QUERY_ALL_PACKAGES` 时对目标包返回不可见 | BMS 枚举引擎完整但受系统权限门（`ohos.permission.GET_BUNDLE_INFO_PRIVILEGED` 等）拦截；普通应用无权全量枚举他人包信息 | `3D`（权限与隐私策略） |
| **权限与操作审计后端** | `PermissionManagerService`（安装时 normal 权限 + 运行时危险权限状态机）叠加 `IAppOpsService` 细粒度 op 级三态（`ALLOWED / IGNORED / ERRORED`） | 宿主 `AccessToken`（`base/security/access_token/services/accesstokenmanager/main/cpp/src/permission/permission_manager.cpp`）提供统一权限裁决，无独立 Android AppOps op 级三态后端 | `2D`（状态机）+ `3D`（安全权威） |
| **硬件信任根与设备主权** | Android KeyStore（TEE / StrongBox 硬件证明链）、`RoleManager`、`DevicePolicyManager`（DeviceOwner/ProfileOwner）、多用户 `USER_SYSTEM` | 宿主 HUKS 引擎、EDM 企业设备管理、OS Account 多用户体系分属不可让渡宿主安全主权面（`Z3`），禁止兼容层代授或软件伪造 | `3D`（不可让渡主权红线 `Z3`） |

### 22.1.2 `PMS → AMS → WMS` 三支柱权威序与联合回收公理

从系统全局拓扑审视，子系统 $\mathcal{S}_4$（PMS）并非孤立存在的静态查表服务，而是与 $\mathcal{S}_3$（AMS）和 $\mathcal{S}_2$（WMS）构成单向不可逆的**三支柱准入与联合回收链** `[AXIOMATIC_PROOF]` `[LOCAL_TREE_VERIFIED]`：

- **定理 22.1（三支柱单向准入与短路律）** `[AXIOMATIC_PROOF]`：任何外部 `Activity` 启动、跨进程 `Service` 绑定或跨 UID 嵌入式窗口挂载请求 $r$，必须严格按 **`PMS/Security → AMS → WMS`** 的拓扑顺序逐级验真：
  1. **PMS 先行准入**：完成组件解析、`PMS-01` 包可见性过滤、`PMS-03` 签名与调用方 UID 核验、`PMS-04` 权限检查及必要时的 `PMS-02` URI 宿主回执验真。任一检查失败或触及 `Z3` 主权红线，请求在 $\mathcal{S}_4$ 层即刻短路终止（$\bot_{\text{sec}}$），绝不向下游传播；
  2. **AMS 生命周期裁决**：仅接收经 PMS 核准的 `(package, component, uid, installGeneration)` 不可变凭证，执行后台启动门禁、任务归属、`resultTo` 账本与服务租约分配；
  3. **WMS 表面与输入承接**：仅在持有真实父会话与有效代际的前提下绑定 `Surface`、输入焦点与安全页退让策略；WMS 绝无权自行补发 PMS 权限，AMS 绝无权绕过 PMS 签名证明。

- **定理 22.2（同代际三支柱幂等联合回收律）** `[AXIOMATIC_PROOF]`：以二元组 `(ownerUid, installGeneration)` 作为贯穿 $\mathcal{S}_4 / \mathcal{S}_3 / \mathcal{S}_2$ 的全局单调栅栏。当发生应用卸载、重签名覆盖升级、进程强杀（`SIGKILL`）或宿主 SA 重启时，故障恢复事务按逆序幂等执行：WMS 释放 `Surface` 与焦点会话 $\to$ AMS 撤销任务/服务/`PendingIntent` 租约 $\to$ PMS 撤销持久化 URI 授权表、清空签名与包索引缓存、回滚未提交安装会话，并写入单一 `death/uninstall receipt`。重复触发该回收事务必须幂等返回已完成，绝不产生副作用或虚构成功状态。

```mermaid
sequenceDiagram
    autonumber
    participant Caller as "调用方 Android 进程 (UID_A)"
    participant PMS as "S4: PMS 桥接与 BMS 权威面"
    participant AMS as "S3: AMS 生命周期与 D_B 账本"
    participant WMS as "S2: WMS 窗口与 Surface 承接"
    participant HostSec as "宿主 AccessToken / BMS 引擎"

    Caller->>PMS: "解析组件 / 查包可见性 / 验签名与 URI 授权"
    PMS->>HostSec: "核验真实 Binder callingUid 与宿主权限/回执"
    alt "G3 越权 / Z3 红线 / 签名或代际失配"
        HostSec-->>PMS: "DENY / NO_EQUIV"
        PMS-->>Caller: "短路拒收 (SecurityException 或空对象, 零副作用)"
    else "PMS 准入通过"
        HostSec-->>PMS: "返回核准身份 (pkg, uid, installGeneration)"
        PMS->>AMS: "传递不可变身份凭证与 URI grantReceipt"
        AMS->>WMS: "校验后台门禁与任务归属后请求绑定父会话"
        WMS-->>Caller: "建立受控窗口/嵌入链 (绑定同一 generation)"
    end

    Note over Caller,HostSec: "G7 触发: 目标包卸载 / 重签名升级 / 进程 SIGKILL"
    HostSec->>PMS: "广播包卸载或 installGeneration 递增事件"
    PMS->>WMS: "级联回收关联 Surface / 焦点与子会话"
    PMS->>AMS: "级联吊销 task / service / PendingIntent 租约"
    PMS->>PMS: "撤销持久 URI 授权、失效证书与包索引缓存 (幂等)"
```

---

## 22.2 `PMS-01..PMS-12` 全量契约分区与 4D 坐标总账

依据锁定版本基线 `AOSP 17.0.0_r1 ⇝ OpenHarmony 7.0.0.39` 的机器差异总账（`differences-69.json`）与 v3.0.0 唯一规范语言定义，`PMS-01..PMS-12` 全部 12 项差异被严格无重叠地分区至 `SUPPORTED`、`PARTIAL_RESIDUAL` 与 `REJECTED` 三类处置态，并显式绑定 108 格合法派生坐标 $(X,Y,Z,T)$、唯一首选主模式、硬件敏感性标记与宿主切口策略 `[LOCAL_TREE_VERIFIED]`。

| 差异 ID | 差异主题 | 主导失配与宏观归因 | 规范 4D 坐标与模板 | 处置态 / 拒收类 | 首选主模式与辅支撑 | `hardware_sensitive` | 宿主锚点与补丁预算 | 外部增量基线观测（只读转述，本工作区 `UNVERIFIED`） |
|---|---|---|---|---|---|---|---|---|
| **`PMS-01`** | 包可见性 `<queries>` 缺失 | `MISSING_GLOBAL_AUTHORITY`（跨包查询策略缺口） | `(X2,Y3,Z2,T2)` `TEMPLATE_E` | `PARTIAL_RESIDUAL` / `NONE` | `P-02`（安装期白名单过滤） | `false` | `bundle_mgr_host_impl.cpp`；`ZERO_PATCH`（适配层本地过滤） | `R-ADP-045` 推进第二批过滤，`D2.5-02` 余项待排期；进程内过滤仍存原生 OH 接口绕过风险 |
| **`PMS-02`** | URI 持久化授权缺失 | `MISSING_GLOBAL_AUTHORITY`（跨重启授权账本缺位） | `(X2,Y2,Z2,T2)` `TEMPLATE_D` | `PARTIAL_RESIDUAL` / `NONE` | `P-01`（`D_B` 持久授权表 + 宿主代验） | `false` | UPMS 客户端 + `bundle_mgr_host_impl.cpp`；候选 `TPB-03` | `D2.7-01` 暴露 URI 权限检查恒为“已授权”高危缺陷（待排期） |
| **`PMS-03`** | 跨 UID 签名校验失效 | `MISSING_GLOBAL_AUTHORITY`（跨 UID 证书读取门禁） | `(X2,Y2,Z2,T2)` `TEMPLATE_D` | `PARTIAL_RESIDUAL` / `NONE` | `P-01`（BMS 只读代查 + X.509 索引） | `false` | `bundle_mgr_host_impl.cpp` + `base_bundle_installer.cpp`；候选 `TPB-03` | `R-ADP-054` 推进签名 4 方法与 `checkUidPermission`，`KeySet` 仍为 STUB |
| **`PMS-04`** | 运行时权限状态机只读 | `SUBSYSTEM_LOCUS_OFFSET`（权限状态机落位差异） | `(X2,Y3,Z2,T2)` `TEMPLATE_E` | `PARTIAL_RESIDUAL` / `NONE` | `P-05`（`AccessToken` 离散映射） | `false` | `permission_manager.cpp`；`ZERO_PATCH`（自身直查、他人返 `UNKNOWN`） | `R-ADP-050` 完成安装时 normal 权限授予，`D2.7-18` 提示旧装 App 需重装 |
| **`PMS-05`** | AppOps op 级状态缺失 | `SUBSYSTEM_LOCUS_OFFSET`（宿主无 op 三态引擎） | `(X2,Y3,Z2,T2)` `TEMPLATE_E` | `PARTIAL_RESIDUAL` / `NONE` | `P-05`（白名单 op 投影 + 防抖） | `false` | `permission_manager.cpp`；`ZERO_PATCH`（漂移时以系统为准） | `IAppOpsService` 覆盖 14/28，存在 `checkPackage` 恒允许缺陷 |
| **`PMS-06`** | KeyStore 无硬件背书 | `SOVEREIGNTY_REDLINE`（缺少 Android 硬件证明根） | `(X3,Y1,Z3,T0)` `TEMPLATE_F` | `REJECTED` / `SECURITY_SOVEREIGNTY` | `P-08` + `P-10.S1` | **`true`** | `ZERO_PATCH`（HUKS 可承接应用密钥，硬件证明链硬拒收） | 无显著变化；维持 `Z3/X3` 宪法红线 |
| **`PMS-07`** | App Links 域名验证失效 | `SUBSYSTEM_LOCUS_OFFSET`（域名验证与默认选择主权） | `(X3,Y3,Z1,T0)` `TEMPLATE_G` | `REJECTED` / `CAPABILITY_ABSENT` | `P-10`（降级用户显式选择器） | `false` | `ZERO_PATCH`（不自动声明 `verified`，不替用户指定默认应用） | 无显著变化；禁止伪造系统域名验证通过 |
| **`PMS-08`** | 角色管理无后端 | `SUBSYSTEM_LOCUS_OFFSET`（OH 无 `RoleManager`） | `(X3,Y3,Z1,T0)` `TEMPLATE_G` | `REJECTED` / `CAPABILITY_ABSENT` | `P-10`（显式不支持 + `Z3` 护栏） | `false` | `ZERO_PATCH`（严禁将 APK 自提为桌面/拨号/助手系统角色） | 无显著变化；维持显式负空间 |
| **`PMS-09`** | 设备策略无管理员 | `SOVEREIGNTY_REDLINE`（EDM 系统企业管理特权面） | `(X3,Y1,Z3,T0)` `TEMPLATE_F` | `REJECTED` / `SECURITY_SOVEREIGNTY` | `P-08` + `P-10.S1` | `false` | `ZERO_PATCH`（仅许无管理态只读查询，写策略/自授 `DeviceOwner` 必拒） | 无显著变化；维持 `Z3/X3` 宪法红线 |
| **`PMS-10`** | PackageInstaller 不可用 | `SUBSYSTEM_LOCUS_OFFSET`（BMS 安装权限门禁） | `(X2,Y3,Z2,T2)` `TEMPLATE_E` | `PARTIAL_RESIDUAL` / `NONE` | `P-02`（用户确认与签名白名单安装） | `false` | `base_bundle_installer.cpp`；受控安装会话 | `D2.6-04` 确认 `getPackageInstaller()` 返回 `null`，`IPackageInstaller` 0% |
| **`PMS-11`** | 已安装应用枚举不完整 | `SUBSYSTEM_LOCUS_OFFSET`（BMS 枚举权限门禁） | `(X2,Y3,Z2,T2)` `TEMPLATE_E` | `PARTIAL_RESIDUAL` / `NONE` | `P-02` + `P-10`（按可见性诚实子集） | `false` | `bundle_mgr_host_impl.cpp`；`ZERO_PATCH`（`AndroidPackageResolver`） | `D2.5-02` 余项待排期；严禁以 `null` 冒充空包列表 |
| **`PMS-12`** | 多用户语义退化 | `SUBSYSTEM_LOCUS_OFFSET`（`os_account` 语义不对等） | `(X3,Y3,Z1,T0)` `TEMPLATE_G` | `REJECTED` / `CAPABILITY_ABSENT` | `P-10`（单用户直通 + 跨用户 `Z3` 拒收） | `false` | `ZERO_PATCH`（禁伪造 `USER_SYSTEM` 与跨用户读取） | 无显著变化；单用户显式披露、跨用户硬拦截 |

> **关键口径对账说明** `[LOCAL_TREE_VERIFIED]`：上表中 `PMS-07`、`PMS-08` 与 `PMS-12` 在机器差异总账（`differences-69.json`）中因宿主缺失对应非硬件引擎（域名验证器、`RoleManager`、等价多用户框架）而标定为 `TEMPLATE_G (X3,Y3,Z1,T0)`；同时在补丁风险清册（`step2-oh-patch-master-catalog.md`）中，针对其**写侧提权试图**（强行伪造域名 `verified`、自授默认桌面/拨号角色、跨用户读取或冒充 `USER_SYSTEM`）划入不可让渡主权红线（`L4 / Z3`）。依据第 17 章的混合切片拆分律（Step 5），工程落地时须采用 `slice_group` 将“无后端只读能力缺席查询（`TEMPLATE_G`）”与“越权写侧主权拒绝（`TEMPLATE_F`）”拆分为成对契约卡片，杜绝在同一 Proof Card 中混拼冲突坐标。

---

## 22.3 核心桥接机制深剖

### 22.3.1 APK v2–v4 签名校验、证书轮转与防降级映射

Android 应用的信任根并非包名字符串，而是签发 APK 的非对称密码学证书谱系。自 Android 7.0 引入 APK Signature Scheme v2（全文件 ZIP 区块完整性校验）、Android 9 引入 v3（支持带签名背书的证书轮转 `Proof-of-Rotation` lineage）、Android 11 引入 v4（基于 Merkle Tree 的增量流式验证）以来，签名校验已成为阻止覆盖升级劫持、保护 `signature` 级权限与同签名 UID 互信的核心防线 `[UPSTREAM_PUBLIC_REPO_VERIFIED]`。

在 `AOSP 17 ⇝ OH 7.0.0.39` 桥接场景下，宿主 `BundleManagerService` 在安装 HAP 包装壳或 Android 应用镜像时会执行鸿蒙侧的证书签名与 `appIdentifier` 校验，但**宿主证书指纹与 Android APK 内的 X.509 签名块分属两套相互独立的密码学信任体系** `[LOCAL_TREE_VERIFIED]`。若仅读取 BMS 返回的宿主 fingerprint 来应答 `PackageManager.getPackageInfo(pkg, GET_SIGNING_CERTIFICATES)` 或 `checkSignatures(uid1, uid2)`，将直接导致跨应用签名互信协议崩溃或任意重打包攻击绕过。

为此，定义**双边签名防降级单调谓词** $\mathcal{V}_{\text{upgrade}}(\text{pkg}_{\text{old}}, \text{pkg}_{\text{new}})$ `[AXIOMATIC_PROOF]`：

$$\mathcal{V}_{\text{upgrade}}(\text{pkg}_{\text{old}}, \text{pkg}_{\text{new}}) \iff \Big(\text{SigScheme}(\text{pkg}_{\text{new}}) \ge \text{MinScheme}(targetSdk)\Big) \;\land\; \Big(\text{CertChain}(\text{pkg}_{\text{old}}) \preceq_{\text{lineage}} \text{CertChain}(\text{pkg}_{\text{new}})\Big) \;\land\; \Big(\text{VersionCode}(\text{pkg}_{\text{new}}) \ge \text{VersionCode}(\text{pkg}_{\text{old}})\Big)$$

其中偏序关系 $\preceq_{\text{lineage}}$ 严格要求：要么新旧 APK 的当前签名证书集合完全一致，要么新包 v3 签名块中的 `Proof-of-Rotation` 链条以密码学签名逐跳证明旧证书显式授权移交至新证书，且在安装期同时验证以下四条硬不变量 `[LOCAL_TREE_VERIFIED]`：
1. **防签名方案剥离（Anti-Stripping）**：对标称 `targetSdk >= 30` 的 APK，若其仅保留 v1 JAR 签名而缺少合法 v2/v3 APK Signing Block，解析器必须在进入宿主安装前直接 Fail-Closed 拒收，杜绝 Janus 类头部篡改漏洞；
2. **独立 X.509 证书索引隔离**：安装期解析并验证完毕的 Android X.509 原始证书字节流、SHA-256 摘要及轮转 lineage 写入受保护的只读索引（归属安装器特权域写、适配层/BMS 只读代查），严禁与 OH fingerprint 混放或相互替代；
3. **KeySet 未闭合显式拒绝**：对于依赖 `SigningDetails` 中 `KeySet` API 进行细粒度公钥校验的场景（`PMS-03` 中尚未闭合的 STUB 接口），必须确定性返回 `UNKNOWN / REJECTED`，严禁静默降级为 `true`；
4. **跨 UID 身份不可伪造**：`checkSignatures(uid1, uid2)` 与 `checkUidPermission` 的调用方身份必须取自底层 Binder 内核态 `callingUid`，严禁轻信应用层参数传入的包名字符串（落实 Rule 5）。

### 22.3.2 `P-01 / P-02` 白名单包可见性过滤与 URI 持久化授权

包可见性（`PMS-01` / `PMS-11`）与 URI 持久化授权（`PMS-02`）共同刻画了“跨应用最小知情权与最小数据访问权”的权限边界。

**1. 声明式可见性过滤算子（`P-02`）**：在安装期解析目标 APK 的 `AndroidManifest.xml` 中全部 `<queries>` 元素（含 `<package>`、`<intent>` 与 `<provider>` 三类声明），固化为不可变的安装期白名单集合 $Q_{\text{decl}}(u, g)$（绑定调用方 UID $u$ 与当前安装代际 $g$）。运行期任何调用 `getInstalledPackages`、`queryIntentActivities` 或 `resolveContentProvider` 时，适配器按确定性流水线执行过滤 `[AXIOMATIC_PROOF]` `[LOCAL_TREE_VERIFIED]`：

$$\mathcal{F}_{\text{vis}}(u, g, P_{\text{host}}) \;=\; \Big\{ p \in P_{\text{host}} \;\Big|\; p = \text{pkg}(u) \;\lor\; p \in P_{\text{sys\_public}} \;\lor\; p \in Q_{\text{decl}}(u, g) \;\lor\; \text{HasPrivQueryPerm}(u) \;\lor\; \text{HasImplicitInteraction}(u, p) \Big\}$$

其中，若调用方无权限且宿主 BMS 返回不可访问错误，适配层必须严格区分三种外部可观测状态：**合法空集合（`EMPTY`）**、**存在但对调用方不可见（`FILTERED_OUT`）**与**宿主查询服务不可用（`UNAVAILABLE`）**，严禁将 `null` 或异常吞并后伪装为空列表返回。

**2. 宿主回执先行的 URI 持久授权账本（`P-01`）**：历史增量缺陷 `D2.7-01` 曾暴露出“URI 权限检查恒返回已授权”的高危安全空洞 `[LOCAL_TREE_VERIFIED]`。规范 SDS 彻底封堵该路径：调用 `takePersistableUriPermission(uri, modeFlags)` 时，必须首先向宿主 `UriPermissionManagerService`（UPMS）或真实系统文件选择器（Picker）核验是否存在有效的临时授权回执（`grantReceipt`）；只有在宿主验真通过后，方可在 `D_B` 持久账本中写入五元组记录 `(granteeUid, ownerUid, uri, rwBits, installGeneration)`。任何一方发生卸载、重签名（`installGeneration` 递增）或显式调用 `releasePersistableUriPermission`，账本原子失效该记录，且跨进程访问在每次打开文件描述符时复验宿主策略与代际一致性。

### 22.3.3 安装、覆盖升级、卸载与 `pm clear` 双边元数据断电原子回滚

由于范式 VI 同时维护两套关联持久化状态——**宿主侧状态**（OH `BMS` 的 `BundleInfo`、`AccessToken` 条目、应用数据沙箱目录 `/data/app/el2/...`）与**桥接侧影子状态**（Android 包索引 `AndroidPackageResolver`、X.509 签名 lineage 索引、`<queries>` 白名单缓存、Split APK 路径映射表及 `D_B` URI/PendingIntent 账本）——若在安装（`INSTALL`）、覆盖升级（`UPGRADE`）、卸载（`UNINSTALL`）或清除数据（`pm clear`）中途发生进程崩溃、宿主重启或整机断电，极易产生“宿主已回滚但桥层残存脏索引”或“宿主已升级但旧沙箱目录未清理”的双边裂脑 `[AXIOMATIC_PROOF]`。

为确保双边状态机满足**崩溃一致性（Crash Consistency）与原子可恢复性**，引入基于**预写事务日志（WAL）+ 不可变目录影子切换 + 单调代际号 `installGeneration`** 的两阶段提交与启动自愈协议 `[AXIOMATIC_PROOF]`：

```mermaid
stateDiagram-v2
    [*] --> IDLE : "系统就绪 / 重启扫描 WAL"
    IDLE --> STAGING : "创建 PackageInstaller Session (校验来源与畸形 APK)"
    STAGING --> VERIFIED : "v2-v4 签名与防降级校验 + 用户显式确认"
    STAGING --> ROLLED_BACK : "畸形 APK / 签名失败 / 用户拒绝 / 超时"
    VERIFIED --> PREPARE_WAL : "落盘 WAL(txId, op, pkg, gen+1) 与新影子目录"
    PREPARE_WAL --> HOST_COMMIT : "调用宿主 BMS 原子提交安装/升级/卸载"
    HOST_COMMIT --> SHADOW_SWAP : "宿主提交成功 -> 原子 rename 切换桥层索引与 gen+1"
    HOST_COMMIT --> COMPENSATE : "宿主提交失败或超时 -> 触发补偿清理"
    SHADOW_SWAP --> COMMITTED : "fsync 标记 WAL=DONE 并广播代际失效"
    COMPENSATE --> ROLLED_BACK : "删除临时目录与未生效索引 -> WAL=ABORTED"

    note right of PREPARE_WAL
        断电恢复律: 若重启发现 WAL 处于 PREPARE_WAL 或 HOST_COMMIT，
        以宿主 BMS 权威态作为唯一裁决点决定前滚 SHADOW_SWAP 或回滚 COMPENSATE
    end note

    COMMITTED --> [*]
    ROLLED_BACK --> [*]
```

该协议的数学安全基石在于**单主权威裁决（Single-Authority Crash Recovery）**：宿主 `BMS` 的持久化数据库是事务是否生效的唯一线性化点（Linearization Point）。系统重启后，恢复守护例程扫描未闭环 WAL：
- 若在 `HOST_COMMIT` 之前断电，宿主 `BMS` 未记录新包/新版本，恢复例程无条件清理临时解压目录、Split APK 暂存文件与未生效影子索引；
- 若在 `HOST_COMMIT` 成功之后、`SHADOW_SWAP` 之前断电，宿主 `BMS` 已切换至新状态，恢复例程自动前滚重建桥层索引并递增 `installGeneration`，同时触发 `PMS → AMS → WMS` 级联失效旧代际租约；
- 针对 **`pm clear`（清除应用数据，关联 `A-10` 与 `PMS-10`）**：严禁在未获宿主真实执行回执（`effect receipt`）前返回 `true`（杜绝假成功）；真实清除按“先强停关联进程与三支柱回收 $\to$ 原子重建空沙箱目录并保留正确 SELinux 上下文与 UID/GID 属主 $\to$ 清除持久 URI 授权与运行时权限缓存”的顺序执行，确保中途掉电不会留下半清残留或权限损坏的不可写目录。

---

## 22.4 $\mathcal{Q}_1$–$\mathcal{Q}_6$ 六大正交维度系统检核矩阵

依据第五卷总编撰宪章铁律 2，以下以第三卷确立的六大正交维度 $\mathcal{Q}_1$–$\mathcal{Q}_6$ 对子系统 $\mathcal{S}_4$（PMS）执行逐维无遗漏检核，明确每一维度的不变量、工程落位与待实机标定指标 `[AXIOMATIC_PROOF]` `[LOCAL_TREE_VERIFIED]`。

| 正交维度 | 核心科学命题 | $\mathcal{S}_4$（PMS）关键不变量与架构约束 | 绑定模式 / 惯用法 / 差异项 | 量化判据与实证状态（含 Measurement Slot） |
|---|---|---|---|---|
| **$\mathcal{Q}_1$ 功能与语义保真** | 组件解析、Split APK 加载与跨生态可见性是否语义等价？ | 1. 12 项差异全分区零黑洞（7 项 `PARTIAL_RESIDUAL` + 5 项显式 `REJECTED`）；<br>2. 完整解析 Base + Split APK 的多 DEX、ABI 原生库与 `resources.arsc` 资源叠加表；<br>3. `IntentFilter` 按 action/category/data/priority 确定性排序，显式区分 `EMPTY` / `FILTERED_OUT` / `UNAVAILABLE`；<br>4. 遵循 `HB-09` 查表规范，缺失字段返显式 `UNMAPPED`，禁止混叠默认值。 | `PMS-01..PMS-12`；`P-02 / P-05 / P-10`；`HB-01 / HB-03 / HB-09` | 双神谕组件解析一致率（待实机标定项 `MS-Q1-S4-01`）；未定义灰区比例 $= 0$；当前 `E1: source_only`, `UNVERIFIED` |
| **$\mathcal{Q}_2$ 安全主权与信任边界** | 能否守住白名单隔离、防降级校验、畸形包拒收与 `Z3` 红线？ | 1. `P-02` 安装期 `<queries>` 白名单强制阻断全量包枚举；<br>2. APK v2–v4 签名校验与防降级单调谓词 $\mathcal{V}_{\text{upgrade}}$，独立保存 X.509 lineage；<br>3. 畸形 APK（截断 ZIP、恶意 ZIP Path Traversal、超大 Manifest 实体膨胀、非法字节码表头）于解析入口 Fail-Closed 拒收且不触发 `-fno-exceptions` 进程 `abort()`（`HB-10`）；<br>4. `PMS-06`（KeyStore 硬件证明）与 `PMS-09`（DeviceOwner）执行 `Z3/X3` 宪法拒收；全跨 UID 入口强制 Rule 5 `UNEXPECTED_UID` 校验。 | `PMS-01..03, 06, 09, 10, 12`；`P-01 / P-02 / P-08`；`HB-07 / HB-10` | G3/G7 越权与畸形 APK 拦截率目标 $= 100\%$（待实机标定项 `MS-Q2-S4-01`）；宿主新增提权边数 $= 0$；静态安全门禁绕过数 $= 0$ |
| **$\mathcal{Q}_3$ 性能、资源与功耗** | 首次安装解析耗时与包索引缓存内存开销是否可控？ | 1. 首次安装并发解析受限且避免重复解压大型 APK 资产；<br>2. `AndroidPackageResolver` 索引缓存设硬内存上限与按需懒加载机制（不常驻全量未查询应用图标与 XML AST）；<br>3. 跨进程签名/包信息代查引入受控代际失效缓存（`HB-04`），防止高频 `getPackageInfo` 触发 IPC 风暴与待机唤醒。 | `PMS-01, 03, 10, 11`；`HB-04 / HB-06` | 首次安装解析耗时 p95（待实机标定项 `MS-Q3-S4-01`）；常驻包索引缓存 PSS 增量（待实机标定项 `MS-Q3-S4-02`）；待机额外唤醒次数 $= 0$ |
| **$\mathcal{Q}_4$ 可靠性、故障隔离与恢复** | 安装/升级/卸载/`pm clear` 中途断电或进程骤死能否原子回滚？ | 1. 两阶段 WAL + 宿主 BMS 单主裁决，确保任意阶段断电重启后双边元数据与沙箱目录原子一致；<br>2. 卸载、重签名与 `pm clear` 触发单调 `installGeneration` 递增及 `PMS → AMS → WMS` 幂等联合回收；<br>3. 任一待装畸形 APK 崩溃隔离于沙箱解析期，绝不拖垮宿主 `BMS` 或原生应用安装主路径。 | `PMS-02, 10`；`P-01 / P-02`；`HB-03 / HB-04 / HB-11` | 断电/强杀故障注入后残留临时文件、孤儿 URI 授权与僵尸会话数 $= 0$（待实机标定项 `MS-Q4-S4-01`）；同机 3×3 宿主原生安装零回归 $= 100\%$ |
| **$\mathcal{Q}_5$ 演进性、宿主侵入度与维护成本** | 双包索引影子态能否对宿主 BMS 保持零侵入或极窄可撤回？ | 1. 12 项中 10 项坚持 `ZERO_PATCH`（`Y1/Y3` 适配层影子态与官方 SA 消费）；<br>2. 仅 `PMS-02 / PMS-03` 涉及候选跨 UID 签名/URI 只读代查（`TPB-03`，预估 100–220 行），严格受限为 `APP_ANDROID` 租户隔离切口 + 独立 `Kill-Switch` 一键撤回 + 强制 `TRACK_C` 独立审批；<br>3. 通过 `HB-06` 版本化 C 函数指针表或 `dlopen` 弱耦合消费宿主接口，抵御 OH 小版本 ABI 漂移。 | `PMS-01..12`；`P-02 / P-12`；`HB-06 / HB-10` | 宿主 BMS 公共路径修改行数 $= 0$；受控窄切口独立回退率 $= 100\%$；单次宿主升级冲突面隔离于单一声明文件 |
| **$\mathcal{Q}_6$ 契约泛化与硬件可移植性** | 零包名特判是否成立？硬件敏感项是否已剥离？ | 1. 严格遵守公设 B2：**源码与配置中硬编码商业包名数 $= 0$**，所有 `<queries>` 过滤、Split APK 加载与签名校验均基于标准 `AndroidManifest.xml` 与 X.509 契约；<br>2. 以留出真实第三方 APK 队列（涵盖单 APK、Split APK、重签升级、畸形包）验证批量装卸泛化能力；<br>3. 严格遵守公设 B3：11 项逻辑层切片标定 `hardware_sensitive: false` 具备条件跨芯片可移植性；唯独 `PMS-06`（TEE/StrongBox）显式标定 `hardware_sensitive: true` 逐芯独立审计。 | `PMS-01..12`；公设 B2 × B3；`HB-12` | 静态扫描硬编码包名数 $= 0$；留出 APK 队列批量装卸通过率（待实机标定项 `MS-Q6-S4-01`）；跨芯片免改代码复用率 $11/12$（91.7%） |

---

## 22.5 四重完备性闭环证据（$\mathbf{R}/\mathbf{D}/\mathbf{I}/\mathbf{V}$）

为严格满足第一卷定理 I–IV 的四重完备性锁链（$\mathbf{R} \Longrightarrow \mathbf{D} \Longrightarrow \mathbf{I} \Longrightarrow \mathbf{V}$），本节梳理子系统 $\mathcal{S}_4$ 在 **SRS、SDS、实现、验证** 四个阶段的闭环证据与诚实当前状态 `[LOCAL_TREE_VERIFIED]`：

1. **需求完备（$\mathbf{R}$ · SRS 阶段）**：
   - 依据五源权威抽取方法（AOSP 17 `IPackageManager.aidl` / `IPackageInstaller.aidl` / `IAppOpsService.aidl` 源码真源 + Android CTS `PackageManagerTest` / `PackageInstallerTest` / `PackageVisibilityTest` 断言集 + 锁定参照机行为 + OH 7.0.0.39 BMS/ATM 源码差分 + 应用生态画像），`PMS-01..PMS-12` 已完成纯 WHAT 契约分解，完整区分允许面（`SUPPORTED / PARTIAL_RESIDUAL`）与拒收面（`REJECTED`），杜绝将实现细节（如具体账本结构或类名）泄漏进 SRS。
2. **设计完备（$\mathbf{D}$ · SDS 阶段）**：
   - 全部 12 项均已映射至 108 格合法派生坐标（`TEMPLATE_D / TEMPLATE_E / TEMPLATE_F / TEMPLATE_G`），零落入 24 非法格或 8 矛盾格；
   - 每一项均定义了完备的状态机、失败出口与 `G3/G7` 成对注入点（例如 `PMS-10` 覆盖 `CREATED → SOURCE_CHECKED → SIGNATURE_CHECKED → USER_CONFIRMED → COMMITTING → INSTALLED | ROLLED_BACK | FAILED`），并与 `HB-01..HB-11` 形成双向 `Serves(HB, P)` 闭环。
3. **实现完备（$\mathbf{I}$ · 实现阶段约束）**：
   - 严格实行“设计到代码双射保真”：禁止保留 `D2.7-01`（URI 恒授权）、`checkPackage` 恒允许或 `getPackageInstaller() == null` 伪装成功等空桩；
   - 入口全量无异常预检（适配宿主 `-fno-exceptions` 编译约束），严禁硬编码包名特判，全路径对称释放文件描述符、临时解压目录与句柄资源，并为所有候选窄门禁配置独立 `Kill-Switch`。
4. **验证完备（$\mathbf{V}$ · 验证阶段计划与诚实状态）**：
   - 构造零私有依赖的纯 Android **`HB-12` 独立验证探针套件**：覆盖正向装卸/Split APK/组件解析（双神谕 `G5`）、反向同机 3×3 原生 `BMS` 零回归（`G6`）、以及负向越权/畸形 APK/卸载重签/掉电回滚故障注入（`G7`）；
   - **当前诚实状态**：截至本冻结基线，12 项差异在机器台账中均处于 `CATALOGED_SOURCE_ONLY`（`evidence_level: source_only`、`verification_state: UNVERIFIED`），尚未完成 `G4A` 双干净构建与 `G4B..G7` 真机硬件在环认证；外部寒冰 `66e25bf9` 的局部进度（如 `R-ADP-045/050/054`）属于未在本工作区复跑的只读对照，绝不提前升格为 `VERIFIED`。

---

## 22.6 构造性反例与失效边界

严格遵循编撰铁律 4，本节给出三个源自一手源码审计与协议推演的构造性反例，刻画子系统 $\mathcal{S}_4$ 若违背核心不变量时的必然失效机理 `[AXIOMATIC_PROOF]` `[LOCAL_TREE_VERIFIED]`。

### 反例 22.1：OH Fingerprint 冒充 Android X.509 签名引发跨 UID 签名越权与降级覆盖

- **前置条件**：应用 $A_1$（正规支付或 SDK 宿主应用）与应用 $A_2$（同厂商插件）均被打包封装运行于宿主 OpenHarmony 7.0.0.39 上；若二者在转化/重打包入仓过程中共用了同一套企业调试或平台重签 OH 证书（具有相同的 OH `appIdentifier` 前缀或宿主签名指纹），但原始 Android APK 的 X.509 签名密钥分属不同开发者。
- **破坏点**：桥接层为图省事，在实现 `PMS-03` 的 `checkSignatures(uid1, uid2)` 与覆盖升级检查时，未建立独立的 Android X.509 证书谱系索引，而是直接读取宿主 BMS 返回的 OH 签名指纹进行等值比对。
- **观测症状**：
  1. 恶意第三方应用 $A_{\text{evil}}$ 若经同一测试/转化通道封装获得相同 OH 签名指纹，即可在 `checkSignatures` 中骗过 `SIGNATURE_MATCH`，进而访问 $A_1$ 声明为 `protectionLevel="signature"` 的受保护 `ContentProvider` 或绑定敏感 `Service`；
  2. 攻击者甚至可构造较低安全版本的重签 APK 覆盖安装，绕过 Android v3 证书轮转（`Proof-of-Rotation`）防降级约束。
- **修复定理与不变量**：**定理 22.3（双密码学信任域严格正交律）**——宿主 OH 签名证书仅证明“该包获准在宿主底座安装”，绝不充当 Android 应用级互信凭证。`PMS-03` 与 `PMS-10` 必须在安装期独立验签并持久化原始 APK v2–v4 X.509 证书链与轮转 lineage；跨 UID 比对仅认原始 Android 证书谱系与 Binder 内核态 `callingUid`，凡 OH 证书指纹试图代充 X.509 证书的路径一律由 `G3` 与 `G7` 负例测试阻断。

### 反例 22.2：纯进程内 `<queries>` 过滤遭遇宿主接口旁路与 `D2.7-01` URI 恒授权漏洞

- **前置条件**：某普通第三方 Android 应用 $B$ 未在 `AndroidManifest.xml` 中声明 `<queries>` 指向银行应用 $C$，亦未持有 `QUERY_ALL_PACKAGES` 权限；同时应用 $B$ 通过拼凑 `content://com.bank.c.provider/account` URI 发起跨进程访问请求。
- **破坏点**：
  1. 若 `PMS-01` 仅在应用进程内的 Java 适配层对 `PackageManager` 返回列表做后置过滤，但底层的宿主查询通道或本地缓存文件对应用可读，应用 $B$ 可通过 JNI 反射或直接探测宿主接口绕过进程内过滤，枚举全机已安装敏感包列表；
  2. 若 URI 授权层存在 `hanbing-wms15-and-69-delta.md` 所记录的 `D2.7-01` 缺陷（`checkUriPermission` 桩实现恒返回 `PERMISSION_GRANTED`），则应用 $B$ 无需任何 Picker 回执即可读取受保护 URI 资产。
- **观测症状**：在 `G7` 越权注入用例下，未声明 `<queries>` 的探针进程成功探知目标敏感应用存在，或在无合法 `grantReceipt` 情况下 `checkUriPermission` 返回 `0`（已授权），导致严重隐私与跨应用数据泄露。
- **修复定理与不变量**：**定理 22.4（权威侧前置过滤与回执绑定律）**——包可见性裁决不得仅依赖可被调用方进程篡改的内存过滤；跨 UID 包元数据必须由权威侧（BMS 只读代查或受保护 `D_B` 代理）依据安装期固化的不可变 $Q_{\text{decl}}(u, g)$ 执行前置过滤。同时，一切持久化 URI 授权必须持有宿主 UPMS/Picker 真实签发的 `grantReceipt` 并与 `(granteeUid, ownerUid, uri, rwBits, installGeneration)` 强绑定，彻底铲除恒授权空桩。

### 反例 22.3：覆盖升级或卸载中途掉电引发双边裂脑与跨代幽灵授权重放

- **前置条件**：应用 $A$（安装代际 `gen = 1`）合法获得了对文档 URI $u_0$ 的持久化读授权（`PMS-02`）以及一条可唤醒自身服务的 `PendingIntent`（`A-08`）。随后用户触发卸载应用 $A$，或攻击者在同包名卸载后安装了另一签名版本的应用 $A'$（理应进入 `gen = 2`）。
- **破坏点**：卸载事务先删除了宿主 BMS 中的 `BundleInfo` 并释放了沙箱目录，但在更新桥接层 `AndroidPackageResolver` 与清理 `D_B` 持久 URI 授权表之前发生突然断电（或守护进程收到 `SIGKILL`）；同时 `D_B` 账本仅以字符串包名 `packageName` 为键，未绑定单调递增的 `installGeneration`。
- **观测症状**：设备重启后，宿主 BMS 已无应用 $A$，但桥接层影子索引仍残留脏包记录导致 `PMS-11` 枚举返回幽灵应用；更严重的是，当同包名不同签名的新应用 $A'$ 重新安装后，因旧 `D_B` 账本未按代际失效，新应用 $A'$ 竟自动继承了旧应用 $A$ 对敏感文档 $u_0$ 的持久读授权，形成致命的跨代权限劫持。
- **修复定理与不变量**：**定理 22.5（单主 WAL 与代际栅栏失效律）**——双边状态变更必须受 WAL 保护并以宿主 BMS 作为重启后唯一线性化裁决点；任何跨重启持久化凭证（URI 授权、签名缓存、可见性白名单、`PendingIntent`）严禁以裸包名作为主键，必须强制绑定单调不回绕的 `installGeneration`。包卸载或重签完成时，`installGeneration` 必然递增，一切旧代际记录在逻辑上瞬间失效并被启动恢复例程物理清零。

---

## 22.7 工程校验规则与本章小结

面向 `bridge_lint.py` 与 CI 外部防伪门禁，子系统 $\mathcal{S}_4$ 沉淀出五条可机械执行的硬规则 `[LOCAL_TREE_VERIFIED]`：
1. **命名空间隔离检核**：所有 PMS 需求与证明卡必须以 `PMS-01..PMS-12` 标注 `diff_id`，阻断与架构模式 `P-01..P-12` 的任何混写；
2. **红线词法强制绑定**：凡 `PMS-06`（TEE/StrongBox）、`PMS-09`（DeviceOwner/ProfileOwner）及写侧系统角色/跨用户项，必须落于 `(X3, *, Z3, T0)` + `TEMPLATE_F` + `SECURITY_SOVEREIGNTY`，并绑定负例探针断言；
3. **Rule 5 跨 UID 强检**：`PMS-01 / PMS-02 / PMS-03 / PMS-10 / PMS-11` 凡标记 `Y2` 或 `Z2`，必须配对声明 `G7` `UNEXPECTED_UID` 用例并绑定真实控制入口；
4. **真效果回执禁假绿灯**：`PMS-10`（安装/卸载）与 `pm clear` 禁止以适配器返回值自证成功，必须核验宿主 BMS 外部 `hidumper` 与文件沙箱真实状态；
5. **零包名特判扫描**：静态扫描器对 `src/framework/app-bridge/pm/` 实施零硬编码第三方包名检查，确保公设 B2 契约泛化不被破坏。

**本章小结**：子系统 $\mathcal{S}_4$（PMS）以“密码学签名正交隔离、声明式可见性前置过滤、单主 WAL 原子回滚、单调 `installGeneration` 三支柱级联失效”四大工程支柱，将 Android 17 与 OpenHarmony 7.0.0.39 在应用分发与信任根上的结构失配收敛至 12 项边界清晰、可机械校验的契约切片。在确立了静态身份与权限信任根之后，下一章将沿纵切谱系进入广度最大、软硬件边界最错综复杂的子系统 $\mathcal{S}_5$——水平系统服务、多媒体与设备外设。
