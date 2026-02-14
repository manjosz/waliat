---
name: skl-agents-memory
description: WHEN Agent 需要持久化记忆 THEN 使用本Skill 管理记忆存储、检索和语义搜索，支持多 Agent 记忆隔离
license: Apache-2.0
compatibility: LNS v3.0+
type: infrastructure
---

# 智能体记忆管理

## Overview

本 Skill 为 Agent 提供持久化记忆管理能力，支持记忆增删改查（CRUD）、语义搜索和多 Agent 记忆隔离。后端使用 PostgreSQL + pgvector。

## Capabilities

| 能力 | 描述 | API |
|:---|:---|:---|
| **记忆 CRUD** | 创建、读取、更新、删除记忆条目 | `remember()`, `recall()`, `forget()` |
| **混合搜索** | 支持标签/类型过滤的增强向量检索 | `search(tags=[], type=...)` |
| **记忆图谱** | 建立记忆间的有向带权关联 | `associate()`, `get_associations()` |
| **多 Agent 隔离** | 每个 Agent 拥有独立的记忆空间 | `agent_id` 参数 |
| **RAG 知识库** | 文档向量化存储与语义检索 | `RAGManager` |
| **自我进化** | 交互历史分析、记忆优化、能力成长 | `EvolutionEngine` |
| **Token 优化** | 上下文压缩、重要性排序、按需加载 | `TokenOptimizer` |

## 触发类型 SSOT

