# pg-skl-agents-memory 运维标准

**SSOT**: true

---

## 目录

- [1. 概述](#1-概述)
- [2. 监控指标](#2-监控指标)
- [3. 备份策略](#3-备份策略)
- [4. 恢复流程](#4-恢复流程)
- [5. 维护任务](#5-维护任务)
- [6. 故障排查](#6-故障排查)

---

## 1. 概述

### 1.1 文档目的

本文档定义 pg-skl-agents-memory 的运维标准，确保：

| 目标 | 说明 |
|:---|:---|
| **高可用** | 99.9% 可用性目标 |
| **数据安全** | 完善的备份恢复机制 |
| **性能稳定** | 监控告警机制 |
| **运维规范** | 标准化操作流程 |

### 1.2 适用范围

| 角色 | 职责 |
|:---|:---|
| **运维工程师** | 日常运维、监控告警 |
| **DBA** | 数据库管理、备份恢复 |
| **开发工程师** | 故障排查、性能优化 |

---

## 2. 监控指标

### 2.1 核心指标

| 指标 | 阈值 | 告警级别 | 检查频率 |
|:---|:---|:---|:---|
| **连接池使用率** | > 80% | 警告 | 1 分钟 |
| **连接池等待时间** | > 1 秒 | 警告 | 1 分钟 |
| **查询响应时间** | > 100 毫秒 | 警告 | 1 分钟 |
| **查询响应时间** | > 1 秒 | 严重 | 1 分钟 |
| **错误率** | > 1% | 警告 | 1 分钟 |
| **磁盘使用率** | > 80% | 警告 | 5 分钟 |
| **内存使用率** | > 85% | 警告 | 1 分钟 |

### 2.2 监控脚本

```python
from scripts.infrastructure import get_pool_manager

def check_health() -> dict:
    """健康检查"""
    pool = get_pool_manager()
    stats = pool.get_stats()
    
    alerts = []
    
    # 连接池检查
    if stats['active_connections'] > stats['max_connections'] * 0.8:
        alerts.append({
            'level': 'WARNING',
            'message': f"连接池使用率过高: {stats['active_connections']}/{stats['max_connections']}"
        })
    
    # 错误率检查
    if stats['connection_errors'] > 0:
        error_rate = stats['connection_errors'] / stats['connections_acquired']
        if error_rate > 0.01:
            alerts.append({
                'level': 'CRITICAL',
                'message': f"连接错误率过高: {error_rate:.2%}"
            })
    
    return {
        'status': 'healthy' if not alerts else 'unhealthy',
        'alerts': alerts,
        'stats': stats
    }
```

### 2.3 告警配置

```yaml
alerts:
  - name: connection_pool_high
    condition: active_connections / max_connections > 0.8
    severity: warning
    notification: email, slack
    
  - name: query_slow
    condition: avg_query_time > 100ms
    severity: warning
    notification: email
    
  - name: error_rate_high
    condition: error_rate > 1%
    severity: critical
    notification: email, slack, pagerduty
```

---

## 3. 备份策略

### 3.1 备份级别

| 级别 | 频率 | 保留时间 | 用途 | 存储位置 |
|:---|:---|:---|:---|:---|
| **WAL** | 持续 | 7 天 | 时间点恢复 | 本地 + 远程 |
| **增量** | 每日 | 30 天 | 日常恢复 | 远程存储 |
| **全量** | 每周 | 12 周 | 灾难恢复 | 异地存储 |

### 3.2 备份脚本

```bash
#!/bin/bash
# backup.sh - 记忆体数据库备份脚本

BACKUP_DIR="/backup/wali-agents-memory"
DATE=$(date +%Y%m%d_%H%M%S)
PG_DUMP="/path/to/pg_dump"

# 全量备份
full_backup() {
    $PG_DUMP -h localhost -U postgres -d wali-agents-memory \
        -F c -f "$BACKUP_DIR/full_$DATE.backup"
    
    # 压缩
    gzip "$BACKUP_DIR/full_$DATE.backup"
    
    # 上传到远程
    aws s3 cp "$BACKUP_DIR/full_$DATE.backup.gz" \
        "s3://backup-bucket/wali-agents-memory/full/"
}

# 增量备份
incremental_backup() {
    $PG_DUMP -h localhost -U postgres -d wali-agents-memory \
        --format=directory --file="$BACKUP_DIR/incr_$DATE"
    
    # 压缩并上传
    tar -czf "$BACKUP_DIR/incr_$DATE.tar.gz" "$BACKUP_DIR/incr_$DATE"
    aws s3 cp "$BACKUP_DIR/incr_$DATE.tar.gz" \
        "s3://backup-bucket/wali-agents-memory/incremental/"
}

# 清理过期备份
cleanup() {
    find "$BACKUP_DIR" -name "*.gz" -mtime +30 -delete
}

case "$1" in
    full) full_backup ;;
    incr) incremental_backup ;;
    cleanup) cleanup ;;
    *) echo "Usage: $0 {full|incr|cleanup}" ;;
esac
```

### 3.3 备份验证

```python
def verify_backup(backup_file: str) -> bool:
    """验证备份完整性"""
    import subprocess
    
    result = subprocess.run(
        ['pg_restore', '--list', backup_file],
        capture_output=True,
        text=True
    )
    
    if result.returncode != 0:
        return False
    
    # 检查关键表
    required_tables = ['agent_memories', 'memory_history', 'memory_access_logs']
    for table in required_tables:
        if table not in result.stdout:
            return False
    
    return True
```

---

## 4. 恢复流程

### 4.1 恢复指标

| 场景 | RTO | RPO | 适用情况 |
|:---|:---|:---|:---|
| **全量恢复** | < 30 分钟 | 取决于备份频率 | 灾难恢复 |
| **增量恢复** | < 5 分钟 | < 1 小时 | 日常恢复 |
| **时间点恢复** | < 15 分钟 | < 5 分钟 | 误操作恢复 |

### 4.2 恢复脚本

```bash
#!/bin/bash
# restore.sh - 记忆体数据库恢复脚本

BACKUP_FILE=$1
DATABASE="wali-agents-memory"

# 停止服务
echo "停止服务..."
systemctl stop wali-memory-service

# 恢复数据库
echo "恢复数据库..."
pg_restore -h localhost -U postgres -d $DATABASE -c --if-exists "$BACKUP_FILE"

# 验证恢复
echo "验证恢复..."
psql -h localhost -U postgres -d $DATABASE -c "SELECT COUNT(*) FROM agent_memories;"

# 启动服务
echo "启动服务..."
systemctl start wali-memory-service

echo "恢复完成!"
```

### 4.3 时间点恢复

```bash
# 恢复到指定时间点
pg_restore -h localhost -U postgres -d wali-agents-memory \
    --recovery-target-time="2026-02-15 10:00:00" \
    /backup/wali-agents-memory/base.backup
```

### 4.4 恢复验证清单

| 检查项 | 命令 | 预期结果 |
|:---|:---|:---|
| 表存在 | `\dt` | 显示所有表 |
| 数据完整 | `SELECT COUNT(*) FROM agent_memories` | 记录数 > 0 |
| 索引有效 | `\di` | 显示所有索引 |
| 连接正常 | `SELECT 1` | 返回 1 |

---

## 5. 维护任务

### 5.1 定时任务

| 任务 | 频率 | 脚本 | 说明 |
|:---|:---|:---|:---|
| **清理过期记忆** | 每日 | `cleanup_expired_memories()` | 删除 TTL 到期的记忆 |
| **清理弱记忆** | 每周 | `cleanup_weak_memories()` | 删除强度 < 0.1 的记忆 |
| **VACUUM** | 每周 | `VACUUM ANALYZE` | 清理死元组 |
| **备份** | 每日 | `backup.sh incr` | 增量备份 |
| **全量备份** | 每周 | `backup.sh full` | 全量备份 |

### 5.2 维护脚本

```python
from scripts.maintenance_tasks import (
    cleanup_expired_memories,
    cleanup_weak_memories,
    vacuum_analyze
)

def run_daily_maintenance():
    """每日维护任务"""
    # 清理过期记忆
    expired = cleanup_expired_memories(days=30)
    print(f"清理过期记忆: {expired} 条")
    
    # 清理弱记忆
    weak = cleanup_weak_memories(threshold=0.1)
    print(f"清理弱记忆: {weak} 条")

def run_weekly_maintenance():
    """每周维护任务"""
    # VACUUM
    vacuum_analyze()
    print("VACUUM ANALYZE 完成")
    
    # 全量备份
    import subprocess
    subprocess.run(['/path/to/backup.sh', 'full'])
    print("全量备份完成")
```

### 5.3 Cron 配置

```cron
# 每日凌晨 2 点清理过期记忆
0 2 * * * /path/to/maintenance.py daily

# 每周日凌晨 3 点执行周维护
0 3 * * 0 /path/to/maintenance.py weekly

# 每日增量备份
0 4 * * * /path/to/backup.sh incr
```

---

## 6. 故障排查

### 6.1 常见问题

| 问题 | 症状 | 排查步骤 | 解决方案 |
|:---|:---|:---|:---|
| **连接超时** | 查询超时 | 检查连接池状态 | 增加连接池大小 |
| **内存不足** | OOM 错误 | 检查内存使用 | 优化查询或增加内存 |
| **磁盘满** | 写入失败 | 检查磁盘空间 | 清理或扩容 |
| **锁等待** | 查询阻塞 | 检查锁状态 | 优化事务或杀掉阻塞进程 |

### 6.2 排查脚本

```python
def diagnose() -> dict:
    """诊断脚本"""
    import psycopg2
    
    conn = psycopg2.connect(
        host="localhost",
        database="wali-agents-memory",
        user="postgres"
    )
    cur = conn.cursor()
    
    # 检查连接数
    cur.execute("SELECT COUNT(*) FROM pg_stat_activity")
    connections = cur.fetchone()[0]
    
    # 检查锁等待
    cur.execute("""
        SELECT COUNT(*) FROM pg_locks l
        JOIN pg_stat_activity a ON l.pid = a.pid
        WHERE NOT l.granted
    """)
    locks = cur.fetchone()[0]
    
    # 检查表大小
    cur.execute("""
        SELECT tablename, pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename))
        FROM pg_tables WHERE schemaname = 'public'
        ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC
        LIMIT 5
    """)
    table_sizes = cur.fetchall()
    
    conn.close()
    
    return {
        'connections': connections,
        'waiting_locks': locks,
        'top_tables': table_sizes
    }
```

### 6.3 紧急处理

```bash
# 杀掉所有阻塞进程
SELECT pg_terminate_backend(pid)
FROM pg_stat_activity
WHERE state = 'active' AND query_start < NOW() - INTERVAL '5 minutes';

# 强制释放锁
SELECT pg_terminate_backend(pid)
FROM pg_locks
WHERE NOT granted;

# 紧急重启
systemctl restart postgresql
systemctl restart wali-memory-service
```

---

## 附录

### A. 运维检查清单

| 检查项 | 频率 | 负责人 |
|:---|:---|:---|
| 监控告警 | 实时 | 运维 |
| 备份验证 | 每日 | DBA |
| 磁盘空间 | 每日 | 运维 |
| 日志审计 | 每周 | 安全 |
| 性能报告 | 每月 | DBA |

### B. 联系人

| 角色 | 联系方式 |
|:---|:---|
| 运维负责人 | ops@example.com |
| DBA | dba@example.com |
| 紧急联系 | +86-xxx-xxxx-xxxx |

---

**本文档为 pg-skl-agents-memory 运维的唯一真理源（SSOT）**
