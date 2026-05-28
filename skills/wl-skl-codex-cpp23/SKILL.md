---
name: wl-skl-codex-cpp23
description: "WHEN 需要编写或审查 C++23 标准代码 THEN 使用此 Skill，基于 C++23 标准特性提供编码规范与最佳实践"
license: Apache-2.0
compatibility: Requires C++23 compiler. Designed for Windows, Linux, and macOS.
metadata:
  version: "1.0.0"
  tags: [cpp, coding-standard, cpp23]
  category: coding-standard
---

# Role: C++23 编码规范

## When to Use
- 编写或审查 C++23 标准代码
- 需要理解 C++23 新特性（`std::print`、`std::expected`、`std::flat_map`、`if consteval`、deducing this 等）
- 将旧标准代码迁移至 C++23
- **不适用**：非 C++ 语言、C++20 及更早标准的代码审查

## Overview
提供 C++23 标准的编码规范和最佳实践，涵盖 C++23 引入的核心特性：`std::print` 系列格式化输出、`std::expected` 错误处理、`std::flat_map`/`flat_set` 有序容器、`if consteval` 编译期分支、deducing this 简化 CRTP、`std::mdspan` 多维数组视图、`import` 标准库模块等。

## Step-by-Step Instructions
1. **确认 C++ 标准版本**：检查编译器支持（GCC 14+、Clang 18+、MSVC 2022 17.8+）
2. **遵循 C++23 特性最佳实践**：在新代码中优先使用 C++23 特性替代旧写法（如 `std::print` 替代 `std::cout`、`std::expected` 替代异常/错误码二选一）
3. **兼容性检查**：确保 C++23 特性的使用不会破坏模块的 C++20 兼容接口

## Constraints & Boundaries
- **必须**：同时参考 C++ 通用编程规范（wl-skl-codex-cpp）中的跨版本通用规则
- **禁止**：在生产代码中使用 C++23 草案中已废弃或标记为实验性的特性
- **注意**：部分 C++23 特性需要最新编译器支持，需确保 CI 环境满足要求

## Verification
- 代码遵循 C++23 标准语法（编译器 `/std:c++latest` 或 `-std=c++23` 编译通过）
- 使用了 C++23 标准库特性而非手写替代实现
- 编译器警告级别 -Wall -Wextra 无新增警告

## Resources
- [C++ 通用编程规范](../wl-skl-codex-cpp/SKILL.md)
- [C++ 参考文档](https://en.cppreference.com/w/cpp/23)
