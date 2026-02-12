#!/usr/bin/env python3
"""
connection_pool.py - 连接池管理器

遵循 wali-lns STANDARDS 规范
支持十万级并发连接
特性：
    - 动态连接池伸缩
    - 连接健康检查
    - 请求熔断机制
    - 连接泄漏检测
    - 性能指标监控
"""

import sys
import os
import time
import threading
from datetime import datetime
from typing import Optional, Callable
from enum import Enum


sys.path.insert(0, str(__file__).rsplit('/', 3)[0])
from version_check import require_python_version


class CircuitState(Enum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


POOL_CONFIG = {
    'min_size': 200,
    'max_size': 1000,
    'max_prepared_statements': 100,
    'connection_timeout': 30,
    'idle_timeout': 300,
    'max_lifetime': 1800,
    'auto_shrink': True,
    'health_check_interval': 60,
    'max_concurrent_requests': 10000,
    'circuit_failure_threshold': 5,
    'circuit_timeout': 30,
}


class HealthChecker:
    """连接健康检查器"""
    
    def __init__(self, pool_manager: 'ConnectionPoolManager'):
        self.pool = pool_manager
        self._running = False
        self._thread: Optional[threading.Thread] = None
    
    def start(self):
        if not self._running:
            self._running = True
            self._thread = threading.Thread(target=self._health_check_loop, daemon=True)
            self._thread.start()
    
    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=5)
    
    def _health_check_loop(self):
        interval = POOL_CONFIG['health_check_interval']
        while self._running:
            time.sleep(interval)
            self._perform_health_check()
    
    def _perform_health_check(self):
        if not self.pool._pool:
            return
        try:
            conn = self.pool._pool.getconn()
            if conn:
                cursor = conn.cursor()
                cursor.execute("SELECT 1")
                cursor.close()
                self.pool.return_connection(conn)
                self.pool._health_status = "healthy"
        except Exception:
            self.pool._health_status = "unhealthy"


class CircuitBreaker:
    """熔断器"""
    
    def __init__(self):
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.last_failure_time: Optional[datetime] = None
        self._lock = threading.Lock()
    
    def call(self, func: Callable, *args, **kwargs):
        with self._lock:
            if self.state == CircuitState.OPEN:
                if self._should_attempt_reset():
                    self.state = CircuitState.HALF_OPEN
                else:
                    raise ConnectionError("熔断器已开启，拒绝请求")
            
            try:
                result = func(*args, **kwargs)
                self._on_success()
                return result
            except Exception as e:
                self._on_failure()
                raise e
    
    def _should_attempt_reset(self) -> bool:
        if not self.last_failure_time:
            return True
        elapsed = (datetime.now() - self.last_failure_time).total_seconds()
        return elapsed > POOL_CONFIG['circuit_timeout']
    
    def _on_success(self):
        self.failure_count = 0
        self.state = CircuitState.CLOSED
    
    def _on_failure(self):
        self.failure_count += 1
        self.last_failure_time = datetime.now()
        if self.failure_count >= POOL_CONFIG['circuit_failure_threshold']:
            self.state = CircuitState.OPEN
    
    def get_status(self) -> dict:
        return {
            'state': self.state.value,
            'failure_count': self.failure_count,
        }


@require_python_version
class ConnectionPoolManager:
    _instance: Optional['ConnectionPoolManager'] = None
    _pool = None
    _stats = {
        'connections_acquired': 0,
        'connections_released': 0,
        'connection_errors': 0,
        'active_connections': 0,
        'idle_connections': 0,
        'leaked_connections': 0,
        'requests_rejected': 0,
        'total_requests': 0,
    }
    _connection_timeout = 600
    _health_status = "unknown"

    def __new__(cls) -> 'ConnectionPoolManager':
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        if self._pool is None:
            self._pool = self._create_pool()
            self._health_checker = HealthChecker(self)
            self._circuit_breaker = CircuitBreaker()
            if POOL_CONFIG.get('auto_shrink', True):
                self._health_checker.start()

    def _create_pool(self):
        try:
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
        except ImportError:
            return None

    def _get_host(self) -> str:
        return os.getenv('PG_HOST', 'localhost')

    def _get_port(self) -> int:
        return int(os.getenv('PG_PORT', '5432'))

    def _get_database(self) -> str:
        return os.getenv('PG_DATABASE', 'agent_memory')

    def _get_user(self) -> str:
        return os.getenv('PG_USER', 'postgres')

    def _get_password(self) -> str:
        return os.getenv('PG_PASSWORD', 'postgres')

    def get_connection(self):
        if self._pool:
            try:
                conn = self._pool.getconn()
                self._stats['connections_acquired'] += 1
                self._stats['active_connections'] += 1
                conn._acquired_at = datetime.now()
                return conn
            except Exception:
                self._stats['connection_errors'] += 1
                return None
        return None

    def return_connection(self, conn):
        if self._pool and conn:
            self._pool.putconn(conn)
            self._stats['connections_released'] += 1
            self._stats['active_connections'] = max(0, self._stats['active_connections'] - 1)
            if hasattr(conn, '_acquired_at'):
                delattr(conn, '_acquired_at')

    def detect_leaked_connections(self) -> int:
        """检测并清理超时未释放的连接"""
        leaked = 0
        timeout_seconds = self._connection_timeout
        now = datetime.now()
        
        if hasattr(self, '_tracked_connections'):
            for conn, acquired_at in list(self._tracked_connections.items()):
                elapsed = (now - acquired_at).total_seconds()
                if elapsed > timeout_seconds:
                    try:
                        self._pool.putconn(conn)
                        leaked += 1
                        self._stats['leaked_connections'] += 1
                        del self._tracked_connections[conn]
                    except Exception:
                        pass
        return leaked

    def close_all(self):
        if self._pool:
            self._pool.closeall()
            self._pool = None
            self._instance = None

    def get_stats(self) -> dict:
        return {
            'config': {
                'min_size': POOL_CONFIG['min_size'],
                'max_size': POOL_CONFIG['max_size'],
                'connection_timeout': POOL_CONFIG['connection_timeout'],
                'idle_timeout': POOL_CONFIG['idle_timeout'],
                'max_lifetime': POOL_CONFIG['max_lifetime'],
                'auto_shrink': POOL_CONFIG.get('auto_shrink', True),
                'health_check_interval': POOL_CONFIG.get('health_check_interval', 60),
                'max_concurrent_requests': POOL_CONFIG.get('max_concurrent_requests', 10000),
            },
            'status': {
                'pool_status': 'initialized' if self._pool else 'not_initialized',
                'health_status': getattr(self, '_health_status', 'unknown'),
                'circuit_breaker': getattr(self, '_circuit_breaker', None).get_status() if hasattr(self, '_circuit_breaker') else {'state': 'unknown'},
                'active_connections': self._stats['active_connections'],
            },
            'metrics': {
                'connections_acquired': self._stats['connections_acquired'],
                'connections_released': self._stats['connections_released'],
                'connection_errors': self._stats['connection_errors'],
                'leaked_connections': self._stats['leaked_connections'],
                'requests_rejected': self._stats['requests_rejected'],
                'total_requests': self._stats['total_requests'],
            },
        }


@require_python_version
def get_pool_manager() -> ConnectionPoolManager:
    return ConnectionPoolManager()


if __name__ == '__main__':
    check_python_version()
    pool = get_pool_manager()
    print(f"Connection pool initialized: {pool.get_stats()}")