> [!IMPORTANT]
> **所有触发类型必须从以下枚举中选择，禁止使用枚举外的值！**
> 详情见: [references/DESIGN.md](references/DESIGN.md#6-触发条件规范)

| 触发类型 | 说明 | 优先级 | 代码示例 |
|:---|:---|:---:|:---|
| `USER_EXPLICIT` | 用户明确指令 | P0 | `trigger_type="USER_EXPLICIT"` |
| `USER_IMPLICIT` | 用户行为推断 | P1 | `trigger_type="USER_IMPLICIT"` |
| `AUTO_INFER` | Agent 自主判断 | P2 | `trigger_type="AUTO_INFER"` |
| `POLICY_TRIGGER` | 系统策略触发 | P2 | `trigger_type="POLICY_TRIGGER"` |

---

## Workflow

### 1. 环境安装（一次性）

> [!IMPORTANT]
> **安装必须是全自动的，不需要手动编译！**

```bash
# 进入安装目录
cd setup

# 安装 PostgreSQL + pgvector (全自动)
python setup.py

# 验证安装 (从项目根目录)
python setup/scripts/verify_installation.py
```

### 2. 记忆操作

所有 CRUD 操作必须遵循触发条件规范。调用前请先判断是否满足触发条件。

#### 创建记忆（CREATE）

```python
from skills.skl_agents_memory.scripts import MemoryManager

memory = MemoryManager(agent_id="agt-wali-lns-gaga")

# 创建记忆 - 仅当满足触发条件时执行
memory.remember(
    key="用户姓名",
    value={"姓名": "张三"},
    tags=["用户", "身份"],
    trigger_type="USER_EXPLICIT",
    trigger_reason="用户明确要求记住"
)
```

#### 查询记忆（READ）

```python
# 精确查询
result = memory.recall("用户姓名")
print(result)  # {"姓名": "张三"}

# 条件查询
results = memory.query(
    tags=["用户"],
    limit=10
)

# 语义搜索
results = memory.search(
    query_text="用户叫什么名字",
    tags=["用户"],
    top_k=5
)
```

#### 更新记忆（UPDATE）

```python
# 更新记忆 - 覆盖原有值
memory.remember(
    key="用户姓名",
    value={"姓名": "李四"},
    tags=["用户", "身份"],
    trigger_type="USER_EXPLICIT",
    trigger_reason="用户更正姓名信息"
)
```

#### 删除记忆（DELETE）

```python
# 删除记忆 - 仅当满足触发条件时执行
memory.forget(
    key="用户姓名",
    trigger_type="USER_EXPLICIT",
    trigger_reason="用户要求删除"
)
```

---

## 高级功能

### RAG 知识库

```python
from skills.skl_agents_memory.scripts import RAGManager

rag = RAGManager(agent_id="agt-wali-lns-gaga")

# 添加文档
doc_id = rag.add_document("path/to/document.md")

# 语义检索
results = rag.search("查询内容", top_k=5)
```

### 自我进化引擎

```python
from skills.skl_agents_memory.scripts import EvolutionEngine

evolution = EvolutionEngine()

# 记录交互事件
evolution.record_event(
    agent_id="agt-wali-lns-gaga",
    event_type="task_complete",
    event_data={"task": "xxx"},
    success=True
)

# 分析历史
analysis = evolution.analyze_history("agt-wali-lns-gaga", days=30)

# 获取成长报告
growth = evolution.get_growth_report("agt-wali-lns-gaga")
```

### Token 优化器

```python
from skills.skl_agents_memory.scripts import TokenOptimizer

optimizer = TokenOptimizer(token_budget=4000)

# 获取上下文记忆（智能选取）
context = optimizer.get_contextual_memories("agt-wali-lns-gaga", budget=4000)

# 获取热点记忆
hot = optimizer.get_hot_memories("agt-wali-lns-gaga", hours=24)
```

---

## Configuration

### 环境变量

| 变量 | 说明 | 默认值 |
|:---|:---|:---|
| `PG_HOST` | PostgreSQL 主机 | localhost |
| `PG_PORT` | PostgreSQL 端口 | 5432 |
| `PG_DATABASE` | 数据库名称 | wali-agents-memory |
| `PG_USER` | 数据库用户 | postgres |
| `PG_PASSWORD` | 数据库密码 | (空) |

---

## 文档体系

| 文档 | 描述 |
|:---|:---|
| [references/DESIGN.md](references/DESIGN.md) | 设计文档（架构、数据模型、触发条件、强化算法） |
| [references/OPERATIONS.md](references/OPERATIONS.md) | 运维文档（监控、备份、恢复） |
| [setup/docs/INSTALLATION_STANDARD.md](setup/docs/INSTALLATION_STANDARD.md) | 安装配置标准 |

---

## 性能指标

| 指标 | 目标值 | 说明 |
|:---|:---|:---|
| **查询延迟** | < 10ms | L1 缓存命中 |
| **查询延迟** | < 50ms | L2 缓存命中 |
| **查询延迟** | < 100ms | 数据库查询 |
| **向量搜索** | < 200ms | 10000 条向量 |
| **并发连接** | 20 | 最大连接数 |

---

## API Reference

### MemoryManager

| 方法 | 说明 | 参数 |
|:---|:---|:---|
| `remember(key, value, **kwargs)` | 创建/更新记忆 | key, value, tags, importance, trigger_type, trigger_reason |
| `recall(key)` | 精确查询 | key |
| `query(**kwargs)` | 条件查询 | tags, memory_type, min_importance, limit |
| `search(query_text, **kwargs)` | 语义搜索 | query_text, tags, top_k |
| `forget(key, **kwargs)` | 删除记忆 | key, trigger_type, trigger_reason |

### RAGManager

| 方法 | 说明 | 参数 |
|:---|:---|:---|
| `add_document(file_path, **kwargs)` | 添加文档 | file_path, metadata |
| `search(query, top_k)` | 语义检索 | query, top_k |
| `list_documents()` | 列出文档 | - |

### TokenOptimizer

| 方法 | 说明 | 参数 |
|:---|:---|:---|
| `get_contextual_memories(agent_id, budget)` | 获取上下文记忆 | agent_id, budget |
| `get_hot_memories(agent_id, hours)` | 获取热点记忆 | agent_id, hours |
| `estimate_tokens(text)` | 估算 token 数 | text |

### EvolutionEngine

| 方法 | 说明 | 参数 |
|:---|:---|:---|
| `record_event(agent_id, event_type, event_data, success)` | 记录事件 | agent_id, event_type, event_data, success |
| `analyze_history(agent_id, days)` | 分析历史 | agent_id, days |
| `get_growth_report(agent_id)` | 获取成长报告 | agent_id |
