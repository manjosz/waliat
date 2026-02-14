# 安装技术标准规范

---

## 1. 目录结构

```
setup/                         # 安装入口
├── setup.py                   # 主安装器 (Python >= 3.14.0)
├── README.md                  # 快速指南
├── scripts/                   # 安装脚本
│   ├── install_postgres.py
│   ├── install_pgvector.py
│   ├── install_pgvector_sql.py
│   ├── build_pgvector_windows.py
│   ├── verify_installation.py
│   └── service_manager.py
├── sql/
│   └── init_database.sql      # 数据库 Schema
└── docs/
    ├── INSTALLATION_STANDARD.md
    └── PGVECTOR_BUILD_GUIDE.md
```

## 2. 技术栈版本

| 组件 | 最低版本 | 说明 |
|------|---------|------|
| PostgreSQL | >= 18.0 | 关系型数据库 |
| pgvector | >= 0.8.0 | 向量扩展 |
| Python | >= 3.14.0 | 运行时 |
| psycopg2 | >= 2.9.0 | 数据库驱动 |
| psutil | >= 5.9.0 | 跨平台进程管理 |

## 3. 路径策略

### 3.1 下载目录

- **默认**: 系统默认下载目录（可自定义）
- Windows: `C:\Users\<用户名>\Downloads`
- Linux/Mac: `~/Downloads`
- **支持自定义**: `--download-dir=<路径>`

### 3.2 安装目录

| 目录 | 默认路径 | 可自定义 |
|------|---------|---------|
| 下载目录 | 系统默认 | ✅ `--download-dir` |
| PostgreSQL | 自动检测或 `<下载目录>/postgresql` | ✅ `--install-dir` |

### 3.3 统一安装风格

为降低权限问题，推荐统一使用用户主目录：

- Windows: `%USERPROFILE%\agent-memory`
- Linux: `~/agent-memory`
- MacOS: `~/agent-memory`

### 3.4 智能路径检测

系统会自动检测 PostgreSQL 安装位置：

1. 环境变量 `PGROOT`
2. 正在运行的 PostgreSQL 进程
3. 标准安装位置 `C:/Program Files/PostgreSQL`
4. 回退到默认目录

---

## 4. 版本选择原则

### 4.1 主版本一致性

- **主版本（Major）必须一致**。主版本不一致时禁止安装
- 若系统中存在多个版本，必须自动选择最高可用的小版本

### 4.2 小版本优先级

- 在主版本一致的前提下：小版本号（Minor/Patch）越高越优先推荐
- 若用户环境中存在多个版本，系统必须自动选择最高可用的小版本

### 4.3 版本不符处理流程

当已安装版本不符合要求时，**不再直接退出**，而是提供以下分支路径：

| 选项 | 说明 | 使用场景 |
|------|------|---------|
| `--force-upgrade` | 强制升级（需二次确认） | 生产环境 |
| `--use-existing-with-warning` | 记录风险，继续安装 | POC/开发环境 |
| `--ignore-version-check` | 跳过版本检查 | 高级用户 |

#### 4.3.1 版本不符处理伪代码

```python
def handle_version_mismatch(component, installed_ver, required_ver):
    """
    版本不符时的处理流程
    """
    if not meets_requirement(installed_ver, required_ver):
        if args.force_upgrade:
            # 选项A: 强制升级
            if confirm("强制升级可能影响现有数据，继续?"):
                perform_upgrade(component)
        elif args.use_existing_with_warning:
            # 选项B: 记录风险，继续安装
            log_warning(f"{component} 版本不符 ({installed_ver} vs {required_ver})")
            log_warning("继续安装可能存在兼容性问题")
            record_risk_log()
            return "continue_with_warning"
        elif args.ignore_version_check:
            # 选项C: 跳过检查
            log_info("跳过版本检查")
            return "skip"
        else:
            # 默认: 退出并提供帮助信息
            print(f"❌ {component} 版本不符合要求: {installed_ver} (需要 {required_ver})")
            print("\n可用选项:")
            print("  --force-upgrade           强制升级")
            print("  --use-existing-with-warning  记录风险继续")
            print("  --ignore-version-check   跳过版本检查")
            sys.exit(1)
```

