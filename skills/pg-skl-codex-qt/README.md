# Qt Codex

> PANGGOU 体系的 Qt/C++ 编码标准与工具集

## ✨ Features

- **编码规范**：Qt >= 6、C++17、UTF-8 without BOM、snake_case 源文件命名
- **信号与槽**：Qt5 新语法（函数指针）优先，禁止旧语法宏
- **文档规范**：Doxygen 文档字符串
- **质量工具**：clang-format、clang-tidy、qmllint
- **构建系统**：CMake >= 3.16

## 📌 Status

**Stable** – Actively maintained.

## 📦 Quick Start

### 1. CMake 项目配置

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

### 2. clang-format 配置

```yaml
# .clang-format
BasedOnStyle: Google
IndentWidth: 4
ColumnLimit: 120
```

### 3. clang-tidy 配置

```yaml
# .clang-tidy
Checks: '-*,clang-analyzer-*,cppcoreguidelines-*,modernize-*,performance-*,readability-*'
```

## 🛠 Usage

### 代码格式化
```bash
# 格式化单个文件
clang-format -i src/user_manager.cpp

# 格式化所有文件
find src -name "*.cpp" -o -name "*.h" | xargs clang-format -i

# 检查但不修改
clang-format --dry-run --Werror src/**/*.cpp
```

### 静态分析
```bash
# 检查单个文件
clang-tidy src/user_manager.cpp -- -std=c++17 -I./include

# 检查整个项目
run-clang-tidy -p build src/
```

### QML 检查
```bash
# 检查单个 QML 文件
qmllint ui/MainView.qml

# 检查所有 QML 文件
find ui -name "*.qml" | xargs qmllint
```

## 📖 Documentation

- [Full Specification](references/coding-standards.md)
- [Coding Standards Guide](references/coding-standards.md)

## 📄 License

[Apache-2.0 License](../../LICENSE)
