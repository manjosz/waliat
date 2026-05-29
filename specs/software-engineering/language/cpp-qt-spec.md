# 通用 Qt 编程规范指南

## 1. 通用性与跨平台开发规范

### 1.0 通用性原则

本规范兼容 C++11 及以上所有版本（C++11 为最低支持版本），Qt 功能限定于 **QCore** 和 **QWidget** 模块。所有功能类（字符串、容器、文件 I/O、智能指针、线程同步等）优先使用 Qt 自身提供的类型，仅当 Qt 不提供对应功能或不满足场景时使用 C++ 标准库。固定宽度类型使用标准库 `intN_t`/`uintN_t`。

### 1.1 固定宽度类型

使用标准库 `intN_t`/`uintN_t`，与通用 C++ 规范一致。

```cpp
int32_t  session_id = 0;           // ✅ 标准固定 32 位
uint64_t timestamp = 0;            // ✅ 标准固定 64 位
double   ratio     = 1.0;          // ✅ 标准浮点
// long  fsize;                    // ❌ 跨平台宽度不确定
```

### 1.2 Qt 类型优先

在 QCore 和 QWidget 模块范围内，功能类优先使用 Qt 提供的类型。仅当 Qt 不提供对应功能时使用 C++ 标准库。

```cpp
// ✅ Qt Core: 字符串
QString name = "test";

// ✅ Qt Core: 容器
QList<int> ids;
QMap<QString, int> config;

// ✅ Qt Core: 文件 I/O
QFile file("data.bin");
file.open(QIODevice::ReadOnly);
QByteArray data = file.readAll();

// ✅ Qt Core: 线程同步
QMutex mutex;
QMutexLocker locker(&mutex);

// ✅ Qt Core: JSON 处理
QJsonDocument doc = QJsonDocument::fromJson(jsonData);

// ✅ Qt Core: 智能指针
QScopedPointer<int> ptr(new int(42));
QSharedPointer<QTimer> timer(new QTimer());

// ✅ Qt Core + Widgets: 对象树 + 界面
auto* timer = new QTimer(this);
connect(timer, &QTimer::timeout, this, &MyClass::onTimeout);
auto* layout = new QVBoxLayout(this);
layout->addWidget(new QPushButton("OK", this));

// ❌ 超出 QCore/QWidget 模块范围
// QTcpSocket socket;       // Qt Network
// QSqlDatabase db;         // Qt Sql
```

### 1.3 字符串处理

优先使用 `QString`（UTF-16），与 Qt API 自然对接。与外部标准库接口交界时做显式转换。

```cpp
// ✅ 默认使用 QString
QString name = "你好世界";
QString greeting = QStringLiteral("欢迎");

// ✅ 与 std 接口交界时过渡
std::string stdStr = name.toStdString();
QString back = QString::fromStdString(stdStr);

// ❌ 内部逻辑混用 std::string 增加转换开销
// std::string temp = "hello";
// ui->label->setText(QString::fromStdString(temp));
```

### 1.4 字节序处理

Qt Core 提供 `qToBigEndian`/`qFromBigEndian`（QCore 范围内），也可用标准库位运算。

```cpp
// ✅ Qt Core 字节序函数
uint32_t n_val = qToBigEndian(static_cast<uint32_t>(value));
uint32_t h_val = qFromBigEndian(n_val);

// ✅ 纯 C++ 实现（等价）
uint32_t to_be32(uint32_t v) {
    return (v >> 24) | ((v >> 8) & 0xFF00) | ((v << 8) & 0xFF0000) | (v << 24);
}

// ❌ 直接 memcpy 结构体进行 I/O
// memcpy(buf, &value, sizeof(value));
```

## 2. 命名规范

Qt 类与方法遵循 Qt 命名风格（PascalCase 类 / camelCase 方法）；成员变量命名与通用 C++ 规范一致。

### 2.1 命名速查表

| 类别 | 元素 | 命名规则 | 示例 |
|------|------|---------|------|
| 文件 | 源文件/头文件 | `PascalCase` | `SessionManager.h` |
| 命名空间 | 命名空间 | 全小写 | `network` |
| 类型 | 类/结构体 | `PascalCase` | `SessionManager` |
| 类型 | 枚举类/成员 | `PascalCase` / `PascalCase` | `State::Active` |
| 函数 | 方法 | `camelCase` | `openSession()` |
| 函数 | 信号/槽 | `camelCase` | `sessionOpened()` |
| 变量 | 局部变量 | `camelCase` | `sessionId` |
| 变量 | `private` 成员 | `_` 前缀 + `snake_case` | `_session_id` |
| 变量 | `protected` 成员 | `__` 前缀 + `snake_case` | `__session_id` |
| 变量 | `public` 成员 | `snake_case` | `host` |
| 常量 | 枚举值/常量 | `PascalCase` | `AlignLeft` |
| 宏 | 预处理器宏 | `SCREAMING_CASE` | `MY_LIB_EXPORT` |

### 2.2 补充示例

```cpp
// QObject 派生类：PascalCase 类名 + camelCase 方法 + snake_case 成员
class SessionManager : public QObject {
    Q_OBJECT
public:
    explicit SessionManager(QObject* parent = nullptr);

    // Qt 风格 getter/setter
    QString sessionId() const;
    void setSessionId(const QString& id);

    bool isOpen() const;
    void open();
    void close();

signals:
    void sessionOpened(const QString& id);
    void sessionClosed();

private:
    QString _session_id;       // private → _ 前缀 + snake_case
    int _timeout_ms;
    bool _is_open = false;
};

// 结构体：public 成员无前缀
struct Config {
    QString host;
    int port = 8080;
    int timeout_ms = 5000;
};
```

