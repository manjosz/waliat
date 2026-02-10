# Libwalicpp Memory Operation Rules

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
- **强制使用内存池**：所有堆内存分配必须通过 `libwalicpp` 的内存池接口（基于 mimalloc），严禁使用原生 `new`/`delete` 或 `malloc`/`free`。
- **命名空间约束**：所有内存相关操作位于 `ns_walicpp::memory` 命名空间下。
- **STL 容器适配**：必须使用带有 `ns_walicpp::memory::allocator` 的容器别名，禁止直接使用 `std::vector` 等默认容器。

## 2. 规则详情 (Rule Details)

| Category | Prohibited (禁止) | Mandatory Replacement (强制替代) | Note |
| :--- | :--- | :--- | :--- |
| **Object Allocation** | `new T(...)` | `ns_walicpp::memory::new_object<T>(...)` | Throws `std::bad_alloc` on failure |
| **Object Allocation (NoThrow)** | `new (std::nothrow) T(...)` | `ns_walicpp::memory::new_object_nothrow<T>(...)` | Returns `nullptr` on failure |
| **Object Deallocation** | `delete ptr` | `ns_walicpp::memory::delete_object(ptr)` | Automatically calls destructor and frees memory |
| **Shared Pointer** | `std::make_shared<T>` | `ns_walicpp::memory::make_shared<T>(...)` | Uses `std::allocate_shared` internally with pool allocator |
| **Unique Pointer** | `std::make_unique<T>` | `ns_walicpp::memory::make_ptr<T>(...)` (raw ptr) or custom unique_ptr | `make_ptr` returns `T*`. For unique ownership, use `std::unique_ptr` with custom deleter or `scoped_handle` |
| **Vector** | `std::vector<T>` | `ns_walicpp::memory::vector<T>` | `std::vector<T, ns_walicpp::memory::allocator<T>>` |
| **String** | `std::string` | `ns_walicpp::memory::string` | `std::basic_string<char, ..., allocator<char>>` |
| **Map** | `std::map<K, V>` | `ns_walicpp::memory::map<K, V>` | Must use `ns_walicpp::memory::allocator` |
| **Raw Malloc** | `malloc(size)` | `ns_walicpp::memory::malloc(size)` | Thread-safe, pool-allocated |
| **Raw Free** | `free(ptr)` | `ns_walicpp::memory::free(ptr)` | |

## 3. 代码示例 (Code Examples)

### 3.1 对象创建与销毁
```cpp
// Positive Example (Correct)
#include <walicpp/memory.h>

void valid_usage() {
    // 创建对象
    MyClass* obj = ns_walicpp::memory::new_object<MyClass>(10, "test");
    
    // 使用对象
    obj->do_something();
    
    // 销毁对象
    ns_walicpp::memory::delete_object(obj);
}

// Negative Example (Incorrect)
void invalid_usage() {
    MyClass* obj = new MyClass(10, "test"); // ERROR: Raw new prohibited
    delete obj; // ERROR: Raw delete prohibited
}
```

### 3.2 智能指针
```cpp
// Positive Example (Correct)
void valid_smart_ptr() {
    auto ptr = ns_walicpp::memory::make_shared<MyClass>(10);
    // ptr is std::shared_ptr<MyClass> with custom allocator
}
```

### 3.3 STL 容器
```cpp
// Positive Example (Correct)
void valid_container() {
    ns_walicpp::memory::vector<int> vec;
    vec.push_back(1);
    
    ns_walicpp::memory::string str = "hello";
}

// Negative Example (Incorrect)
void invalid_container() {
    std::vector<int> vec; // ERROR: Default allocator used
    std::string str;      // ERROR: Default allocator used
}
```

## 4. 审计检查项 (Audit Checklist)
- [ ] 是否引用了 `<walicpp/memory.h>`？
- [ ] 是否存在任何 `new` 关键字（除了 placement new）？
- [ ] 是否存在任何 `delete` 关键字？
- [ ] 所有的 `std::vector`/`std::string` 是否都替换为了 `ns_walicpp::memory` 下的对应类型？
- [ ] `make_shared` 是否来自于 `ns_walicpp::memory`？
