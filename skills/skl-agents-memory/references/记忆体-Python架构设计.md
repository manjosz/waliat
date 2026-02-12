# 架构设计文档：Agent Memory System

**适用范围**: skl-agents-memory Skill 开发
**规范类型**: 架构设计规范

---

## 1. 系统架构

### 1.1 整体架构

```
┌─────────────────────────────────────────────────────────────┐
│                         Agent Layer                        │
│   ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐   │
│   │ Agent A │  │ Agent B │  │ Agent C │  │ Agent N │   │
│   └────┬────┘  └────┬────┘  └────┬────┘  └────┬────┘   │
│        │            │            │            │          │
│        └────────────┴────────────┴────────────┘          │
│                           │                               │
│              ┌────────────┴────────────┐                   │
│              │  skl-agents-memory    │                   │
│              │     (Python SDK)      │                   │
│              └───────────┬───────────┘                   │
└──────────────────────────┼───────────────────────────────┘
                           │
┌──────────────────────────┼───────────────────────────────┐
│              ┌───────────┴───────────┐                   │
│              │    MemoryManager     │                   │
│              │   (Facade Pattern)   │                   │
│              └───────────┬───────────┘                   │
│         ┌────────────────┼────────────────┐              │
│         │                │                │              │
│   ┌─────┴─────┐    ┌─────┴─────┐    ┌─────┴─────┐      │
│   │ L1 Cache  │    │ L2 Cache  │    │ L3 Cache   │      │
│   │ (LRU)     │    │ (Redis)   │    │ (PostgreSQL│      │
│   └───────────┘    └───────────┘    └───────────┘      │
│                                                                 │
└─────────────────────────────────────────────────────────────┘
```

### 1.2 核心组件

| 组件 | 职责 | 实现 | 优先级 |
|:---|:---|:---|:---:|
| **MemoryManager** | 门面类，统一入口 | `MemoryManager` | P0 |
| **ThreeTierCache** | 三级缓存，极致读写 | `ThreeTierCache` | P0 |
| **ConnectionPool** | 连接池，万级并发 | `ConnectionPoolManager` | P0 |
| **MemoryReinforcementEngine** | 记忆强化，越用越明 | `MemoryReinforcementEngine` | P1 |
| **MemoryValueEvaluator** | 记忆价值评估 | `MemoryValueEvaluator` | P1 |
| **PatternExtractor** | 模式自动提取 | `PatternExtractor` | P1 |
| **Smart淘汰Manager** | 智能淘汰 | `Smart淘汰Manager` | P2 |
| **BackupManager** | 备份管理 | `BackupManager` | P1 |
| **MigrationTool** | 迁移工具 | `MigrationExporter/Importer` | P2 |

---

## 2. 设计模式

### 2.1 Facade Pattern（门面模式）

```python
class MemoryManager:
    """门面类，隐藏复杂细节"""
    
    def __init__(self, agent_id: str, backend_type: str = None):
        if backend_type is None:
            backend_type = self._detect_backend()
        
        self.backend: BaseBackend = self._create_backend(backend_type)
        
        # 初始化缓存系统
        self.cache = ThreeTierCache()
        
        # 初始化记忆强化系统
        self.reinforcement = MemoryReinforcementEngine()
        
        # 初始化淘汰系统
        self.elimination = Smart淘汰Manager()
    
    def remember(self, key: str, value: Any, **metadata) -> bool:
        """门面方法：写入记忆"""
        # 1. 评估记忆价值
        importance = self.reinforcement.evaluate_value(memory=metadata)
        
        # 2. 写入数据
        result = self.backend.remember(agent_id=self.agent_id, 
                                      key=key, 
                                      value=value, 
                                      importance=importance,
                                      **metadata)
        
        # 3. 更新缓存
        if result:
            self.cache.set(self.agent_id, key, {
                'value': value,
                'importance': importance,
                **metadata
            })
        
        # 4. 触发强化检查
        self.reinforcement.check_and_strengthen(self.agent_id, key)
        
        return result
    
    def recall(self, key: str) -> Optional[Any]:
        """门面方法：读取记忆（带缓存）"""
        # 1. 尝试从缓存读取
        cached = self.cache.get(self.agent_id, key)
        if cached:
            self.backend._update_access_stats(self.agent_id, key)
            return cached['value']
        
        # 2. 从数据库读取
        result = self.backend.recall(agent_id=self.agent_id, key=key)
        
        # 3. 回填缓存
        if result:
            self.cache.set(self.agent_id, key, result)
        
        return result.get('value') if result else None
    
    def query(self, tags: List[str] = None, 
              memory_type: str = None, 
              limit: int = 10) -> List[Dict]:
        """门面方法：条件查询"""
        return self.backend.query(agent_id=self.agent_id,
                                  tags=tags,
                                  memory_type=memory_type,
                                  limit=limit)
    
    def search(self, query_text: str, 
               top_k: int = 5,
               min_similarity: float = 0.7,
               tags: List[str] = None,
               memory_type: str = None,
               min_importance: float = None,
               rerank: bool = False) -> List[Dict]:
        """门面方法：语义搜索 (支持过滤与精排)"""
        # 1. 生成查询向量
        query_embedding = self.backend.generate_embedding(query_text)
        
        # 2. 向量检索 (初筛)
        results = self.backend.search_similar(
            agent_id=self.agent_id,
            query_embedding=query_embedding,
            top_k=top_k * 2 if rerank else top_k,
            min_similarity=min_similarity,
            tags=tags,
            memory_type=memory_type,
            min_importance=min_importance
        )
        
        # 3. 精排 (Rerank)
        if rerank and results:
            results = self._rerank(query_text, results)[:top_k]
            
        return results

    def _rerank(self, query: str, results: List[Dict]) -> List[Dict]:
        """精排钩子：集成 Cross-Encoder 或 LLM 判断"""
        return sorted(results, key=lambda x: x.get("similarity", 0), reverse=True)
```