## 3. 资源管理与对象生命周期

### 3.1 QObject 父子体系

QObject 设置 parent 后由 parent 负责析构，是 Qt 最核心的资源管理机制（QCore 范围）。

```cpp
// ✅ 父子树自动管理
auto* timer = new QTimer(this);       // this 析构时自动 delete timer
auto* label = new QLabel("Text", this);

// ✅ 布局接管子控件所有权
auto* layout = new QVBoxLayout(this);
layout->addWidget(new QPushButton("OK", this));

// ❌ 无 parent 的 QObject 必须手动管理
// auto* timer = new QTimer();        // 泄漏
```

### 3.2 资源所有权

非 QObject 资源使用 Qt 智能指针（`QScopedPointer` / `QSharedPointer`）；QObject 特有的非拥有观察者可用 `QPointer`（QCore 范围）。

```cpp
// ✅ 作用域独占所有权（QScopedPointer，不可复制/移动）
QScopedPointer<Session> session(new Session());

// ✅ 共享所有权
QSharedPointer<Task> task(new Task());

// ✅ QPointer：QObject 专有观察者，对象析构后自动置 nullptr（QCore 范围）
QPointer<QLabel> label = ui->label;
if (label) label->setText("Updated");

// ❌ 裸指针 + delete
// Session* s = new Session();
// delete s;

// ✅ 工厂返回独占对象时可用标准库 unique_ptr（QScopedPointer 不可移动）
std::unique_ptr<Config> loadConfig(const QString& path);
```

### 3.3 Const 正确性

与通用 C++ 规范一致。

```cpp
// ✅ 入参 const 保护
void printMsg(const QString& msg) { /* 不修改 msg */ }

// ✅ const 成员函数
QString name() const { return _name; }

// ✅ 返回值保护内部状态
const QString& path() const { return _path; }

// ❌ 非 const 引用传参意图不明
// void parse(std::string& out);
// ✅ 改为指针明确语义
// void parse(std::string* out);
```

### 3.4 枚举规范

默认优先使用 `enum class`（强类型、作用域限定）。Qt 历史代码大量使用传统 `enum` 搭配 `Q_DECLARE_FLAGS`，新代码应优先使用 `enum class`，仅在以下场景使用传统 `enum`。

| 场景 | 推荐类型 | 原因 |
|------|---------|------|
| 类型安全的状态码、选项集 | `enum class` | 强类型，作用域限定，无隐式转换 |
| 位掩码（需配合 QFlags） | `enum class` + `Q_DECLARE_FLAGS` | Qt 6 支持 `enum class` 作为 QFlags 类型参数 |
| 兼容 Qt 历史 API | 传统 `enum` | 部分 Qt API 要求传统 enum 类型 |
| 需要隐式 int 转换 | 传统 `enum` | 隐式转换到 int |

```cpp
// ✅ enum class：类型安全，作用域限定
enum class EState { Idle, Active, Error };
EState state = EState::Active;
// int v = state;               // ❌ 编译错误，无隐式转换

// ✅ enum class + 指定底层类型
enum class EFlag : uint8_t { Read = 1, Write = 2 };

// ✅ enum class + Q_DECLARE_FLAGS（Qt 5+/6 均支持）
enum class EAccess { Read, Write, Exec };
Q_DECLARE_FLAGS(AccessFlags, EAccess)
Q_DECLARE_OPERATORS_FOR_FLAGS(AccessFlags)

// ✅ 传统 enum：兼容 Qt 历史 API / C 接口
enum EReturn { RET_OK, RET_FAIL };
int check = RET_OK;

// ❌ 新代码中使用裸传统 enum 但无 Qt 兼容需求
// enum Color { Red, Green };   // 命名污染
```


## 4. 异常处理与错误恢复

### 4.1 Qt 错误处理策略

Qt API 不抛出异常（QBadAlloc 除外），错误通过返回值 + errorString() 处理。非 Qt 部分使用 C++ 异常或错误码。

```cpp
// ✅ Qt 返回值风格
QFile file("data.bin");
if (!file.open(QIODevice::ReadOnly)) {
    qWarning() << "文件打开失败:" << file.errorString();
    return;
}

// ✅ Qt JSON 解析（QCore 范围）
QJsonParseError err;
auto doc = QJsonDocument::fromJson(jsonData, &err);
if (err.error != QJsonParseError::NoError) {
    qWarning() << "JSON 解析失败:" << err.errorString();
    return;
}

// ❌ 依赖异常处理 Qt 错误
// try { file.open(...); } catch (...) { }
```

## 5. 代码审查清单 (Code Review Checklist)

### 5.1 通用审查项
- [ ] 是否使用了标准固定宽度类型（int32_t/uint64_t 等）？
- [ ] Qt 模块是否仅使用了 QCore 和 QWidget，未引入 Qt Network/Qt Sql 等？
- [ ] 功能类（字符串、容器、I/O）是否优先使用了 Qt 自身提供的类型？
- [ ] 命名是否遵循了命名规范速查表？

### 5.2 安全性审查
- [ ] QObject 子类是否正确设置了 parent 所有权？
- [ ] 非 QObject 资源是否使用了 Qt 智能指针（QScopedPointer/QSharedPointer）？
- [ ] 信号/槽连接是否考虑了线程安全性（Qt::QueuedConnection）？
- [ ] 输入参数是否进行了有效性检查？

### 5.3 通用性与兼容性审查
- [ ] 代码是否仅使用了最低支持版本及之前已引入的语言/库特性，未使用更高版本的独有特性？
- [ ] 代码是否与具体 C++ / Qt 版本无关，通用于最低兼容版本及以上所有版本？
- [ ] 编码转换是否显式处理（QString ↔ std::string 交界处）？
