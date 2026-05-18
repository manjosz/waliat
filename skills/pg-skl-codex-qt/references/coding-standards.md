# Qt/C++ 编码规范

> 本规范源自 PANGGOU 体系，定义 Qt/C++ 代码的编写标准。

## 1. 版本和编码要求

### 1.1 版本要求
**强制**：Qt >= 6、C++17

| 要求 | 标准 |
| :--- | :--- |
| **框架** | Qt >= 6 |
| **语言标准** | C++17 及以上 |
| **构建系统** | CMake >= 3.16 |
| **格式** | `.cpp`、`.h`、`.hpp`、`.qml`、`.ui` |

### 1.2 文件编码（强制）
**必须使用 UTF-8 without BOM 编码**

| 编码类型 | 状态 | 说明 |
|---------|------|------|
| **UTF-8 without BOM** | ✅ 正确 | PANGGOU 强制要求 |
| UTF-8 with BOM | ❌ 禁止 | Windows 某些工具会产生 BOM |
| GBK | ❌ 禁止 | 中文 Windows 默认编码 |
| 其他编码 | ❌ 禁止 | 必须使用 UTF-8 |

## 2. 文件命名规范（强制）

**Qt/C++ 源文件必须使用 snake_case 命名**

| 命名类型 | 正确示例 | 错误示例 |
|---------|---------|---------|
| **源文件** | `user_manager.cpp` | `UserManager.cpp` / `userManager.cpp` |
| **头文件** | `user_manager.h` | `UserManager.h` / `userManager.h` |
| **QML 文件** | `UserManager.qml`（PascalCase） | `user_manager.qml` |
| 类名 | `UserManager` | `userManager` / `user_manager` |
| 方法名 | `getUserById()` | `GetUserById()` / `get_user_by_id()` |
| 变量名 | `userName` | `user_name` / `UserName` |
| 常量名 | `MAX_RETRIES` | `maxRetries` / `max_retries` |

**snake_case 规则（源文件）**：
- 所有单词小写
- 单词之间用下划线 `_` 分隔
- 示例：`user_manager.cpp`、`data_processor.h`

**PascalCase 规则（QML 文件）**：
- 首字母大写
- 每个单词首字母大写
- 示例：`UserManager.qml`、`MainView.qml`

**禁止**：
- ❌ PascalCase 源文件（如 `UserManager.cpp`）
- ❌ camelCase 源文件（如 `userManager.cpp`）
- ❌ kebab-case 源文件（如 `user-manager.cpp`）

## 3. 命名规则

| 类型 | 命名风格 | 示例 |
| :--- | :--- | :--- |
| 类名 | **PascalCase** | **`UserManager`** |
| 接口名 | **I + PascalCase** | **`IDataProvider`** |
| 方法名 | camelCase | `getUserById()` |
| 变量名 | camelCase | `userName` |
| 成员变量 | m_ + camelCase | `m_userName` |
| 常量名 | UPPER_SNAKE_CASE | `MAX_RETRIES` |
| 信号名 | camelCase | `userChanged()` |
| 槽函数名 | camelCase | `onUserChanged()` |
| 枚举值 | PascalCase | `Status::Active` |

### 3.1 Qt 类声明结构

```cpp
#ifndef USER_MANAGER_H
#define USER_MANAGER_H

#include <QObject>
#include <QString>

class UserManager : public QObject
{
    Q_OBJECT

public:
    explicit UserManager(QObject *parent = nullptr);
    ~UserManager() override;

    QString getUserById(int userId) const;

signals:
    void userChanged(const QString &userName);
    void errorOccurred(const QString &error);

public slots:
    void refreshUsers();

private slots:
    void onDataLoaded();

private:
    class Impl;
    std::unique_ptr<Impl> m_impl;
};

#endif // USER_MANAGER_H
```

## 4. Qt 特性规范

### 4.1 信号与槽

**强制**：使用 Qt5 新语法（函数指针），禁止使用旧语法（SIGNAL/SLOT 宏）。

```cpp
// ✅ 正确 - Qt5 新语法（编译期检查）
connect(button, &QPushButton::clicked, this, &MainWindow::onButtonClicked);

// ❌ 禁止 - Qt4 旧语法（运行时检查，容易出错）
connect(button, SIGNAL(clicked()), this, SLOT(onButtonClicked()));

// ✅ 正确 - Lambda 连接
connect(button, &QPushButton::clicked, this, [this]() {
    qDebug() << "Button clicked";
});
```

### 4.2 属性系统

```cpp
class UserManager : public QObject
{
    Q_OBJECT
    Q_PROPERTY(QString userName READ userName WRITE setUserName NOTIFY userNameChanged)

public:
    QString userName() const { return m_userName; }
    void setUserName(const QString &name);

signals:
    void userNameChanged(const QString &name);

private:
    QString m_userName;
};
```

### 4.3 内存管理

