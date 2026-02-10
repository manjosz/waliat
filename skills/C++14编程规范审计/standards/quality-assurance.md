# Quality Assurance: C++14 Programming Audit

## 1. Overview
本文档定义了《C++14编程规范审计》的质量保障流程，确保审计结果准确、客观、建设性。

## 2. QA Dimensions (质量维度)

### 2.1 Accuracy (准确性) - P0
- **No False Positives**: 严禁将合法的 C++14 代码标记为错误（例如：C++14 允许 constexpr 函数包含循环，不应报错）。
- **No Hallucinations**: 严禁引用不存在的 C++14 特性或标准条款。
- **Version Awareness**: 明确区分 C++11 vs C++14 的差异（如 `std::make_unique` 仅在 C++14 可用）。

### 2.2 Completeness (完整性) - P1
- **Coverage**: 必须覆盖所有关键文件和逻辑路径。
- **Explanation**: 每一项 Fail 必须附带明确的原因解释和标准引用。

### 2.3 Constructiveness (建设性) - P1
- **Actionable Advice**: 必须提供具体的修复代码或重构建议。
- **Educational Value**: 解释为何这样做更好（如："使用 `std::make_unique` 可以防止参数求值顺序导致的内存泄漏"）。

## 3. Verification Process (验证流程)

### 3.1 Audit the Auditor (审计自检)
在输出审计报告前，执行以下检查：
1.  **Citation Check**: 引用的规则 ID 是否存在于 `standards/audit-criteria.md`？
2.  **Code Verify**: 建议的修复代码是否符合 C++14 标准？
3.  **Tone Check**: 语气是否专业、客观？

### 3.2 Feedback Handling (反馈处理)
- 若用户质疑审计结果，需重新查阅 ISO C++14 标准文档进行核实。
- 若确认误报，必须更新 `standards/audit-criteria.md` 中的 Edge Case 说明。
