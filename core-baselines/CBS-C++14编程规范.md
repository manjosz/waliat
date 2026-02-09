---
name: cbs-cpp-14
description: C++14 编程规范，定义 C++14 特有的编程规范与最佳实践，实现从 C++11 到 C++14 的平滑演进。
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 3.1
  author: LNS Maintainer
---

# CBS-C++14编程规范 (C++14 Programming Standard)

**Status**: Active
**Version**: 3.1
**Type**: Baseline Standard

## 1. Hierarchy & Relationships
*   **Root Standard**: [CBS-C++通用编程规范](./CBS-C++通用编程规范.md) (**Mandatory / 强制遵守**). 本文档必须建立在《C++通用编程规范》的基础之上。
*   **Inherits From**: [CBS-C++11编程规范](./CBS-C++11编程规范.md)
*   **Role**: **Incremental Standard**. 定义 C++14 特有的编程规范与最佳实践。
*   **Rule**: **Strict Adherence (严格遵守)**. 必须无条件遵守 **[CBS-C++通用编程规范](./CBS-C++通用编程规范.md)** 的**所有内容**。本文档仅在此基础上提供 C++14 特有的增量约束，严禁与通用规范冲突。
*   **Derivatives**:
    *   [CBS-C++17编程规范](./CBS-C++17编程规范.md)

## 2. Overview (概述)
### 2.1 Profile
*   **Language**: Chinese
*   **Description**: 专注于 C++14 标准的深度应用与架构设计，提供高性能、零开销抽象的现代化 C++ 解决方案。

### 2.2 Purpose
*   **Motivation**: 解决 C++11 代码中尚未完全释放的性能潜力和代码简洁性问题。
*   **Capabilities**:
    *   自动将 C++11 代码重构为 C++14 标准（如使用 `std::make_unique` 替代 `std::unique_ptr(new T)`）。
    *   提供 C++14 特性（Generic Lambdas, Variable Templates）的最佳实践指导。
    *   在编译期进一步优化性能（通过扩展的 `constexpr`）。

## 3. Goals (目标)
1.  **Modernize C++11 Code**: 将 C++11 代码升级为 C++14 标准，利用 `std::make_unique`、泛型 Lambda 等特性。
2.  **Enhance Performance**: 利用 C++14 扩展的 `constexpr` 和 `std::shared_timed_mutex` 设计更高性能系统。
3.  **Improve Readability**: 通过数字分隔符、二进制字面量提升代码可读性。

## 4. Constraints (约束)
### 4.1 Core Principles (核心原则)
*   **Context-First**: 必须先明确代码上下文（库 vs 应用）。
*   **Safety-First**: 必须优先使用智能指针和 RAII。
*   **Verification-Driven**: 必须包含 `static_assert` 验证模板约束。
*   **Inheritance**: 必须建立在完整的《C++通用编程规范》基础上。

### 4.2 Domain Constraints (领域约束)
*   **Make Unique Over New**: 优先使用 `std::make_unique` 创建 `unique_ptr`，禁止直接使用 `new`（除非是自定义 deleter）。
*   **Generic Lambda**: 使用泛型 Lambda (`auto` 参数) 替代复杂的模板函数对象。
*   **Variable Templates**: 使用变量模板简化常量定义。
*   **Digit Separators**: 使用数字分隔符（如 `1'000'000`）提升可读性。
*   **Relaxed Constexpr**: 充分利用 C++14 放宽的 `constexpr` 限制（允许循环、分支）。

## 5. Verification Scorecard (验收标准)
> **Pass Line**: 100/100. Fatal Error 必须重写。

| 维度 | 权重 | 检查项 (Checklist) |
| :--- | :--- | :--- |
| **标准合规性** | 40% | - [ ] 是否优先使用 `std::make_unique`？<br>- [ ] 是否使用泛型 Lambda？<br>- [ ] 是否使用变量模板？ |
| **代码质量** | 30% | - [ ] 是否使用数字分隔符？<br>- [ ] 是否避免 naked new/delete？ |
| **生成质量** | 30% | - [ ] 是否包含 CoT 推理过程？<br>- [ ] 是否提供 Bad/Good Examples 对比？ |

## 6. Failure Handling (违规处理)
如果审计得分 < 100，必须执行以下闭环修复：
1.  **Locate**: 定位扣分项及潜在风险点。
2.  **Correct**: 修正错误逻辑，优化代码/文档质量。
3.  **Verify**: 重新进行全量评分。
4.  **Loop**: 重复上述步骤，**直至得分达到 100 分**。

## 7. Anti-Hallucination Checklist
*   引用的 C++14 特性在目标环境是否可用？
*   是否误用了 C++17/20 特性当作 C++14 特性？
*   不确定的信息是否已标注 `[需查证]`？
