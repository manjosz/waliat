---
name: workflows
description: 标准工作流定义
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 1.0
  author: LNS Architect
---

# 标准工作流 (Workflows)

## 1. 为什么要用这个
Workflows 定义了 LNS 体系中的“生产流水线”。它确保复杂任务能够按照既定的、最优的路径高效执行，减少人为错误和过程波动。

## 2. 产生这个的历史背景
在引入 Agent 之前，SOP (标准作业程序) 往往停留在纸面上，执行依赖人的自觉。Agent 时代，SOP 需要转化为机器可读的 DAG (有向无环图) 或流程脚本。

## 3. 解决了什么问题
-   **过程不可控**: 强制规定了任务的先后顺序和依赖关系。
-   **结果不可复现**: 确保同样的输入经过流程后，产出同样质量的结果。
-   **协作断层**: 定义了上下游环节的交付标准 (Input/Output)。

## 4. 怎么使用
1.  **定义**: 在本目录下创建 `{flow-name}/` 目录。
2.  **编排**: 编写流程定义文件 (如 `flow.yaml` 或 `README.md`)，描述步骤、涉及的 Agent 和检查点。
3.  **执行**: 由 Workflow Engine (或人工按步骤) 调度 Agent 执行。

## 5. 使用相关示例
**目录**: `workflows/release-flow/`
-   **Step 1**: Lint Check (调用 `rules/automation/lint_rules`)
-   **Step 2**: Unit Test (调用 `scripts/test_runner.py`)
-   **Step 3**: Build Artifact (调用 `skills/build-skill`)
-   **Step 4**: Generate Release Note (调用 `agents/release-agent`)

## 6. 标准与约束
-   **命名**: `{flow-name}/` (e.g., `release-flow/`, `code-review-flow/`)。
-   **确定性**: 流程步骤必须清晰明确，无歧义，最好是 DAG 结构。
-   **闭环**: 每个流程必须有明确的开始条件 (Trigger) 和结束条件 (Definition of Done)。
