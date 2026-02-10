---
name: agents
description: 存放 Agent 定义与系统提示词
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 1.0
  author: LNS Architect
---

# 智能体 (Agents)

## 1. 为什么要用这个
Agent 是 LNS 体系的决策中枢与执行主体。将 Agent 定义标准化、文档化，是实现“人机协作”向“机机协作”进化的基础。

## 2. 产生这个的历史背景
在早期 LLM 应用中，Prompt 散落在代码各处，角色定义模糊，导致 Agent 行为不可控、难以复用，且无法进行版本管理。

## 3. 解决了什么问题
-   **角色漂移**: 通过明确的 Profile 和 Constraints，锁定 Agent 的行为边界。
-   **复用性差**: 标准化的 Agent 定义文件可被不同 Workflow 和 Swarm 调用。
-   **黑盒化**: 将 Prompt Engineering 显性化为文档，便于人类审计与优化。

## 4. 怎么使用
1.  **新建**: 复制 `templates/Agent定义模板.md` (如有) 或参照示例创建 `{agent-name}-agent.md`。
2.  **定义**: 填充 Role, Goals, Constraints, Skills 等核心要素。
3.  **引用**: 在 Swarm 或 Workflow 中通过文件名引用该 Agent。

## 5. 使用相关示例
**文件名**: `prompt-manager-agent.md`
```markdown
# Role: Prompt Manager
## Profile
- Author: LNS Team
- Version: 1.0
- Language: English/Chinese

## Goals
1. Optimize user prompts for clarity.
2. Ensure adherence to LNS standards.

## Constraints
- Never hallucinate constraints.
- Always output in Markdown.
```

## 6. 标准与约束
-   **命名**: `{agent-name}-agent.md` (e.g., `code-review-agent.md`)。
-   **单一职责**: 每个 Agent 专注解决一类特定问题。
-   **引用标准**: 必须遵循 `rules/baselines/` 中的 CBS 标准。
-   **禁止**: 不包含具体业务代码，代码应放在 `scripts/` 或 `skills/` 中。
