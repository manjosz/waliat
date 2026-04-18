# 原子技能 (Skills)

## 1. 为什么要用这个
Skills 是 Agent 的“手”和“工具箱”。通过将通用能力（如搜索、文件操作、Git 操作）封装为原子技能，避免了重复造轮子，并确保了工具执行的安全性和规范性。

## 2. 产生这个的历史背景
Agent 需要与外部世界交互，直接生成代码执行存在安全风险且不稳定。将常用操作封装为经过测试的 Skill，是 Tool Use 范式的最佳实践。

## 3. 解决了什么问题
-   **安全性**: 限制 Agent 只能调用白名单内的 Skill，防止危险操作。
-   **稳定性**: Skill 经过封装和测试，比 Agent 临场生成的代码更可靠。
-   **复用性**: 一个 Skill 可被多个 Agent 共享。

## 4. 怎么使用

1. **开发**: 使用 [skill-creator](../skill-creator/SKILL.md) 初始化符合标准的新 Skill。
2. **审计**: 使用 [llm-output-quality-auditor](../llm-output-quality-auditor/SKILL.md) 快速审计或 [llm-output-quality-auditor-full](../llm-output-quality-auditor-full/SKILL.md) 正式审计。
3. **调用**: Agent 在执行过程中根据意图自动调用 Skill。

## 5. 核心 Skills

| Skill | 功能 | 标准 |
|:---|:---|:---|
| [skill-creator](./skill-creator/) | 创建、审计、升级 Skill | [skill-protocol.md](./skill-creator/references/skill-protocol.md) |
| [llm-output-quality-auditor](./llm-output-quality-auditor/) | 快速审计（60分及格） | [llm-artifact-audit-standard.md](./llm-output-quality-auditor/references/llm-artifact-audit-standard.md) |
| [llm-output-quality-auditor-full](./llm-output-quality-auditor-full/) | 正式审计（85分及格） | [llm-artifact-audit-full.md](./llm-output-quality-auditor-full/references/llm-artifact-audit-full.md) |
