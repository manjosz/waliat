#!/usr/bin/env python3
"""
three_tier_cache.py - 三级缓存系统

遵循 wali-lns STANDARDS 规范
L1: 本地 LRU 缓存
L2: Redis 分布式缓存
L3: PostgreSQL 数据库
"""

import sys
import json
from typing import Optional, Any


sys.path.insert(0, str(__file__).rsplit('/', 3)[0])
from version_check import require_python_version


class LRUCache:
    def __init__(self, max_size: int = 10000) -> None:
        self.max_size = max_size
        self.cache = {}
        self.order = []

    def get(self, key: str) -> Optional[str]:
        if key not in self.cache:
            return None
        self.order.remove(key)
        self.order.append(key)
        return self.cache[key]

    def set(self, key: str, value: str, ttl: int = 3600) -> None:
        if key in self.cache:
            self.order.remove(key)
        elif len(self.cache) >= self.max_size:
            oldest = self.order.pop(0)
            del self.cache[oldest]
        self.cache[key] = value
        self.order.append(key)
        self.order = self.order[-self.max_size:]

    def delete(self, key: str) -> None:
        if key in self.cache:
            del self.cache[key]
            if key in self.order:
                self.order.remove(key)

    def clear(self) -> None:
        self.cache.clear()
        self.order.clear()

    def get_stats(self) -> dict:
        return {
            'size': len(self.cache),
            'max_size': self.max_size,
            'hit_rate': 0.0,
        }


@require_python_version
class ThreeTierCache:
    L1_CACHE_SIZE = 10000
    L2_TTL = 86400
    L1_TTL = 3600

    def __init__(
        self,
        redis_host: str = 'localhost',
        redis_port: int = 6379,
    ) -> None:
        self.l1_cache = LRUCache(self.L1_CACHE_SIZE)
        self._init_l2_cache(redis_host, redis_port)
        self._init_db_pool()

    def _init_l2_cache(self, host: str, port: int) -> None:
        try:
            import redis
            self.l2_cache = redis.Redis(
                host=host,
                port=port,
                db=0,
                decode_responses=True,
                socket_timeout=5,
                socket_connect_timeout=5,
            )
            self.l2_available = True
        except ImportError:
            self.l2_available = False

    def _init_db_pool(self) -> None:
        try:
            from connection_pool import get_pool_manager
            self.db_pool = get_pool_manager()
        except Exception:
            self.db_pool = None

    def get(self, agent_id: str, key: str) -> Optional[Any]:
        cache_key = f"{agent_id}:{key}"
        value = self.l1_cache.get(cache_key)
        if value is not None:
            self._log_hit('L1')
            return json.loads(value)
        if self.l2_available:
            try:
                value = self.l2_cache.get(cache_key)
                if value is not None:
                    self._log_hit('L2')
                    self.l1_cache.set(cache_key, value, self.L1_TTL)
                    return json.loads(value)
            except Exception:
                pass
        value = self._query_database(agent_id, key)
        if value is not None:
            serialized = json.dumps(value)
            try:
                if self.l2_available:
                    self.l2_cache.setex(cache_key, self.L2_TTL, serialized)
            except Exception:
                pass
            self.l1_cache.set(cache_key, serialized, self.L1_TTL)
            self._log_hit('L3')
        return value

    def set(self, agent_id: str, key: str, value: Any, ttl: int = None) -> None:
        cache_key = f"{agent_id}:{key}"
        serialized = json.dumps(value)
        self.l1_cache.set(cache_key, serialized, ttl or self.L1_TTL)
        if self.l2_available:
            try:
                self.l2_cache.setex(cache_key, ttl or self.L2_TTL, serialized)
            except Exception:
                pass

    def invalidate(self, agent_id: str, key: str) -> None:
        cache_key = f"{agent_id}:{key}"
        self.l1_cache.delete(cache_key)
        if self.l2_available:
            try:
                self.l2_cache.delete(cache_key)
            except Exception:
                pass

    def _query_database(self, agent_id: str, key: str) -> Optional[Any]:
        if not self.db_pool:
            return None
        query = """
            SELECT memory_value, memory_type, importance, tags
            FROM agent_memories
            WHERE agent_id = %s AND memory_key = %s
        """
        conn = self.db_pool.get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(query, (agent_id, key))
                row = cur.fetchone()
                if row:
                    return {
                        'value': row[0],
                        'type': row[1],
                        'importance': row[2],
                        'tags': row[3],
                    }
        finally:
            if conn:
                self.db_pool.return_connection(conn)
        return None

    def _log_hit(self, tier: str) -> None:
        pass

    def get_stats(self) -> dict:
        return {
            'l1_size': len(self.l1_cache.cache),
            'l1_max': self.L1_CACHE_SIZE,
            'l2_available': self.l2_available,
        }


@require_python_version
def get_cache() -> ThreeTierCache:
    return ThreeTierCache()


if __name__ == '__main__':
    check_python_version()
    cache = get_cache()
    print(f"Cache initialized: {cache.get_stats()}")
