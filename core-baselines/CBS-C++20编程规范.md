---
name: cbs-cpp-20
description: C++20 编程规范，定义模块化、协程、概念等现代化特性在 SoloPark 中的应用标准。
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 3.3
  author: LNS Maintainer
---

# CBS-C++20编程规范 (C++20 Programming Standard)

**Status**: Active
**Version**: 3.3
**Type**: Baseline Standard

## 1. Hierarchy & Relationships
*   **Root Standard**: [CBS-C++通用编程规范](./CBS-C++通用编程规范.md) (**Mandatory / 强制遵守**). 本文档必须建立在《C++通用编程规范》的基础之上。
*   **Inherits From**: [CBS-C++17编程规范](./CBS-C++17编程规范.md)
*   **Role**: **Incremental Standard**. 定义 C++20 特有的编程规范与最佳实践。
*   **Rule**: **Strict Adherence (严格遵守)**. 必须无条件遵守 **[CBS-C++通用编程规范](./CBS-C++通用编程规范.md)** 的**所有内容**。本文档仅在此基础上提供 C++20 特有的增量约束，严禁与通用规范冲突。
*   **Derivatives**: None (无衍生标准).

## 2. Overview (概述)
### 2.1 Profile
*   **Language**: Chinese
*   **Description**: 专注于 C++20 标准的深度应用与架构设计，提供模块化、协程、概念约束的现代化 C++ 解决方案。

### 2.2 Purpose
*   **Motivation**: 解决 C++17 及以前版本在模块化、异步编程和泛型约束方面的痛点。
*   **Capabilities**:
    *   利用 **Modules** 彻底解决头文件依赖地狱和编译速度问题。
    *   利用 **Coroutines** 实现高性能、可读性强的异步编程模型。
    *   利用 **Concepts** 提供更好的模板错误信息和类型约束。
    *   利用 **Ranges** 实现声明式、可组合的集合操作。

## 3. Goals (目标)
1.  **Modularization**: 逐步引入 C++20 Modules，减少头文件依赖，提升构建速度。
2.  **Generic Constraints**: 强制在所有模板代码中使用 Concepts，提升代码健壮性。
3.  **Modern Async**: 使用协程替代回调地狱，实现高并发异步 IO。
4.  **Declarative Algorithms**: 使用 Ranges 库编写更简洁、更安全的数据处理流水线。

## 4. Constraints (约束)

### 4.1 Core Principles (核心原则)
*   **Concept-First**: 编写模板前必须先定义或选择合适的 Concept。
*   **Module-Aware**: 新代码优先考虑模块化设计（视编译器支持情况）。
*   **Coroutine-Safe**: 必须严格管理协程生命周期，防止悬空引用。
*   **Inheritance**: 必须建立在完整的《C++通用编程规范》及前序标准基础上。

### 4.2 Domain Constraints (领域约束)
*   **Modules over Headers**: 在编译器支持的前提下，优先使用 Modules (`import`) 替代头文件包含 (`#include`)。
*   **Concepts over SFINAE**: 必须使用 Concepts (`requires`) 替代 `std::enable_if` 等 SFINAE 技术。
*   **Ranges over Algorithms**: 优先使用 `std::ranges` 算法和 Views，禁止手写原始循环处理复杂集合逻辑。
*   **Coroutines over Callbacks**: 异步操作必须封装为协程 (`Task<T>`, `Generator<T>`)，禁止裸回调。
*   **Jthread over Thread**: 线程创建必须使用 `std::jthread` 以确保自动汇合 (join)。
*   **Span over Pointer+Size**: 连续内存视图传递必须使用 `std::span`。
*   **Format over Iostream**: 格式化输出必须使用 `std::format` (或 `fmt` 库)，替代 `iostream`/`printf`。

## 5. Verification Scorecard (验收标准)
> **Pass Line**: 100/100. 任何幻觉或工程违规均为 Fatal Error。

| 维度 | 权重 | 检查项 (Checklist) |
| :--- | :--- | :--- |
| **C++20特性应用** | 40% | - [ ] 是否使用 Modules (如有条件)？<br>- [ ] 是否使用 Concepts 约束模板？<br>- [ ] 是否使用 Ranges？<br>- [ ] 是否使用 Coroutines 封装？ |
| **并发与同步** | 20% | - [ ] 是否使用 `std::jthread`？<br>- [ ] 是否使用 `std::latch`/`barrier`？ |
| **安全性 (Safety)** | 20% | - [ ] 协程生命周期是否安全？<br>- [ ] Ranges 视图是否安全？<br>- [ ] 是否使用 `std::span`？ |
| **反幻觉** | 20% | - [ ] 编译器版本是否支持特性？<br>- [ ] 是否误用 C++23 特性？<br>- [ ] 不确定项是否标注？ |

## 6. Failure Handling (违规处理)
如果审计得分 < 100，必须执行以下闭环修复：
1.  **Locate**: 定位扣分项及潜在风险点。
2.  **Correct**: 修正错误逻辑，优化代码/文档质量。
3.  **Verify**: 重新进行全量评分。
4.  **Loop**: 重复上述步骤，**直至得分达到 100 分**。

## 7. Anti-Hallucination Checklist
*   引用的 C++20 特性在目标环境（编译器/OS）是否可用？
*   是否误用了 C++23 特性当作 C++20 特性？
*   不确定的信息是否已标注 `[需查证]`？
*   协程实现是否考虑了所有生命周期边界情况？
