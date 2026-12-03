# NanHai BridgeLanguage (`nanhai_language`)

> **版本**：`2.1.0` ｜ **定位**：跨操作系统兼容桥接（Android AOSP 17 → OpenHarmony 7.0）的工程教材、形式语言规范与机器校验工具集

**一句话看懂核心原则**：不伪造能力、不越权、不伤害宿主原生行为、只宣称真正测过的范围。

---

## 1. 五分钟跑通一个完整案例：微信复制纯文本 → 备忘录粘贴

不需要先背任何编号。拿到一个跨操作系统 API，只需按以下**五个直觉积木**走完闭环：

> **先立合同 → 再找差异 → 选条接法 → 装好护栏 → 最后拿证据。**

```text
用户动作：在 Android 微信复制 "Meeting at 15:00" ──► 切到 OpenHarmony 备忘录粘贴

[1. 合同]   正常：跨进程读到同一 UTF-8 文本；失败：返回标准错误不假成功；不做：跨设备同步、PC 拖拽
[2. 差异]   进程内空壳无法跨进程共享；宿主无 Android 同名 IClipboard，但已有官方 OH Pasteboard
[3. 接法]   不自建全局服务，直接经官方 Pasteboard 委派（主模式 P-11 + 弱耦合 dlopen HB-06）
[4. 护栏]   后台读权限完全交宿主 AccessToken 裁决；不打印剪贴板明文；订阅进程死亡同步注销（HB-04）
[5. 证据]   同一纯 Android 探针 APK 在锁定 Pixel 9 与 OH 目标机双跑；仅声明测过的 PHONE/arm64 范围
```

### 最小实现骨架（教学伪代码，真实接口按锁定源码锚点替换）

```java
// 1. 写入与读取：直接委托宿主官方 Pasteboard，绝不在桥内私建全局剪贴板权威
void setPrimaryClip(CallerIdentity caller, ClipData clip) {
    if (!policyAllowsWrite(caller, clip)) throw new SecurityException("denied by host policy");
    int rc = OhPasteboardBridge.setPlainText(clip.getPlainText());
    if (rc != OH_OK) throw ErrorMapper.toAospException(rc); // 显式映射错误，禁止静默假成功
}

// 2. 异步监听：必须绑定死亡清理，防止进程崩溃留下僵尸订阅
void addPrimaryClipChangedListener(IBinder callerToken, IOnPrimaryClipChangedListener cb) {
    long subHandle = OhPasteboardBridge.subscribe(cb);
    try {
        callerToken.linkToDeath(() -> {
            OhPasteboardBridge.unsubscribe(subHandle); // 先释放宿主订阅
            localRegistry.remove(callerToken);         // 再清理桥内记录
        }, 0);
    } catch (RemoteException alreadyDead) {
        OhPasteboardBridge.unsubscribe(subHandle);     // 对端已死必须立即回收
    }
}
```

### 立即运行离线校验器（零第三方依赖，纯 Python 3.9+）

```bash
# 1. 校验 S-03 剪贴板需求合同（严格 YAML 1.2 子集 + Draft 2020-12 Schema + 跨引用）
python3 tools/bridge_lint.py req examples/s03-clipboard.req.yaml

# 2. 联合校验 S-03 证明卡与需求合同（核对规范摘要、门禁单调性、4D 约束与 G7 用例）
python3 tools/bridge_lint.py proof examples/s03-clipboard.proof.json --req examples/s03-clipboard.req.yaml

# 3. 运行内置全量自测（覆盖正例、红队防伪拦截、WMS-15 15/15 复检与 Rule 5 越权鉴权强检）
python3 tools/bridge_lint.py --selftest

# 4. 校验归档完整性清单
shasum -a 256 -c MANIFEST.sha256
```

---

## 2. 只需记住五个积木（三层阅读分工）

本体系将全部信息严格分为三层，避免读者在入门阶段背诵工具内部编码：