### 2.2 Strategy Pattern（策略模式）

```python
class MemoryBackendFactory:
    """后端工厂，根据配置选择不同策略"""
    
    BACKENDS = {
        'postgresql': PostgreSQLBackend,
        'file': FileBackend,
        # 未来可扩展：redis, mongodb 等
    }
    
    @classmethod
    def create_backend(cls, backend_type: str) -> BaseBackend:
        """创建指定类型的后端"""
        backend_class = cls.BACKENDS.get(backend_type)
        if not backend_class:
            raise ValueError(f"Unsupported backend: {backend_type}")
        return backend_class()
```

### 2.3 Observer Pattern（观察者模式）

```python
class MemoryEventManager:
    """事件管理器，观察者模式实现"""
    
    _observers: List[Callable] = []
    
    @classmethod
    def register(cls, observer: Callable):
        """注册观察者"""
        cls._observers.append(observer)
    
    @classmethod
    def notify(cls, event_type: str, data: Dict):
        """通知所有观察者"""
        for observer in cls._observers:
            observer(event_type, data)
```

---

## 3. 三级缓存设计

### 3.1 缓存层级

| 层级 | 组件 | 命中率目标 | 淘汰策略 | 容量 |
|:---|:---|:---|:---|:---|
| **L1** | Python 内存 (LRU Cache) | 60-70% | LRU | 1000 条 |
| **L2** | Redis | 80-90% | LRU + TTL | 10000 条 |
| **L3** | PostgreSQL | 100% | TTL + 手动清理 | 无限制 |

### 3.2 缓存实现

```python
class ThreeTierCache:
    """三级缓存管理器"""
    
    def __init__(self):
        # L1: 本地内存缓存
        self.l1_cache = LRUCache(max_size=1000)
        
        # L2: Redis 缓存
        self.l2_cache = RedisCache(
            host=os.getenv('REDIS_HOST', 'localhost'),
            port=int(os.getenv('REDIS_PORT', 6379)),
            max_size=10000
        )
        
        # L3: PostgreSQL 缓存
        self.l3_cache = PostgreSQLCache()
    
    def get(self, agent_id: str, key: str) -> Optional[Dict]:
        """获取记忆（依次查询 L1 → L2 → L3）"""
        # 1. 查询 L1
        result = self.l1_cache.get(agent_id, key)
        if result:
            return result
        
        # 2. 查询 L2
        result = self.l2_cache.get(agent_id, key)
        if result:
            self.l1_cache.set(agent_id, key, result)
            return result
        
        # 3. 查询 L3
        result = self.l3_cache.get(agent_id, key)
        if result:
            self.l2_cache.set(agent_id, key, result)
            self.l1_cache.set(agent_id, key, result)
            return result
        
        return None
    
    def set(self, agent_id: str, key: str, value: Dict):
        """设置记忆（同时写入 L1 和 L2）"""
        self.l1_cache.set(agent_id, key, value)
        self.l2_cache.set(agent_id, key, value)
```

---

## 4. 连接池设计

### 4.1 连接池配置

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

### 4.2 连接池实现

