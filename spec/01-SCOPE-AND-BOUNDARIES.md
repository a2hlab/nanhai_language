# 卷 1 · 范围、三元边界公设与统一命名空间（v2.1.0）

> **文档角色**：唯一规范源（第 1 章）｜ **冲突优先级**：本仓规范文件按 `spec/frozen/`（冻结基础定义）> `spec/01..04`（v2.1 正式规范）> `process/`（工程流程）> `README.md`（非规范入门导读）生效；任何冲突以较高层级为准。

---

## 1. 三元边界公设（Tripartite Boundary Postulate）

跨操作系统桥接结论若不限定范围，极易滑向“纸面通用”或“过度外推”。本规范对每一项桥接需求、设计与认证均施加三条显式边界：

### 边界 I：源与宿主精确版本锁（Version Lock Boundary）
- **当前锁定基线**：源侧为 **`AOSP 17.0.0_r1`**（`frameworks/base` 去重 AIDL interface 声明 `1,332` 项，见 `spec/frozen/GLOSSARY.md`），宿主侧为 **`OpenHarmony 7.0.0.39`**（SceneBoard 窗口模型与公开/受控系统服务）。
- **失效原则**：所有接口签名、异常语义与宿主原语锚点必须绑定该版本下的相对路径、行号区间与内容摘要（`blob_sha256`）。任一平台升级时，经接口差异分析受影响的切片自动置为 `EVIDENCE_STALE`，不得静默沿用旧认证结论。

### 边界 II：契约泛化与有限实证抽样（Contract Generalization & Finite Sampling Boundary）
- **设计泛化依据**：以 AOSP 官方接口契约、CTS 断言语义与锁定 Android 参照机（Pixel 9 锁定指纹）原始观测界定“正确行为”，而非针对单个商业 App 做特例硬编码。
- **实证范围限制**：运行期验证受限于有限的纯标准 Android 独立探针（`HB-12`）与代表性商业 APK 样本集。因此任何认证状态严格限定为**有界上下文认证 `CERTIFIED_WITHIN_SCOPE(C)`**；未验证的调用组合、未验证的设备形态（如 `PC`、`TABLET`、`MULTI_DISPLAY`）与显式排除的场景必须写入 `non_claims`，绝不对外宣称“任意应用无条件等价”。

### 边界 III：`system_server` 硬件无关条件可移植与硬件敏感项显式剥离（Hardware Portability Boundary）
- **条件硬件无关面（默认 `hardware_sensitive: false`）**：绝大多数系统服务语义桥接（如剪贴板、闹钟提醒、通知渠道、包可见性、账号与权限查询、进程间状态账本）依赖操作系统框架层与标准 IPC，满足在同版本 OpenHarmony / 同 ABI（`arm64-v8a`）下的**条件可移植性**；但跨机型发布仍须完成目标机型的基线健康与回归确认。
- **硬件敏感面（显式标记 `hardware_sensitive: true`）**：凡直接触及图形渲染驱动栈（EGL/GLES/RenderService 硬件层挖洞、`gpu-mali` vs `gpu-adreno`）、dmabuf/GPU fence 回收、硬件编码虚拟显示、TEE/硬件信任根（DisplayHash/KeyStore 硬件证明）或 SoC 专属外设服务（摄像头/传感器/蜂窝基带/温控）的切片，必须在 `REQ-<ID>.yaml` 与 `proof-card.json` 中显式标记 `hardware_sensitive: true`。
- **硬规则**：`hardware_sensitive: true` 的切片必须按目标机型构建独立归档、独立采集真机证据，**严格禁止跨芯片平台或跨 GPU 驱动栈继承真机证明**。

---

## 2. 69 项全局差异与 15 项 WMS 差异的精确集合关系

针对既往版本“引用数字却缺乏机读清单与集合关系”的缺陷，本版正式交付受控机读清单 **[`examples/differences-69.json`](../examples/differences-69.json)**，明确定义覆盖分母与外键关系：

- **集合包含关系**：WMS 15 项语义差异集合 $W_{15}$ 是 69 项跨系统语义差异总集 $D_{69}$ 的**精确真子集**：
  $$W_{15} \subset D_{69},\quad |W_{15}| = 15,\quad |D_{69}| = 69$$
- **六大子系统精确划分（无重叠、无遗漏）**：

