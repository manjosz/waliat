# pgvector 编译指南：Agent Memory System

**适用范围**: pgvector 编译问题排查与解决
**依赖脚本**: `setup/scripts/*.py`

---

## 1. 概述

### 1.1 pgvector 简介

pgvector 是 PostgreSQL 的向量相似度搜索扩展，支持：
- 存储和查询向量嵌入
- 余弦相似度搜索
- 欧几里得距离搜索
- 内积搜索

### 1.2 版本要求

| 组件 | 版本 | 说明 |
|:---|:---|:---|
| pgvector | 0.8.0 | 向量扩展 |
| PostgreSQL | 18.1 | 关系型数据库 |
| GCC | >= 4.9 | C 编译器 |

---

## 2. 编译环境准备

### 2.1 Windows 环境

#### 2.1.1 安装 Visual Studio Build Tools

```powershell
# 下载 Visual Studio Build Tools
# 地址: https://visualstudio.microsoft.com/visual-cpp-build-tools/

# 安装组件:
# - MSVC v143 - VS 2022 C++ x64/x86 生成工具
# - Windows 11 SDK (或对应版本)
# - C++ ATL 用于最新生成工具
```

#### 2.1.2 配置编译环境

```powershell
# 打开 "x64 Native Tools Command Prompt for VS 2022"
cd E:\wali-lns	ools\postgresql\contribector

# 编译
nmake /F Makefile.win
nmake /F Makefile.win install
```

### 2.2 Linux 环境

```bash
# Ubuntu/Debian
sudo apt-get install -y gcc make perl python3 pkg-config
sudo apt-get install -y postgresql-server-dev-18

# CentOS/RHEL
sudo dnf install -y gcc make perl python3 pkg-config
sudo dnf install -y postgresql18-devel
```

### 2.3 macOS 环境

```bash
# 安装 Xcode Command Line Tools
xcode-select --install

# 使用 Homebrew 安装 PostgreSQL 开发包
brew install postgresql@18
brew link --force postgresql@18
```

---

## 3. 编译步骤

### 3.1 标准编译流程

```bash
# 进入 pgvector 源码目录
cd tools/postgresql/contrib/vector

# 清理旧编译
make clean

# 配置编译
make

# 安装
make install

# 验证安装
psql -d agent_memory -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

### 3.2 Windows 编译

```powershell
# 在 "x64 Native Tools Command Prompt for VS 2022" 中执行
cd E:\wali-lns	ools\postgresql\contribector

# 编译
nmake /F Makefile.win

# 安装
nmake /F Makefile.win install
```

### 3.3 自定义编译选项

```bash
# 指定 PostgreSQL 安装路径
make PG_CONFIG=/path/to/pg_config
make PG_CONFIG=/path/to/pg_config install
```

---

## 4. 常见编译错误

### 4.1 错误: `pg_config not found`

**原因**: PostgreSQL 开发文件未安装

**解决**:
```bash
# Ubuntu/Debian
sudo apt-get install postgresql-server-dev-18

# CentOS/RHEL
sudo dnf install postgresql18-devel
```

### 4.2 错误: `could not determine integerDatetimes`

**原因**: 编译时使用的 PostgreSQL 版本与运行时不一致

**解决**:
```bash
# 确保使用相同版本的 pg_config
which pg_config
ls -la /usr/lib/postgresql/*/bin/pg_config
```

### 4.3 错误: `unrecognized token type`

**原因**: PostgreSQL 版本不兼容

**解决**:
```bash
# 检查 PostgreSQL 版本
psql --version

# 下载对应版本的 pgvector
# https://github.com/pgvector/pgvector/releases
```

### 4.4 错误: `permission denied`

**原因**: 编译输出目录权限不足

**解决**:
```bash
# 授权
sudo chown -R $(whoami):$(whoami) tools/postgresql/contrib/vector

# 或使用 sudo
cd tools/postgresql/contrib/vector
sudo make install
```

---

## 5. SQL-only 安装（替代方案）

如果编译失败，可以使用 SQL-only 模式：

### 5.1 安装 SQL 扩展

```bash
# 查找 SQL 安装脚本
ls tools/postgresql/share/extension/vector--*.sql

# 安装扩展
psql -d agent_memory -f tools/postgresql/share/extension/vector--0.8.0.sql
```

### 5.2 验证安装

```sql
-- 检查扩展
SELECT * FROM pg_extension WHERE extname = 'vector';

-- 创建测试向量
CREATE TABLE test_vector (embedding vector(3));
INSERT INTO test_vector VALUES ('[1,2,3]');
SELECT * FROM test_vector ORDER BY embedding <-> '[3,2,1]' LIMIT 1;
```

---

## 6. 性能优化

### 6.1 索引推荐 (HNSW)

> [!IMPORTANT]
> **HNSW**（Hierarchical Navigable Small World）是 Agent Memory 系统唯一推荐的索引类型。相较于过时的 IVFFlat，HNSW 在高并发、不断更新的数据集下具有极高的召回率（Recall）和极低的延迟。

```sql
-- HNSW 索引 (推荐标准，pgvector 0.5.0+)
-- 参数说明:
-- m: 每个节点的连接数 (推荐 16-64)
-- ef_construction: 构建索引时的搜索集大小 (推荐 64-200)
CREATE INDEX ON table_name USING hnsw (embedding vector_cosine_ops)
WITH (m = 16, ef_construction = 64) WHERE embedding IS NOT NULL;
```

### 6.2 查询优化

```sql
-- 设置有效载荷
SET hnsw.ef_search = 100;

-- 使用近似最近邻搜索
SELECT id, embedding, embedding <-> query_vector AS distance
FROM table_name
ORDER BY embedding <-> query_vector
LIMIT 10;
```

---

## 7. 验证测试

### 7.1 运行 pgvector 测试

```bash
# 进入测试目录
cd tools/postgresql/contrib/vector

# 运行测试
make installcheck
```

### 7.2 集成测试

```python
from scripts.memory_manager import MemoryManager

# 初始化
mm = MemoryManager()

# 测试向量存储
mm.remember(
    key="test_embedding",
    value={"text": "测试文本"},
    tags=["test"],
    generate_embedding=True
)

# 验证
result = mm.search("测试文本", limit=1)
print(f"搜索结果: {result}")
```

---

**pgvector 编译指南完成！**
