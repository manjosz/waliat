# Quality Assurance: C++14 Programming Standard

## 1. Overview
本文档定义了《C++14编程规范》的质量保障流程，确保大模型生成的代码符合 C++14 标准且高质量。

## 2. QA Dimensions (质量维度)

### 2.1 Correctness (正确性) - P0
- **Syntax Check**: 生成的代码必须能通过 C++14 编译器 (Clang 3.4+, GCC 4.9+, MSVC 2015) 编译。
- **Feature Usage**: 严禁使用 C++17/20 特性（如 `if constexpr`, `std::optional`）除非明确作为迁移目标。
- **Undefined Behavior**: 严禁引入 UB（如悬空引用、未初始化变量）。

### 2.2 Best Practices (最佳实践) - P1
- **Smart Pointers**: 必须使用 `std::make_unique` 替代 `new`。
- **Type Deduction**: 合理使用 `auto` 和 `decltype`，但在易混淆处应显式声明。
- **Modern Syntax**: 优先使用 Generic Lambdas, Variable Templates。

### 2.3 Performance (性能) - P1
- **Move Semantics**: 确保移动构造/赋值操作正确实现。
- **Constexpr**: 尽可能将计算移至编译期（利用 C++14 增强的 constexpr）。

## 3. Verification Process (验证流程)

### 3.1 Self-Check (自检)
每次生成代码后，必须执行以下自检：
1.  **Compilation Simulation**: 模拟编译器行为，检查语法错误。
2.  **Safety Scan**: 扫描是否存在 naked new/delete, raw pointers ownership。
3.  **Style Check**: 检查命名约定和格式。

### 3.2 Feedback Handling (反馈处理)
- 若用户反馈编译错误，必须立即记录为 "Critical Failure"，并生成修正后的代码。
- 修正时需明确指出 C++14 标准的具体条款。
