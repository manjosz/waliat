# C++17编码规范约束

## 1.1 文档设计目标

#### 🎯 核心使命

**让大模型学会本规范，从而可生成符合C++17标准的高质量代码。**

本文档是一份**完全符合 Qoder SKILL 生成与审计规范、约束、标准**的工业级工程规范，专为大模型学习与 RAG（检索增强生成）规则引擎场景设计。与传统技术文档不同，本文档的每一个设计决策都围绕"大模型能否准确学习"和"能否输出高质量代码"展开。

#### 📚 大模型学习保证

本文档采用**原子规则结构**，确保大模型能够：

1. **精确理解每条规则的边界**
   - 每条规则都是独立的、完整的、自包含的
   - 无隐含上下文依赖，单独阅读即可理解完整语义
   - 明确的触发条件和适用范围，无模糊词汇

2. **稳定执行规则检查**
   - 规则具有明确的输入条件和输出结果
   - 检查方法可转化为AST规则或正则表达式
   - 避免"推荐"、"建议"、"尽量"等模糊表述

3. **生成一致的审查结果**
   - 相同的代码模式总是触发相同的规则判定
   - 规则优先级明确，冲突消解策略清晰
   - 拒绝理由格式统一，便于大模型学习输出模板

4. **输出高质量代码**
   - 所有规则都配有正确示例和错误示例
   - 示例代码可独立编译，包含必要的头文件和类型定义
   - 规则覆盖内存安全、线程安全、跨平台兼容、性能优化等关键领域

#### 🤖 RAG规则引擎优化

为支持精确检索和自动化检查，本文档确保：

- **规则编号唯一**: 每条规则有唯一的编号（RULE-{模块}-{序号}）
- **结构统一**: 所有规则遵循相同的YAML友好结构
- **可机器解析**: 规则可直接转换为JSON/YAML格式供工具使用
- **完整索引**: 提供规则索引表，支持按模块、优先级、规则级别快速检索

---

## 第一部分：C++17特有规范

### RULE-CPP17-001：必须使用结构化绑定

**规则级别**: MANDATORY
**触发条件**: 解包tuple、pair或聚合类型
**检查方法**: 静态分析检测std::tie或传统解包方式

**正确示例**:

```cpp
#include <tuple>
#include <utility>

std::pair<int, std::string> get_data();

void func() {
    auto [id, name] = get_data();  // ✅ 正确：使用结构化绑定
    // 处理id和name...
}
```

**错误示例**:

```cpp
#include <tuple>
#include <utility>

std::pair<int, std::string> get_data();

void func() {
    std::pair<int, std::string> data = get_data();
    int id = data.first;        // ❌ 错误：未使用结构化绑定
    std::string name = data.second;
    
    // 或者
    int id;
    std::string name;
    std::tie(id, name) = get_data();  // ❌ 错误：使用了std::tie
}
```

**拒绝理由**:

> 违反 RULE-CPP17-001：C++17中应使用结构化绑定而非std::tie或传统解包方式，以提升代码可读性。

***

### RULE-CPP17-002：优先使用if constexpr

**规则级别**: MANDATORY
**触发条件**: 编译期条件判断
**检查方法**: 静态分析检测SFINAE使用

**正确示例**:

```cpp
#include <type_traits>

template<typename T>
void process_value(T value) {
    if constexpr (std::is_integral_v<T>) {
        // 整数类型特殊处理
        process_integral(value);
    } else if constexpr (std::is_floating_point_v<T>) {
        // 浮点类型特殊处理
        process_floating(value);
    } else {
        // 其他类型处理
        process_generic(value);
    }
}
```

**错误示例**:

```cpp
#include <type_traits>

// ❌ 错误：使用SFINAE技术
template<typename T>
std::enable_if_t<std::is_integral_v<T>, void>
process_value(T value) {
    process_integral(value);
}

template<typename T>
std::enable_if_t<std::is_floating_point_v<T>, void>
process_value(T value) {
    process_floating(value);
}
```

**拒绝理由**:

> 违反 RULE-CPP17-002：C++17中应优先使用if constexpr而非SFINAE技术，以简化模板元编程。

***

### RULE-CPP17-003：使用折叠表达式处理参数包

**规则级别**: MANDATORY
**触发条件**: 展开模板参数包
**检查方法**: 静态分析检测传统递归展开方式

**正确示例**:

```cpp
#include <iostream>

template<typename... Args>
void print_all(Args&&... args) {
    ((std::cout << args << " "), ...);  // ✅ 正确：使用折叠表达式
    std::cout << std::endl;
}

// 二元折叠示例
template<typename... Args>
auto sum_all(Args... args) {
    return (args + ... + 0);  // ✅ 正确：使用折叠表达式求和
}
```

**错误示例**:

```cpp
#include <iostream>

// ❌ 错误：使用传统递归展开
template<typename T>
void print_all_impl(T&& arg) {
    std::cout << arg << " ";
}

template<typename T, typename... Args>
void print_all_impl(T&& arg, Args&&... args) {
    std::cout << arg << " ";
    print_all_impl(args...);
}

template<typename... Args>
void print_all(Args&&... args) {
    print_all_impl(args...);
}
```

**拒绝理由**:

> 违反 RULE-CPP17-003：C++17中应使用折叠表达式处理参数包，避免复杂的递归模板。

***

## 第二部分：与通用规范的集成

以下规范已在《C++通用编程规范》中定义，C++17代码应遵循这些通用规范：

- 命名规范（参见通用规范第1部分）
- 代码布局规范（参见通用规范第2部分）
- RAII与资源管理规范（参见通用规范第3部分）
- SOLID原则规范（参见通用规范第4部分）
- 错误处理规范（参见通用规范第5部分）

本规范专注于C++17特有的语言特性和最佳实践，通用编程规范的要求同样适用于C++17代码。