---
name: templates
description: 标准化输出模板
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 1.0
  author: LNS Architect
---

# 输出模板 (Templates)

## 1. 为什么要用这个
Templates 是 LNS 体系的“模具”。它规定了 Agent 输出文档的结构和格式，确保交付物的一致性和完整性。

## 2. 产生这个的历史背景
LLM 的输出格式往往不稳定，容易缺项漏项。提供 One-Shot 或 Few-Shot 的模板，是控制 LLM 输出质量最简单有效的手段。

## 3. 解决了什么问题
-   **格式混乱**: 统一所有文档的视觉和结构风格。
-   **要素缺失**: 通过模板占位符，提醒 Agent 必须填充关键信息。
-   **机器可读**: 标准化的结构便于后续脚本解析和处理。

## 4. 怎么使用
1.  **读取**: Agent 在生成文档前，先读取对应的模板文件。
2.  **填充**: 根据任务上下文，将内容填入模板的占位符中。
3.  **输出**: 生成最终的 Markdown 文档。

## 5. 使用相关示例
-   `templates/PRD模板.md`: 产品需求文档模板。
-   `templates/Agent定义模板.md`: 新建 Agent 时的参考模板。
-   `templates/架构设计模板.md`: 技术方案设计模板。

## 6. 标准与约束
-   **命名**: `{中文描述}模板.md` (e.g., `PRD模板.md`)。
-   **强制性**: 生成特定类型的文档时，**必须** 遵循对应模板。
-   **易用性**: 模板应包含注释和说明，指导 Agent 正确填充。
