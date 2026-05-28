---
name: wl-skl-codex-cpp26
description: "WHEN 需要编写或审查 C++26 标准代码 THEN 使用此 Skill，基于 C++26 标准特性提供编码规范与最佳实践"
license: Apache-2.0
compatibility: Requires C++26 compiler. Designed for Windows, Linux, and macOS.
metadata:
  version: "1.0.0"
  tags: [cpp, coding-standard, cpp26]
  category: coding-standard
---

# Role: C++26 编码规范

## When to Use
- 编写或审查 C++26 标准代码
- 需要了解 C++26 新特性（`std::dynarray` 回归、`std::execution` 并行算法、契约编程、反射提案进展）
- 关注最新 C++ 标准化进程
- **不适用**：非 C++ 语言；C++23 及更早标准的代码审查

## Overview
提供 C++26 标准的编码规范和最佳实践。C++26 是 C++23 的下一个次要版本，主要引入特性包括：`std::dynarray` 的回归改进、`std::execution` 并行算法正式标准化、契约编程（Contracts）的可能落地、静态反射提案的阶段性成果，以及更多标准库增强。

## Step-by-Step Instructions
1. **确认 C++ 标准版本**：检查编译器支持（GCC 15+、Clang 19+、MSVC 2022 17.12+）
2. **关注标准化进程**：跟踪 WG21 会议决议，了解已投票纳入 C++26 的特性
3. **渐进式采用**：对于 C++26 独特特性，优先在独立模块中试用，不阻塞主线 C++23 代码的编译

## Constraints & Boundaries
- **必须**：同时参考 C++ 通用编程规范（wl-skl-codex-cpp）中的跨版本通用规则
- **注意**：C++26 部分特性仍处于草案阶段，编译器实现可能不完整或行为有差异
- **禁止**：在需要广泛兼容的生产环境中使用 C++26 仅支持特性

## Verification
- 代码遵循 C++26 标准语法（编译器 `/std:c++latest` 编译通过，且不依赖 C++26 前置实验特性）
- 使用的 C++26 特性已在至少两个主流编译器中实现

## Resources
- [C++ 通用编程规范](../wl-skl-codex-cpp/SKILL.md)
- [C++ 参考文档](https://en.cppreference.com/w/cpp/26)
