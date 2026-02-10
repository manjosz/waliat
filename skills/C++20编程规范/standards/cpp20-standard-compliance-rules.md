# C++20 标准兼容性规则

## 1.1 文档设计目标

#### 🎯 核心使命

**让大模型学会本规范，从而可生成符合标准得高质量代码。**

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

## 1. 核心原则 (Core Principles)

- **C++20 严格兼容**：所有代码必须符合 ISO/IEC 14882:2020 标准，不得使用 C++23/26 早产特性
- **标准库替代策略**：对于 C++23/26 中的新特性，必须使用成熟的第三方库作为替代
- **编译器兼容性**：确保代码能在 MSVC 19.30+、GCC 11+、Clang 13+ 等主流编译器上编译通过

## 2. 禁止的 C++23/26 特性 (Prohibited C++23/26 Features)

| 特性类别 | 禁止内容 | 推荐替代方案 | 说明 |
| :--- | :--- | :--- | :--- |
| **格式化输出** | `std::print`, `std::println` | `fmt::print`, `fmt::println` | 使用 {fmt} 库实现高性能格式化输出 |
| **错误处理** | `std::expected<T, E>` | `boost::outcome::result<T, E>` | 使用 Boost.Outcome 实现类似功能 |
| **协程** | `std::generator<T>` | `boost::coroutines2::generator<T>` | 使用 Boost.Coroutine2 实现协程生成器 |
| **反射** | `std::reflect` (C++26) | 无 | C++26 反射特性尚未稳定 |
| **数学常量** | `std::numbers` 中的新增常量 | 现有 `std::numbers` 常量 | 仅限 C++20 已定义的常量 |
| **文件系统** | C++23 文件系统扩展 | `std::filesystem` (C++17) | 使用 C++17 文件系统库 |

## 3. 推荐的第三方库替代方案 (Recommended Third-Party Alternatives)

### 3.1 格式化库 ({fmt})
```cpp
// Positive Example (Correct) - 使用 {fmt} 库
#include <fmt/format.h>
#include <fmt/printf.h>

void format_examples() {
    // ✅ 使用 fmt::format 替代 std::format
    auto result = fmt::format("Hello {}!", "World");
    
    // ✅ 使用 fmt::print 替代 C++23 std::print
    fmt::print("Value: {}\n", 42);
    
    // ✅ 使用 fmt::sprintf 替代传统 sprintf
    auto formatted = fmt::sprintf("Number: %d", 123);
}
```

### 3.2 错误处理库 (Boost.Outcome)
```cpp
// Positive Example (Correct) - 使用 Boost.Outcome
#include <boost/outcome/result.hpp>
#include <boost/outcome/try.hpp>

namespace outcome = boost::outcome_v2;

outcome::result<int> divide(int a, int b) {
    if (b == 0) {
        return outcome::failure(std::domain_error("Division by zero"));
    }
    return a / b;
}

void use_result() {
    auto result = divide(10, 2);
    if (result.has_value()) {
        fmt::print("Result: {}\n", result.value());
    } else {
        fmt::print("Error: {}\n", result.error().what());
    }
}
```

### 3.3 协程库 (Boost.Coroutine2)
```cpp
// Positive Example (Correct) - 使用 Boost.Coroutine2
#include <boost/coroutine2/coroutine.hpp>
#include <boost/range/adaptors.hpp>

// 使用 Boost 协程替代 C++23 generator
boost::coroutines2::coroutine<int>::pull_type 
create_sequence(boost::coroutines2::coroutine<int>::push_type& sink) {
    for (int i = 0; i < 10; ++i) {
        sink(i * i);  // 生成平方数
    }
}
```

## 4. 代码示例 (Code Examples)

### 4.1 正确示例 (Positive Examples)
```cpp
// Positive Example (Correct) - 完全符合 C++20 标准
#include <walicpp/memory.h>
#include <fmt/format.h>
#include <boost/outcome/result.hpp>

namespace outcome = boost::outcome_v2;

class Cpp20CompliantClass {
public:
    outcome::result<ns_walicpp::memory::vector<int>> processData(int value) {
        try {
            // ✅ 使用 libwalicpp 内存池
            auto result = ns_walicpp::memory::new_object<ns_walicpp::memory::vector<int>>();
            
            // ✅ 使用 {fmt} 库格式化输出
            fmt::print("Processing value: {}\n", value);
            
            // ✅ 使用 Boost.Outcome 处理错误
            if (value < 0) {
                return outcome::failure(std::invalid_argument("Negative value not allowed"));
            }
            
            // ✅ 使用 C++20 特性
            result->push_back(value);
            return std::move(*result);
        } catch (const std::exception& e) {
            return outcome::failure(e);
        }
    }
};
```

### 4.2 错误示例 (Negative Examples)
```cpp
// Negative Example (Incorrect) - 包含 C++23 特性
#include <print>          // ❌ C++23 特性
#include <expected>       // ❌ C++23 特性
#include <generator>      // ❌ C++23 特性
#include <ranges>         // 部分 C++23 功能

// ❌ 使用 C++23 std::print
void bad_print_usage() {
    std::print("Hello World\n");  // ERROR: C++23 feature
}

// ❌ 使用 C++23 std::expected
std::expected<int, std::string> bad_error_handling() {  // ERROR: C++23 feature
    return 42;
}

// ❌ 使用原生 new/delete (违反内存池规则)
class BadClass {
public:
    int* data = new int[100];  // ERROR: Violates memory pool rule
    
    ~BadClass() {
        delete[] data;  // ERROR: Should use asd_memory_s_free
    }
};
```

## 5. 审计检查项 (Audit Checklist)
- [ ] 是否使用了 C++23/26 特性（如 `std::print`, `std::expected`, `std::generator`）？
- [ ] 是否使用了推荐的替代方案（如 `fmt::print`, `boost::outcome::result`）？
- [ ] 是否使用了 libwalicpp 内存池接口？
- [ ] 所有第三方库是否版本兼容且稳定？
- [ ] 代码是否能在所有支持的编译器上编译通过？

## 6. 违规处理 (Violation Handling)
如果发现代码违反 C++20 标准兼容性规则：
1. **定位问题**：明确指出违规的代码行和违反的规则
2. **提供替代**：给出符合 C++20 标准的替代方案
3. **验证修复**：确保修复后的代码符合所有规则
4. **记录原因**：记录违规原因和修复方法，防止再次发生