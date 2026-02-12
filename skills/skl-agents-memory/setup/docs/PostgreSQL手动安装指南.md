# PostgreSQL 手动安装指南：Agent Memory System

**适用范围**: 手动安装 PostgreSQL 18.1 和 pgvector
**依赖脚本**: `scripts/*.py`

---

## 1. Windows 安装

### 1.1 下载 PostgreSQL

```powershell
# 方法 1: 使用 EDB 安装程序
# 下载地址: https://www.enterprisedb.com/downloads/postgres-postgresql-downloads

# 方法 2: 使用便携版本（推荐）
# 下载地址: https://get.enterprisedb.com/postgresql/postgresql-18.1-1-windows-x64-binaries.zip
```

### 1.2 安装步骤

```powershell
# 1. 解压到系统下载目录
Expand-Archive -Path postgresql-18.1-1-windows-x64-binaries.zip -DestinationPath ~/Downloads/wali-lns-install/postgresql

# 2. 设置环境变量
[Environment]::SetEnvironmentVariable(
    "PATH",
    $env:PATH + ";E:\wali-lns	ools\postgresqlin",
    "Machine"
)

# 3. 初始化数据库
& "E:\wali-lns	ools\postgresqlin\initdb.exe" -D "E:\wali-lns	ools\postgresql\data"

# 4. 启动服务
& "E:\wali-lns	ools\postgresqlin\pg_ctl.exe" start -D "E:\wali-lns	ools\postgresql\data"
```

### 1.3 配置 postgresql.conf

```ini
# ~/Downloads/wali-lns-install/postgresql/data/postgresql.conf

listen_addresses = 'localhost'
port = 5432
max_connections = 100
shared_buffers = 256MB
work_mem = 16MB
max_wal_size = 1GB
min_wal_size = 512MB
log_timezone = 'Asia/Shanghai'
datestyle = 'iso, mdy'
timezone = 'Asia/Shanghai'
```

---

## 2. Linux 安装

### 2.1 使用包管理器

```bash
# Ubuntu/Debian
sudo sh -c 'echo "deb http://apt.postgresql.org/pub/repos/apt $(lsb_release -cs)-pgdg main" > /etc/apt/sources.list.d/pgdg.list'
wget --quiet -O - https://www.postgresql.org/media/keys/ACCC4CF8.asc | sudo apt-key add -
sudo apt-get update
sudo apt-get install postgresql-18 pgvector

# CentOS/RHEL
sudo dnf install postgresql18-server postgresql18-contrib
```

### 2.2 手动编译

```bash
# 下载 PostgreSQL 源码
wget https://ftp.postgresql.org/pub/source/v18.1/postgresql-18.1.tar.gz
tar -xzf postgresql-18.1.tar.gz

# 安装依赖
sudo dnf install -y gcc make perl python3 pkgconfig

# 编译 PostgreSQL
cd postgresql-18.1
./configure --prefix=/opt/postgresql/18.1
make -j$(nproc)
sudo make install

# 编译 pgvector
cd ../postgresql-18.1/contrib/vector
make
sudo make install
```

---

## 3. macOS 安装

### 3.1 使用 Homebrew

```bash
# 安装 PostgreSQL
brew install postgresql@18
brew install pgvector

# 启动服务
brew services start postgresql@18
```

### 3.2 配置环境变量

```bash
# ~/.zshrc
export PATH="/usr/local/opt/postgresql@18/bin:$PATH"
export LDFLAGS="-L/usr/local/opt/postgresql@18/lib"
export CPPFLAGS="-I/usr/local/opt/postgresql@18/include"
```

---

## 4. pgvector 安装

### 4.1 SQL-only 安装（所有平台）

```bash
# 直接安装 SQL 扩展
psql -d agent_memory -f ~/Downloads/wali-lns-install/postgresql/share/extension/vector--0.8.0.sql
```

### 4.2 编译安装（可选）

```bash
# 进入 pgvector 目录
cd ~/Downloads/wali-lns-install/postgresql/contrib/vector

# 编译
make
make install

# 创建扩展
psql -d agent_memory -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

---

## 5. 数据库配置

### 5.1 创建数据库

```bash
# 创建数据库和用户
sudo -u postgres psql

CREATE DATABASE agent_memory;
CREATE USER memory_user WITH ENCRYPTED PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE agent_memory TO memory_user;
GRANT ALL ON SCHEMA public TO memory_user;
```

### 5.2 初始化 Schema

```bash
# 执行初始化脚本
psql -U memory_user -d agent_memory -f setup/sql/init_database.sql
```

---

## 6. 验证安装

### 6.1 检查 PostgreSQL

```bash
psql --version
# 预期输出: psql (PostgreSQL) 18.1
```

### 6.2 检查 pgvector

```bash
psql -d agent_memory -c "SELECT * FROM pg_extension WHERE extname = 'vector';"
# 预期输出: vector 扩展信息
```

### 6.3 运行验证脚本

```bash
python setup/scripts/verify_installation.py
```

---

## 7. 常见问题

### Q1: 端口冲突
```bash
# 检查端口占用
netstat -ano | findstr :5432

# 修改端口
# postgresql.conf 中设置 port = 5433
```

### Q2: 权限问题
```bash
# Linux/macOS: 修改数据目录权限
sudo chown -R $(whoami):$(whoami) /path/to/postgresql/data
```

### Q3: 内存不足
```bash
# 减少 shared_buffers
shared_buffers = 128MB
```

---

**PostgreSQL 安装完成！**
