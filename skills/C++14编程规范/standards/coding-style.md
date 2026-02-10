# C++14 Coding Style Rules

## 1.1 文档设计目标
#### 🎯 核心使命
**定义 C++14 特有的编程规范，强制执行最佳实践。**

---

## 2. Rules Index

### P1: Major Rules (Mandatory)

### RULE-CPP14-P1-001: Prefer std::make_unique

| Field | Value |
| :--- | :--- |
| **Priority** | P1 (Major) |
| **Scope** | Memory Management |
| **Tags** | Smart Pointers, C++14 |

#### 📝 Definition
在创建 `std::unique_ptr` 时，必须使用 C++14 引入的 `std::make_unique`，严禁使用 `new` 直接初始化。这能避免异常泄漏并简化代码。

#### ❌ Bad Example
```cpp
// ❌ Potential leak if func() throws
foo(std::unique_ptr<T>(new T()), func());
```

#### ✅ Good Example
```cpp
// ✅ Exception safe
foo(std::make_unique<T>(), func());
```

#### 🔍 Audit Logic
- **Check**: Regex `std::unique_ptr<.*>\s*\(new\s+.*\)` matches.
- **Reasoning**: `std::make_unique` is mandatory in C++14 for exception safety.

---

### RULE-CPP14-P1-002: Use Generic Lambdas

| Field | Value |
| :--- | :--- |
| **Priority** | P1 (Major) |
| **Scope** | Lambdas |
| **Tags** | Generic, C++14 |

#### 📝 Definition
当 Lambda 参数类型显而易见或需要多态时，必须使用 `auto` 定义参数（Generic Lambdas），避免显式类型声明。

#### ❌ Bad Example
```cpp
// ❌ Verbose and potentially mismatching types
std::for_each(begin(v), end(v), [](const std::map<int, std::string>::value_type& p) { ... });
```

#### ✅ Good Example
```cpp
// ✅ Concise and generic
std::for_each(begin(v), end(v), [](const auto& p) { ... });
```

#### 🔍 Audit Logic
- **Check**: Identify explicit type usage in lambda arguments where `auto` could suffice.

---

### P2: Minor Rules (Recommended)

### RULE-CPP14-P2-001: Variable Templates

| Field | Value |
| :--- | :--- |
| **Priority** | P2 (Minor) |
| **Scope** | Templates |
| **Tags** | C++14, Templates |

#### 📝 Definition
对于参数化的常量，优先使用变量模板（Variable Templates）而非传统的类模板静态成员或 constexpr 函数。

#### ❌ Bad Example
```cpp
template<typename T>
struct pi { static constexpr T value = T(3.14159); };
// Usage: pi<double>::value
```

#### ✅ Good Example
```cpp
template<typename T>
constexpr T pi = T(3.14159);
// Usage: pi<double>
```

---

### RULE-CPP14-P2-002: Digit Separators

| Field | Value |
| :--- | :--- |
| **Priority** | P2 (Minor) |
| **Scope** | Literals |
| **Tags** | C++14, Readability |

#### 📝 Definition
对于超过 4 位的数字字面量，必须使用单引号 `'` 作为分隔符以提高可读性。

#### ❌ Bad Example
```cpp
auto million = 1000000;
```

#### ✅ Good Example
```cpp
auto million = 1'000'000;
```
