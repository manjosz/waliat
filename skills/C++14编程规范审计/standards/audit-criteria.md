# C++14 Audit Criteria

## 1.1 文档设计目标
#### 🎯 核心使命
**定义可执行的 C++14 审计规则，覆盖代码合规性与文档规范性。**

---

## 2. Rules Index

### P1: Major Rules (Document Integrity)

### RULE-DOC-P1-001: Mandatory Inheritance
| Field | Value |
| :--- | :--- |
| **Priority** | P1 (Major) |
| **Scope** | SKILL.md |
| **Tags** | Inheritance, LNS |

#### 📝 Definition
《C++14编程规范》必须显式引用并建立在以下两个基础规范之上：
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
《C++14编程规范》在涉及通用领域（如命名、格式、错误处理、文件结构等）时，必须严格符合《C++通用编程规范》。
1.  **禁止另立一套**：不得定义与通用规范冲突或并行的规则。
2.  **禁止重复定义**：不得抄写通用规范的内容（必须使用链接引用）。
3.  **特例允许**：仅当 C++14 特性（如 Variable Templates）需要特殊扩展时，才可定义补充规则，且必须明确注明是对通用规范的扩展。

#### ❌ Bad Example
```markdown
### RULE-CPP14-001: Naming Convention
Use snake_case for functions. (违规：另立了一套命名规则，且重复了通用规范)
```

#### ✅ Good Example
```markdown
### RULE-CPP14-001: Variable Templates Naming
(Extension) Variable templates follow constant naming rules... (合规：针对 C++14 特性的扩展)
```

#### 🔍 Audit Logic
- **Check**: Scan for generic keywords (naming, security, snake_case) and flag if they duplicate general standards.
- **Check**: Verify that any overlapping topic explicitly links to the General Standard.

---

### P1: Major Rules (Code Compliance)

### RULE-AUDIT-P1-001: Enforce std::make_unique
| Field | Value |
| :--- | :--- |
| **Priority** | P1 (Major) |
| **Scope** | Memory |
| **Tags** | Smart Pointers, C++14 |

#### 📝 Definition
在 C++14 环境下，必须强制检查 `std::unique_ptr` 的创建方式。若发现使用 `new` 直接初始化，必须报错并建议替换为 `std::make_unique`。

#### ❌ Bad Example
```cpp
// ❌ Detected new inside unique_ptr constructor
std::unique_ptr<T> p(new T());
```

#### ✅ Good Example
```cpp
// ✅ make_unique used
auto p = std::make_unique<T>();
```

#### 🔍 Audit Logic
- **Check**: Regex `unique_ptr\s*<.*>\s*\(\s*new\s+`
- **Reasoning**: C++14 introduced `make_unique` for safety.

---

### RULE-AUDIT-P1-002: Enforce Generic Lambdas
| Field | Value |
| :--- | :--- |
| **Priority** | P1 (Major) |
| **Scope** | Lambdas |
| **Tags** | C++14 |

#### 📝 Definition
检查 Lambda 表达式参数。如果参数类型冗长且可以用 `auto` 推导，或者该 Lambda 被用于多种类型（多态场景），则必须建议使用 Generic Lambda。

#### ❌ Bad Example
```cpp
// ❌ Verbose explicit type
[](const std::vector<int>::iterator& it) { ... }
```

#### ✅ Good Example
```cpp
// ✅ Generic
[](const auto& it) { ... }
```

#### 🔍 Audit Logic
- **Check**: Look for verbose type declarations in lambda arguments.
- **Reasoning**: `auto` parameters (Generic Lambdas) are a key C++14 feature for readability and flexibility.

---

### P2: Minor Rules (Recommended)

### RULE-AUDIT-P2-001: Check Digit Separators
| Field | Value |
| :--- | :--- |
| **Priority** | P2 (Minor) |
| **Scope** | Readability |
| **Tags** | C++14 |

#### 📝 Definition
检查大数字字面量（>4位）。如果未使用分隔符，建议添加。

#### ❌ Bad Example
```cpp
int timeout = 1000000;
```

#### ✅ Good Example
```cpp
int timeout = 1'000'000;
```
