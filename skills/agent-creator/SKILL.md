---
name: agent-creator
description: WHEN 需要创建、审计、优化或更新 Agent 时 THEN 调用此工具以确保符合 CBS-Agent 规范，强制创建标准文件夹结构和记忆体。
disabled: false
version: 2.0.0
---

# Agent 生成与审计器

## Overview
本 Skill 是 LNS 体系中 Agent 全生命周期管理的 SSOT 工具，确保所有 Agent 严格遵循 `CBS-Agent.md`，实现全生命周期管理、架构瘦身与记忆隔离。

**核心原则**: 无论 Agent 是否使用，**必须**创建所有规定的文件夹和记忆体。

## 强制规范 (Mandatory Requirements)

### 必须创建的文件夹结构 (Required Directory Structure)
无论 Agent 是否使用以下功能，**必须**创建以下文件夹：

```
agents/
└── AgentName/
    ├── README.md                 # Agent 说明文档
    ├── assets/                   # 资产目录（必须创建）
    │   ├── data/                 # 数据存储（必须创建）
    │   │   └── README.md
    │   └── examples/             # 示例文件（必须创建）
    │       └── README.md
    ├── prompts/                  # 提示词目录（必须创建）
    │   └── README.md
    ├── tests/                    # 测试目录（必须创建）
    │   └── README.md
    ├── references/               # 参考资料（必须创建）
    │   └── README.md
    ├── scripts/                  # 脚本文件（必须创建）
    │   └── README.md
    └── memory/                   # 记忆体目录（必须创建）
        ├── short-term/           # 短期记忆
        │   ├── README.md
        │   └── session.json
        ├── long-term/            # 长期记忆
        │   ├── README.md
        │   └── persistent.json
        └── context/              # 上下文记忆
            ├── README.md
            └── current.json
```

### 必须创建的记忆体 (Required Memory Structure)
每个 Agent **必须**拥有以下记忆体，即使不使用：

#### 短期记忆 (Short-term Memory)
- **用途**: 存储当前会话的临时信息
- **文件**: `memory/short-term/session.json`
- **内容模板**:
```json
{
  "agent_name": "Agent名称",
  "session_id": "会话ID",
  "created_at": "创建时间",
  "updated_at": "更新时间",
  "context": {},
  "temporary_data": {}
}
```

#### 长期记忆 (Long-term Memory)
- **用途**: 存储跨会话的持久化信息
- **文件**: `memory/long-term/persistent.json`
- **内容模板**:
```json
{
  "agent_name": "Agent名称",
  "version": "1.0.0",
  "created_at": "创建时间",
  "updated_at": "更新时间",
  "preferences": {},
  "learned_patterns": [],
  "historical_data": {}
}
```

#### 上下文记忆 (Context Memory)
- **用途**: 存储当前任务上下文
- **文件**: `memory/context/current.json`
- **内容模板**:
```json
{
  "agent_name": "Agent名称",
  "task_id": "任务ID",
  "started_at": "开始时间",
  "context_variables": {},
  "related_agents": [],
  "status": "active"
}
```

## Workflow
**决策树**:
1.  **创建新 Agent**:
    -   Action: 初始化目录结构和 `README.md`，**强制创建所有文件夹和记忆体**。
    -   Script: `python scripts/create_agent.py <agent-name>`
    -   Check: 验证所有强制文件夹和记忆体存在
2.  **审计现有 Agent**:
    -   Action: 运行自动化审计以检查合规性，包括文件夹和记忆体完整性。
    -   Script: `python scripts/audit_agent.py <agent-path>`
    -   Report: 输出缺失的文件夹和记忆体
3.  **优化/修复 Agent**:
    -   Action: 补充缺失的强制文件夹和记忆体。
    -   Script: `python scripts/fix_agent.py <agent-path>`
4.  **更新 Agent**:
    -   Action: 升级到最新规范版本，确保符合新的强制要求。
    -   Script: `python scripts/upgrade_agent.py <agent-path>`
5.  **CI/CD 检查**:
    -   Action: 在流水线中进行质量门禁，检查强制结构。
    -   Script: `python scripts/ci_check.py`

## Capabilities
| 场景 | 动作 | 资源/脚本 |
| :--- | :--- | :--- |
| **Create** | 生成新 Agent 骨架，强制创建所有文件夹和记忆体 | `scripts/create_agent.py` |
| **Audit** | 检查合规性，验证文件夹和记忆体完整性 | `scripts/audit_agent.py` |
| **Fix** | 修复缺失的文件夹和记忆体 | `scripts/fix_agent.py` |
| **Upgrade** | 升级到最新规范 | `scripts/upgrade_agent.py` |
| **CI/CD** | 批量质量门禁 | `scripts/ci_check.py` |

## Constraints
1.  **SSOT**: [CBS-Agent.md](../../rules/baselines/大模型规范/CBS-Agent.md) 是唯一权威。
2.  **Thin Agent**: 严禁 Agent 目录包含代码或数据。
3.  **Sibling Memory**: 记忆必须托管在 `../skills/` 下。
4.  **Mandatory Structure**: **无论是否使用，必须创建所有规定的文件夹和记忆体**。
5.  **No Exceptions**: 不允许以"不使用"为由省略任何强制文件夹或记忆体。

## Resources
-   **Standards**: [CBS-Agent.md](../../rules/baselines/大模型规范/CBS-Agent.md)
-   **Templates**: 内置于 scripts 或参考 [CBS-Agent.md](../../rules/baselines/大模型规范/CBS-Agent.md#L71)
-   **Scripts**: [scripts/README.md](scripts/README.md)

## Verification
使用 `scripts/audit_agent.py` 验证。评分 < 80 或存在 Critical/Blocker 问题视为失败。
-   **v2.0.0** (2026-02-11): 添加强制文件夹和记忆体规范。
-   **v1.0.0** (2026-02-10): Initial release supporting CBS-Agent.
