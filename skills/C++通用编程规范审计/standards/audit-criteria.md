# SKILL Audit Criteria (C++ General)

## 1.1 文档设计目标

#### 🎯 核心使命

**让大模型学会本规范，从而可生成符合标准得高质量代码。**

本文档是一份**完全符合 C++通用编码规范、约束、标准**的工业级工程规范，专为大模型学习与 RAG（检索增强生成）规则引擎场景设计。与传统技术文档不同，本文档的每一个设计决策都围绕"大模型能否准确学习"和"能否输出高质量代码"展开。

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

## 1. Audit Priority Levels

| 级别 | 定义 | 处理策略 |
| :--- | :--- | :--- |
| **P0 (Fatal)** | 内存泄漏、未定义行为 (UB)、违反库强制选型、版本不兼容。 | **Blocking**: 必须立即修复。 |
| **P1 (Major)** | 违反性能最佳实践（如未使用 Boost 优化）。 | **Mandatory**: 发布前必须修复。 |
| **P2 (Minor)** | 命名不规范、代码风格不统一。 | **Advisory**: 建议修复。 |

## 2. Audit Rules Index

### P0: Fatal Error Rules (Safety & Compliance)

### RULE-AUDIT-P0-004: Universal Standard Compliance

| Field | Value |
| :--- | :--- |
| **Priority** | P0 (Fatal) |
| **Tags** | Compliance, Standard |

#### 📝 Definition
代码必须完全遵循《C++通用编程规范》中的所有规范、标准和约束。《C++通用编程规范》不是参考依据，而是必须完全遵守的规范。只要引用了《C++通用编程规范》，就等同于遵守了该规范中的全部标准、约束和指南。

#### ❌ Bad Example (Anti-Pattern)
```cpp
// ❌ Code that violates the Universal C++ Standard
void bad_func() {
    int* ptr = new int(42);  // Violates Universal Standard's memory management rule
    delete ptr;
}
```

#### ✅ Good Example (Best Practice)
```cpp
// ✅ Code that complies with Universal C++ Standard
#include "libwalicpp/memory_wrapper.h"
void good_func() {
    auto ptr = ns_walicpp::memory::make_unique<int>(42);
}
```

#### 🔍 Audit Logic
- **Check**: Verify that all code follows the Universal C++ Standard's guidelines, including memory management, naming conventions, and safety practices.

---

### P0: Fatal Error Rules (Safety & Compliance)

### RULE-AUDIT-P0-001: Version Compatibility Check

| Field | Value |
| :--- | :--- |
| **Priority** | P0 (Fatal) |
| **Tags** | Compatibility, Standard |

#### 📝 Definition
代码必须兼容 C++11 及后续所有版本。严禁使用仅在 C++20/23 等高版本中存在且无向下兼容方案的特性。

#### ❌ Bad Example (Anti-Pattern)
```cpp
// ❌ C++20 only, fails in C++11/14/17
#include <span>
void func(std::span<int> s) {} 
```

#### ✅ Good Example (Best Practice)
```cpp
// ✅ C++11 Compatible
#include <vector>
void func(std::vector<int>& v) {}
```

#### 🔍 Audit Logic
- **Check**: Scan for headers/keywords like `<span>`, `co_await`, `concept` (unless guarded by macros).

---

### RULE-AUDIT-P0-002: Mandatory Libwalicpp Memory

| Field | Value |
| :--- | :--- |
| **Priority** | P0 (Fatal) |
| **Tags** | Memory, Library |

#### 📝 Definition
必须使用 `libwalicpp` 提供的内存操作方法。严禁直接使用原生 `new`/`delete`/`malloc`/`free`。

#### ❌ Bad Example (Anti-Pattern)
```cpp
void bad() {
    int* p = new int(10); // ❌ Forbidden raw new
    delete p;
}
```

#### ✅ Good Example (Best Practice)
```cpp
void good() {
    // ✅ Use libwalicpp wrapper/pool
    auto p = ns_walicpp::memory::make_unique<int>(10);
}
```

#### 🔍 Audit Logic
- **Check**: Scan for `new`, `delete`, `malloc`, `free`.
- **Exempt**: Implementation internals of `libwalicpp`.

---

### RULE-AUDIT-P0-003: Memory Safety Check

| Field | Value |
| :--- | :--- |
| **Priority** | P0 (Fatal) |
| **Tags** | Memory, Leak, Safety |

#### 📝 Definition
代码中严禁出现内存泄漏、Double Free 或 Use-After-Free。所有资源必须被 `libwalicpp` 智能指针接管。

#### ❌ Bad Example (Anti-Pattern)
```cpp
void bad() {
   int* p = (int*)malloc(sizeof(int)); // ❌ Leak & Malloc
}
```

#### ✅ Good Example (Best Practice)
```cpp
void good() {
   auto p = ns_walicpp::memory::make_unique<int>(10);
}
```

#### 🔍 Audit Logic
- **Check**: Scan for raw pointers escaping scope without ownership transfer.

---

### RULE-AUDIT-P1-001: Mandatory Fmt Output

| Field | Value |
| :--- | :--- |
| **Priority** | P1 (Major) |
| **Tags** | IO, Library |

