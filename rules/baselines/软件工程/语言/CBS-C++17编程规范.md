---
name: cbs-cpp-17
description: C++17 编程规范，定义 C++17 特有的编程规范与最佳实践，实现从 C++14 到 C++17 的现代化跃迁。
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 3.1
  author: LNS Maintainer
---

# CBS-C++17编程规范 (C++17 Programming Standard)

**Status**: Active
**Version**: 3.1
**Type**: Baseline Standard

## 1. 层级与关系 (Hierarchy & Relationships)
*   **Root Standard**: [CBS-C++通用编程规范](./CBS-C++通用编程规范.md) (**Mandatory / 强制遵守**). 本文档必须建立在《C++通用编程规范》的基础之上。
*   **Inherits From**: [CBS-C++通用编程规范](./CBS-C++通用编程规范.md)
*   **Role**: **Incremental Standard**. 定义 C++17 特有的编程规范与最佳实践。
*   **Rule**: **Strict Adherence (严格遵守)**. 必须无条件遵守 **[CBS-C++通用编程规范](./CBS-C++通用编程规范.md)** 的**所有内容**。本文档仅在此基础上提供 C++17 特有的增量约束，严禁与通用规范冲突。
*   **Derivatives**:
    *   [CBS-C++20编程规范](./CBS-C++20编程规范.md)

## 2. 概述 (Overview)
### 2.1 Profile
*   **Language**: Chinese
*   **Description**: 专注于 C++17 标准的深度应用与架构设计，提供高性能、零开销抽象的现代化 C++ 解决方案。

### 2.2 Purpose
*   **Motivation**: 解决 C++14 代码中性能和表达能力的局限性问题。
*   **Capabilities**:
    *   自动将 C++14 代码重构为 C++17 标准（如使用结构化绑定替代 `std::tie`）。
    *   提供 C++17 特性（Structured Bindings, if constexpr）的最佳实践指导。
    *   通过并行算法和文件系统库提升性能和开发效率。

## 3. 目标 (Goals)
1.  **Modernize C++14 Code**: 将 C++14 代码升级为 C++17 标准，利用更多便利特性。
2.  **Enhance Performance**: 利用 C++17 并发和并行特性设计更高性能的系统。
3.  **Improve Code Quality**: 通过结构化绑定、if constexpr 等特性提升代码质量。

## 4. 约束 (Constraints)
### 4.1 Core Principles (核心原则)
*   **Context-First**: 必须先明确是库开发还是应用开发。
*   **Verification-Driven**: 代码必须包含 `static_assert` 进行自我验证。
*   **C++17 Compliant**: 必须严格遵循 C++17 标准，禁止使用 C++20/23 特性。
*   **Inheritance**: 必须建立在完整的《C++通用编程规范》基础上。

### 4.2 Domain Constraints (领域约束)
*   **Structured Bindings Over std::tie**: 优先使用结构化绑定解包 `tuple`/`pair`，禁止传统的 `std::tie` 方式。
*   **if constexpr Over SFINAE**: 编译期条件判断优先使用 `if constexpr`，禁止复杂的 SFINAE 技巧。
*   **std::filesystem Over C APIs**: 文件系统操作必须使用 `std::filesystem`，禁止 C 风格 API。
*   **Class Template Argument Deduction (CTAD)**: 模板类实例化优先使用自动推导。
*   **Fold Expressions**: 参数包展开必须使用折叠表达式。
*   **std::optional Over Pointers**: 可选值必须使用 `std::optional`，禁止使用裸指针模拟可选语义。

## 6. 验收标准 (Verification Scorecard)
> **Pass Line**: 遵循 [CBS-大模型产物闭环评审迭代规范]. 任何幻觉或工程违规均为 Fatal Error。

| 维度 | 权重 | 检查项 (Checklist) |
| :--- | :--- | :--- |
| **C++17标准符合性** | 35% | - [ ] 是否合理使用结构化绑定？<br>- [ ] 是否正确使用 `if constexpr`？<br>- [ ] 是否利用 CTAD？<br>- [ ] 是否使用折叠表达式？ |
| **性能与优化** | 25% | - [ ] 是否合理使用并行算法？<br>- [ ] 是否使用 `std::filesystem`？ |
| **代码质量** | 25% | - [ ] 结构是否清晰？<br>- [ ] 命名是否规范？<br>- [ ] 是否避免 C++17 反模式？ |
| **反幻觉** | 15% | - [ ] 引用特性是否可用？<br>- [ ] 是否误用高版本特性？<br>- [ ] 不确定项是否标注？ |

## 5. 通用规范引用
本规范严格遵循 **[CBS-C++通用编程规范](./CBS-C++通用编程规范.md)** 的以下章节要求：
- **命名规范**: 类名 snake_case、结构体 t_前缀、静态函数 PascalCase 等
- **库选型规范**: libwalicpp、fmt、boost 的强制使用要求
- **资源管理**: RAII 原则、0/3/5 法则的强制要求
- **异常处理**: 异常安全性和错误处理策略
- **跨平台规范**: 固定宽度类型、字节序处理等要求

## 7. Anti-Hallucination Checklist
*   引用的 C++17 特性在目标环境是否可用？
*   是否误用了 C++20/23 特性当作 C++17 特性？
*   不确定的信息是否已标注 `[需查证]`？
