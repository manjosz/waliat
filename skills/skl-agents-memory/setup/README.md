# Agent Memory 安装指南 (skl-agents-memory)

## 概述

skl-agents-memory 是一个高性能的 Agent 记忆体系统。本安装器提供“零卡死”、“顶级安全”且“极致幂等”的安装体验。

## 快速开始

### 1. 推荐安装 (交互模式)
```powershell
cd setup
python setup.py
```
*交互模式会引导您完成路径选择、组件检测及 `--dry-run` 计划预览。*

### 2. 自动化部署 (非交互模式)
```bash
python setup.py --non-interactive --download-dir="C:\Downloads" --stop-if-needed
```

## 技术标准要求

| 组件 | 最低版本 | 说明 |
| :--- | :--- | :--- |
| **PostgreSQL** | >= 18.0 | 核心数据库 |
| **pgvector** | >= 0.8.0 | 向量搜索支持 |
| **Python** | >= 3.14.0 | 运行时环境 |

## 核心优化特性 (Ultimate Optimization)

1.  **零卡死 (Zero-Stall)**: 遇到版本冲突或环境异常时，自动尝试多种修复方案，确保安装成功。
2.  **顶级安全**: 全链路 SHA256 校验和 GPG 签名验证；数据库迁移受事务保护并支持自动回滚。
3.  **Windows 优化**: pgvector 采用 SQL-only 版本，无需手动编译，全程自动化安装。
4.  **大表保护**: 自动识别规模超过 1GB 的数据库表，强制提示备份并支持 `--dry-run-db-migration`。

## 常用命令选项

| 选项 | 说明 |
| :--- | :--- |
| `--dry-run` | 仅输出安装计划，不执行任何实际更改。 |
| `--non-interactive` | 非交互模式部署。 |
| `--download-dir=<路径>` | 自定义组件下载路径。 |
| `--stop-if-needed` | 安装过程中自动停止冲突的服务。 |
| `--log-format=json` | 输出 JSON 格式日志，便于自动审计。 |

## 详细文档

*   [安装技术标准规范 (INSTALLATION_STANDARD.md)](./docs/INSTALLATION_STANDARD.md)
*   [pgvector 安装指南 (PGVECTOR_BUILD_GUIDE.md)](./docs/PGVECTOR_BUILD_GUIDE.md)

## 故障排查

若遇到安装失败，请首选检查日志文件：`<安装目录>/logs/install-YYYYMMDD.log`。

### pgvector 安装失败
安装程序会自动尝试修复。如果仍然失败，请运行：
```powershell
# 自动修复 pgvector
python scripts/install_pgvector.py --fix
```

### PostgreSQL 连接问题
```powershell
# 检查 PostgreSQL 是否运行
pg_isready -h 127.0.0.1 -p 5432

## 验证安装
```powershell
python scripts/verify_installation.py
```
