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

## 6. 版本兼容性

| 版本 | 特性 | 兼容性 |
|------|------|--------|
| 1.0.0 | 基础记忆体架构 | 不兼容 |
| 2.0.0 | 三层记忆体架构 | 向后兼容 |

## 7. 未来规划

### 7.1 已完成功能

| 功能 | 状态 | 实现时间 | 影响与好处 | 依赖技术 |
|------|------|----------|------------|----------|
| **自动化记忆管理** | ✅ 已完成 | 2026-04 | 自动清理过期记忆、优化存储、备份和健康检查，减少人工维护成本 | Python 标准库、shutil、json |

### 7.2 当前可实现功能（推荐优先实现）

#### 7.2.1 智能记忆检索

| 项目 | 说明 |
|------|------|
| **影响与好处** | - 基于语义相似度的检索，提高记忆查找效率<br>- 支持同义词和上下文理解<br>- 智能排序返回最相关的记忆<br>- 支持模糊查询和拼写容错 |
| **依赖技术** | - 向量数据库（如 pgvector、Pinecone）<br>- 文本嵌入模型（如 Sentence-BERT、OpenAI Embeddings）<br>- 相似度算法（余弦相似度、欧氏距离） |
| **实现复杂度** | 中等 |
| **优先级** | P0 - 高 |

#### 7.2.2 记忆关联分析

| 项目 | 说明 |
|------|------|
| **影响与好处** | - 自动发现记忆之间的语义关联<br>- 构建知识图谱展示概念关系<br>- 发现相似经验和解决方案<br>- 支持基于关联的推理和推荐 |
| **依赖技术** | - 图数据库（如 Neo4j）<br>- 知识图谱构建技术<br>- 关系抽取算法 |
| **实现复杂度** | 较高 |
| **优先级** | P1 - 中高 |

### 7.3 中期规划

#### 7.3.1 记忆可视化

| 项目 | 说明 |
|------|------|
| **影响与好处** | - 知识图谱可视化展示<br>- 时间线视图展示记忆演变<br>- 分类统计和趋势分析图表<br>- 交互式探索界面 |
| **依赖技术** | - 前端可视化库（如 D3.js、ECharts）<br>- 图形渲染引擎<br>- Web 框架（如 Flask/Django） |
| **预期时间** | 3-6 个月 |
| **优先级** | P2 - 中 |

### 7.4 长期规划

#### 7.4.1 记忆推理引擎

| 项目 | 说明 |
|------|------|
| **影响与好处** | - 基于记忆内容进行逻辑推理<br>- 自动生成决策建议<br>- 预测未来趋势<br>- 智能问答系统 |
| **依赖技术** | - 大语言模型 API<br>- 推理引擎框架<br>- 提示工程技术 |
| **预期时间** | 6-12 个月 |
| **优先级** | P3 - 低 |

#### 7.4.2 多模态记忆支持

| 项目 | 说明 |
|------|------|
| **影响与好处** | - 支持图片、音频、视频等多种媒体类型<br>- 丰富记忆内容的表达形式<br>- 更好的信息检索和理解 |
| **依赖技术** | - 多模态嵌入模型<br>- 媒体处理库<br>- 向量数据库 |
| **预期时间** | 12+ 个月 |
| **优先级** | P4 - 最低 |

### 7.5 推荐实施路线图

```
阶段 1（1-2 周）：智能记忆检索
    ↓
阶段 2（2-3 周）：记忆关联分析
    ↓
阶段 3（3-4 周）：记忆可视化
    ↓
阶段 4（4-6 周）：记忆推理引擎
    ↓
阶段 5（长期）：多模态记忆支持
```

### 7.6 功能优先级排序

| 优先级 | 功能 | 理由 |
|--------|------|------|
| **P0** | 智能记忆检索 | 最直接提升用户体验，解决记忆查找效率问题 |
| **P1** | 记忆关联分析 | 增强知识发现能力，挖掘记忆价值 |
| **P2** | 记忆可视化 | 提升可理解性，便于人工审查和分析 |
| **P3** | 记忆推理引擎 | 实现高级智能功能，需要基础功能完善后再实施 |
| **P4** | 多模态记忆支持 | 扩展功能边界，根据实际需求决定是否实施 |