# BridgeLanguage

本词汇表定义 Android 到 OpenHarmony 桥接项目中的接口范围、公开性和宿主关系。统计对象与公开性必须分别记录。

## 核心系统服务

**核心系统服务**：固定 AOSP 版本中纳入统计范围的 `frameworks/base` AIDL 接口集合。它是本项目的范围名称，不表示这些接口全部由 `system_server` 进程承载，也不表示它们全部属于 Public SDK。
_Avoid_: Public SDK、全部 Android 系统服务、system_server 服务总数

## 核心系统服务接口

**核心系统服务接口**：核心系统服务集合中的一个 AIDL 接口 FQN，以及它在固定源码版本中声明的方法和类型关系。
_Avoid_: Binder 注册名、Java SystemService 类、SDK Manager 类

## AIDL 类型与方法

**AIDL 类型**：AIDL 源文件中声明的命名类型。类型种类包括 `interface`、`parcelable`、`enum` 和 `union`。

**AIDL interface 声明**：AIDL 源文件中使用 `interface` 关键字声明的源级接口。AOSP17 的 `1,332` 统计的是去重后的 AIDL interface 声明 FQN，不包含生成的 Java、Kotlin、C++ 或 NDK binding。

**`aidl_interface` 构建模块**：Soong `Android.bp` 中的构建模块。它组织 AIDL 源文件、后端、版本和 API dump，可以包含一个或多个 AIDL 声明。它不是一个 AIDL interface 声明，也不是一个 Binder 服务端点。

**生成语言 interface**：AIDL 编译器根据 AIDL interface 声明生成的语言绑定。例如生成的 Java `IJobScheduler` 接口、`Stub` 和 `Proxy`。它们是实现产物，不增加 AIDL interface 声明数量。

**Binder 实现对象**：继承生成的 `Stub` 或使用其他后端实现 AIDL interface 的对象。它是运行时对象，不增加 AIDL interface 声明数量。

**AIDL 方法**：某个 AIDL `interface` 类型直接声明的方法。参数或返回值引用的接口另行计数，不能把被引用接口的方法并入当前接口。

## 公开核心系统服务接口

**公开核心系统服务接口**：核心系统服务接口具备明确的对外能力或平台合约证据。记录时必须区分 `facade_surface`、`aidl_contract_surface` 和 `runtime_endpoint`。公开的 Java/Kotlin facade 不自动使原始 AIDL 成为公开应用 API。
_Avoid_: 只要能通过 ServiceManager 获取就算公开

## 未公开核心系统服务接口

**未公开核心系统服务接口**：核心系统服务集合中没有公开 facade 或明确平台合约证据的 AIDL 接口。它可以是 Framework 内部协议，也可以是回调、返回对象或其他进程使用的内部契约。未公开不等于不存在或未实现。
_Avoid_: 不存在的接口、未实现接口

## API surface

**API surface**：接口面向调用方的发布层级。facade surface 包括 `public_sdk`、`system_api`、`test_api` 和 `none`。AIDL 合约可见性、Binder 注册和 facade surface 是不同字段。
_Avoid_: 文件路径分类、服务名分类

## 宿主进程

**宿主进程**：实际创建并提供 Binder 对象的进程。`frameworks/base` AIDL 声明位置不能单独证明宿主进程。
_Avoid_: 声明仓库、Java 包名、注册调用位置