```python
class ConnectionPoolManager:
    """连接池管理器"""
    
    _instance: Optional['ConnectionPoolManager'] = None
    _pool = None
    
    def __new__(cls) -> 'ConnectionPoolManager':
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self) -> None:
        if self._pool is None:
            self._pool = self._create_pool()
    
    def _create_pool(self):
        """创建连接池"""
        import psycopg2.pool
        return psycopg2.pool.ThreadedConnectionPool(
            minconn=POOL_CONFIG['min_size'],
            maxconn=POOL_CONFIG['max_size'],
            host=self._get_host(),
            port=self._get_port(),
            database=self._get_database(),
            user=self._get_user(),
            password=self._get_password(),
            connect_timeout=POOL_CONFIG['connection_timeout'],
        )
    
    def get_connection(self):
        """获取连接"""
        if self._pool:
            return self._pool.getconn()
        return None
    
    def return_connection(self, conn):
        """归还连接"""
        if self._pool:
            self._pool.putconn(conn)
```

---

## 5. 后端架构

### 5.1 后端接口

```python
class BaseBackend(ABC):
    """后端抽象基类"""
    
    @abstractmethod
    def remember(self, agent_id: str, key: str, value: Any, **kwargs) -> bool:
        """写入记忆"""
        pass
    
    @abstractmethod
    def recall(self, agent_id: str, key: str) -> Optional[Dict]:
        """读取记忆"""
        pass
    
    @abstractmethod
    def query(self, agent_id: str, **kwargs) -> List[Dict]:
        """条件查询"""
        pass
    
    @abstractmethod
    def search_similar(self, agent_id: str, 
                       query_embedding: List[float], 
                       top_k: int = 5,
                       min_similarity: float = 0.7,
                       tags: List[str] = None,
                       memory_type: str = None,
                       min_importance: float = None) -> List[Dict]:
        """语义相似度检索 (带混合过滤)"""
        pass
    
    @abstractmethod
    def forget(self, agent_id: str, key: str) -> bool:
        """删除记忆"""
        pass
```

### 5.2 PostgreSQL 后端

```python
class PostgreSQLBackend(BaseBackend):
    """PostgreSQL 存储后端"""
    
    def __init__(self):
        self.pool = ConnectionPoolManager()
        self.pgvector_available = self._check_pgvector()
    
    def remember(self, agent_id: str, key: str, value: Any, 
                 embedding: List[float] = None,
                 trigger_type: str = None,
                 trigger_reason: str = None,
                 **kwargs) -> bool:
        """写入记忆（支持触发审计）"""
        conn = self.pool.get_connection()
        try:
            with conn.cursor() as cur:
                # 执行 UPSERT
                cur.execute("""
                    INSERT INTO agent_memories 
                        (agent_id, memory_key, memory_value, embedding, 
                         trigger_type, trigger_reason, last_accessed_at)
                    VALUES (%s, %s, %s, %s::vector, %s, %s, CURRENT_TIMESTAMP)
                    ON CONFLICT (agent_id, memory_key) 
                    DO UPDATE SET
                        memory_value = EXCLUDED.memory_value,
                        embedding = COALESCE(EXCLUDED.embedding, agent_memories.embedding),
                        trigger_type = EXCLUDED.trigger_type,
                        trigger_reason = EXCLUDED.trigger_reason,
                        access_count = agent_memories.access_count + 1,
                        last_accessed_at = CURRENT_TIMESTAMP
                """, (agent_id, key, json.dumps(value), 
                      embedding, trigger_type, trigger_reason))
                conn.commit()
                return True
        except Exception as e:
            print(f"❌ 保存记忆失败: {e}")
            conn.rollback()
            return False
        finally:
            self.pool.return_connection(conn)
    
    def search_similar(self, agent_id: str, 
                       query_embedding: List[float], 
                       top_k: int = 5,
                       min_similarity: float = 0.7,
                       tags: List[str] = None,
                       memory_type: str = None,
                       min_importance: float = None) -> List[Dict]:
        """向量相似度搜索 (支持混合过滤)"""
        # 动态构建 SQL 过滤条件 (tags && %s, memory_type = %s, importance >= %s)
        # 1 - (embedding <=> %s::vector) >= %s
        pass # 详见实际实现代码
```

---

## 6. 目录结构

```
scripts/
├── __init__.py
├── memory_manager.py          # 内存管理
├── connection_pool.py          # 连接池管理
├── three_tier_cache.py        # 三级缓存
├── reinforcement_engine.py     # 记忆强化
├── maintenance_tasks.py        # 维护任务
├── backup_manager.py           # 备份管理
├── init_agent_memory.py       # Agent 初始化
├── migrate_to_postgres.py     # 数据迁移
├── exceptions.py              # 自定义异常
└── version_check.py           # 版本检查

scripts/backends/
├── __init__.py
├── base.py                    # 后端基类
├── postgresql_backend.py      # PostgreSQL 后端
└── file_backend.py            # 文件后端（回退）

tests/
├── __init__.py
├── test_memory_manager.py
├── test_backends.py
└── test_demo.py
