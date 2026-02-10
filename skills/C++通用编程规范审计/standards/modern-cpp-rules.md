# Modern C++ Rules (C++11+)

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

## 2. Rules Definition (规则定义)

### RULE-MEM-001: Resource Acquisition Is Initialization (RAII)

| Field | Value |
| :--- | :--- |
| **Priority** | P0 (Fatal) |
| **Version** | C++11+ |
| **Tags** | Memory, Resource, Safety |

#### 📝 Definition
任何资源（内存、文件、锁）的生命周期必须绑定到对象的生命周期。严禁手动调用 `close`, `delete`, `unlock` 等清理函数。

#### ❌ Bad Example (Anti-Pattern)
```cpp
void func() {
    FILE* f = fopen("test.txt", "r"); // ❌ Risk: Leak on exception or early return
    if (!f) return;
    // ...
    fclose(f);
}
```

#### ✅ Good Example (Best Practice)
```cpp
void func() {
    // ✅ Safe: Auto-closed by destructor (using libwalicpp file wrapper if available, or std::ifstream)
    std::ifstream f("test.txt"); 
}
```

#### 🔍 Audit Logic
- **Trigger**: Function calls like `fopen`, `new`, `malloc`, `pthread_mutex_lock`.
- **Check**: Verify if the resource handle is immediately passed to a stack object (e.g., `unique_ptr`, `lock_guard`).

---

### RULE-MEM-002: Mandatory Libwalicpp Smart Pointers

| Field | Value |
| :--- | :--- |
| **Priority** | P0 (Fatal) |
| **Version** | C++11+ |
| **Tags** | Memory, Pointers, Libwalicpp |

#### 📝 Definition
严禁使用原生 `new`/`delete`。必须使用 `libwalicpp` 提供的内存分配接口（如 `ns_walicpp::memory::make_unique`）。

#### ❌ Bad Example (Anti-Pattern)
```cpp
class MyClass {
public:
    void op() {
        int* p = new int(5); // ❌ Raw new
        delete p;
    }
};
```

#### ✅ Good Example (Best Practice)
```cpp
class MyClass {
public:
    void op() {
        // ✅ Use libwalicpp memory interface
        auto p = ns_walicpp::memory::make_unique<int>(5);
    }
};
```

#### 🔍 Audit Logic
- **Trigger**: Usage of `new`, `delete`, `std::make_unique` (if libwalicpp is required instead of std), `std::make_shared`.
- **Check**: Ensure `ns_walicpp::memory` namespace is used for allocation.

---

### RULE-IO-001: Mandatory Fmt Library

| Field | Value |
| :--- | :--- |
| **Priority** | P1 (Major) |
| **Version** | C++11+ |
| **Tags** | IO, Fmt |

#### 📝 Definition
格式化输出强制使用 `fmt` 库。相比 `std::cout` 和 `printf`，`fmt` 提供了更好的类型安全和性能。

#### ❌ Bad Example (Anti-Pattern)
```cpp
printf("Value: %d\n", value); // ❌ Unsafe type checking
std::cout << "Value: " << value << std::endl; // ❌ Performance overhead
```

#### ✅ Good Example (Best Practice)
```cpp
fmt::print("Value: {}\n", value); // ✅ Type-safe and fast
```

#### 🔍 Audit Logic
- **Trigger**: `printf`, `std::cout`, `fprintf`.
- **Output**: "Replace with fmt::print for better safety and performance."

---

### RULE-EXT-001: Mandatory Boost Usage

| Field | Value |
| :--- | :--- |
| **Priority** | P1 (Major) |
| **Version** | C++11+ |
| **Tags** | Boost, Performance |

#### 📝 Definition
当标准库功能缺失（C++11环境）或性能不如 Boost 时，强制使用 Boost 库。例如 Regex, Filesystem (pre-C++17), Asio 等。

#### ❌ Bad Example (Anti-Pattern)
```cpp
// ❌ Using slow std::regex in C++11
std::regex re(".*"); 
```

#### ✅ Good Example (Best Practice)
```cpp
// ✅ Using optimized boost::regex
boost::regex re(".*");
```

#### 🔍 Audit Logic
- **Trigger**: `std::regex`, `std::filesystem` (if C++ version < 17), custom implementations of existing Boost libraries.

---

### RULE-FS-001: Mandatory Boost Filesystem

| Field | Value |
| :--- | :--- |
| **Priority** | P1 (Major) |
| **Version** | C++11+ |
| **Tags** | Filesystem, Boost |

#### 📝 Definition
所有文件系统相关操作（Path manipulation, Directory iteration, Status check）必须使用 `boost::filesystem`。这确保了在 C++11 环境下的可用性及跨平台的一致性。

#### ❌ Bad Example (Anti-Pattern)
```cpp
// ❌ Using std::filesystem (requires C++17)
if (std::filesystem::exists("log.txt")) { ... }
```

#### ✅ Good Example (Best Practice)
```cpp
// ✅ Using boost::filesystem (Universal)
if (boost::filesystem::exists("log.txt")) { ... }
```

#### 🔍 Audit Logic
- **Trigger**: Usage of `std::filesystem` namespace or `<filesystem>` header.
- **Output**: "Detected usage of std::filesystem. MUST use boost::filesystem for compatibility."
