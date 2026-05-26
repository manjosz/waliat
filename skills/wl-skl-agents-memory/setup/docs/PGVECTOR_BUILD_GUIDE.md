# pgvector 安装指南：Agent Memory 系统

本文档定义 pgvector 的安装标准。**推荐使用 SQL-only 版本，全程自动化安装，无需手动编译！**

---

## 1. 概述与版本要求

| 组件 | 版本 | 说明 |
| :--- | :--- | :--- |
| pgvector | >= 0.8.0 | 向量扩展 |
| PostgreSQL | >= 18.0 | 关系型数据库 |

## 2. 安装方式选择

| 方式 | 难度 | 说明 |
| :--- | :--- | :--- |
| **SQL-only (推荐)** | ⭐ 简单 | 全自动，无需编译，一行命令安装 |
| 预编译 Binary | ⭐⭐ 中等 | 下载预编译文件，手动复制 |
| 手动编译 | ⭐⭐⭐ 复杂 | 需要 Visual Studio Build Tools |

## 3. SQL-only 安装 (推荐)

### 3.1 自动安装

```powershell
# 进入安装目录
cd setup

# 运行安装脚本 (全自动)
python scripts/install_pgvector.py --non-interactive
```

### 3.2 手动安装 (一步到位)

```powershell
$pgHome = "C:\Users\<用户名>\PostgreSQL"

# 创建扩展目录
New-Item -ItemType Directory -Force -Path "$pgHome\share\extension"

# 创建 vector.control (版本号必须用引号!)
@"
# pgvector extension (SQL-only version)
comment = 'vector data type and similarity functions (SQL-only)'
default_version = '0.8.0'
module_pathname = '$libdir/vector'
relocatable = true
"@ | Out-File -FilePath "$pgHome\share\extension\vector.control" -Encoding UTF8

# 创建 SQL 文件
@"
CREATE EXTENSION IF NOT EXISTS vector;
"@ | Out-File -FilePath "$pgHome\share\extension\vector--0.8.0.sql" -Encoding UTF8

# 在数据库中启用扩展
& "$pgHome\bin\psql.exe" -h 127.0.0.1 -U postgres -d postgres -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

## 4. 故障排查

| 问题 | 解决方案 |
|------|---------|
| 创建扩展失败 | 运行 `python scripts/install_pgvector.py --fix` 自动修复 |
| control 文件语法错误 | 检查 `default_version = '0.8.0'` 版本号是否用引号包裹 |
| 连接失败 | 使用 `127.0.0.1` 替代 `localhost` |

### 4.1 Linux 编译安装 (备选)
```bash
# Ubuntu/Debian 示例
sudo apt-get install postgresql-server-dev-18
git clone --branch v0.8.1 https://github.com/pgvector/pgvector.git
cd pgvector
make
sudo make install
```

### 4.2 PG18 兼容性修复
若遇到编译问题，运行项目提供的修复脚本：
```bash
python scripts/fix_pgvector_pg18.py
```

## 5. 性能优化建议

> [!IMPORTANT]
> **HNSW 索引**：推荐用于生产环境。
> ```sql
> CREATE INDEX ON table_name USING hnsw (embedding vector_cosine_ops)
> WITH (m = 16, ef_construction = 64);
> ```
