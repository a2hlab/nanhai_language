# Corpus-69 — BridgeLanguage v5.0.0 脱敏契约基准语料库

69 对（138 份）跨 OS 桥接规格卡（`*.req.yaml`）与证明卡（`*.proof.json`），
覆盖 AOSP 17 → OpenHarmony 7.0.0.39 全量 69 项差异切片。
每份文件均通过 `tools/bridge_lint.py` 逐对验证：**138/138 PASS**。

## 用途

- BridgeLanguage v5.0.0 公开发布的基准语料（benchmark corpus）；
- 桥接模式（`template`/`coords_4d`）、设计模式（`P-*`）与工程习语（`HB-*`）
  的机器可读训练/评估样本；
- 后续 G4A 交叉编译与真机 HIL 验证的合同基准。

## 内容

| 组 | 对数 | 域 |
|---|---|---|
| w1-wms | 16 | WMS（S-03、N-01/05、W3-01..W3-10、W4-01..W4-04） |
| w2-batch | 17 | Shortcut/Share/Media/AVSession/VPN/Storage 等 batch 切片 |
| w4-ams | 10 | AMS A-01..A-10 |
| w4-pms | 12 | PMS-01..PMS-12 |
| w4-hw-net | 14 | HW-Sensitive M-01/02/04/05/06/11/12、N-02/03/04/06/07/08/10 |

每对文件命名：`<stem>.req.yaml` + `<stem>.proof.json`（stem 即切片蓝本名）。

机器索引见 `INDEX.json`：每项含 `diff_id`、`req_id`、`domain`、`wave`、
`coords_4d`（X/Y/Z/T/template）、`template`、`patterns`（P-\* 设计模式）、
`idioms`（HB-\* 工程习语）、`hardware_sensitive`、`req_file`、`proof_file`。

## 公开卫生（Public Hygiene Gate）

- ✅ 0 本机绝对路径（无 `/opt/`、`/Users/`、用户名）
- ✅ 0 设备序列号字面量（无任何真实设备/测试机序列号，公开卫生门 0 命中）
- ✅ 0 IP 地址 / 私钥 / token
- ✅ 完整保留 AOSP 17 与 OpenHarmony 7.0.0.39 的**相对**源码路径、行号与
  `blob_sha256` 锚点（`[hex-redacted]` 形式）
- ✅ 当前 `corpus-69` 实盘共 **11 张** `hardware_sensitive` 卡的证明文件均显式包含逐芯不可继承
  `non_claims`（DAYU600 证明不继承到其他 PMIC/SoC 板，需独立 HIL）。
  早期 `differences-69.json` 的域汇总采用 **10 张**口径；该差异来自后续切片归并与语料演进口径，不得混用为同一计数。当前基准以 `INDEX.json` 的 11 张实盘为准。

## 验证命令

```bash
cd examples/corpus-69
for stem in $(ls *.req.yaml | sed 's/\.req\.yaml//'); do
  python3 ../../tools/bridge_lint.py req "$stem.req.yaml" &&
  python3 ../../tools/bridge_lint.py proof "$stem.proof.json" --req "$stem.req.yaml"
done
# 期望: 69/69 对（138/138 份）全部 PASS
```

## 诚实边界

- 证据等级与 `verification_state` 以每份证明卡自身声明为准。当前实盘为 **59 张 `SPEC_APPROVED` + 10 张 `DESIGN_FALSIFIED`**，均保持 `source_only` / `UNVERIFIED`；
- 主机级 69/69 ASan/UBSan 单测全绿（见 forward 集成回归 26/26）；
  真机 HIL（`V_VERIF`）仍为 UNKNOWN，语料库不对真机行为作任何声明。
