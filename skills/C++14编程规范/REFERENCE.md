# Reference: C++14 Quality Assurance

## 1.1 文档设计目标
#### 🎯 核心使命
**提供 C++14 规范的背景知识、设计原理与质量验证方法。**

## 2. Why C++14?
C++14 是 C++11 的一次重要完善（"Completing C++11"），填补了许多 C++11 的疏漏。
- **std::make_unique**: 补全了 `make_shared` 的遗憾。
- **Generic Lambdas**: 让 Lambda 真正具备了模板的能力。
- **constexpr**: 大幅放宽了 constexpr 函数的限制（允许局部变量、循环等）。

## 3. Anti-Hallucination Strategy
- **Version Check**: 始终验证编译器标志 `-std=c++14`。
- **Feature Availability**: 不要假设所有 C++14 编译器都支持完整特性（如 N3652 Relaxed Constexpr 在早期 Clang 中支持不全）。
