# Agent Memory 安装指南 (pg-skl-agents-memory)

## 概述

pg-skl-agents-memory 是一个高性能的 Agent 记忆体系统。本安装器提供智能、安全、跨平台的安装体验。

## 快速开始

### 交互模式（推荐）
```powershell
cd setup
python setup.py
```

### 非交互模式
```powershell
python setup.py --non-interactive
```

### 指定安装目录
```powershell
python setup.py --install-dir "D:\wali-lns-install"
```

## 技术标准要求

| 组件 | 最低版本 | 说明 |
|:---|:---|:---|
| PostgreSQL | >= 18.0 | 核心数据库 |
| pgvector | >= 0.8.0 | 向量搜索支持（SQL-only 版本） |
| Python | >= 3.14.0 | 运行时环境 |

## 安装目录策略

安装程序自动选择最优安装位置：

1. **优先最大空间盘符**: 自动选择剩余空间最大的非系统盘
2. **回退 C 盘**: 如果没有其他盘符，则使用 C 盘

```
<最大空间盘符>:\wali-lns-install\
├── postgresql\           # PostgreSQL 安装
│   ├── bin\              # 可执行文件
│   ├── lib\              # 库文件
│   └── data\             # 数据目录
├── logs\                 # 日志目录
├── downloads\            # 下载缓存
└── backups\              # 备份目录
```

## 智能复用机制

安装程序具备智能复用能力，避免重复下载和安装：

### 下载文件复用

| 检查项 | 行为 |
|:---|:---|
| 文件存在 | 计算 SHA256 校验和 |
| 校验通过 | 跳过下载，直接使用 |
| 校验失败 | 删除损坏文件，重新下载 |

### 安装目录复用

| 检查项 | 行为 |
|:---|:---|
| 目录存在 | 验证核心文件完整性 |
| 完整性通过 | 跳过安装，直接使用 |
| 完整性失败 | 备份旧目录，重新安装 |

### 数据目录复用

| 检查项 | 行为 |
|:---|:---|
| 数据目录存在 | 验证 PG_VERSION、配置文件等 |
| 完整性通过 | 跳过初始化，保留数据 |
| 完整性失败 | 备份旧数据，重新初始化 |

### 服务复用

| 检查项 | 行为 |
|:---|:---|
| 服务运行中 | 检测端口 5432 占用 |
| 连接成功 | 跳过启动，直接使用 |
| 连接失败 | 尝试重启服务 |

## 常用命令选项

| 选项 | 说明 |
|:---|:---|
| `--non-interactive` | 非交互模式部署 |
| `--install-dir <路径>` | 指定安装根目录 |
| `--dry-run` | 仅输出安装计划，不执行 |
| `--verify-only` | 仅验证安装 |
| `--skip-postgres` | 跳过 PostgreSQL 安装 |
| `--skip-pgvector` | 跳过 pgvector 安装 |

## 目录结构

```
setup/
├── setup.py                   # 主安装器
├── install.bat                # Windows 一键安装
├── install.sh                 # Linux/macOS 一键安装
├── requirements.txt           # Python 依赖
├── docker-compose.yml         # Docker 部署（可选）
├── scripts/                   # 安装脚本
│   ├── install_paths.py       # 统一路径配置
│   ├── install_postgres.py    # PostgreSQL 安装
│   ├── install_pgvector_sql.py # pgvector SQL-only 安装
│   ├── service_manager.py     # 服务管理
│   ├── verify_installation.py # 安装验证
│   ├── verify_pgvector.py     # pgvector 验证
│   ├── backup_manager.py      # 备份管理
│   └── uninstall.py           # 卸载脚本
├── sql/
│   └── init_database.sql      # 数据库 Schema
├── config/
│   └── memory_config.json     # 配置模板
└── docs/
    ├── INSTALLATION_STANDARD.md # 安装技术标准
    └── PGVECTOR_BUILD_GUIDE.md  # pgvector 构建指南
```

## 验证安装

```powershell
python scripts/verify_installation.py
```

## 故障排查

### 查看日志
```powershell
type <安装目录>\logs\install-*.log
```

### PostgreSQL 连接问题
```powershell
pg_isready -h 127.0.0.1 -p 5432
```

### pgvector 验证
```powershell
python scripts/verify_pgvector.py
```

## 详细文档

- [安装技术标准规范](./docs/INSTALLATION_STANDARD.md)
- [pgvector 构建指南](./docs/PGVECTOR_BUILD_GUIDE.md)
