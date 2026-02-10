---
name: swarms
description: 智能体蜂群组织
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 1.0
  author: LNS Architect
---

# 智能体蜂群 (Swarms)

## 1. 为什么要用这个
单体 Agent 能力有限，Swarms 通过组织多个专用 Agent 协作，涌现出解决复杂系统性问题的能力。它是 LNS 体系的“组织架构”。

## 2. 产生这个的历史背景
面对复杂的软件工程任务（如重构整个代码库），单一 Agent 容易上下文溢出或顾此失彼。借鉴人类公司的组织形式，多 Agent 协作 (Multi-Agent Collaboration) 成为必然。

## 3. 解决了什么问题
-   **复杂性分解**: 将大任务拆解为小任务，分发给不同专长的 Agent。
-   **自我纠错**: 通过 Reviewer Agent 和 Doer Agent 的对抗/协作，提高产出质量。
-   **动态适应**: Router Agent 可以根据任务类型动态组建团队。

## 4. 怎么使用
1.  **组建**: 创建 `{swarm-name}/` 目录。
2.  **定义**: 编写 Swarm 配置文件，定义包含哪些 Agent、通信拓扑 (Mesh/Star) 和路由逻辑。
3.  **运行**: 启动 Swarm 入口，提交任务。

## 5. 使用相关示例
**目录**: `swarms/dev-team/`
-   **Manager**: `product-manager-agent` (拆解需求)
-   **Tech Lead**: `architect-agent` (设计方案)
-   **Engineer**: `coder-agent` (编写代码)
-   **QA**: `test-agent` (编写测试)
**流程**: Manager -> Tech Lead -> Engineer <-> QA

## 6. 标准与约束
-   **命名**: `{swarm-name}/` (e.g., `dev-team/`, `maintenance-squad/`)。
-   **去中心化**: 鼓励 Agent 间的自主交互，避免单点瓶颈。
-   **通信协议**: 明确 Agent 间的消息格式和交接标准 (Handoffs)。