#### 📝 Definition
必须使用 `fmt` 库作为打印输出库。严禁使用 `printf`, `std::cout`。

#### ❌ Bad Example (Anti-Pattern)
```cpp
std::cout << "Hello " << name << std::endl; // ❌ Slow & unsafe
printf("Hello %s\n", name.c_str()); // ❌ Unsafe
```

#### ✅ Good Example (Best Practice)
```cpp
fmt::print("Hello {}\n", name); // ✅ Safe & Fast
```

#### 🔍 Audit Logic
- **Check**: Scan for `std::cout`, `printf`, `fprintf`.

---

### RULE-AUDIT-P1-002: Mandatory Boost Extensions

| Field | Value |
| :--- | :--- |
| **Priority** | P1 (Major) |
| **Tags** | Performance, Library |

#### 📝 Definition
对于标准库之外的功能，或 `boost` 实现性能优于标准库的功能（如 Regex, Filesystem in older C++），强制使用 `boost`。

#### ❌ Bad Example (Anti-Pattern)
```cpp
// ❌ Using std::regex (known for poor performance in some versions)
std::regex re(".*"); 
```

#### ✅ Good Example (Best Practice)
```cpp
// ✅ Using boost::regex (often faster)
boost::regex re(".*");
```

#### 🔍 Audit Logic
- **Check**: Evaluate usage of `std::` features known to be slower than `boost::` equivalents.

---

### RULE-AUDIT-P1-003: Mandatory Boost Filesystem

| Field | Value |
| :--- | :--- |
| **Priority** | P1 (Major) |
| **Tags** | Filesystem, Boost, Consistency |

#### 📝 Definition
文件系统操作（路径处理、目录遍历、文件存在性检查等）必须强制统一使用 `boost::filesystem`。严禁使用 `std::filesystem` (C++17) 或平台特定 API。

#### ❌ Bad Example (Anti-Pattern)
```cpp
// ❌ C++17 dependency or Platform specific
#include <filesystem>
std::filesystem::path p("test.txt"); 
// OR
#include <sys/stat.h>
struct stat buffer;
stat("test.txt", &buffer);
```

#### ✅ Good Example (Best Practice)
```cpp
// ✅ Consistent Boost usage
#include <boost/filesystem.hpp>
boost::filesystem::path p("test.txt");
if (boost::filesystem::exists(p)) { ... }
```

#### 🔍 Audit Logic
- **Check**: Scan for `<filesystem>`, `<experimental/filesystem>`, `std::filesystem`, `std::experimental::filesystem`.

---

### RULE-AUDIT-P0-005: Universal Applicability Check

| Field | Value |
| :--- | :--- |
| **Priority** | P0 (Fatal) |
| **Tags** | Compatibility, Standard |

#### 📝 Definition
被审计的代码和内容必须通用于C++11及以上的任何版本，与具体C++标准无关。严禁使用特定版本独有的特性，除非有明确的向后兼容方案。重点检查代码的通用性、可移植性和稳定性。

#### ❌ Bad Example (Anti-Pattern)
```cpp
// ❌ Uses C++17 specific feature without fallback
if constexpr (std::is_same_v<T, int>) {  // C++17 feature
    // ...
}
```

#### ✅ Good Example (Best Practice)
```cpp
// ✅ Compatible with C++11+
template<typename T>
void func() {
    // Implementation compatible across C++11+ versions
    static_assert(std::is_integral<T>::value, "Must be integral");
}
```

#### 🔍 Audit Logic
- **Check**: Verify that code uses features available in C++11 and later consistently.
- **Check**: Ensure no version-specific idioms are used without proper fallbacks.
- **Check**: Confirm code focuses on stability and portability over version-specific optimizations.

---

### RULE-AUDIT-P0-006: Exception Safety and Error Handling

| Field | Value |
| :--- | :--- |
| **Priority** | P0 (Fatal) |
| **Tags** | Safety, Exception, ErrorHandling |

#### 📝 Definition
代码必须遵循异常安全原则，确保在异常发生时资源不会泄漏，程序状态保持一致。必须提供适当的错误处理机制而不是忽略错误。

#### ❌ Bad Example (Anti-Pattern)
```cpp
// ❌ Not exception safe - potential leak
void bad_func() {
    int* ptr = new int(42);
    some_operation_that_might_throw();  // If this throws, ptr leaks
    delete ptr;
}

// ❌ Ignoring return values
FILE* f = fopen("file.txt", "r");  // Ignored return value
fwrite(f, data, size, 1);  // May crash if fopen failed
```

#### ✅ Good Example (Best Practice)
```cpp
// ✅ Exception safe with RAII
void good_func() {
    auto ptr = ns_walicpp::memory::make_unique<int>(42);
    some_operation_that_might_throw();  // Safe - automatic cleanup
}

// ✅ Proper error handling
FILE* f = fopen("file.txt", "r");
if (!f) {
    // Handle error appropriately
    throw std::runtime_error("Cannot open file");
}
// Proceed with file operations
```

#### 🔍 Audit Logic
- **Check**: Verify that resources are managed with RAII or smart pointers.
- **Check**: Ensure return values from functions that can fail are checked.
- **Check**: Confirm exception safety guarantees (no-leak guarantee at minimum).
