# skl-agents-memory 设计文档

**SSOT**: true

---

## 目录

- [1. 概述](#1-概述)
- [2. 存储后端标准](#2-存储后端标准)
- [3. 系统架构](#3-系统架构)
- [4. 数据模型](#4-数据模型)
- [5. 接口设计](#5-接口设计)
- [6. 触发条件规范](#6-触发条件规范)
- [7. 智能记忆强化](#7-智能记忆强化)
- [8. 一致性检查](#8-一致性检查)

---

## 1. 概述

### 1.1 文档目的

本文档是 Agent-Memory 系统的企业级标准，经专家讨论审核，确保：

| 目标 | 说明 |
|:---|:---|
| **长期记忆** | 跨会话持久化存储，不丢失 |
| **多 Agent 隔离** | 每个 Agent 独立记忆空间 |
| **越用越聪明** | 记忆强化与衰减机制 |
| **Token 优化** | 最少 token 携带最有价值记忆 |

### 1.2 核心问题解决

| 问题 | 解决方案 |
|:---|:---|
| **状态丢失** | 跨会话持久化存储 |
| **记忆混乱** | 分类管理（procedural/semantic/episodic/working） |
| **质量不可控** | 记忆强化与衰减机制 |
| **安全隐患** | 敏感信息处理规范 |
| **容量失控** | TTL + 智能淘汰机制 |
| **检索效率** | PostgreSQL + pgvector (HNSW) + 混合过滤 |

### 1.3 定位声明

**记忆体是一个跨 Agent 的基础设施子系统**，而非 Agent 的私有属性。

**关键原则**:
- Agent 是记忆体的**消费者**，而非**所有者**
- **每个 Agent 必须有独立的记忆命名空间**（强制）
- **所有 Agent 必须通过 `skl-agents-memory` Skill 访问记忆功能**（强制）

---

## 2. 存储后端标准

### 2.1 强制性要求

| 项目 | 标准 | 说明 |
|:---|:---|:---|
| **数据库** | PostgreSQL >= 18.0 | 推荐 18.x 系列最新稳定版 |
| **安装形式** | 便携版本 (Portable) | Windows x64 二进制压缩包 |
| **检索算法** | **HNSW** | 高并发下性能更优 |
| **Skill** | `skl-agents-memory` | 统一使用 Skill 管理记忆 |

### 2.2 技术栈版本

| 组件 | 版本 | 说明 |
|:---|:---|:---|
| PostgreSQL | 18.x | 关系型数据库 |
| pgvector | ≥ 0.8.0 | 向量扩展 (可选) |
| Python | 3.14+ | 运行时要求 |

### 2.3 禁止事项

| 禁止项 | 说明 |
|:---|:---|
| ❌ 使用 JSON 文件存储记忆 | 已废弃 |
| ❌ 使用 SQLite 等其他数据库 | 不支持 |
| ❌ 每个 Agent 自己管理记忆 | 必须统一通过 Skill 访问 |

---

## 3. 系统架构

### 3.1 整体架构

```
┌─────────────────────────────────────────────────────────────┐
│                      Agent Layer                            │
│   ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐       │
│   │ Agent A │  │ Agent B │  │ Agent C │  │ Agent N │       │
│   └────┬────┘  └────┬────┘  └────┬────┘  └────┬────┘       │
│        └────────────┴────────────┴────────────┘             │
│                           │                                  │
│              ┌────────────┴────────────┐                    │
│              │  skl-agents-memory     │                    │
│              │      (Skill)           │                    │
│              └───────────┬───────────┘                    │
└──────────────────────────┼─────────────────────────────────┘
                           │
              ┌────────────┴────────────┐
              │    MemoryManager        │
              │   (Facade Pattern)      │
              └───────────┬─────────────┘
         ┌────────────────┼────────────────┐
         │                │                │
   ┌─────┴─────┐    ┌─────┴─────┐    ┌─────┴─────┐
   │ L1 Cache  │    │ L2 Cache  │    │ L3 Cache   │
   │ (LRU)     │    │ (Redis)   │    │ (PostgreSQL│
   └───────────┘    └───────────┘    └───────────┘
```

### 3.2 缓存架构

| 层级 | 组件 | 命中率目标 | 淘汰策略 | 容量 | 状态 |
|:---|:---|:---|:---|:---|:---:|
| **L1** | Python 内存 (LRU Cache) | 60-70% | LRU | 1000 条 | ✅ 已实现 |
| **L2** | Redis (可选) | 80-90% | LRU + TTL | 10000 条 | 📋 规划中 |
| **L3** | PostgreSQL | 100% | TTL + 手动清理 | 无限制 | ✅ 已实现 |

### 3.3 核心组件

| 组件 | 文件 | 职责 |
|:---|:---|:---|
| **MemoryManager** | `memory_manager.py` | 门面类，统一入口 |
| **PostgreSQLBackend** | `backends/postgresql_backend.py` | PostgreSQL 存储 |
| **RAGManager** | `rag_manager.py` | RAG 知识库管理 |
| **TokenOptimizer** | `token_optimizer.py` | Token 优化 |
| **EvolutionEngine** | `evolution_engine.py` | 自我进化引擎 |
| **ReinforcementEngine** | `reinforcement_engine.py` | 记忆强化引擎 |
| **Infrastructure** | `infrastructure.py` | 缓存+连接池 |

### 3.4 设计模式

#### 3.4.1 Facade Pattern（门面模式）

```python
class MemoryManager:
    """门面类，隐藏复杂细节"""
    
    def __init__(self, agent_id: str, backend_type: str = None):
        self.backend: BaseBackend = self._create_backend(backend_type)
        self.cache = ThreeTierCache()
        self.reinforcement = MemoryReinforcementEngine()
    
    def remember(self, key: str, value: Any, **metadata) -> bool:
        """门面方法：写入记忆"""
        importance = self.reinforcement.evaluate_value(memory=metadata)
        result = self.backend.remember(agent_id=self.agent_id, key=key, 
                                        value=value, importance=importance, **metadata)
        if result:
            self.cache.set(self.agent_id, key, {'value': value, 'importance': importance})
        return result
    
    def recall(self, key: str) -> Optional[Any]:
        """门面方法：读取记忆（带缓存）"""
        cached = self.cache.get(self.agent_id, key)
        if cached:
            return cached['value']
        return self.backend.recall(agent_id=self.agent_id, key=key)
```

#### 3.4.2 Strategy Pattern（策略模式）

```python
class MemoryBackendFactory:
    """后端工厂，根据配置选择不同策略"""
    
    BACKENDS = {
        'postgresql': PostgreSQLBackend,
        'file': FileBackend,
    }
    
    @classmethod
    def create_backend(cls, backend_type: str) -> BaseBackend:
        backend_class = cls.BACKENDS.get(backend_type)
        if not backend_class:
            raise ValueError(f"Unsupported backend: {backend_type}")
        return backend_class()
```

---

## 4. 数据模型

### 4.1 核心表结构

```sql
CREATE TABLE IF NOT EXISTS agent_memories (
    -- 基础标识
    id              BIGSERIAL PRIMARY KEY,
    agent_id        VARCHAR(64) NOT NULL,
    memory_key      VARCHAR(512) NOT NULL,
    
    -- 记忆内容
    memory_value    JSONB NOT NULL,
    memory_type     VARCHAR(32) NOT NULL DEFAULT 'semantic',
    
    -- 元数据
    importance      FLOAT NOT NULL DEFAULT 0.5,
    tags            TEXT[] DEFAULT '{}',
    embedding       float8[],  -- 向量嵌入 (兼容模式)
    metadata        JSONB DEFAULT '{}',
    
    -- 生命周期
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at      TIMESTAMPTZ,
    
    -- 质量评估
    access_count    INTEGER NOT NULL DEFAULT 0,
    last_accessed_at TIMESTAMPTZ,
    
    -- 触发审计
    trigger_type    VARCHAR(32),
    trigger_reason  TEXT,
    
    -- 扩展字段
    session_id      VARCHAR(255),
    is_pinned       BOOLEAN DEFAULT FALSE,
    is_deleted      BOOLEAN DEFAULT FALSE,
    is_archived     BOOLEAN DEFAULT FALSE,
    version         INTEGER DEFAULT 1,
    source          VARCHAR(100),
    
    CONSTRAINT uk_agent_memory_key UNIQUE (agent_id, memory_key)
);
```

### 4.2 字段说明

| 字段名 | 类型 | 说明 |
|:---|:---|:---|
| `id` | BIGSERIAL | 自增主键 |
| `agent_id` | VARCHAR(64) | Agent 唯一标识 |
| `memory_key` | VARCHAR(512) | 记忆键名 |
| `memory_value` | JSONB | 记忆值（任意 JSON 数据） |
| `memory_type` | VARCHAR(32) | 记忆类型 |
| `importance` | FLOAT | 重要性评分（0.0-1.0） |
| `tags` | TEXT[] | 标签数组 |
| `embedding` | float8[] | 向量嵌入 |
| `metadata` | JSONB | 扩展元数据 |
| `trigger_type` | VARCHAR(32) | 触发类型 |
| `trigger_reason` | TEXT | 触发原因 |
| `session_id` | VARCHAR(255) | 会话标识 |
| `is_pinned` | BOOLEAN | 是否置顶 |
| `is_deleted` | BOOLEAN | 软删除标记 |
| `is_archived` | BOOLEAN | 归档标记 |
| `version` | INTEGER | 版本号 |
| `source` | VARCHAR(100) | 来源标识 |

### 4.3 记忆类型枚举

| 类型 | 标识符 | 说明 | 典型 TTL |
|:---|:---|:---|:---|
| **语义性** | `semantic` | 知识、事实、信息 | 永久 |
| **程序性** | `procedural` | 技能、流程、方法 | 永久 |
| **情景性** | `episodic` | 经历、对话、事件 | 30 天 |
| **工作性** | `working` | 当前任务上下文 | 会话结束 |

### 4.4 审计日志表

```sql
CREATE TABLE IF NOT EXISTS memory_access_logs (
    id              BIGSERIAL PRIMARY KEY,
    agent_id        VARCHAR(64) NOT NULL,
    memory_key      VARCHAR(512) NOT NULL,
    access_type     VARCHAR(32) NOT NULL,
    access_time     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    trigger_type    VARCHAR(32),
    trigger_reason  TEXT,
    query_context   JSONB,
    execution_time_ms FLOAT
);

CREATE INDEX IF NOT EXISTS idx_memory_access_logs_agent_time 
    ON memory_access_logs(agent_id, access_time DESC);
```

---

## 5. 接口设计

### 5.1 核心接口 (MemoryManager)

```python
from skills.skl_agents_memory.scripts import MemoryManager

memory = MemoryManager(agent_id="my_agent")
```

#### 5.1.1 创建记忆

```python
# 基本创建
memory.remember("user_name", "张三")

# 带元数据创建
memory.remember(
    key="user_preference",
    value={"language": "python", "style": "concise"},
    entry_type="semantic",  # 记忆类型参数
    tags=["用户", "偏好"],
    importance=0.9,
    trigger_type="USER_EXPLICIT",
    trigger_reason="用户明确要求记住"
)
```

#### 5.1.2 读取记忆

```python
# 精确 key 查询
value = memory.recall("user_name")

# 条件查询
results = memory.query(tags=["用户"], memory_type="semantic", limit=10)

# 语义搜索 (需要后端支持向量)
results = memory.search("用户偏好", top_k=5)
```

#### 5.1.3 更新记忆

```python
# 覆盖更新
memory.remember("user_name", "李四")

# 部分更新
memory.update("user_preference", {"language": "typescript"})
```

#### 5.1.4 删除记忆

```python
# 显式删除
memory.forget("user_name", trigger_type="USER_EXPLICIT", trigger_reason="用户要求删除")
```

### 5.2 RAG 接口

```python
from skills.skl_agents_memory.scripts import RAGManager

rag = RAGManager(agent_id="my_agent")

# 添加文档
doc_id = rag.add_document("/path/to/document.pdf")

# 语义搜索
results = rag.search("查询内容", top_k=5)
```

### 5.3 Token 优化接口

```python
from skills.skl_agents_memory.scripts import TokenOptimizer

optimizer = TokenOptimizer(token_budget=4000)

# 获取上下文记忆
context = optimizer.get_contextual_memories("my_agent", budget=1000)

# 获取热点记忆
hot = optimizer.get_hot_memories("my_agent", hours=24)
```

### 5.4 连接池配置

```python
POOL_CONFIG = {
    'min_size': 5,
    'max_size': 20,
    'max_prepared_statements': 100,
    'connection_timeout': 30,
    'idle_timeout': 600,
    'max_lifetime': 3600,
}
```

---

## 6. 触发条件规范

### 6.1 触发类型枚举

| 值 | 说明 | 优先级 |
|:---|:---|:---:|
| `USER_EXPLICIT` | 用户明确指令 | P0 |
| `USER_IMPLICIT` | 用户行为推断 | P1 |
| `AUTO_INFER` | Agent 自主判断 | P2 |
| `POLICY_TRIGGER` | 系统策略触发 | P2 |

### 6.2 CRUD 操作触发映射

| 操作 | 方法 | 触发类型 | 触发频率 |
|:---|:---|:---|:---|
| **创建（CREATE）** | `remember()` | 主动触发 / 策略触发 | 低频 |
| **查询（READ）** | `recall()` / `query()` / `search()` | 上下文触发 | 高频 |
| **修改（UPDATE）** | `remember()` (覆盖) | 纠正触发 / 策略触发 | 中频 |
| **删除（DELETE）** | `forget()` | 显式触发 / 系统触发 | 低频 |

### 6.3 创建触发场景

| 场景编号 | 触发场景 | 触发信号 | 优先级 |
|:---|:---|:---|:---|
| **C-01** | 用户明确要求记住 | "记住"、"存下来"、"以后用" | P0 |
| **C-02** | 长期有效偏好设置 | 用户偏好、默认配置、风格选择 | P0 |
| **C-03** | 项目上下文信息 | 项目背景、目标、约束条件 | P1 |
| **C-04** | 跨会话必要信息 | 需要在下次会议继续的信息 | P1 |
| **C-05** | Agent 策略判断 | 判定为长期有用的信息 | P2 |

#### C-01 示例：用户显式要求记

```
用户输入：「记住，我姓张，以后叫我张哥。」 → 触发创建
     key="用户姓名" | value="张哥" | tags=["用户", "身份"]
     trigger_type="USER_EXPLICIT" | importance=0.9
```

```python
memory.remember(
    key="用户姓名",
    value="张哥",
    tags=["用户", "身份"],
    importance=0.9,
    trigger_type="USER_EXPLICIT",
    trigger_reason="用户明确要求记住"
)
```

### 6.4 查询触发场景

| 场景编号 | 触发场景 | 触发信号 | 方法 |
|:---|:---|:---|:---|
| **R-01** | 决策前需要历史信息 | Agent 需要做出决策 | `recall()` |
| **R-02** | 当前任务需要上下文 | 任务执行需要背景知识 | `query()` |
| **R-03** | 用户要求回忆 | 用户明确要求"回忆" | `recall()` |
| **R-04** | 语义搜索相关记忆 | 遇到模糊匹配场景 | `search()` |

### 6.5 更新触发场景

| 场景编号 | 触发场景 | 触发信号 |
|:---|:---|:---|
| **U-01** | 用户纠正信息 | "不对"、"改一下" |
| **U-02** | 偏好发生变化 | 用户偏好改变 |
| **U-03** | 任务状态更新 | 任务进度变更 |

### 6.6 删除触发场景

| 场景编号 | 触发场景 | 触发信号 |
|:---|:---|:---|
| **D-01** | 用户明确要求删除 | "删除"、"不要了"、"忘了它" |
| **D-02** | TTL 到期 | 临时记忆过期 |
| **D-03** | 审计策略要求清理 | 敏感数据定期清理 |

---

## 7. 智能记忆强化

### 7.1 记忆强度模型

**强度计算公式**:

```
记忆强度 S = α × I + β × F + γ × R - δ × T
```

| 参数 | 说明 |
|:---|:---|
| **I** | 初始重要性 (0.0-1.0) |
| **F** | 访问频率因子 (0.0-1.0) |
| **R** | 强化奖励因子 (0.0-1.0) |
| **T** | 时间衰减因子 (0.0-1.0) |
| **α, β, γ, δ** | 权重系数 |

### 7.2 强化规则

| 规则 | 触发条件 | 强度变化 |
|:---|:---|:---|
| **访问强化** | 记忆被查询 | +0.05 |
| **引用强化** | 记忆被用于决策 | +0.10 |
| **正确强化** | 用户确认信息正确 | +0.15 |
| **错误惩罚** | 用户纠正信息 | -0.30 |

### 7.3 衰减规则

| 规则 | 条件 | 衰减率 |
|:---|:---|:---|
| **自然衰减** | 30 天未访问 | -0.02/天 |
| **弱化衰减** | 重要性 < 0.3 | -0.05/天 |
| **清除阈值** | 强度 < 0.1 | 自动删除 |

### 7.4 强化引擎接口

```python
class ReinforcementEngine:
    """记忆强化引擎"""
    
    def calculate_strength(self, memory: Memory) -> float:
        """计算记忆强度"""
        
    def reinforce(self, memory_key: str, reinforcement_type: str) -> bool:
        """强化记忆"""
        
    def decay(self, memory_key: str) -> bool:
        """衰减记忆"""
        
    def cleanup_weak_memories(self, threshold: float = 0.1) -> int:
        """清理弱记忆"""
```

### 7.5 强化类型枚举

| 类型 | 标识符 | 强度变化 |
|:---|:---|:---|
| **访问** | `ACCESS` | +0.05 |
| **引用** | `REFERENCE` | +0.10 |
| **确认** | `CONFIRMATION` | +0.15 |
| **纠正** | `CORRECTION` | -0.30 |

### 7.6 调度策略

| 任务 | 频率 | 执行方式 |
|:---|:---|:---|
| **访问强化** | 实时 | 查询时触发 |
| **衰减计算** | 每日 | 定时任务 |
| **弱记忆清理** | 每周 | 定时任务 |

### 7.7 配置示例

```python
REINFORCEMENT_CONFIG = {
    'access_bonus': 0.05,
    'reference_bonus': 0.10,
    'confirmation_bonus': 0.15,
    'correction_penalty': 0.30,
    'daily_decay_rate': 0.02,
    'weak_decay_rate': 0.05,
    'cleanup_threshold': 0.1,
    'cleanup_schedule': '0 2 * * 0',  # 每周日凌晨2点
}
```

---

> **运维标准详见**: [OPERATIONS.md](./OPERATIONS.md)

---

## 8. 一致性检查

### 8.1 文件命名一致性

| 规范要求 | 实际文件 | 状态 |
|:---|:---|:---:|
| `scripts/*.py` | `scripts/*.py` | ✅ |
| `setup/sql/*.sql` | `setup/sql/init_database.sql` | ✅ |
| `tests/test_*.py` | `tests/test_all_modules.py` | ✅ |

### 8.2 代码文档一致性

| 代码元素 | 文档描述 | 状态 |
|:---|:---|:---:|
| `POOL_CONFIG` | 连接池配置标准 | ✅ |
| `MemoryManager.remember()` | 触发条件规范 | ✅ |
| `agent_memories` 表 | 数据库设计标准 | ✅ |
| `trigger_type` 参数 | 触发类型枚举 | ✅ |

### 8.3 目录结构

```
skl-agents-memory/
├── SKILL.md                    # Skill 说明文档
├── DESIGN.md                   # 设计文档 (本文档)
├── OPERATIONS.md               # 运维文档
├── demo.py                     # 演示脚本
├── scripts/                    # 核心代码
│   ├── __init__.py
│   ├── memory_manager.py       # 记忆管理器
│   ├── rag_manager.py          # RAG 管理器
│   ├── token_optimizer.py      # Token 优化器
│   ├── evolution_engine.py     # 进化引擎
│   ├── reinforcement_engine.py # 强化引擎
│   ├── infrastructure.py       # 基础设施
│   ├── exceptions.py           # 异常定义
│   ├── backends/               # 存储后端
│   └── utils/                  # 工具函数
├── setup/                      # 安装配置
│   ├── sql/init_database.sql   # 数据库初始化
│   └── scripts/                # 安装脚本
└── tests/                      # 测试用例
    └── test_all_modules.py     # 完整测试
```

---

## 附录

### A. 缩略语

| 缩略语 | 全称 | 说明 |
|:---|:---|:---|
| **SSOT** | Single Source of Truth | 单一真理源 |
| **TTL** | Time To Live | 存活时间 |
| **RPO** | Recovery Point Objective | 恢复点目标 |
| **RTO** | Recovery Time Objective | 恢复时间目标 |
| **HNSW** | Hierarchical Navigable Small World | 层次导航小世界图 |

---

**本文档为 skl-agents-memory 的唯一真理源（SSOT）**