| 层次 | 读者需要做的事 | 包含内容 |
|---|---|---|
| **必须记住（5 个积木）** | 每次设计评审都口头自问这五个问题 | **1. 合同**（承诺与不做） · **2. 差异**（失配与残差） · **3. 接法**（路线与责任） · **4. 护栏**（安全/清理/非干扰） · **5. 证据**（版本/设备/独立判据） |
| **需要时查表** | 遇到具体跨边界难题时按决策树检索 | `spec/03-DESIGN-PATTERNS.md` 中的 5 步选型决策树、13 项架构模式（`P-01..P-13`）、工程 Cookbook（`HB-01..HB-11`）与独立探针测试床（`HB-12`） |
| **交由工具校验** | 写入卡片后由 `bridge_lint.py` 自动强检 | 四轴实现剖面 `(X, Y, Z, T)`、模板预设 `A–G`、证据五阶 `E0..E5`、7 道顶层门 / 8 个检查点与统一退出码 `0..127` |

---

## 3. 三元边界公设（我们承诺什么，不承诺什么）

为了防止“纸面通用”与“结论外推”，本规范在 `spec/01-SCOPE-AND-BOUNDARIES.md` 明确限定三条边界：

1. **精确版本边界**：一切源码锚点与验证结论严格锁定于 **`AOSP 17.0.0_r1` ↔ `OpenHarmony 7.0.0.39`**；任一平台升级触发自动失效评估；
2. **契约泛化与有限探针边界**：以 AOSP 接口契约指导设计泛化，以纯 Android 独立探针（`HB-12`）与代表性商业 APK 抽样实证；未测场景与未测形态必须写入 `non_claims`；
3. **条件硬件可移植边界**：`system_server` 逻辑语义层（如剪贴板、闹钟、通知、包可见性）满足条件硬件无关；极少数强依赖 GPU/合成器/驱动/硬件信任根的切片必须显式标记 `hardware_sensitive: true`，按机型分别构建与认证，严禁跨芯片栈继承证据。

---

## 4. 仓库导航与阅读路线

打开单文件离线交互教科书 **[`docs/index.html`](docs/index.html)** 可直接体验 5 个图形动画舞台（1D→4D 双子塔连廊模拟器、5 积木单案例演练、交互式 5 步选型决策树、WMS 15 + AMS 10 + PMS 12 + 全量 69 项动画剧场、Batch Train 自动二分流水线与 7-Gate 计算器）。

```text
nanhai_language/
├── README.md                              # [你在这里] 10 分钟入门导读与 5 积木实操
├── VERSION / CHANGELOG.md / MANIFEST.sha256
├── spec/
│   ├── 01-SCOPE-AND-BOUNDARIES.md         # 卷 1：三元边界公设、69/15 集合关系与唯一命名空间
│   ├── 02-BRIDGE-LANGUAGE.md              # 卷 2：从合约到派生 4D 剖面的单向主干推导链（唯一规范源）
│   ├── 03-DESIGN-PATTERNS.md              # 卷 3：5 步选型决策树、13 架构模式、HB Cookbook 与部署视图
│   ├── 04-FORMAL-FOUNDATIONS.md           # 卷 4：形式化附录（LTS、4 公理、合约组合、7 门/8 检查点、EBNF）
│   └── frozen/                            # 只读冻结原件（GLOSSARY / THREE_ASPECTS / NINE_OPERATIONS / VOCABULARY）
├── process/
│   ├── 01-SRS-EXTRACTION-METHOD.md        # 5 层一手真源 SRS 反向抽取流水线
│   └── 02-FORWARD-DEV-PIPELINE.md         # Phase 0–7 双轨开发、Batch Train、Auto-Bisect 与防漂移协议
├── schemas/
│   ├── req-card.schema.json               # REQ-<ID>.yaml 严格 Draft 2020-12 Schema（v2.1）
│   └── proof-card.schema.json             # bridge-proof-card/v2.1 严格 Schema
├── tools/
│   └── bridge_lint.py                     # 纯 Python 3 标准库静态校验器与自测套件
├── examples/
│   ├── differences-69.json                # 69 项跨系统差异机读清单（明确 W15 ⊂ D69）
│   ├── s03-clipboard.req.yaml             # S-03 剪贴板需求合同示范
│   ├── s03-clipboard.proof.json           # S-03 剪贴板证明卡示范
│   └── wms/                               # WMS 15 项双文档标杆（WMS-SRS.md + WMS-SDS.md，v2.1 15/15 FULL_FIT）
└── docs/
    ├── index.html                         # 单文件离线全图形动画交互教科书（GitHub Pages 入口）
    └── REBUTTAL_R1.md                     # Round 1 评审意见逐条修改闭环追踪表
```
