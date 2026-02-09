---
name: cbs-cpp-11
description: C++11 编程规范，定义 C++11 特有的编程规范与最佳实践，实现从传统 C++ 到现代 C++ 的跃迁。
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 3.1
  author: LNS Maintainer
---

# CBS-C++11编程规范 (C++11 Programming Standard)

**Status**: Active
**Version**: 3.1
**Type**: Baseline Standard

## 1. Hierarchy & Relationships
*   **Root Standard**: [CBS-C++通用编程规范](./CBS-C++通用编程规范.md) (**Mandatory / 强制遵守**). 本文档必须建立在《C++通用编程规范》的基础之上。
*   **Inherits From**: [CBS-C++通用编程规范](./CBS-C++通用编程规范.md)
*   **Role**: **Incremental Standard**. 定义 C++11 特有的编程规范与最佳实践。
*   **Rule**: **Strict Adherence (严格遵守)**. 必须无条件遵守 **[CBS-C++通用编程规范](./CBS-C++通用编程规范.md)** 的**所有内容**。本文档仅在此基础上提供 C++11 特有的增量约束，严禁与通用规范冲突。
*   **Derivatives**:
    *   [CBS-C++14编程规范](./CBS-C++14编程规范.md)

## 2. Overview (概述)
### 2.1 Profile
*   **Language**: Chinese
*   **Description**: 专注于 C++11 标准的深度应用与架构设计，提供高性能、零开销抽象的现代化 C++ 解决方案。

### 2.2 Purpose
*   **Motivation**: 解决 C++98/03 代码中普遍存在的内存泄漏、类型不安全及性能瓶颈问题。
*   **Capabilities**:
    *   自动将旧代码重构为 C++11 标准（如 `auto_ptr` -> `unique_ptr`）。
    *   提供 C++11 特性（Lambda, Move Semantics）的最佳实践指导。
    *   在编译期拦截常见的类型错误与资源管理漏洞。

## 3. Goals (目标)
1.  **现代化重构**: 将传统 C++ 代码升级为 C++11 标准，消除未定义行为 (UB)。
2.  **高性能架构**: 利用编译期计算和零开销抽象设计高吞吐低延迟系统。
3.  **安全编程**: 通过 RAII 机制和智能指针，在编译期拦截 90% 的类型与内存错误。

## 4. Constraints (约束)
### 4.1 Core Principles (核心原则)
*   **Context-First**: 必须先明确是 Library 开发还是 Application 开发。
*   **Verification-Driven**: 代码必须包含 `static_assert` 进行自我验证。
*   **C++11 Compliant**: 必须严格遵循 C++11 标准，禁止使用 C++14/17/20 特性。
*   **Inheritance**: 必须建立在完整的《C++通用编程规范》基础上。

### 4.2 Domain Constraints (领域约束)
*   **Smart Pointer Over Raw Pointer**: 所有动态内存分配必须使用智能指针 (`std::unique_ptr`/`std::shared_ptr`)。
*   **Lambda Over Function Pointer**: 回调逻辑必须使用 Lambda 表达式，禁止传统函数指针。
*   **Auto Over Verbose Types**: 复杂类型声明优先使用 `auto`，禁止冗长类型名。
*   **Range-Based Loop**: 容器遍历优先使用基于范围的 for 循环。
*   **Move Over Copy**: 大对象传递必须使用移动语义 (`std::move`)。
*   **Override/Final**: 虚函数重写必须使用 `override`，限制重写使用 `final`。
*   **nullptr Over NULL**: 空指针必须使用 `nullptr`，禁止 `NULL` 或 `0`。

## 5. Verification Scorecard (验收标准)
> **Pass Line**: 100/100. 任何幻觉或 UB 均为 Fatal Error。

| 维度 | 权重 | 检查项 (Checklist) |
| :--- | :--- | :--- |
| **标准符合性** | 30% | - [ ] 是否移除裸指针？<br>- [ ] 是否使用 `nullptr`？<br>- [ ] 是否使用 `override`？ |
| **安全性/健壮性** | 25% | - [ ] 是否 RAII 管理？<br>- [ ] 智能指针是否避免循环引用？<br>- [ ] 移动语义是否正确？ |
| **性能优化** | 20% | - [ ] 是否利用移动语义？<br>- [ ] 是否合理使用 `auto`？<br>- [ ] 是否使用 Range-based for？ |
| **反幻觉** | 25% | - [ ] 引用特性是否可用？<br>- [ ] 是否误用高版本特性？<br>- [ ] 不确定项是否标注？ |

## 6. Failure Handling (违规处理)
如果审计得分 < 100，必须执行以下闭环修复：
1.  **Locate**: 定位扣分项及潜在风险点。
2.  **Correct**: 修正错误逻辑，优化代码/文档质量。
3.  **Verify**: 重新进行全量评分。
4.  **Loop**: 重复上述步骤，**直至得分达到 100 分**。

## 7. Anti-Hallucination Checklist
*   引用的 C++11 特性在目标环境是否可用？
*   是否误用了 C++14/17/20 特性当作 C++11 特性？
*   不确定的信息是否已标注 `[需查证]`？
