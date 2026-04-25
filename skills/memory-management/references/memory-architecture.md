# 记忆体架构设计

## 1. 设计理念

SoloPark Agent 采用三层记忆体架构，基于人类记忆的自然分层特性：

- **长期记忆 (long-term)**：存储核心使命、价值观、关键决策和经验教训
- **当前上下文 (context)**：存储当前任务信息和相关 Agent 协作关系
- **短期会话记忆 (short-term)**：存储会话过程中的临时信息和待处理事项

## 2. 目录结构

```
memory/
├── long-term/                     # 长期记忆
│   ├── persistent.json           # 顶层索引文件
│   ├── vision/                    # 战略愿景
│   │   └── README.md
│   ├── key_decisions/            # 关键决策
│   │   └── README.md
│   └── lessons_learned/          # 经验教训
│       └── README.md
│
├── context/                       # 当前上下文
│   ├── current.json             # 顶层索引文件
│   ├── current_task/             # 当前任务
│   │   └── README.md
│   └── related_agents/           # 相关 Agent
│       └── README.md
│
└── short-term/                   # 短期会话记忆
    ├── session.json              # 顶层索引文件
    ├── session_notes/            # 本次会话笔记
    │   └── README.md
    └── pending/                  # 待处理事项
        └── README.md
```

## 3. 设计优势

| 特性 | 说明 |
|------|------|
| **模块化** | 每类信息独立存储，便于单独更新和维护 |
| **可扩展** | 新增信息类型只需创建新子目录 |
| **可审计** | 关键决策单独记录，便于回溯 |
| **责任分离** | 长期/中期/短期分层清晰 |

## 4. 数据流转

记忆数据的流转遵循以下原则：

1. **短期 → 中期**：会话结束后，重要信息从 short-term 迁移到 context
2. **中期 → 长期**：任务完成后，关键信息从 context 迁移到 long-term
3. **长期 → 短期**：Agent 初始化时，核心信息从 long-term 加载到短期记忆

## 5. 记忆体详细规范

### 5.1 长期记忆 (long-term/)

#### 5.1.1 目录结构

```
long-term/
├── persistent.json           # 顶层索引
├── vision/                   # 战略愿景
│   └── README.md             # 以 Markdown 存储战略文档
├── key_decisions/            # 关键决策
│   └── README.md             # 决策记录列表
└── lessons_learned/          # 经验教训
    └── README.md             # 经验总结列表
```

#### 5.1.2 persistent.json - 顶层索引

```json
{
  "agent_name": "SoloPark-{角色名称}",
  "version": "2.0.0",
  "created_at": "YYYY-MM-DDTHH:mm:ss.sss",
  "updated_at": "YYYY-MM-DDTHH:mm:ss.sss",

  "summary": {
    "total_vision_statements": 0,
    "total_decisions": 0,
    "total_lessons": 0,
    "last_active": "YYYY-MM-DDTHH:mm:ss.sss"
  },

  "references": {
    "vision": "vision/README.md",
    "key_decisions": "key_decisions/README.md",
    "lessons_learned": "lessons_learned/README.md"
  }
}
```

#### 5.1.3 vision/ - 战略愿景

存放 Agent 的核心使命、长期目标、价值观念等战略性文档。

#### 5.1.4 key_decisions/ - 关键决策

记录不可逆转或影响重大的决策，供未来参考。

#### 5.1.5 lessons_learned/ - 经验教训

记录项目执行过程中的教训和成功经验。

### 5.2 当前上下文 (context/)

#### 5.2.1 目录结构

```
context/
├── current.json             # 顶层索引
├── current_task/            # 当前任务
│   └── README.md           # 任务详情
└── related_agents/          # 相关 Agent
    └── README.md           # Agent 关联信息
```

#### 5.2.2 current.json - 顶层索引

```json
{
  "agent_name": "SoloPark-{角色名称}",
  "task_id": "task_{timestamp}_{uuid}",
  "session_id": "session_{timestamp}_{uuid}",
  "version": "2.0.0",
  "created_at": "YYYY-MM-DDTHH:mm:ss.sss",
  "updated_at": "YYYY-MM-DDTHH:mm:ss.sss",

  "current_task_ref": "current_task/README.md",
  "related_agents_ref": "related_agents/README.md",

  "status": "active",
  "completion_percentage": 0
}
```

#### 5.2.3 current_task/ - 当前任务

存放当前任务的详细信息，包括任务概述、进度跟踪和下一步行动。

#### 5.2.4 related_agents/ - 相关 Agent

存放与当前任务相关的其他 Agent 信息，包括协作关系和历史。

### 5.3 短期会话记忆 (short-term/)

#### 5.3.1 目录结构

```
short-term/
├── session.json             # 顶层索引
├── session_notes/           # 本次会话笔记
│   └── README.md           # 会话记录
└── pending/                 # 待处理事项
    └── README.md           # 待办列表
```

#### 5.3.2 session.json - 顶层索引

```json
{
  "agent_name": "SoloPark-{角色名称}",
  "session_id": "session_{timestamp}_{uuid}",
  "parent_task_id": "task_{parent_timestamp}_{uuid}",
  "version": "2.0.0",
  "started_at": "YYYY-MM-DDTHH:mm:ss.sss",
  "ended_at": null,

  "session_notes_ref": "session_notes/README.md",
  "pending_ref": "pending/README.md",

  "status": "active",

  "conversation_summary": {
    "total_turns": 0,
    "user_turns": 0,
    "agent_turns": 0
  }
}
```

#### 5.3.3 session_notes/ - 本次会话笔记

存放本次会话的对话历史、关键洞察和临时计算。

#### 5.3.4 pending/ - 待处理事项

存放当前会话的待处理事项，按优先级排序。

## 6. 操作指南

### 6.1 创建记忆体架构

使用 `create_memory_structure.py` 脚本创建标准的三层记忆体架构：

```bash
# 为特定 Agent 创建记忆体架构
python .walilns/skills/memory-management/scripts/create_memory_structure.py --agent-name "SoloPark-高级架构师"

# 指定自定义路径
python .walilns/skills/memory-management/scripts/create_memory_structure.py --agent-name "SoloPark-高级架构师" --path "custom/path/"
```

### 6.2 迁移记忆系统

使用 `migrate_memory.py` 脚本将旧的 MEMORY.md 文件迁移到新架构：

```bash
# 迁移旧记忆系统
python .walilns/skills/memory-management/scripts/migrate_memory.py --source "MEMORY.md" --target "memory/"
```

### 6.3 验证记忆系统

使用 `validate_memory.py` 脚本验证记忆系统的完整性：

```bash
# 验证记忆系统
python .walilns/skills/memory-management/scripts/validate_memory.py --path "memory/"
```

### 6.4 优化记忆系统

使用 `optimize_memory.py` 脚本优化记忆系统性能：

```bash
# 优化记忆系统
python .walilns/skills/memory-management/scripts/optimize_memory.py --path "memory/"
```

## 7. 版本兼容性

| 版本 | 特性 | 兼容性 |
|------|------|--------|
| 1.0.0 | 基础记忆体架构 | 不兼容 |
| 2.0.0 | 三层记忆体架构 | 向后兼容 |

## 8. 未来规划

1. **自动化记忆管理**：开发自动记忆管理工具
2. **智能记忆检索**：实现基于语义的记忆检索
3. **记忆关联分析**：分析记忆之间的关联关系
4. **记忆可视化**：提供记忆内容的可视化展示