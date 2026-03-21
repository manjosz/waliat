#!/usr/bin/env python3
"""
PostgreSQL + pgvector 存储后端

使用 PostgreSQL 数据库存储记忆体，支持：
- 结构化存储和高效查询
- 向量相似度搜索（语义检索）
- 事务支持和数据一致性
- 多 Agent 数据隔离

依赖:
    - psycopg2: PostgreSQL 驱动
    - pgvector: 向量扩展（需在 PostgreSQL 中安装）

使用示例:
    >>> backend = PostgreSQLBackend(
    ...     host="localhost",
    ...     port=5432,
    ...     database="agent_memory",
    ...     user="lns",
    ...     password="password"
    ... )
    >>> backend.connect()
    >>> backend.save("agt-wai-lns-gaga", "key", {"data": "value"})
"""

import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional

from .base import MemoryBackend

try:
    import psycopg2
    from psycopg2.extras import RealDictCursor, execute_values
    from psycopg2.pool import ThreadedConnectionPool
    POSTGRES_AVAILABLE = True
except ImportError:
    POSTGRES_AVAILABLE = False
    psycopg2 = None
    RealDictCursor = None
    execute_values = None
    ThreadedConnectionPool = None


class PostgreSQLBackend(MemoryBackend):
    """
    PostgreSQL + pgvector 存储后端
    
    适用于生产环境，提供企业级的可靠性、性能和功能。
    
    特性:
        - JSONB 原生支持
        - 向量相似度搜索（pgvector，可选）
        - 连接池管理
        - 事务支持
        - 完善的索引策略
        
    配置参数 (环境变量):
        - PG_HOST: 主机地址 (默认: localhost)
        - PG_PORT: 端口 (默认: 5432)
        - PG_DATABASE: 数据库名 (默认: agent_memory)
        - PG_USER: 用户名 (默认: lns)
        - PG_PASSWORD: 密码 (默认: 从环境变量读取)
        - PG_MIN_CONN: 最小连接数 (默认: 5)
        - PG_MAX_CONN: 最大连接数 (默认: 20)
    """
    
    def __init__(
        self,
        host: Optional[str] = None,
        port: Optional[int] = None,
        database: Optional[str] = None,
        user: Optional[str] = None,
        password: Optional[str] = None,
        min_conn: Optional[int] = None,
        max_conn: Optional[int] = None
    ):
        """
        初始化 PostgreSQL 后端
        
        Args:
            host: 数据库主机地址
            port: 数据库端口
            database: 数据库名
            user: 用户名
            password: 密码
            min_conn: 连接池最小连接数
            max_conn: 连接池最大连接数
        """
        super().__init__()
        
        if not POSTGRES_AVAILABLE:
            raise ImportError(
                "PostgreSQL 后端需要 psycopg2 库。"
                "请安装: pip install psycopg2-binary"
            )
        
        # 从环境变量或参数获取配置
        self.host = host or os.getenv("PG_HOST", "localhost")
        self.port = port or int(os.getenv("PG_PORT", "5432"))
        self.database = database or os.getenv("PG_DATABASE", "wali-agents-memory")
        self.user = user or os.getenv("PG_USER", "postgres")
        self.password = password or os.getenv("PG_PASSWORD", "")
        self.min_conn = min_conn or int(os.getenv("PG_MIN_CONN", "5"))
        self.max_conn = max_conn or int(os.getenv("PG_MAX_CONN", "20"))
        
        self.pool: Optional[ThreadedConnectionPool] = None
        self.pgvector_available = False  # pgvector 是否可用
        import logging
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def _check_postgres_running(self) -> bool:
        """
        检查 PostgreSQL 服务是否运行（快速检测）
        
        检测策略：
        1. 端口检测（最快，0.1秒超时）
        
        Returns:
            bool: 服务是否运行
        """
        import socket
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(0.1)
            result = sock.connect_ex((self.host, self.port))
            sock.close()
            return result == 0
        except Exception:
            return False
    
    def _wait_for_ready(self, max_wait: float = 3.0, interval: float = 0.1) -> bool:
        """
        等待 PostgreSQL 服务就绪
        
        Args:
            max_wait: 最大等待时间（秒）
            interval: 检测间隔（秒）
            
        Returns:
            bool: 服务是否就绪
        """
        import time
        
        elapsed = 0.0
        while elapsed < max_wait:
            if self._check_postgres_running():
                return True
            time.sleep(interval)
            elapsed += interval
        
        return False
    
    def _try_start_postgres(self) -> bool:
        """
        尝试启动 PostgreSQL 服务并等待就绪
        
        Returns:
            bool: 是否成功启动
        """
        import subprocess
        import sys
        from pathlib import Path
        
        try:
            backend_file = Path(__file__)
            skill_root = backend_file.parent.parent.parent
            service_manager_path = skill_root / "setup" / "scripts" / "service_manager.py"
            
            if not service_manager_path.exists():
                print("⚠️ service_manager.py 不存在")
                return False
            
            result = subprocess.run(
                [sys.executable, str(service_manager_path), 'start'],
                capture_output=True,
                text=True,
                timeout=30,
                encoding='utf-8',
                errors='ignore'
            )
            
            if result.returncode == 0 or "server is running" in result.stderr or "already running" in result.stderr:
                return self._wait_for_ready(max_wait=3.0, interval=0.1)
            
            print(f"⚠️ 启动结果: {result.stdout} {result.stderr}")
        except subprocess.TimeoutExpired:
            print("⚠️ 启动命令超时")
        except Exception as e:
            print(f"⚠️ 自动启动 PostgreSQL 失败: {e}")
        
        return False
    
    def connect(self) -> bool:
        """
        连接 PostgreSQL 数据库
        
        初始化连接池并测试连接。
        如果服务未运行，尝试自动启动。
        
        Returns:
            bool: 连接是否成功
            
        Raises:
            ConnectionError: 连接失败时抛出
        """
        try:
            if not POSTGRES_AVAILABLE or ThreadedConnectionPool is None:
                raise ImportError("psycopg2 is not available")
            
            if not self._check_postgres_running():
                print("⚠️ PostgreSQL 服务未运行，尝试自动启动...")
                if not self._try_start_postgres():
                    raise ConnectionError(
                        "PostgreSQL 服务未运行且自动启动失败。"
                        "请手动启动服务: python setup/scripts/service_manager.py start"
                    )
                
            self.pool = ThreadedConnectionPool(
                minconn=self.min_conn,
                maxconn=self.max_conn,
                host=self.host,
                port=self.port,
                database=self.database,
                user=self.user,
                password=self.password,
                connect_timeout=10,
                options='-c statement_timeout=30000'
            )
            
            pool = self.pool
            if pool is None:
                raise ConnectionError("连接池初始化失败")
            conn = pool.getconn()
            with conn.cursor() as cur:
                cur.execute("SELECT version()")
                version = cur.fetchone()[0]
                print(f"[OK] PostgreSQL 连接成功: {version}")
                
                cur.execute("SELECT proname FROM pg_proc WHERE proname IN ('l2_distance', 'inner_product', 'cosine_distance')")
                vector_functions = set(f[0] for f in cur.fetchall())
                
                cur.execute("SELECT * FROM pg_extension WHERE extname = 'vector'")
                native_extension = cur.fetchone() is not None
                
                if native_extension:
                    print("[OK] pgvector 原生扩展已安装")
                    self.pgvector_available = True
                elif vector_functions:
                    print("[OK] pgvector 兼容层已安装")
                    self.pgvector_available = True
                else:
                    print("[WARN] pgvector 扩展未安装，向量搜索功能不可用")
                    self.pgvector_available = False
            
            if self.pool and conn:
                self.pool.putconn(conn)
            self.connected = True
            return True
            
        except Exception as e:
            print(f"[FAIL] PostgreSQL 连接失败: {e}")
            raise ConnectionError(f"无法连接到 PostgreSQL: {e}")
    
    def disconnect(self) -> bool:
        """
        断开 PostgreSQL 连接
        
        关闭连接池中的所有连接。
        
        Returns:
            bool: 断开是否成功
        """
        if self.pool:
            try:
                self.pool.closeall()
                print("[OK] PostgreSQL 连接已关闭")
            except Exception as e:
                print(f"[WARN] 关闭连接时出错: {e}")
        
        self.connected = False
        return True
    
    def _get_connection(self) -> Any:
        """从连接池获取连接"""
        pool = self.pool
        if pool is None:
            raise ConnectionError("连接池未初始化，请先调用 connect()")
        conn = pool.getconn()
        return conn
    
    def _put_connection(self, conn):
        """归还连接到连接池"""
        if self.pool and conn:
            self.pool.putconn(conn)
            
    def _create_empty_memory(self, agent_id: str) -> Dict[str, Any]:
        """创建一个空的记忆数据结构"""
        now = datetime.utcnow().isoformat() + "Z"
        return {
            "_meta": {
                "schema_version": "3.1.0",
                "owner": agent_id,
                "created_at": now,
                "last_modified": now,
                "access_count": 0
            },
            "memory": {},
            "tags": []
        }
    
    def load(self, agent_id: str) -> Dict[str, Any]:
        """
        加载 Agent 的所有记忆
        
        返回数据库格式的记忆数据。
        
        Args:
            agent_id: Agent 唯一标识
            
        Returns:
            Dict[str, Any]: 包含 _meta, _index, memory 的字典
        """
        conn = self._get_connection()
        if not conn:
            return self._create_empty_memory(agent_id)
            
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                # 查询所有记忆
                cur.execute("""
                    SELECT memory_key, memory_value, memory_type, version,
                           importance, tags, created_at, last_modified,
                           last_accessed_at, access_count
                    FROM agent_memories 
                    WHERE agent_id = %s
                    ORDER BY importance DESC, last_accessed_at DESC
                """, (agent_id,))
                
                rows = cur.fetchall()
                
                if not rows:
                    # 返回空结构
                    return {
                        "_meta": {
                            "schema_version": "1.2",
                            "owner": agent_id,
                            "created_at": datetime.utcnow().isoformat() + "Z",
                            "last_modified": datetime.utcnow().isoformat() + "Z",
                            "last_accessed": datetime.utcnow().isoformat() + "Z",
                            "access_count": 0,
                            "entry_count": 0
                        },
                        "_index": {
                            "by_type": {},
                            "by_tag": {},
                            "by_lifetime": {}
                        },
                        "memory": {}
                    }
                
                # 构建内存结构
                meta: Dict[str, Any] = {
                    "schema_version": "3.1.0",
                    "owner": agent_id,
                    "created_at": rows[0]["created_at"].isoformat() if rows[0]["created_at"] else None,
                    "last_modified": max(r["last_modified"] for r in rows).isoformat() if rows else None,
                    "last_accessed": max(r["last_accessed_at"] for r in rows).isoformat() if rows else None,
                    "access_count": sum(r["access_count"] for r in rows),
                    "entry_count": len(rows)
                }
                
                index_by_type: Dict[str, List[str]] = {}
                index_by_tag: Dict[str, List[str]] = {}
                
                memories_dict: Dict[str, Dict[str, Any]] = {}
                
                # 构建记忆和索引
                for row in rows:
                    key = str(row["memory_key"])
                    memories_dict[key] = {
                        "value": row["memory_value"],
                        "type": row["memory_type"],
                        "version": row.get("version", 1),
                        "tags": row["tags"] or [],
                        "created_at": row["created_at"].isoformat() if row["created_at"] else None,
                        "last_modified": row["last_modified"].isoformat() if row["last_modified"] else None,
                        "last_accessed": row["last_accessed_at"].isoformat() if row["last_accessed_at"] else None,
                        "access_count": row["access_count"],
                        "importance": row["importance"]
                    }
                    
                    # 构建类型索引
                    mtype = str(row["memory_type"])
                    if mtype not in index_by_type:
                        index_by_type[mtype] = []
                    index_by_type[mtype].append(key)
                    
                    # 构建标签索引
                    for tag in (row["tags"] or []):
                        t_str = str(tag)
                        if t_str not in index_by_tag:
                            index_by_tag[t_str] = []
                        index_by_tag[t_str].append(key)
                
                return {
                    "_meta": meta,
                    "_index": {
                        "by_type": index_by_type,
                        "by_tag": index_by_tag,
                        "by_lifetime": {}
                    },
                    "memory": memories_dict
                }
                
        except Exception as e:
            self.logger.error(f"加载记忆异常: {e}")
            return self._create_empty_memory(agent_id)
            
        finally:
            self._put_connection(conn)
            
        return self._create_empty_memory(agent_id)
    
    def save(
        self, 
        agent_id: str, 
        key: str, 
        value: Any,
        memory_type: str = "semantic",
        importance: float = 0.5,
        tags: Optional[List[str]] = None,
        embedding: Optional[List[float]] = None,
        trigger_type: Optional[str] = None,
        trigger_reason: Optional[str] = None,
        expires_at: Optional[Any] = None,
        session_id: Optional[str] = None,
        source: Optional[str] = None
    ) -> bool:
        """
        保存单条记忆
        
        使用 UPSERT（INSERT ON CONFLICT UPDATE）实现插入或更新。
        
        Args:
            agent_id: Agent 唯一标识
            key: 记忆键名
            value: 记忆值
            memory_type: 记忆类型
            importance: 重要性评分
            tags: 标签列表
            embedding: 向量嵌入
            trigger_type: 触发类型 (USER_EXPLICIT/USER_IMPLICIT/AUTO_INFER/POLICY_TRIGGER)
            trigger_reason: 触发原因描述
            
        Returns:
            bool: 保存是否成功
        """
        import uuid
        if trigger_type is None:
            trigger_type = "AUTO_INFER"
        if trigger_reason is None:
            trigger_reason = f"自动推断创建记忆: {key}"
        
        audit_id = str(uuid.uuid4())
        
        conn = self._get_connection()
        
        try:
            with conn.cursor() as cur:
                use_vector_type = False
                if self.pgvector_available and embedding:
                    try:
                        cur.execute("SELECT 1::vector")
                        use_vector_type = True
                    except Exception:
                        conn.rollback()
                        use_vector_type = False
                    
                    if use_vector_type:
                        cur.execute("""
                            INSERT INTO agent_memories 
                                (agent_id, memory_key, memory_value, memory_type, 
                                 importance, tags, embedding, trigger_type, trigger_reason, 
                                 expires_at, session_id, source, last_modified)
                            VALUES (%s, %s, %s, %s, %s, %s, %s::vector, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
                            ON CONFLICT (agent_id, memory_key) 
                            DO UPDATE SET
                                memory_value = EXCLUDED.memory_value,
                                memory_type = EXCLUDED.memory_type,
                                importance = EXCLUDED.importance,
                                tags = EXCLUDED.tags,
                                embedding = EXCLUDED.embedding,
                                trigger_type = EXCLUDED.trigger_type,
                                trigger_reason = EXCLUDED.trigger_reason,
                                expires_at = EXCLUDED.expires_at,
                                session_id = EXCLUDED.session_id,
                                source = EXCLUDED.source,
                                last_modified = CURRENT_TIMESTAMP,
                                access_count = agent_memories.access_count + 1
                        """, (
                            agent_id, 
                            key, 
                            json.dumps(value, ensure_ascii=False), 
                            memory_type,
                            importance,
                            tags or [],
                            embedding,
                            trigger_type,
                            trigger_reason,
                            expires_at,
                            session_id,
                            source
                        ))
                    else:
                        cur.execute("""
                            INSERT INTO agent_memories 
                                (agent_id, memory_key, memory_value, memory_type, 
                                 importance, tags, embedding, trigger_type, trigger_reason,
                                 expires_at, session_id, source, last_modified)
                            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
                            ON CONFLICT (agent_id, memory_key) 
                            DO UPDATE SET
                                memory_value = EXCLUDED.memory_value,
                                memory_type = EXCLUDED.memory_type,
                                importance = EXCLUDED.importance,
                                tags = EXCLUDED.tags,
                                embedding = EXCLUDED.embedding,
                                trigger_type = EXCLUDED.trigger_type,
                                trigger_reason = EXCLUDED.trigger_reason,
                                expires_at = EXCLUDED.expires_at,
                                session_id = EXCLUDED.session_id,
                                source = EXCLUDED.source,
                                last_modified = CURRENT_TIMESTAMP,
                                access_count = agent_memories.access_count + 1
                        """, (
                            agent_id, 
                            key, 
                            json.dumps(value, ensure_ascii=False), 
                            memory_type,
                            importance,
                            tags or [],
                            embedding,
                            trigger_type,
                            trigger_reason,
                            expires_at,
                            session_id,
                            source
                        ))
                else:
                    cur.execute("""
                        INSERT INTO agent_memories 
                            (agent_id, memory_key, memory_value, memory_type, 
                             importance, tags, trigger_type, trigger_reason,
                             expires_at, session_id, source, last_modified)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
                        ON CONFLICT (agent_id, memory_key) 
                        DO UPDATE SET
                            memory_value = EXCLUDED.memory_value,
                            memory_type = EXCLUDED.memory_type,
                            importance = EXCLUDED.importance,
                            tags = EXCLUDED.tags,
                            trigger_type = EXCLUDED.trigger_type,
                            trigger_reason = EXCLUDED.trigger_reason,
                            expires_at = EXCLUDED.expires_at,
                            session_id = EXCLUDED.session_id,
                            source = EXCLUDED.source,
                            last_modified = CURRENT_TIMESTAMP,
                            access_count = agent_memories.access_count + 1
                    """, (
                        agent_id, 
                        key, 
                        json.dumps(value, ensure_ascii=False), 
                        memory_type,
                        importance,
                        tags or [],
                        trigger_type,
                        trigger_reason,
                        expires_at,
                        session_id,
                        source
                    ))
                
                if conn:
                    conn.commit()
                
                self._log_access(agent_id, key, "write", trigger_type, trigger_reason)
                
                return True
                
        except Exception as e:
            print(f"❌ 保存记忆失败: {e}")
            if conn:
                conn.rollback()
            return False
            
        finally:
            self._put_connection(conn)
            
        return False # Should theoretically be unreachable due to returns in try/except
    
    def recall(self, agent_id: str, key: str) -> Optional[Any]:
        """
        读取单条记忆
        
        读取成功后自动更新访问统计。
        
        Args:
            agent_id: Agent 唯一标识
            key: 记忆键名
            
        Returns:
            Optional[Any]: 记忆值，不存在返回 None
        """
        conn = self._get_connection()
        
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE agent_memories 
                    SET last_accessed_at = CURRENT_TIMESTAMP,
                        access_count = access_count + 1
                    WHERE agent_id = %s AND memory_key = %s AND (is_deleted = FALSE OR is_deleted IS NULL)
                    RETURNING memory_value
                """, (agent_id, key))
                
                row = cur.fetchone()
                conn.commit()
                
                if row:
                    # 记录访问日志
                    self._log_access(agent_id, key, "read")
                    
                    # 解析 JSON
                    try:
                        return json.loads(row[0])
                    except:
                        return row[0]
                
                return None
                
        except Exception as e:
            print(f"❌ 读取记忆失败: {e}")
            return None
            
        finally:
            self._put_connection(conn)
            
        return None
    
    def query(
        self, 
        agent_id: str, 
        tags: Optional[List[str]] = None,
        memory_type: Optional[str] = None,
        min_importance: Optional[float] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        按条件查询记忆
        
        Args:
            agent_id: Agent 唯一标识
            tags: 标签列表（匹配任意一个）
            memory_type: 记忆类型
            min_importance: 最小重要性
            limit: 结果数量限制
            
        Returns:
            List[Dict[str, Any]]: 记忆列表
        """
        conn = self._get_connection()
        if not conn:
            return []
            
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                # 构建动态 SQL
                conditions = ["agent_id = %s"]
                params: List[Any] = [agent_id]
                
                if memory_type:
                    conditions.append("memory_type = %s")
                    params.append(memory_type)
                
                if tags:
                    conditions.append("tags && %s")  # 数组重叠操作符
                    params.append(tags)
                
                if min_importance is not None:
                    conditions.append("importance >= %s")
                    params.append(min_importance)
                
                sql = f"""
                    SELECT memory_key, memory_value, memory_type, 
                           importance, tags, created_at, last_accessed_at
                    FROM agent_memories 
                    WHERE {' AND '.join(conditions)}
                    ORDER BY importance DESC, last_accessed_at DESC
                    LIMIT %s
                """
                params.append(limit)
                
                cur.execute(sql, params)
                rows = cur.fetchall()
                
                results = []
                for row in rows:
                    result = dict(row)
                    # 解析 JSON
                    try:
                        result["memory_value"] = json.loads(row["memory_value"])
                    except:
                        pass
                    results.append(result)
                
                return results
                
        except Exception as e:
            print(f"❌ 查询记忆失败: {e}")
            return []
            
        finally:
            self._put_connection(conn)
            
        return []
    
    def search_similar(
        self,
        agent_id: str,
        query_embedding: List[float],
        top_k: int = 5,
        min_similarity: float = 0.7,
        tags: Optional[List[str]] = None,
        memory_type: Optional[str] = None,
        min_importance: Optional[float] = None
    ) -> List[Dict[str, Any]]:
        """向量相似度搜索 (支持混合过滤)"""
        conn = self._get_connection()
        if not conn:
            return []
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                filters: List[str] = ["agent_id = %s", "embedding IS NOT NULL", "array_length(embedding, 1) > 0"]
                params: List[Any] = [agent_id]
                
                if tags:
                    filters.append("tags && %s")
                    params.append(tags)
                if memory_type:
                    filters.append("memory_type = %s")
                    params.append(memory_type)
                if min_importance is not None:
                    filters.append("importance >= %s")
                    params.append(min_importance)
                
                if self.pgvector_available:
                    try:
                        cur.execute("SELECT 1::vector")
                        use_native = True
                    except Exception:
                        conn.rollback()
                        use_native = False
                    
                    if use_native:
                        sql = f"""
                            SELECT 
                                memory_key, memory_value, memory_type, importance, tags,
                                1 - (embedding <=> %s::vector) as similarity
                            FROM agent_memories 
                            WHERE {" AND ".join(filters)}
                            AND 1 - (embedding <=> %s::vector) >= %s
                            ORDER BY embedding <=> %s::vector
                            LIMIT %s
                        """
                        final_params = [query_embedding] + params + [query_embedding, min_similarity, query_embedding, top_k]
                    else:
                        sql = f"""
                            SELECT 
                                memory_key, memory_value, memory_type, importance, tags,
                                1 - (l2_distance(embedding, %s) / 200.0) as similarity
                            FROM agent_memories 
                            WHERE {" AND ".join(filters)}
                            AND 1 - (l2_distance(embedding, %s) / 200.0) >= %s
                            ORDER BY l2_distance(embedding, %s)
                            LIMIT %s
                        """
                        final_params = [query_embedding] + params + [query_embedding, min_similarity, query_embedding, top_k]
                else:
                    self.logger.warning("pgvector 不可用，无法执行向量搜索")
                    return []
                
                cur.execute(sql, final_params)
                rows = cur.fetchall()
                
                results = []
                for row in rows:
                    result = dict(row)
                    val = result.get("memory_value")
                    if isinstance(val, (str, bytes)):
                        try:
                            result["memory_value"] = json.loads(val)
                        except: pass
                    results.append(result)
                
                return results
        except Exception as e:
            self.logger.error(f"相似度搜索失败: {e}")
            return []
            
        finally:
            self._put_connection(conn)
            
        return []
    
    def delete(self, agent_id: str, key: str, trigger_type: Optional[str] = None, trigger_reason: Optional[str] = None) -> bool:
        """
        删除记忆
        
        Args:
            agent_id: Agent 唯一标识
            key: 记忆键名
            trigger_type: 触发者类型
            trigger_reason: 触发原因
            
        Returns:
            bool: 删除是否成功
        """
        conn = self._get_connection()
        
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    DELETE FROM agent_memories 
                    WHERE agent_id = %s AND memory_key = %s
                """, (agent_id, key))
                
                conn.commit()
                
                # 记录访问日志
                self._log_access(agent_id, key, "delete", trigger_type, trigger_reason)
                
                return True
                
        except Exception as e:
            print(f"❌ 删除记忆失败: {e}")
            if conn:
                conn.rollback()
            return False
            
        finally:
            self._put_connection(conn)
            
        return False
    
    def _log_access(
        self,
        agent_id: str,
        memory_key: str,
        action: str,
        trigger_type: Optional[str] = None,
        trigger_reason: Optional[str] = None
    ):
        """
        记录访问日志
        
        异步记录，失败不影响主流程。
        
        Args:
            agent_id: Agent 唯一标识
            memory_key: 记忆键名
            action: 操作类型 (read/write/delete)
            trigger_type: 触发类型 (USER_EXPLICIT/USER_IMPLICIT/AUTO_INFER/POLICY_TRIGGER)
            trigger_reason: 触发原因描述
        """
        try:
            conn = self._get_connection()
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO memory_access_logs 
                        (agent_id, memory_key, access_type, trigger_type, trigger_reason, access_time)
                    VALUES (%s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
                """, (agent_id, memory_key, action, trigger_type, trigger_reason))
                conn.commit()
            self._put_connection(conn)
        except:
            pass
    
    def generate_embedding(self, text: str) -> Optional[List[float]]:
        """
        生成文本嵌入向量 (支持 OpenAI 和 本地降级)
        """
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            try:
                import requests
                response = requests.post(
                    "https://api.openai.com/v1/embeddings",
                    headers={"Authorization": f"Bearer {api_key}"},
                    json={"input": text, "model": "text-embedding-3-small"}
                )
                if response.status_code == 200:
                    return response.json()["data"][0]["embedding"]
            except Exception as e:
                self.logger.warning(f"调用 OpenAI API 失败，切换至本地嵌入: {e}")
        
        # 使用本地化确定性嵌入
        try:
            from ..utils.embedding import LocalEmbedding
            return LocalEmbedding.generate(text, dimension=1536)
        except ImportError:
            # 最底层的纯 Python 降级
            from ..utils.embedding import LocalEmbedding
            return LocalEmbedding.fallback_generate(text, dimension=1536)
    
    def health_check(self) -> bool:
        """
        健康检查
        
        Returns:
            bool: 健康状态
        """
        if not self.pool:
            return False
        
        conn = None
        try:
            conn = self._get_connection()
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                result = cur.fetchone()
            return result[0] == 1
        except Exception:
            return False
        finally:
            if conn:
                try:
                    self._put_connection(conn)
                except:
                    pass

    def associate(
        self, 
        agent_id: str, 
        source_key: str, 
        target_key: str, 
        relation_type: str = "related",
        weight: float = 1.0,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """关联两条记忆 (图关联)"""
        conn = self._get_connection()
        if not conn:
            return False
            
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO memory_links 
                        (agent_id, source_key, target_key, relation_type, weight, metadata)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (agent_id, source_key, target_key) 
                    DO UPDATE SET
                        relation_type = EXCLUDED.relation_type,
                        weight = EXCLUDED.weight,
                        metadata = EXCLUDED.metadata
                """, (
                    agent_id, 
                    source_key, 
                    target_key, 
                    relation_type, 
                    weight, 
                    json.dumps(metadata or {}, ensure_ascii=False)
                ))
                if conn:
                    conn.commit()
                return True
        except Exception as e:
            self.logger.error(f"关联记忆失败: {e}")
            if conn:
                conn.rollback()
            return False
        finally:
            self._put_connection(conn)
            
        return False

    def get_associations(self, agent_id: str, key: str) -> List[Dict[str, Any]]:
        """获取指定记忆的所有关联项"""
        conn = self._get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    SELECT target_key as memory_key, relation_type, weight, metadata, created_at
                    FROM memory_links
                    WHERE agent_id = %s AND source_key = %s
                    UNION
                    SELECT source_key as memory_key, relation_type, weight, metadata, created_at
                    FROM memory_links
                    WHERE agent_id = %s AND target_key = %s
                    ORDER BY weight DESC
                """, (agent_id, key, agent_id, key))
                results = cur.fetchall()
                if conn:
                    conn.commit()
                return results
        except Exception as e:
            self.logger.error(f"获取记忆关联失败: {e}")
            return []
            
        finally:
            self._put_connection(conn)
            
        return []

    def maintain(self, agent_id: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """维护操作 (清理过期数据)"""
        if not agent_id:
            return {"status": "skipped", "reason": "agent_id is required for PostgreSQL cleanup"}
            
        conn = self._get_connection()
        if not conn:
            return {"status": "error", "message": "Failed to get database connection"}
            
        try:
            days = kwargs.get("days", 30)
            threshold = kwargs.get("importance_threshold", 0.3)
            
            with conn.cursor() as cur:
                cur.execute("SELECT cleanup_expired_memories(%s, %s, %s)", (agent_id, days, threshold))
                row = cur.fetchone()
                deleted = row[0] if row else 0
                if conn:
                    conn.commit()
                return {"status": "success", "deleted_count": deleted}
        except Exception as e:
            self.logger.error(f"维护失败: {e}")
            if conn:
                conn.rollback()
            return {"status": "error", "message": str(e)}
        finally:
            self._put_connection(conn)
            
        return {"status": "error", "message": "Unknown error in maintenance"}
