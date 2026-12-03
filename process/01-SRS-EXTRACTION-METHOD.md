# 流程卷 1 · 五层一手真源 SRS 反向抽取流水线（Part II · 第 6 章，v3.0.0）

> **文档角色**：规范如何从真实操作系统源码、测试套、物理参照机与商业应用生态中，机械化、无臆测地反向抽取**纯 WHAT 需求规格说明书（SRS）**。  
> **核心铁律**：SRS 严格隔离于 SDS（实现设计）；SRS 只允许包含外部可观察行为、允许面与拒收面边界、安全主权红线、非功能预算与独立验收判据，**禁止出现设计模式 ID、源码惯用法或适配层内部类名**。

---

## 1. 为什么必须以五层一手真源反向抽取 SRS？

仅靠二手文档、记忆或“同名 API 直觉”撰写跨 OS 桥接需求会导致三类系统性失真：
1. **隐性前提遗漏**：AOSP 公开 Java 文档常省略 `enforceCallingOrSelfPermission`、跨 UID 可见性过滤、异步回调线程约束与边界错误码；
2. **厂商与版本漂移**：不同 Android 版本在后台限制、剪贴板隐私、锁屏弹窗与悬浮窗政策上差异巨大；
3. **需求范围失控**：将商业 App 极少触发的 5% 特权边缘能力与 95% 高频合法需求混作一团，导致整项被误判红线或过度修改宿主底座。

因此，本规范要求任何子系统（如 WMS 15 项、AMS 10 项、PMS 12 项）的 SRS 必须依次穿过以下**五层一手真源抽取管道**：

```text
[Layer 1 · AOSP 17 一手源码]   ──► 提取 AIDL/SDK/NDK 精确签名、权限校验、异常与状态机锚点
             │
             ▼
[Layer 2 · Android CTS 契约]   ──► 提取官方强制断言集合、正负例测试矩阵与版本边界
             │
             ▼
[Layer 3 · Pixel 9 实时神谕]   ──► 运行零私有依赖 HB-12 探针，捕获真实行为基线（纠正文档偏差）
             │
             ▼
[Layer 4 · OH 7.0 底座对账]    ──► 逐项核对宿主官方原语与门禁行号，区分「红线 / 引擎缺席 / 仅门禁 / 官方跨子系统」
             │
             ▼
[Layer 5 · 商业 APK 生态画像]  ──► 扫描目标应用集调用频率与真实场景，切分 95% 合法主片 vs 5% 越权残余核
             │
             ▼
   输出：版本化 REQ-<ID>.yaml + 纯 WHAT SRS（含 slice_group、hardware_sensitive 与 non_goals）
```

---

## 2. 五层抽取逐层作业规范与输入/输出契约

| 层级 | 一手真源输入 | 机械化提取动作 | 本层必须产出的 SRS 字段 | 严禁犯的错误 |
|---|---|---|---|---|
| **Layer 1 · AOSP 17 源码抽取** | 锁定 `AOSP 17.0.0_r1` 源码树（`frameworks/base`、`native`） | 解析 AIDL 声明 FQN、Java Facade 方法、权限注解（`@EnforcePermission`）、`Binder.getCallingUid()` 检查点与返回/异常路径 | `apis[]`（含 `fqn`, `method_signature`, `facade_surface`, `caller_privilege`, `aosp_anchor{path,line_start,line_end,blob_sha256}`） | 严禁凭历史记忆手写签名；严禁把生成 Stub 或 Binder 注册名当 AIDL 声明 |
| **Layer 2 · Android CTS 契约抽取** | 对应 API 级别的 CTS 测试源码与行为变更说明 | 抽取正向功能断言、权限拒绝断言、空参数/越界异常断言与进程生命周期断言 | `contract_assertions[]` 初稿（`expected_source: AOSP_SPEC`）与边界失败矩阵 | 严禁只抄正常路径断言而删掉负空间安全断言 |
| **Layer 3 · Pixel 9 原生参照实测** | 锁定指纹的 `<ANDROID_REF_DEVICE>`（Pixel 9）+ 纯 Android `HB-12` 探针 | 在参照机实跑探针，记录真实返回值、异常文本、超时行为与系统可观测状态，固化带 5 元键的参考观察基线 | 校验并增补 `contract_assertions[]`（`expected_source: ANDROID_REFERENCE_RAW`），标注厂商行为差异 | 严禁用想象或桥接实现结果反填参照预期 |
| **Layer 4 · OpenHarmony 7.0 底座对账** | 锁定 `OpenHarmony 7.0.0.39` 源码树与 `hidumper` 观测 | 对照每一项需求核查宿主真实能力与门禁行号：区分“不可让渡安全红线”“宿主引擎缺席”“跨子系统已有官方原语”“仅缺门禁开关”；识别是否涉及 GPU/驱动/硬件信任根 | `diff_id`、`oh_anchor`、`hardware_sensitive` 布尔标志、宿主全局安全护栏（如 `SG-1..SG-5`）与 `refusal_kind` 初判 | 严禁将“门禁拦截”误记为“引擎缺失”；严禁把实现方案写进 SRS |
| **Layer 5 · 商业 APK 生态画像与意图切片** | 目标应用集静态 DEX/Manifest 扫描与动态崩溃追踪 | 统计高频核心用户任务与低频高危边缘调用，将混合诉求按意图切片为“合法允许面”与“不可让渡拒收面”，明确界定 `non_goals` | `scenarios[]`、`non_goals[]`、`slice_group`（混合切片成对关联）、`nfr` 预算与 `priority` | 严禁拿 5% 越权需求封死 95% 合法需求，也严禁借 95% 放行 5% 红线 |

---

## 3. SRS 完备性准出检查清单（DoR Gate）

一份子系统 SRS（参考标杆：`examples/wms/WMS-SRS.md`）只有在全部满足以下 6 项条件后，方可准出进入 SDS 设计与 Swarm 原型探索：
1. **纯 WHAT 洁净性**：全文检索零架构模式编号（`P-*`）、零工程惯用法编号（`HB-*`）、零桥接适配层内部源码路径；
2. **三元边界显式化**：完整声明源/宿主精确版本、未验证形态（`non_claims`）及每一项的 `hardware_sensitive` 标记；
3. **正负双面闭合**：每项需求同时写明「允许面需求」与「拒收面/可接受残差」，混合需求已标注成对切片拆分边界；
4. **独立外部判据**：每项需求均绑定宿主系统级可观测判据（窗口树、通知记录、合成像素、`hidumper` 计数），绝不依赖桥接日志；
5. **非功能硬预算**：包含零崩溃/零 ANR、最大回收耗时（如 ≤ 2000ms）、残留资源 = 0 及预注册性能非劣效阈值；
6. **机检通过**：对应的 `REQ-<ID>.yaml` 经 `python3 tools/bridge_lint.py req <file>` 返回 `rc = 0`。
