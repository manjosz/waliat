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
| **精排架构** | 支持 Cross-Encoder 精排结果优化 | `search(rerank=True)` |
| **记忆图谱** | 建立记忆间的有向带权关联 | `associate()`, `get_associations()` |
| **离线 AI** | 确定性离线语义嵌入生成 | `LocalEmbedding` |
| **多 Agent 隔离** | 每个 Agent 拥有独立的记忆空间 | `agent_id` 参数 |

> [!IMPORTANT]
> 详细的触发场景（USER_EXPLICIT, AUTO_INFER 等）以及精确的判断逻辑见：
> [记忆体-触发条件规范.md](references/记忆体-触发条件规范.md)

---

## Workflow

### 1. 环境安装（一次性）

```bash
# 进入安装目录
cd setup

# 安装 PostgreSQL + pgvector
python setup.py

# 验证安装 (从项目根目录)
python setup/scripts/verify_installation.py
```

### 2. Agent 记忆初始化

```python
from skills.skl_agents_memory.scripts.init_agent_memory import init_agent_memory

# 初始化当前 Agent 的记忆体
init_agent_memory(agent_id="agt-wali-lns-gaga")
```

### 3. 记忆操作

所有 CRUD 操作必须遵循触发条件规范。调用前请先判断是否满足触发条件。

#### 创建记忆（CREATE）

```python
from skills.skl_agents_memory.scripts.memory_manager import MemoryManager

memory = MemoryManager(agent_id="agt-wali-lns-gaga")

# 创建记忆 - 仅当满足触发条件时执行
# 触发条件：用户明确要求记住/ 长期偏好 / 项目上下文 / Agent 策略判断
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

# 语义搜索（增强版：混合过滤 + 精排）
results = memory.search(
    query_text="用户叫什么名字",
    tags=["用户"],
    memory_type="semantic",
    min_importance=0.6,
    rerank=True,
    top_k=5
)
```

#### 更新记忆（UPDATE）

```python
# 更新记忆 - 覆盖原有值
# 触发条件：用户明确更正 / 偏好变化
memory.remember(
    key="用户姓名",
    value={"姓名": "李四"},  # 张三 → 李四
    tags=["用户", "身份"],
    trigger_type="USER_EXPLICIT",
    trigger_reason="用户更正姓名信息"
)
```

#### 删除记忆（DELETE）

```python
# 删除记忆 - 仅当满足触发条件时执行
# 触发条件：用户显式删除 / TTL 到期 / 审计策略
memory.forget(
    key="用户姓名",
    trigger_type="USER_EXPLICIT",
    trigger_reason="用户要求删除"
)
```

---

## Configuration

### 环境变量

| 变量 | 说明 | 默认值 |
|:---|:---|:---|
| `PG_HOST` | PostgreSQL 主机 | localhost |
| `PG_PORT` | PostgreSQL 端口 | 5432 |
| `PG_DATABASE` | 数据库名称 | agent_memory |
| `PG_USER` | 数据库用户 | postgres |
| `PG_PASSWORD` | 数据库密码 | postgres |

> [!NOTE]
> 详细的连接池、三级缓存（L1/L2/L3）设计见：
> [记忆体-Python架构设计.md](references/记忆体-Python架构设计.md)

---

## 文档体系

### 核心规范文档

| 文档 | 描述 | SSOT |
|:---|:---|:---|
| [references/记忆体-设计规范与实现标准.md](references/记忆体-设计规范与实现标准.md) | 架构、数据模型、存储后端 | ✅ 是 |
| [references/记忆体-触发条件规范.md](references/记忆体-触发条件规范.md) | CRUD 触发条件、索引设计 | ✅ 是 |
| [references/记忆体-数据库设计标准.md](references/记忆体-数据库设计标准.md) | 数据库 Schema 设计 | ✅ 是 |
| [references/记忆体-Python架构设计.md](references/记忆体-Python架构设计.md) | Python 代码架构 | ✅ 是 |
| [references/记忆体-智能记忆强化.md](references/记忆体-智能记忆强化.md) | 记忆强化算法 | ✅ 是 |
| [references/运维标准/备份与恢复标准.md](references/运维标准/备份与恢复标准.md) | 备份恢复流程 | ✅ 是 |
| [setup/docs/INSTALLATION_STANDARD.md](setup/docs/INSTALLATION_STANDARD.md) | 安装配置标准 | ✅ 是 |

### 脚本与文档分离原则

- ✅ 所有脚本独立存放（`scripts/`, `setup/scripts/`）
- ✅ 文档中仅以引用方式指向脚本
- ✅ 脚本中不嵌入文档内容
- ✅ 文档路径使用相对路径引用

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

### 版本历史

| 版本 | 日期 | 变更 |
|:---|:---|:---|
| 3.1.0 | 2026-02-13 | 终级对齐：全栈版本同步 (v3.1.0)、DB-First 初始化、工业级 Rerank 架构、跨平台路径鲁棒性强化 |
| 2.2.0 | 2026-02-13 | 工业级抛光：HNSW 标准化、混合检索、Rerank 架构、PgVectorScale 推荐 |
| 2.1.0 | 2026-02-13 | 满分强化：跨平台并发锁、记忆图谱、确定性离线嵌入、自动维护接口 |
| 2.0.0 | 2026-02-12 | 企业级重构，引入三级缓存 |
| 1.0.0 | 2026-02-11 | 初始版本 |