```cpp
// ✅ 正确 - 使用 Qt 父子关系管理内存
auto *button = new QPushButton("Click", this);

// ✅ 正确 - 使用智能指针管理非 Qt 对象
auto data = std::make_unique<DataProcessor>();

// ❌ 禁止 - 手动 delete Qt 对象（应由父对象管理）
delete button;  // 如果有父对象，不要手动删除

// ✅ 正确 - 使用 deleteLater() 延迟删除
button->deleteLater();
```

### 4.4 QML 命名规范

```qml
// ✅ 正确
import QtQuick

Rectangle {
    id: root
    width: 400
    height: 300

    property string userName: ""
    signal userClicked(string name)

    function updateDisplay() {
        // ...
    }

    Text {
        id: nameLabel
        text: root.userName
        anchors.centerIn: parent
    }
}
```

## 5. Doxygen 文档

### 5.1 类文档
```cpp
/**
 * @brief 用户管理器类。
 *
 * 负责用户的创建、查询、更新和删除操作。
 *
 * @code
 * auto manager = new UserManager(this);
 * connect(manager, &UserManager::userChanged, this, &App::onUserChanged);
 * manager->getUserById(123);
 * @endcode
 *
 * @since 1.0.0
 */
class UserManager : public QObject
{
    // ...
};
```

### 5.2 方法文档
```cpp
/**
 * @brief 根据用户ID获取用户信息。
 *
 * @param userId 用户ID，必须为正整数
 * @return 用户名，如果用户不存在返回空字符串
 *
 * @throws std::invalid_argument 当 userId <= 0 时抛出
 *
 * @since 1.0.0
 */
QString getUserById(int userId) const;
```

## 6. CMake 规范

### 6.1 基本项目结构
```cmake
cmake_minimum_required(VERSION 3.16)
project(MyQtApp VERSION 1.0.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)
set(CMAKE_AUTORCC ON)
set(CMAKE_AUTOUIC ON)

find_package(Qt6 REQUIRED COMPONENTS Core Quick)

qt_add_executable(${PROJECT_NAME}
    src/main.cpp
    src/user_manager.cpp
)

target_link_libraries(${PROJECT_NAME} PRIVATE
    Qt6::Core
    Qt6::Quick
)
```

### 6.2 模块化 CMake
```cmake
# src/core/CMakeLists.txt
add_library(core_lib
    user_manager.cpp
    data_provider.cpp
)

target_include_directories(core_lib PUBLIC
    ${CMAKE_CURRENT_SOURCE_DIR}/include
)

target_link_libraries(core_lib PUBLIC
    Qt6::Core
)
```

## 7. 代码质量工具

### 7.1 clang-format
**触发条件**：文件保存时、编码后、提交前、CI/CD 流水线

```yaml
# .clang-format
BasedOnStyle: Google
IndentWidth: 4
ColumnLimit: 120
AllowShortFunctionsOnASingleLine: Inline
BreakBeforeBraces: Attach
PointerAlignment: Left
```

**常用命令**：
```bash
# 格式化单个文件
clang-format -i src/user_manager.cpp

# 格式化所有文件
find src -name "*.cpp" -o -name "*.h" | xargs clang-format -i

# 检查但不修改
clang-format --dry-run --Werror src/**/*.cpp
```

### 7.2 clang-tidy
**触发条件**：编码后、提交前、CI/CD 流水线、代码审查时

```yaml
# .clang-tidy
Checks: >
  -*,
  clang-analyzer-*,
  cppcoreguidelines-*,
  modernize-*,
  performance-*,
  readability-*,
  -modernize-use-trailing-return-type
```

**常用命令**：
```bash
# 检查单个文件
clang-tidy src/user_manager.cpp -- -std=c++17 -I./include

# 检查整个项目
run-clang-tidy -p build src/
```

### 7.3 qmllint
**触发条件**：QML 文件保存时、编码后、提交前、CI/CD 流水线

```bash
# 检查单个 QML 文件
qmllint ui/MainView.qml

# 检查所有 QML 文件
find ui -name "*.qml" | xargs qmllint
```

## Verification

### 必须通过的检查
- [ ] **Qt 版本 >= 6**
- [ ] **C++ 标准 >= 17**
- [ ] **文件编码为 UTF-8 without BOM**
- [ ] **源文件命名符合 snake_case**（如 `user_manager.cpp`）
- [ ] **QML 文件命名符合 PascalCase**（如 `MainView.qml`）
- [ ] **类名符合 PascalCase**
- [ ] **信号使用 Qt5 新语法**
- [ ] **clang-format 检查通过**
- [ ] **clang-tidy 检查通过**
- [ ] **qmllint 检查通过**
- [ ] **CMake 构建成功**
- [ ] **无敏感信息硬编码**

### 验证命令
```bash
# 格式化检查
clang-format --dry-run --Werror src/**/*.cpp src/**/*.h

# 静态分析
clang-tidy src/**/*.cpp -- -std=c++17 -I./include

# QML 检查
qmllint ui/**/*.qml

# CMake 构建检查
cmake -B build -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
cmake --build build

# 完整检查脚本
python scripts/full_check.py
```
