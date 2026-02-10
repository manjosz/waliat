# C++11 Audit Criteria (C++11 审计标准)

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

## 2. Audit Rules Index (审计规则索引)

### P1: Major Rules (Document Integrity)

### RULE-DOC-P1-001: Mandatory Inheritance
| Field | Value |
| :--- | :--- |
| **Priority** | P1 (Major) |
| **Scope** | SKILL.md |
| **Tags** | Inheritance, LNS |

#### 📝 Definition
《C++11编程规范》必须显式引用并建立在以下两个基础规范之上：
1. 《大模型AI输出防幻觉规范和约束》
2. 《C++通用编程规范》
这通常在 `SKILL.md` 的 `参考依据` 或 `Initialization` 章节体现。

#### ❌ Bad Example
```markdown
## 参考依据
(Empty or only external links)
```

#### ✅ Good Example
```markdown
## 参考依据
- [1] [《大模型AI输出防幻觉规范和约束》](...)
- [2] [《C++通用编程规范》](...)
```

#### 🔍 Audit Logic
- **Check**: Verify existence of links/references to the two mandatory base standards in `SKILL.md`.

---

### RULE-DOC-P1-002: Strict Compliance & No Redefinition
| Field | Value |
| :--- | :--- |
| **Priority** | P1 (Major) |
| **Scope** | standards/*.md |
| **Tags** | Compliance, DRY |

#### 📝 Definition
《C++11编程规范》在涉及通用领域（如命名、格式、错误处理、文件结构等）时，必须严格符合《C++通用编程规范》。
1.  **禁止另立一套**：不得定义与通用规范冲突或并行的规则。
2.  **禁止重复定义**：不得抄写通用规范的内容（必须使用链接引用）。
3.  **特例允许**：仅当 C++11 特性（如 `auto` 类型推导）需要特殊扩展时，才可定义补充规则。

#### ❌ Bad Example
```markdown
### RULE-CPP11-001: Naming Convention
Use snake_case for functions. (违规：另立了一套命名规则，且重复了通用规范)
```

#### ✅ Good Example
```markdown
### RULE-CPP11-001: Auto Variable Naming
(Extension) Auto variables follow local variable naming rules... (合规：针对 C++11 特性的扩展)
```

#### 🔍 Audit Logic
- **Check**: Scan for generic keywords (naming, security, snake_case) and flag if they duplicate general standards.
- **Check**: Verify that any overlapping topic explicitly links to the General Standard.

---

### P0: Fatal Error Rules (Safety & Compliance)

### RULE-CPP11-P0-001: No Auto_Ptr

| Field | Value |
| :--- | :--- |
| **Priority** | P0 (Fatal) |
| **Version** | C++11 |
| **Tags** | Memory, Safety, Deprecated |

#### 📝 Definition
严禁使用 `std::auto_ptr`。C++11 引入了 `std::unique_ptr` 来替代存在所有权转移陷阱的 `auto_ptr`。使用 `auto_ptr` 会导致容器操作异常和难以追踪的 Bug。

#### ❌ Bad Example (Anti-Pattern)
```cpp
void func() {
    std::auto_ptr<int> p1(new int(10)); // ❌ Deprecated and unsafe
    std::auto_ptr<int> p2 = p1; // p1 is now null, ownership stolen silently
}
```

#### ✅ Good Example (Best Practice)
```cpp
void func() {
    std::unique_ptr<int> p1(new int(10)); // ✅ Safe move semantics
    // std::unique_ptr<int> p2 = p1; // Compilation Error: cannot copy
    std::unique_ptr<int> p2 = std::move(p1); // ✅ Explicit move
}
```

#### 🔍 Audit Logic
- **Check**: Regex scan for `std::auto_ptr` or `auto_ptr`.

---

### RULE-CPP11-P0-002: Mandatory Nullptr

| Field | Value |
| :--- | :--- |
| **Priority** | P0 (Fatal) |
| **Version** | C++11 |
| **Tags** | TypeSafety, Modern |

#### 📝 Definition
必须使用 `nullptr` 表示空指针，严禁使用 `NULL` 或 `0`。`nullptr` 具有独立的类型 `std::nullptr_t`，避免了整数重载的歧义。

#### ❌ Bad Example (Anti-Pattern)
```cpp
void f(int);
void f(char*);

f(0);    // ❌ Ambiguous or calls f(int)
f(NULL); // ❌ Implementation defined (usually 0)
```

#### ✅ Good Example (Best Practice)
```cpp
f(nullptr); // ✅ Unambiguously calls f(char*)
```

#### 🔍 Audit Logic
- **Check**: AST check for pointer initialization/assignment with `0` or `NULL`.

---

### P1: Major Rules (Modernization & Performance)

### RULE-CPP11-P1-001: Mandatory Override Final

| Field | Value |
| :--- | :--- |
| **Priority** | P1 (Major) |
| **Version** | C++11 |
| **Tags** | Inheritance, Safety |

#### 📝 Definition
重写虚函数时必须使用 `override` 关键字。如果类不应被继承或函数不应被重写，必须使用 `final`。这能防止因签名不匹配导致的意外隐藏而非重写。

#### ❌ Bad Example (Anti-Pattern)
```cpp
class Base { virtual void foo(int); };
class Derived : public Base {
    void foo(float); // ❌ Created a new function, didn't override!
};
```

#### ✅ Good Example (Best Practice)
```cpp
class Derived : public Base {
    void foo(int) override; // ✅ Compiler checks signature match
};
```

#### 🔍 Audit Logic
- **Check**: Class methods overriding base virtuals without `override`.

---

### RULE-CPP11-P1-002: Range-Based For Loop

| Field | Value |
| :--- | :--- |
| **Priority** | P1 (Major) |
| **Version** | C++11 |
| **Tags** | Readability, Performance |

#### 📝 Definition
遍历容器时，优先使用范围 `for` 循环 (`for (auto& x : container)`)，替代传统的迭代器或下标循环，除非需要操作迭代器位置。

#### ❌ Bad Example (Anti-Pattern)
```cpp
std::vector<int> v = {1, 2, 3};
for (std::vector<int>::iterator it = v.begin(); it != v.end(); ++it) { // ❌ Verbose
    std::cout << *it;
}
```

#### ✅ Good Example (Best Practice)
```cpp
for (const auto& x : v) { // ✅ Clean and Safe
    std::cout << x;
}
```

#### 🔍 Audit Logic
- **Check**: Loops using `begin()`/`end()` that can be simplified.

---

### P2: Minor Rules (Style & Maintenance)

### RULE-CPP11-P2-001: Use Auto for Complex Types

| Field | Value |
| :--- | :--- |
| **Priority** | P2 (Minor) |
| **Version** | C++11 |
| **Tags** | Readability |

#### 📝 Definition
对于类型名过长或复杂的变量（如迭代器、lambda、模板实例），必须使用 `auto` 进行类型推导。但简单内置类型（如 `int`, `double`）应显式声明。

#### ❌ Bad Example (Anti-Pattern)
```cpp
std::map<std::string, std::vector<int>>::const_iterator it = map.begin(); // ❌ Hard to read
```

#### ✅ Good Example (Best Practice)
```cpp
auto it = map.begin(); // ✅ Readable
```

#### 🔍 Audit Logic
- **Check**: Variable declarations with type names longer than 20 characters where `auto` is applicable.