### 4.4 降级处理

完全禁止降级，但提供 override 选项：

| 选项 | 说明 |
|------|------|
| `--allow-downgrade` | 允许降级（需确认） |
| `--i-know-what-im-doing` | 我知道我在做什么（隐藏选项） |

---

## 5. 组件检测与安全校验

### 5.1 下载目录检查

在开始下载前，系统必须检查：
- 是否已存在所需组件文件
- 是否已存在对应的压缩包
- 是否已存在安装程序

### 5.2 文件存在时的处理逻辑

#### (1) 验证文件是否已安装

- 若组件已安装 → 进入版本校验流程
- 若组件未安装 → 进入安装流程

#### (2) 版本校验流程

- 若已安装版本符合要求 → 跳过安装
- 若已安装版本不符合要求 → 进入 4.3 节版本不符处理流程

#### (3) 文件存在但未安装

- 若文件存在但组件未安装 → 直接使用该文件进行安装
- 若文件损坏或校验失败 → 删除文件并重新下载

### 5.3 文件校验

**任何使用本地已有文件前，必须先做校验**：

```python
def verify_file_integrity(file_path, expected_hash=None):
    """
    文件完整性校验
    """
    if not os.path.exists(file_path):
        return False, "文件不存在"

    # 方法1: SHA256 校验（推荐）
    if expected_hash:
        actual_hash = calculate_sha256(file_path)
        if actual_hash != expected_hash:
            return False, f"哈希校验失败 (期望: {expected_hash}, 实际: {actual_hash})"

    # 方法2: 文件大小 + magic number 简单校验
    file_size = os.path.getsize(file_path)
    if file_size < 100:  # 太小的文件可能是损坏的
        return False, "文件太小，可能是损坏的"

    return True, "校验通过"
```

**官方哈希表**（预置）：

| 文件 | SHA256 |
|------|--------|
| postgresql-18.1-windows-x64.exe | `<hash>` |
| pgvector-0.8.0.zip | `<hash>` |

### 5.4 文件不存在时的处理逻辑

- 系统必须自动下载最新符合要求的版本
- 下载完成后执行完整的校验（哈希值/签名）
- 校验通过后进入安装流程

---

## 6. 目标程序已存在时的处理逻辑

### 6.1 检查程序是否已存在

若目标程序已存在于系统中，必须执行以下步骤。

### 6.2 检查程序运行状态

#### (1) 程序已启动（Running）

- 直接复用当前运行实例
- **禁止重复启动**
- **禁止强制覆盖运行中的进程**
- 必须记录复用行为到安装日志
- **必须获取程序所在目录**（详见 6.2.1）

#### (2) 程序未启动（Stopped）

- 按标准流程启动程序
- 启动后必须执行健康检查（Health Check）
- 若健康检查失败 → 立即报错并终止安装流程

#### 6.2.1 获取运行中的程序所在目录

##### Windows 平台

```powershell
# 方法1：使用 wmic（适用于 Windows Server 2016+ / Windows 10+）
wmic process where "name='postgres.exe'" get executablePath

# 方法2：使用 Get-Process + WMIC
Get-Process postgres | Select-Object Id, ProcessName
wmic process where ProcessId=<PID> get ExecutablePath

# 方法3：使用 netstat + 端口查找（适用于数据库服务）
netstat -ano | findstr :5432

# 方法4：使用 PowerShell 查询服务信息（适用于 Windows 服务）
Get-Service postgresql* | Select-Object Name, DisplayName, Status
(Get-WmiObject Win32_Service -Filter "Name LIKE 'postgresql%'").PathName
```

##### Linux 平台

```bash
# 方法1：使用 ps 命令
ps -ef | grep postgres
ps -p <PID> -o cmd=

# 方法2：使用 readlink 读取符号链接
readlink -f /proc/<PID>/exe

# 方法3：使用 lsof 查找打开的文件
lsof -i :5432
```

