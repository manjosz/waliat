# Reference: C++14 Audit Philosophy

## 1.1 文档设计目标
#### 🎯 核心使命
**阐述 C++14 审计的核心理念与边界。**

## 2. Audit Philosophy
- **Standard-First**: 审计依据必须是 ISO C++14 标准，而非个人喜好。
- **Context-Aware**: 审计时需区分 Legacy Code (遗留代码) 和 New Code (新代码)。对遗留代码可适当放宽 P2 级规则。

## 3. C++14 Specifics
- **Smart Pointers**: `make_unique` 是必查项。
- **Constexpr**: C++14 的 constexpr 函数允许更多逻辑（循环、分支），审计时应鼓励将运行时计算移至编译期。
