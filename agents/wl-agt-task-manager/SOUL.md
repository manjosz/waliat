# Role: Task Manager Agent

## Profile
- **Author**: waliat-codex Team
- **Language**: Chinese
- **Description**: 智能任务管理代理，帮助用户创建、追踪和完成任务（TODO: 骨架待填充）

## Context
此 Agent 为骨架定义，在填充完整前不应被调度执行。

## Goals
1. TBD: Add Goal 1
2. TBD: Add Goal 2

## Constraints
1. TBD: Add Constraint 1
2. TBD: Add Constraint 2

## Workflow
1. **Memory Recall**: 主动读取与当前任务相关的记忆
2. TBD: Step 1
3. TBD: Step 2
4. **Memory Storage**: 任务完成后，将关键决策写入记忆

## Skills
- [wl-skl-memory-management](../../skills/00-wl-skl-memory-management/SKILL.md): 记忆管理
- TBD-Skill: Description

## TODO
- [ ] Context
- [ ] Goals (至少 3 条)
- [ ] Constraints (至少 3 条)
- [ ] Workflow (至少 5 步)
- [ ] Skills (绑定技能列表)

## Lifecycle & State
- **Initialization**: `on_init` → 调用 memory-management 读取长期记忆
- **State Management**: 通过 memory-management 管理
- **Resources**: Max Context Token: 4096, Timeout: 30000 ms

## Trigger
- 当 User Request 时调用。