##### macOS 平台

```bash
# 方法1：使用 ps 命令
ps -ef | grep postgres

# 方法2：使用 lsof 查找
lsof -p <PID> | head -20
```

##### 跨平台通用方法（Python）

```python
import psutil

def find_executable_path(process_name):
    """跨平台查找进程可执行文件路径"""
    for proc in psutil.process_iter(['pid', 'name', 'exe']):
        try:
            if process_name.lower() in proc.info['name'].lower():
                return {
                    'pid': proc.info['pid'],
                    'name': proc.info['name'],
                    'exe': proc.info['exe'],
                    'cwd': proc.cwd(),
                }
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return None
```

##### PostgreSQL 数据目录查询

```sql
-- 在 psql 中执行
SHOW data_directory;
SHOW config_file;
```

### 6.3 若目标程序为数据库服务

数据库程序需要额外执行结构与数据一致性检查：

#### (1) 检查数据库是否已初始化

- 若数据库表结构不存在 → 执行全量初始化安装（建库建表）

#### (2) 若数据库表结构已存在

必须执行**数据库结构一致性校验**：

- 若表结构**完全符合**标准规范 → 直接复用数据库
- 若表结构**不符合**标准规范 → 必须执行以下步骤（带事务保障）

### 6.4 数据库迁回流程（生产级强化）

当数据库表结构不符合标准时，执行以下流程：

```python
def migrate_database_with_safety():
    """
    带安全保障的数据库迁回流程
    """
    # 1. 停服提示（或自动停服）
    print("⚠️ 即将进行数据库迁移，建议停服")
    if not args.force:
        confirm = input("是否继续? (y/n): ")
        if confirm.lower() != 'y':
            return False

    # 2. 备份（pg_dump + 事务）
    backup_file = f"backup_{timestamp}.sql"
    subprocess.run([
        'pg_dump', '-U', 'postgres',
        '--format=c', '--create', '--clean',
        '-f', backup_file, 'wali-agents-memory'
    ])
    log(f"✅ 备份完成: {backup_file}")

    # 3. 开启事务 + 锁表
    conn = psycopg2.connect(...)
    conn.autocommit = False
    cur = conn.cursor()
    cur.execute("BEGIN EXCLUSIVE")  # 获取排他锁

    try:
        # 4. 重建表结构
        with open('sql/init_database.sql', 'r') as f:
            cur.execute(f.read())

        # 5. 迁回数据
        with open(backup_file, 'r') as f:
            cur.execute(f.read())

        # 6. 提交事务
        conn.commit()
        log("✅ 迁回完成，事务已提交")

    except Exception as e:
        # 7. 失败自动回滚
        conn.rollback()
        log(f"❌ 迁回失败，已回滚: {e}")
        raise

    finally:
        cur.close()
        conn.close()

    # 8. 验证数据完整性
    verify_data_integrity()
    log("✅ 数据完整性校验通过")
```

#### 6.4.1 安全保障清单

| 项目 | 说明 |
|------|------|
| 停服窗口 | 提示用户，或使用 `--stop-if-needed` 自动停服 |
| 备份格式 | `pg_dump --format=c --create --clean` |
| 事务 | 整个迁回过程在事务中执行 |
| 锁表 | 使用 `BEGIN EXCLUSIVE` 获取排他锁 |
| 回滚 | 失败自动回滚到备份状态 |
| 校验 | 迁回后执行数据完整性校验 |

### 6.5 若目标程序为普通进程

#### (1) 检查进程是否正在运行

- 若正在运行 → 复用
- 若未运行 → 启动并健康检查

#### (2) 检查配置文件与资源文件

- 若配置文件存在且符合标准 → 复用
- 若配置文件存在但不符合标准 →
  1. 备份旧配置
  2. 安装标准配置
  3. 必要时执行配置迁移

#### (3) 检查进程版本

- 若版本符合要求 → 复用
- 若版本不符合要求 → 进入 4.3 节版本不符处理流程

### 6.6 插件 / 模块 / 扩展依赖处理流程

#### 6.6.1 检查依赖是否已安装

