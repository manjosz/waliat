# 安装技术标准规范

**文档编号**: INSTALLATION_STANDARD
**版本**: 1.0.0
**适用范围**: Agent Memory 系统安装配置
**最后更新**: 2026-02-13

---

## 目录

1. [规范概述](#1-规范概述)
2. [目录结构规范](#2-目录结构规范)
3. [文件命名规范](#3-文件命名规范)
4. [技术栈版本规范](#4-技术栈版本规范)
5. [pgvector安装规范](#5-pgvector安装规范)
6. [工具、开源库、编译环境版本限制](#6-工具开源库编译环境版本限制)
7. [跨平台兼容性规范](#7-跨平台兼容性规范)
8. [服务自启动规范](#8-服务自启动规范)
9. [SQL标准规范](#9-sql标准规范)
10. [附录](#10-附录)

---

## 1. 规范概述

本文档定义了 **Agent Memory** 环境安装的强制性技术标准，是所有安装相关决策的唯一真理源（SSOT）。

### 1.1 适用范围

| 层级 | 范围 | 说明 |
|:---|:---|:---|
| **安装层** | `setup/` | 所有安装脚本和配置 |
| **文档层** | `docs/` | 技术规范文档 |
| **SQL层** | `sql/` | 数据库初始化脚本 |

### 1.2 规范等级

| 标记 | 含义 | 约束 |
|:---|:---|:---|
| ⭐ | 强制性标准 | 必须遵守，违背需记录并评审 |
| ℹ️ | 推荐实践 | 建议遵守，提升质量 |
| ⚠️ | 注意事项 | 需要注意，避免问题 |

---

## 2. 目录结构规范

### 2.1 标准结构

```
setup/                                    # ⭐ 强制：安装入口目录
├── setup.py                              # ⭐ 主安装器 (Python >= 3.14.0)
├── docker-compose.yml                    # Docker Compose 部署配置
├── README.md                             # ⭐ 使用指南
├── scripts/                              # ⭐ 安装脚本目录 (Python >= 3.14.0)
│   ├── install_pgvector_sql.py          # ⭐ pgvector SQL-only 安装
│   ├── verify_installation.py            # ⭐ 安装验证
│   ├── service_manager.py                # ⭐ 跨平台服务管理
│   ├── fix_pgvector_pg18.py             # ⭐ PostgreSQL 18 兼容性修复
│   ├── build_pgvector_windows.py         # ⭐ Windows pgvector 编译
│   └── set_env.py                       # ⭐ 环境变量设置
├── sql/                                  # ⭐ SQL 初始化脚本目录
│   └── init_database.sql                 # ⭐ Agent Memory v3.0+ 标准 Schema
├── config/                               # 配置文件目录（安装时生成）
├── logs/                                 # 安装日志目录
└── docs/                                 # 详细文档目录
    ├── INSTALLATION_STANDARD.md          # ⭐ 本文档 - 技术规范
    └── PGVECTOR_BUILD_GUIDE.md           # pgvector 编译指南
```

### 2.2 禁止出现的结构

| 禁止项 | 原因 | 替代方案 |
|:---|:---|:---|
| `scripts/setup/` | 冗余目录 | 使用 `setup/` |
| 绝对路径 | 不可移植 | 使用相对路径或动态计算 |
| 硬编码密码 | 安全风险 | 环境变量或配置文件 |
| 嵌入脚本代码 | 难以维护 | 独立脚本 + 引用 |

### 2.3 路径标准

| 路径类型 | 标准格式 | 示例 |
|:---|:---|:---|
| 系统下载目录 | `<用户下载目录>` | `C:\Users\<用户名>\Downloads` (Windows) 或 `/home/<用户名>/Downloads` (Linux/Mac) |
| 安装基础目录 | `<用户下载目录>/wali-lns-install` | `C:\Users\<用户名>\Downloads\wali-lns-install` |
| PostgreSQL目录 | `<安装基础目录>/postgresql` | `C:\Users\<用户名>\Downloads\wali-lns-install\postgresql` |
| 数据目录 | `<PostgreSQL目录>/data` | `C:\Users\<用户名>\Downloads\wali-lns-install\postgresql\data` |
| 项目根目录 | `<项目根目录>` | `D:\wali-lns` 或 `/home/user/wali-lns` |
| 配置文件 | `setup/config/memory_config.json` | JSON 格式 |

**关键原则**：
- ⭐ 所有下载和安装文件默认保存到系统下载目录
- ⭐ 安装基础目录：`~/Downloads/wali-lns-install`
- ⭐ 禁止将安装文件污染项目目录
- ⭐ 项目目录保持干净，只包含代码和配置

---

## 3. 文件命名规范

### 3.1 命名约定

| 类型 | 规则 | 示例 |
|:---|:---|:---|
| Python 脚本 | snake_case | `install_pgvector.py` |
| SQL 文件 | snake_case | `init_database.sql` |
| 配置文件 | snake_case | `memory_config.json` |
| 文档 | kebab-case | `installation-standard.md` |

### 3.2 扩展名规范

| 扩展名 | 用途 | 要求 |
|:---|:---|:---|
| `.py` | Python 脚本 | ⭐ 必须有版本检查 |
| `.sql` | SQL 脚本 | ⭐ 必须符合 Agent Memory v3.0+ |
| `.yml` / `.yaml` | Docker Compose | ⭐ 必须有版本标记 |
| `.md` | 文档 | ⭐ 禁止嵌入脚本代码 |

---

## 4. 技术栈版本规范

### 4.1 核心组件版本矩阵

| 组件 | 版本 | 最低版本 | 最高版本 | 状态 |
|:---|:---:|:---:|:---:|:---:|
| **PostgreSQL** | **18.1** | 18.0 | 18.x | ⭐ 锁定 18.1 |
| **pgvector** | **0.8.0** | 0.8.0 | 0.8.x | ⭐ 锁定 0.8.0 |
| **Python** | **3.14+** | 3.14.0 | - | ⭐ 强制 |
| **pgvector (Python)** | **0.2.9+** | 0.2.4 | - | 推荐 |

### 4.2 Python 版本强制要求

**⭐ 强制要求：Python >= 3.14.0**

所有 Python 脚本必须在文件顶部添加版本检查：

```python
#!/usr/bin/env python3
"""
安装验证脚本
遵循 wali-lns STANDARDS 规范
"""

import sys

def require_python_version(min_version: tuple) -> None:
    """
    检查 Python 版本是否满足最低要求
    
    Args:
        min_version: 最低版本元组，如 (3, 14, 0)
        
    Raises:
        SystemExit: 版本不满足要求时退出
    """
    if sys.version_info < min_version:
        print(f"错误: 需要 Python >= {'.'.join(map(str, min_version))}, 当前版本: {sys.version}")
        sys.exit(1)

require_python_version((3, 14, 0))
```

### 4.3 版本检查点

| 类型 | 检查位置 | 检查方法 |
|:---|:---|:---|
| Python 脚本 | 文件顶部 | `sys.version_info` |
| Dockerfile | FROM 镜像 | 固定标签 |
| docker-compose.yml | image 标签 | 固定标签 |
| requirements.txt | 包版本 | 固定版本 |

---

## 5. pgvector安装规范

### 5.1 安装方法对比

| 方法 | 适用场景 | 优点 | 缺点 |
|:---|:---|:---|:---|
| **SQL-only** (推荐) | Windows、快速部署 | 无需编译、跨平台 | 不支持 HNSW/IVFFlat |
| **编译版** | Linux/macOS、需要完整功能 | 支持所有索引 | 需要编译环境 |

### 5.2 SQL-only 版本安装

**适用场景**：
- Windows 环境
- 快速部署
- 不需要 HNSW/IVFFlat 索引

**使用脚本**：
```bash
cd <项目根目录>/skills/skl-agents-memory/setup/scripts
python install_pgvector_sql.py --pgroot "~/Downloads/wali-lns-install/postgresql"
```

### 5.3 编译版本安装

**适用场景**：
- 需要 HNSW/IVFFlat 索引
- 生产环境高性能需求
- 有编译环境

**使用脚本**：
```bash
cd <项目根目录>/skills/skl-agents-memory/setup/scripts
python build_pgvector_windows.py --pgroot "~/Downloads/wali-lns-install/postgresql"
```

### 5.4 PostgreSQL 18 兼容性

**问题**：PostgreSQL 18 改变了 `vacuum_delay_point()` 函数签名

**解决方案**：
```bash
cd <项目根目录>/skills/skl-agents-memory/setup/scripts
python fix_pgvector_pg18.py --pgvector-dir "~/Downloads/wali-lns-install/pgvector"
```

---

## 6. 工具、开源库、编译环境版本限制

### 6.1 版本矩阵

| 类别 | 工具/库 | 版本 | 最低版本 | 最高版本 | 说明 |
|:---|:---|:---:|:---:|:---:|:---|
| **数据库** | PostgreSQL | **18.1** | 18.0 | 18.x | ⭐ 锁定 18.1 |
| **扩展** | pgvector | **0.8.0** | 0.8.0 | 0.8.x | ⭐ 锁定 0.8.0 |
| **语言** | Python | **3.14+** | 3.14 | - | ⭐ 强制 |
| **驱动** | psycopg2 | **2.9.9+** | 2.9.0 | - | 二进制版本 |
| **计算** | numpy | **1.24+** | 1.20 | - | - |
| **向量** | pgvector (PyPI) | **0.2.4+** | 0.2.0 | - | Python 包 |
| **OS** | Windows | **10/11** | 10 | 11 | x64 必需 |

### 6.2 技术选型约束

```yaml
constraints:
  database:
    engine: "postgresql_only"
    reason: "Agent Memory v3.0+ 强制要求"
    alternatives_allowed: false

  vector_storage:
    extension: "pgvector_only"
    type: "sql_only_preferred"
    reason: "PostgreSQL 18 兼容性"

  python_packages:
    psycopg2:
      source: "binary_only"
      reason: "避免编译依赖"
      command: "pip install psycopg2-binary"

    numpy:
      version_constraint: ">=1.24.0"
      reason: "性能优化"

  installation:
    method: "portable_only"
    path: "~/Downloads/wali-lns-install/postgresql"
    reason: "绿色安装，无需管理员权限，保存到系统下载目录"

  service:
    auto_start: true
    required: true
    reason: "后台数据服务必须随系统启动，确保Agent Memory可用"
    implementation:
      windows: "注册为Windows服务或使用任务计划程序"
      linux: "systemd服务单元"
      macos: "launchd plist"
```

### 6.3 禁止使用的技术

| 技术 | 禁止原因 | 替代方案 |
|:---|:---|:---|
| MySQL/MariaDB | 不符合 Agent Memory 标准 | PostgreSQL 18.1 |
| MongoDB | 不符合 Agent Memory 标准 | PostgreSQL + JSONB |
| SQLite | 不满足并发需求 | PostgreSQL 18.1 |
| pgvector C 扩展 (编译版) | PostgreSQL 18 不兼容 | SQL-only 版本 |
| Docker | 超出当前范围 | 便携版本 |

---

## 7. 跨平台兼容性规范

### 7.1 支持平台

| 平台 | 架构 | 支持级别 | 测试状态 |
|:---|:---:|:---:|:---:|
| Windows 10 | x64 | ⭐ 完全支持 | 已测试 |
| Windows 11 | x64 | ⭐ 完全支持 | 已测试 |
| Windows Server 2019 | x64 | ⚠️ 理论支持 | 未测试 |
| Ubuntu 22.04 | x64 | 📅 计划 | - |
| macOS 14 | x64/ARM | 📅 计划 | - |

### 7.2 跨平台路径处理

所有路径操作必须使用 `pathlib`：

```python
from pathlib import Path

# ✅ 正确：使用 pathlib
project_root = Path(__file__).parent.parent.parent
pg_root = project_root / "tools" / "postgresql"

# ❌ 错误：使用字符串拼接
pg_root = project_root + "/tools/postgresql"
```

### 7.3 服务管理

使用 `service_manager.py` 脚本实现跨平台服务管理：

| 平台 | 实现方式 | 需要管理员权限 |
|:---|:---|:---|
| Windows | Windows Service 或 Task Scheduler | ⭐ 是 |
| Linux | systemd service 单元 | ⭐ 是 |
| macOS | launchd plist | ⭐ 是 |

**使用服务管理脚本**：

```bash
cd <项目根目录>/skills/skl-agents-memory/setup/scripts

# 查看服务状态
python service_manager.py status

# 启动服务
python service_manager.py start

# 停止服务
python service_manager.py stop

# 配置开机自启
python service_manager.py enable
```

---

## 8. 服务自启动规范

### 8.1 自启动要求

| 组件 | 是否必须自启动 | 启动依赖 | 失败处理 |
|:---|:---:|:---|:---|
| PostgreSQL | ⭐ 必须 | 网络服务 | 告警 + 重试 |
| Agent 服务 | ⭐ 必须 | PostgreSQL | 告警 + 退出 |

### 8.2 自启动配置

**使用服务管理脚本配置自启动**（需要管理员权限）：

```bash
# 进入脚本目录
cd <项目根目录>/skills/skl-agents-memory/setup/scripts

# 配置开机自启动（需要管理员权限）
python service_manager.py enable
```

---

## 9. SQL标准规范

### 9.1 Agent Memory v3.0+ Schema

所有 SQL 文件必须符合 Agent Memory v3.0+ 标准：

| 表名 | 说明 | 关键字段 |
|:---|:---|:---|
| `agent_memories` | Agent 记忆主表 | id, agent_id, memory_key, memory_value, memory_type, importance, tags |
| `memory_access_logs` | 记忆访问日志 | id, agent_id, memory_key, operation, trigger_type, trigger_reason |
| `memory_history` | 记忆历史表 | id, agent_id, memory_key, old_value, new_value, operation |

### 9.2 向量存储标准

**SQL-only 版本使用 JSONB 存储向量**：

```sql
-- ✅ 正确：使用 JSONB 存储向量
CREATE TABLE agent_memories (
    embedding_json JSONB DEFAULT NULL
);

-- ❌ 错误：尝试使用 vector 类型
CREATE TABLE agent_memories (
    embedding vector(1536)
);
```

### 9.3 索引规范

| 索引类型 | 适用场景 | 创建语句 |
|:---|:---|:---|
| GIN (JSONB) | 向量相似度搜索 | `CREATE INDEX ... USING GIN (embedding_json)` |
| B-tree | 精确匹配 | `CREATE INDEX ... ON table (agent_id, memory_key)` |
| GIN (Array) | 标签数组查询 | `CREATE INDEX ... USING GIN (tags)` |

---

## 10. 附录

### 10.1 相关文档

- [Agent Memory v3.0+ 规范](../references/记忆体-设计规范与实现标准.md)
- [PostgreSQL 18.1 官方文档](https://www.postgresql.org/docs/18/)
- [pgvector 官方文档](https://github.com/pgvector/pgvector)

### 10.2 版本历史

| 版本 | 日期 | 变更 |
|:---|:---|:---|
| 1.0.0 | 2026-02-13 | 初始版本 |

---

**文档结束**