| 子系统域代码 | 中文名称 | 差异条目 ID 范围 | 条目数 | 包含硬件敏感项典型示例 |
|---|---|---|---:|---|
| `WMS` | 窗口管理与显示合成（即 $W_{15}$） | `W4-01a`, `W4-01b`, `W4-02..04`, `W3-01..10` | **15** | `W4-03`（负 Z 挖洞）、`W4-04`（虚拟屏编码）、`W3-05`（硬件签名） |
| `AMS` | 活动、任务与服务调度 | `A-01..A-10` | **10** | 逻辑层为主（`hardware_sensitive: false`） |
| `PMS_SECURITY` | 包管理、权限与安全策略 | `P-01..P-12` | **12** | `P-06`（KeyStore 硬件背书） |
| `WIDGET_CLIP_SHARE` | 小组件、剪贴板与跨包共享 | `S-01..S-10` | **10** | 逻辑层为主（`S-03` 为入门示范案例） |
| `NOTIF_SCHED_DATA` | 通知、定时任务与数据共享 | `N-01..N-10` | **10** | 逻辑层为主（`N-05`、`N-07` 为跨子系统零补丁样板） |
| `MEDIA_NET_STORAGE` | 定位、网络、媒体与硬件传感 | `M-01..M-12` | **12** | `M-01..M-06`, `M-11..M-12`（硬件/驱动强相关） |
| **合计** | **全量差异域 $D_{69}$** | **见 `examples/differences-69.json`** | **69** | 覆盖追溯遵循 `diff_id → req_id/revision → realization → evidence` |

- **差异—实现—证据外键闭环**：任一 `diff_id ∈ D_69` 允许对应 1 个或多个版本化需求卡片（混合允许面与拒收面时通过 `slice_group` 成对关联），最终状态只能落于「已有合法实现（追踪至 `proof-card`）」「经前置证伪的显式不支持（附负例探针证据）」或「尚未评估的 `UNKNOWN`」，严禁孤儿条目。

---

## 3. 唯一命名空间规范（彻底消除跨层编号碰撞）

为根除既往版本中裸 `L1..L4` 同时指代合约层、风险级、补丁级与物理栈位，以及字母 `Z` 同时指代窗口层序与安全等级的命名冲突，本规范自 `v2.1.0` 起强制执行以下**互不重叠命名空间**：

| 概念域 | v2.1 唯一命名空间 | 取值与含义 | 明确废除的易混旧写法 |
|---|---|---|---|
| **合约组合层次** | `C1..C4` | `C1` 平台接口合约、`C2` 子系统域合约、`C3` 模式不变量合约、`C4` 实例设计合约 | 废除裸 `L1..L4` |
| **工程风险级别** | `R0..R4` | `R0` 零补丁纯适配低风险、`R1` 批量低风险、`R2` 跨进程/共享构建域中风险、`R3` 窄门禁/高敏安全、`R4` 不可让渡主权红线 | 废除风险侧 `L0..L4` |
| **证据强度五阶** | `E1..E5`（加 `E0` 未评估） | `E0` 未评估、`E1` `source_only`、`E2` `build`、`E3` `host`、`E4` `device`、`E5` `independent_oracle` | 废除证据侧 `L0..L5` |
| **物理部署载具** | `V-*` | `V-APP-BRIDGE`、`V-OH-KIT`、`V-GPU-MALI`、`V-GPU-ADRENO`、`V-ZYGOTE-BOOT`、`V-BRIDGE-DAEMON` | 废除载具侧 `L0..L6` |
| **窗口绘制层序** | `z-order` / `belowParent` | 窗口渲染前后遮挡顺序一律写 `z-order`、`belowParent` 或 `overlayLayer=9000` | 禁止与安全区 `Z1/Z2/Z3` 共用裸字母 `Z` |
| **验证状态 vs 证据等级** | 双字段分离 | `evidence_level` 仅取 `E1..E5` 对应枚举；`verification_state` 仅取 `UNVERIFIED \| PARTIALLY_VERIFIED \| VERIFIED` | 废除 `source_only / unverified` 斜杠复合标签 |

---

## 4. 三方面元模型边界澄清（继承 `spec/frozen/THREE_ASPECTS.md`）

在保持 `spec/frozen/THREE_ASPECTS.md` 逐字节冻结的前提下，本版明确**实现部署事实**与**实例证据**的界限：
1. **语义基础（Semantic Foundation）**：定义源侧合约、权威来源、非目标与差异诊断（`Difference`、`REQ.yaml`）；
2. **桥接机制与实现部署（Bridge Mechanism & Realization）**：定义处置算子图、架构模式（`P-*`）、源码惯用法（`HB-*`）、派生四轴实现剖面与物理部署载具（`V-*`）；
3. **实例证据（Instance Evidence）**：仅记录绑定精确 `realization_digest`、构件摘要、设备指纹、独立外部判据观测与签名回执的事实集合（`proof-card.json`）。部署载具的变化会导致 `context_digest` 变化并使旧证据失效，但部署载具本身归属实现层而非证据层。