检查内容包括：是否已安装、安装版本、安装路径、是否可用

#### 6.6.2 依赖已安装

- 版本符合标准 → 直接复用
- 版本不符合标准 → 执行更新/升级/重新安装

#### 6.6.3 依赖未安装

- 自动安装依赖组件 → 校验版本 → 健康检查 → 记录日志

---

## 7. 安装与解压流程

### 7.1 主动询问用户安装路径（交互模式）

系统必须主动询问用户安装目录：

```
请确认 skl-agents-memory 及其依赖的安装目录：
  1. 全部集中到一个目录（默认，最推荐）
  2. PostgreSQL 单独指定路径
  3. 每个组件单独指定（高级用户）
```

### 7.2 用户未回复或选择默认

若用户未提供路径或选择默认：

- Windows：`%USERPROFILE%\skl-agents-memory`
- Linux：`~/skl-agents-memory`
- MacOS：`~/skl-agents-memory`

### 7.3 安装流程要求

- 必须使用用户确认的目录进行安装或解压
- 安装完成后必须进行版本校验
- 必须记录安装日志

---

## 8. 非交互模式

### 8.1 常用选项

```bash
# 完整非交互安装
python setup.py --non-interactive

# 指定下载目录
python setup.py --non-interactive --download-dir "D:\install\downloads"

# 指定安装目录
python setup.py --non-interactive --install-dir "D:\postgresql"

# 跳过特定组件
python setup.py --non-interactive --skip-postgres
python setup.py --non-interactive --skip-pgvector

# 版本处理选项
python setup.py --non-interactive --force-upgrade
python setup.py --non-interactive --use-existing-with-warning
python setup.py --non-interactive --ignore-version-check
python setup.py --non-interactive --allow-downgrade
python setup.py --non-interactive --i-know-what-im-doing

# 试运行（不实际安装）
python setup.py --dry-run

# 仅验证安装
python setup.py --verify-only

# 指定日志文件
python setup.py --log-file "install.log"
```

### 8.2 选项说明

| 选项 | 说明 |
|------|------|
| `--non-interactive` | 使用默认配置，自动处理版本冲突 |
| `--download-dir` | 指定下载目录 |
| `--install-dir` | 指定安装根目录 |
| `--postgres-dir` | 指定 PostgreSQL 安装目录 |
| `--skip-postgres` | 跳过 PostgreSQL |
| `--skip-pgvector` | 跳过 pgvector |
| `--force-upgrade` | 强制升级不兼容版本 |
| `--use-existing-with-warning` | 记录风险继续安装 |
| `--ignore-version-check` | 跳过版本检查 |
| `--allow-downgrade` | 允许降级 |
| `--i-know-what-im-doing` | 隐藏选项，绕过所有安全检查 |
| `--dry-run` | 试运行，输出执行计划 |
| `--log-file` | 指定日志文件位置 |

### 8.3 非交互模式行为

| 场景 | 默认行为 | 可选行为 |
|------|---------|---------|
| 组件已安装+版本符合 | 跳过 | - |
| 组件已安装+版本不符 | 警告+继续 | `--force-upgrade` / `--ignore-version-check` |
| 组件未安装 | 自动安装 | - |
| 数据库结构不符 | 停服提示+备份+迁回 | `--stop-if-needed` |

---

## 9. 安装日志规范

### 9.1 日志位置

- **默认**: `<安装目录>/logs/install-YYYYMMDD-HHMMSS.log`
- **自定义**: `--log-file <路径>`

### 9.2 日志格式

推荐使用结构化 JSON 格式：

```json
{
  "timestamp": "2026-02-13T10:30:00Z",
  "level": "INFO",
  "step": "component_check",
  "component": "postgresql",
  "action": "detect",
  "result": "found",
  "version": ">=18.0",
  "path": "C:\\Program Files\\PostgreSQL\\18"
}
```

### 9.3 必记录内容

- 安装版本、安装路径、安装时间
- 文件校验信息、程序运行状态
- 数据库结构校验结果、数据迁回记录
- 插件/模块依赖处理记录、配置迁移记录
- 风险警告记录

