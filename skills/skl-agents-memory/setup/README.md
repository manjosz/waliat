# Agent Memory 完整环境安装指南

## 概述

本安装器为 **skl-agents-memory** Skill 提供完整的运行环境安装。

## 快速开始

```powershell
cd <wali-lns安装目录>/skills/skl-agents-memory/setup
python setup.py
```

**说明**: `<wali-lns安装目录>` 是 wali-lns 项目的根目录，可以是任意路径（Windows/Linux/macOS）。

## 安装内容

- ✅ **PostgreSQL 18.1** - 关系型数据库
- ✅ **pgvector 0.8.0** - 向量扩展（SQL-only 版本）
- ✅ **Python 依赖** - psycopg2, numpy, pgvector 等
- ✅ **配置文件** - JSON 配置和环境变量
- ✅ **数据库结构** - 完整的表、索引、函数、触发器

## 命令选项

```powershell
python setup.py [选项]

选项:
  --skip-postgres    跳过 PostgreSQL 安装
  --skip-pgvector    跳过 pgvector 安装
  --skip-python      跳过 Python 环境安装
  --skip-config      跳过配置文件创建
  --skip-init        跳过数据库初始化
  --verify-only      仅验证安装
```

## 系统要求

| 项目 | 要求 |
|------|------|
| 操作系统 | Windows 10/11 x64 / Linux / macOS |
| Python | >= 3.14.0 |
| 磁盘空间 | >= 1GB |

## 目录结构

```
setup/                                    # 标准安装入口目录 (所有安装相关脚本)
├── setup.py                              # 主安装程序 (Python >= 3.14.0)
├── docker-compose.yml                    # Docker Compose 部署配置
├── README.md                             # 本文件 - 使用指南
│
├── scripts/                              # 安装脚本 (Python >= 3.14.0)
│   ├── install_pgvector_sql.py           # pgvector SQL-only 安装
│   ├── verify_installation.py            # 安装验证
│   ├── service_manager.py                # 服务管理 (Windows/Linux/macOS)
│   ├── fix_pgvector_pg18.py             # PostgreSQL 18 兼容性修复
│   ├── build_pgvector_windows.py         # Windows pgvector 编译
│   └── set_env.py                       # 环境变量设置
│
├── sql/                                  # SQL 初始化脚本
│   └── init_database.sql                # CBS-Memory v3.0+ 标准 (PostgreSQL 18.1 + pgvector 0.8.0)
│
├── config/                               # 配置文件（安装时生成）
├── logs/                                 # 安装日志
└── docs/                                 # 详细文档
    ├── INSTALLATION_STANDARD.md          # 技术规范、版本要求、路径约束
    └── PGVECTOR_BUILD_GUIDE.md           # pgvector 编译指南

scripts/                                  # 运行时脚本 (业务逻辑)
├── backends/                             # 后端实现
│   ├── base.py
│   ├── file_backend.py
│   └── postgresql_backend.py
├── memory_manager.py                     # 内存管理
├── init_agent_memory.py                  # Agent 初始化
└── migrate_to_postgres.py                # 数据迁移

references/                               # 参考文档
├── 记忆体-设计规范与实现标准.md            # 架构规范 (SSOT)
├── 记忆体-触发条件规范.md                  # 触发条件规范
├── 记忆体-数据库设计标准.md                # 数据库设计规范
├── 记忆体-Python架构设计.md               # Python 架构设计
├── 记忆体-智能记忆强化.md                  # 智能记忆强化
└── 运维标准/                             # 运维标准
    ├── README.md
    └── 备份与恢复标准.md                   # 备份恢复标准
```

**注意**: 所有安装相关脚本统一在 `setup/` 目录下，Python 版本要求 >= 3.14.0

## 详细文档

| 文档 | 说明 | 查看时机 |
|------|------|----------|
| [docs/INSTALLATION_STANDARD.md](./docs/INSTALLATION_STANDARD.md) | 技术选型、版本规范、路径约束 | 想知道为什么选这个版本 |
| [docs/PGVECTOR_BUILD_GUIDE.md](./docs/PGVECTOR_BUILD_GUIDE.md) | pgvector编译失败案例、解决方案 | 编译pgvector失败 |

## 安装后验证

```powershell
# 验证 PostgreSQL
psql --version

# 验证 pgvector
psql -d agent_memory -c "SELECT * FROM pg_extension WHERE extname = 'vector';"

# 验证数据库连接
python setup/scripts/verify_installation.py
```

## 常见问题

### Q1: Python 版本不满足要求
```
错误: Python 3.14+ is required
解决: 安装 Python 3.14 或更高版本
```

### Q2: PostgreSQL 安装失败
```
错误: PostgreSQL installation failed
解决: 检查防火墙设置，确保 5432 端口可用
```

### Q3: pgvector 编译失败
```
错误: pgvector compilation failed
解决: 参考 docs/PGVECTOR_BUILD_GUIDE.md 获取解决方案
```

## 下一步

安装完成后，请参考：
- [快速启动指南](../setup/docs/快速启动指南.md)
- [记忆体-设计规范与实现标准.md](../references/记忆体-设计规范与实现标准.md)
