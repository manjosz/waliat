---
name: cbs-cpp-20
description: C++20 编程规范，定义模块化、协程、概念等现代化特性在项目中的应用标准。
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 4.0
  author: LNS Maintainer
---

# CBS-C++20编程规范 (C++20 Programming Standard)

**Status**: Active
**Version**: 4.0
**Type**: Baseline Standard

## 1. 层级与关系 (Hierarchy & Relationships)
*   **Root Standard**: [CBS-C++通用编程规范](./CBS-C++通用编程规范.md) (**Mandatory / 强制遵守**). 本文档必须建立在《C++通用编程规范》的基础之上。
*   **Inherits From**: [CBS-C++通用编程规范](./CBS-C++通用编程规范.md)
*   **Role**: **Incremental Standard**. 定义 C++20 特有的编程规范与最佳实践。
*   **Rule**: **Strict Adherence (严格遵守)**. 必须无条件遵守 **[CBS-C++通用编程规范](./CBS-C++通用编程规范.md)** 的**所有内容**。本文档仅在此基础上提供 C++20 特有的增量约束，严禁与通用规范冲突。
*   **Derivatives**:
    *   (Future C++23/26 standards)

## 2. 概述 (Overview)
### 2.1 Profile
*   **Language**: Chinese
*   **Description**: 专注于 C++20 标准的深度应用与架构设计，提供模块化、协程、概念等现代化特性在项目中的应用标准。

### 2.2 Purpose
*   **Motivation**: 解决 C++17 及旧版本中的依赖地狱、模板错误晦涩、回调地狱等核心痛点。
*   **Capabilities**:
    *   通过 Modules 解决依赖地狱问题
    *   通过 Concepts 提升模板错误可读性
    *   通过 Coroutines 简化异步编程
    *   通过 Ranges 提升循环安全性

## 3. 目标 (Goals)
1.  **现代化重构**: 将传统 C++ 代码升级为 C++20 标准，消除未定义行为 (UB)。
2.  **模块化架构**: 利用 Modules 特性实现真正的模块化开发。
3.  **类型安全**: 通过 Concepts 在编译期约束模板参数。
4.  **异步简化**: 使用 Coroutines 简化异步编程逻辑。

## 4. 约束 (Constraints)
### 4.1 Core Principles (核心原则)
*   **Context-First**: 必须先明确是 Library 开发还是 Application 开发。
*   **Verification-Driven**: 代码必须包含 `static_assert` 进行自我验证。
*   **C++20 Compliant**: 必须严格遵循 C++20 标准，合理使用现代化特性。
*   **Inheritance**: 必须建立在完整的《C++通用编程规范》基础上。

### 4.2 Domain Constraints (领域约束)
*   **Modules over Headers**: 在编译器支持的前提下，优先使用 Modules (`import`) 替代头文件包含 (`#include`)。
*   **Concepts over SFINAE**: 必须使用 Concepts (`requires`) 替代 `std::enable_if` 等 SFINAE 技术。
*   **Ranges over Algorithms**: 优先使用 `std::ranges` 算法和 Views，禁止手写原始循环处理复杂集合逻辑。
*   **Coroutines over Callbacks**: 异步操作必须封装为协程 (`Task<T>`, `Generator<T>`)，禁止裸回调。
*   **Jthread over Thread**: 线程创建必须使用 `std::jthread` 以确保自动汇合 (join)。
*   **Span over Pointer+Size**: 连续内存视图传递必须使用 `std::span`。
*   **Format over Iostream**: 格式化输出必须使用 `std::format` (或 `fmt` 库)，替代 `iostream`/`printf`。

## 7. 验收标准 (Verification Scorecard)
> **Pass Line**: 遵循 [CBS-大模型产物闭环评审迭代规范]. 任何幻觉或工程违规均为 Fatal Error。

| 维度 | 权重 | 检查项 (Checklist) |
| :--- | :--- | :--- |
| **C++20特性应用** | 40% | - [ ] 是否使用 Modules (如有条件)？<br>- [ ] 是否使用 Concepts 约束模板？<br>- [ ] 是否使用 Ranges？<br>- [ ] 是否使用 Coroutines 封装？ |
| **并发与同步** | 20% | - [ ] 是否使用 `std::jthread`？<br>- [ ] 是否使用 `std::latch`/`barrier`？ |
| **安全性 (Safety)** | 20% | - [ ] 协程生命周期是否安全？<br>- [ ] Ranges 视图是否安全？<br>- [ ] 是否使用 `std::span`？ |
| **反幻觉** | 20% | - [ ] 编译器版本是否支持特性？<br>- [ ] 是否误用 C++23 特性？<br>- [ ] 不确定项是否标注？ |

## 5. 通用规范引用
本规范严格遵循 **[CBS-C++通用编程规范](./CBS-C++通用编程规范.md)** 的以下章节要求：
- **命名规范**: 类名 snake_case、结构体 t_前缀、静态函数 PascalCase 等
- **库选型规范**: libwalicpp、fmt、boost 的强制使用要求
- **资源管理**: RAII 原则、0/3/5 法则的强制要求
- **异常处理**: 异常安全性和错误处理策略
- **跨平台规范**: 固定宽度类型、字节序处理等要求

## 6. Anti-Hallucination Checklist
*   引用的 C++20 特性在目标环境（编译器/OS）是否可用？
*   是否误用了 C++23 特性当作 C++20 特性？
*   不确定的信息是否已标注 `[需查证]`？
*   协程实现是否考虑了所有生命周期边界情况？