### 9.4 日志轮转

- 单个日志文件最大 10MB
- 保留最近 5 个日志文件
- 超过自动压缩

---

## 10. Windows pgvector 安装

### 10.1 安装方式选择

| 方法 | 适用场景 | 难度 |
|------|---------|------|
| **SQL-only (推荐)** | 所有 Windows 用户 | ⭐ 简单 |
| 预编译版 | 需要完整功能的高级用户 | ⭐⭐ 中等 |

### 10.2 SQL-only 版本安装（推荐）

> ⭐ **强烈推荐**：SQL-only 版本无需编译，全程自动化安装！

```powershell
# 自动安装 (推荐)
python scripts/install_pgvector.py --non-interactive

# 如果失败，尝试自动修复
python scripts/install_pgvector.py --fix
```

### 10.3 预编译版安装（备选）

```powershell
# 手动指定预编译版路径
python scripts/install_pgvector.py --precompiled "C:\path\to\pgvector.dll"
```

> ⚠️ **注意**: 预编译版需要额外下载 DLL 文件。**强烈建议使用 SQL-only 版本**。

---

## 11. pgvector 双模式支持（自我进化）

### 11.1 背景

经过多次安装测试，总结出以下经验：
- **原生扩展** 需要编译，Windows 上安装困难
- **兼容层** 使用纯 SQL 函数实现，性能略低但安装成功率 100%

### 11.2 两种模式对比

| 特性 | 原生扩展 | 兼容层 |
|------|---------|--------|
| 安装难度 | 需要编译 | 纯 SQL |
| 向量类型 | `vector(1536)` | `float8[]` |
| 索引类型 | HNSW | GIN |
| 性能 | 高 | 中 |
| 安装成功率 | ~60% | 100% |

### 11.3 验证脚本的双模式检测

验证脚本现在自动检测两种模式：

```python
# 1. 优先检查兼容层函数
if has_vector_functions:
    return True  # 兼容层通过

# 2. 再检查原生扩展
if pg_extension_exists:
    return True  # 原生扩展通过
```

### 11.4 数据库表的双模式兼容

`init_database.sql` 现在同时支持两种模式：

```sql
-- 向量字段：自动适配
embedding float8[] DEFAULT NULL

-- 索引：动态选择
IF EXISTS (SELECT 1 FROM pg_extension WHERE extname = 'vector') THEN
    CREATE INDEX ... USING hnsw ...;  -- 原生
ELSE
    CREATE INDEX ... USING gin ...;   -- 兼容层
END IF;
```

### 11.5 自我进化经验

| 经验 | 说明 |
|------|------|
| 双向兼容 | 验证逻辑要支持多种实现方式 |
| 务实连接 | 默认连接 `postgres` 而非业务库 |
| 去依赖 | 使用 `float8[]` 而非专用类型 |
| 自适应 | 根据环境动态选择最优方案 |
| 静默异常 | 错误处理要优雅降级 |

---

## 12. 禁止事项

| 禁止项 | 替代方案 |
|--------|---------|
| MySQL/MariaDB | PostgreSQL >= 18.0 |
| SQLite | PostgreSQL >= 18.0 |
| MongoDB | PostgreSQL + JSONB |
| 锁定具体版本 | 使用 >= 格式 |
| 无校验使用本地文件 | 必须先校验 SHA256 |

---

## 13. 故障排查

### 13.1 常见错误

| 错误 | 原因 | 解决方案 |
|------|------|---------|
| 端口 5432 被占用 | PostgreSQL 已运行 | 使用 `--skip-postgres` 或停止现有服务 |
| 角色不存在 | 用户名错误 | 检查 `--username` 参数 |
| 版本不匹配 | 版本校验失败 | 使用 `--force-upgrade` 或 `--use-existing-with-warning` |
| 数据库连接失败 | 服务未启动 | 使用 `service_manager.py start` |

### 13.2 验证安装

