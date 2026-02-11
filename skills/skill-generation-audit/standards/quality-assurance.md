# SKILL Quality Assurance Guidelines (质量保障指南)

## 1.1 文档设计目标
#### 🎯 核心使命
**定义验证 SKILL 有效性的标准流程，确保其能引导大模型生成高质量内容。**

## 2. Quality Verification Process (质量验证流程)

### 2.1 Prompt Effectiveness Testing (提示词有效性测试)
仅通过静态审计（Static Audit）是不够的，必须进行动态验证（Dynamic Verification）。

#### ✅ Verification Checklist
- [ ] **Ambiguity Test**: 输入模糊指令，检查 SKILL 是否能主动澄清或拒绝，而非产生幻觉。
- [ ] **Edge Case Test**: 输入边界条件（如空文件、超大文件、非标格式），检查 SKILL 的鲁棒性。
- [ ] **Reasoning Test**: 检查 SKILL 输出的 "Reasoning" 或 "Analysis" 部分是否逻辑严密，而非简单的模板填充。

### 2.2 Few-Shot Example Quality (示例质量)
示例是模型学习的最佳途径。

#### ❌ Common Pitfalls (常见陷阱)
- **Trivial Examples**: 示例过于简单，无法覆盖真实世界的复杂性。
- **Inconsistent Examples**: 示例代码风格与规则描述不一致。
- **Outdated Examples**: 示例使用了已废弃的 API。

#### ✅ Best Practices (最佳实践)
- **Real-World Complexity**: 示例应源自真实项目代码。
- **Commented Rationale**: 在示例代码中添加注释，解释 *为什么* 这样做是正确的。

### 2.3 CoT (Chain of Thought) Design (思维链设计)
SKILL 必须引导模型展示思考过程。

#### ❌ Bad Pattern
直接给出结果：
> "File `main.cpp` is invalid."

#### ✅ Good Pattern
展示推导过程：
> "Analyzing `main.cpp`...
> 1. Checking include headers... Found `<iostream>` (Allowed).
> 2. Checking memory usage... Found `new int[10]` (Violation of RULE-MEM-001).
> Conclusion: File is invalid due to raw memory allocation."

## 3. Continuous Improvement (持续改进)
- **Feedback Mechanism**: 收集用户对 SKILL 生成内容的反馈（Thumbs up/down）。
- **Bad Case Analysis**: 对每一次生成质量不达标的 Case 进行复盘，更新 `Bad Examples`。