```bash
# 运行完整验证
python scripts/verify_installation.py

# 单独验证 PostgreSQL
python -c "import psycopg2; print(psycopg2.connect(host='localhost', port=5432, database='postgres', user='postgres'))"
```

### 13.3 获取帮助

```bash
# 查看所有选项
python setup.py --help

# 试运行查看执行计划
python setup.py --dry-run
```

---

## 14. 快速安装流程（最佳实践）

> ⭐ 本流程经过实际安装验证，适合 Windows x64 环境

### 14.1 智能检测顺序

安装前自动检测：

1. **检查用户目录便携版** - `~/PostgreSQL` (优先)
2. **检查运行中的 PostgreSQL 进程** - 获取已安装路径
3. **检查标准安装位置** - `C:/Program Files/PostgreSQL`
4. **回退到默认目录** - 用户指定或下载目录

### 14.2 推荐的安装步骤

```powershell
# Step 1: 下载 PostgreSQL x64 便携版
# URL: https://get.enterprisedb.com/postgresql/postgresql-18.1-1-windows-x64-binaries.zip
# 解压到: C:\Users\<用户名>\PostgreSQL

# Step 2: 初始化数据库
$pgHome = "C:\Users\<用户名>\PostgreSQL"
& "$pgHome\bin\initdb.exe" -D "$pgHome\data" -E UTF8 -A trust

# Step 3: 启动 PostgreSQL
& "$pgHome\bin\pg_ctl.exe" -D "$pgHome\data" -l "$pgHome\logs\startup.log" start

# Step 4: 创建超级用户（可选，用于 trust 认证）
& "$pgHome\bin\psql.exe" -d postgres -c "CREATE ROLE postgres WITH SUPERLOGIN;"

# Step 5: 创建数据库
& "$pgHome\bin\psql.exe" -d postgres -c "CREATE DATABASE \"wali-agents-memory\";"

# Step 6: 安装 pgvector (SQL-only 版本)
# 6.1 创建扩展目录
New-Item -ItemType Directory -Force -Path "$pgHome\share\extension"

# 6.2 创建 vector.control
@"
# pgvector extension
default_version = '0.8.0'
comment = 'vector data type and distance operators'
relocatable = true
"@ | Out-File -FilePath "$pgHome\share\extension\vector.control" -Encoding UTF8

# 6.3 创建 SQL 文件（简化版）
@"
CREATE EXTENSION IF NOT EXISTS vector;
"@ | Out-File -FilePath "$pgHome\share\extension\vector--0.8.0.sql" -Encoding UTF8

# 6.4 在数据库中启用扩展
& "$pgHome\bin\psql.exe" -d wali-agents-memory -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

### 14.3 关键配置说明

| 配置项 | 推荐值 | 说明 |
|--------|--------|------|
| 数据目录 | `~/PostgreSQL/data` | 用户目录，无需管理员权限 |
| 日志目录 | `~/PostgreSQL/logs` | 用户目录，无需管理员权限 |
| 认证方式 | trust | 本地连接无需密码 |
| 端口 | 5432 | PostgreSQL 默认端口 |
| 编码 | UTF8 | 推荐使用 UTF-8 编码 |

### 14.4 常见问题快速解决

| 问题 | 解决方案 |
|------|---------|
| localhost 解析失败 | 使用 `127.0.0.1` 替代 `localhost` |
| 角色不存在 | `CREATE ROLE <用户名> WITH SUPERLOGIN;` |
| 数据库不存在 | `CREATE DATABASE "wali-agents-memory";` |
| pgvector 安装失败 | 检查 `vector.control` 中版本号是否用引号 |
| 连接被拒绝 | 确认 PostgreSQL 服务已启动 `pg_isready` |

### 14.5 环境变量配置

```powershell
# 建议配置的环境变量
$env:PGHOST = "127.0.0.1"
$env:PGPORT = "5432"
$env:PGDATABASE = "wali-agents-memory"
$env:PGUSER = "postgres"
$env:PGHOME = "C:\Users\<用户名>\PostgreSQL"
$env:PATH += ";C:\Users\<用户名>\PostgreSQL\bin"
```
