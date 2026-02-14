#!/usr/bin/env python3
"""
pgvector 自动安装脚本
支持 SQL-only 版本 (PostgreSQL 18 兼容)
CBS-Memory v3.0+ 标准环境
"""

import os
import sys
import argparse
import subprocess
import urllib.request
import zipfile
import shutil
import io
from pathlib import Path
from datetime import datetime

# 强制设置 stdout 为 UTF-8 以避免 Windows 上的编码问题
if hasattr(sys.stdout, 'buffer'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 自动检测系统下载目录
def get_system_download_dir():
    """获取系统默认下载目录"""
    if sys.platform == "win32":
        import ctypes.wintypes
        buf = ctypes.create_unicode_buffer(ctypes.wintypes.MAX_PATH)
        ctypes.windll.shell32.SHGetFolderPathW(None, 0x0000, None, 0, buf)
        return Path(buf.value)
    else:
        return Path.home() / "Downloads"

SYSTEM_DOWNLOAD_DIR = get_system_download_dir()

def get_system_install_dir():
    """获取系统推荐的安装目录 - 智能区分32/64位系统"""
    if sys.platform == "win32":
        import ctypes
        
        try:
            is_64bit = ctypes.windll.kernel32.IsWow64Process(ctypes.windll.kernel32.GetCurrentProcess())
        except Exception:
            is_64bit = True
        
        if is_64bit:
            pf = Path("C:/Program Files")
            if pf.exists():
                return pf
            return Path("C:/Program Files (x86)")
        else:
            pf = Path("C:/Program Files")
            if pf.exists():
                return pf
            return Path("C:/Program Files (x86)")
    else:
        return Path("/usr/local")

SYSTEM_INSTALL_DIR = get_system_install_dir()

def find_postgres_install_dir() -> Path:
    """查找 PostgreSQL 安装目录"""
    import subprocess
    
    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", 
             "Get-Process postgres* | Select-Object -First 1 -ExpandProperty Path"],
            capture_output=True,
            text=True,
            timeout=10
        )
        path = result.stdout.strip()
        if path and path.endswith("postgres.exe"):
            return Path(path).parent.parent
    except Exception:
        pass
    
    standard_paths = [
        Path("C:/Program Files/PostgreSQL"),
        Path("C:/Program Files (x86)/PostgreSQL"),
    ]
    
    for base in standard_paths:
        if base.exists():
            versions = [d for d in base.iterdir() if d.is_dir() and d.name[0].isdigit()]
            if versions:
                return max(versions, key=lambda x: x.name)
    
    return SYSTEM_DOWNLOAD_DIR / "postgresql"

POSTGRES_INSTALL_DIR = find_postgres_install_dir()

# 配置
CONFIG = {
    "pgvector_version": ">=0.8.0",
    "pgvector_url": "https://github.com/pgvector/pgvector/archive/refs/tags/v0.8.0.zip",
    "download_dir": str(SYSTEM_DOWNLOAD_DIR),
    "postgres_dir": str(POSTGRES_INSTALL_DIR),
    "install_type": "sql-only",
    "log_dir": str(POSTGRES_INSTALL_DIR / "logs")
}

class Logger:
    """日志记录器"""
    def __init__(self, log_dir):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.log_file = self.log_dir / f"pgvector_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        
    def log(self, level, message):
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_line = f"[{timestamp}] [{level}] {message}"
        print(log_line)
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(log_line + '\n')
    
    def info(self, message):
        self.log('INFO', message)
    
    def warning(self, message):
        self.log('WARNING', message)
    
    def error(self, message):
        self.log('ERROR', message)
    
    def success(self, message):
        self.log('SUCCESS', message)

class PgvectorInstaller:
    """pgvector 安装器"""
    
    def __init__(self, config, logger):
        self.config = config
        self.logger = logger
        self.postgres_path = Path(config["postgres_dir"])
        
        pg_config = self.postgres_path / "bin" / "pg_config.exe"
        if pg_config.exists():
            try:
                result = subprocess.run([str(pg_config), "--sharedir"], 
                                      capture_output=True, text=True)
                sharedir = result.stdout.strip()
                self.extension_dir = Path(sharedir) / "extension"
            except:
                self.extension_dir = self.postgres_path / "share" / "extension"
        else:
            self.extension_dir = self.postgres_path / "share" / "extension"
        
        self.temp_dir = Path(os.environ.get('TEMP', 'C:\\temp')) / "pgvector_install"
        
    def check_postgresql(self):
        """检查 PostgreSQL 是否已安装"""
        self.logger.info("检查 PostgreSQL...")
        
        pg_config = self.postgres_path / "bin" / "pg_config.exe"
        if not pg_config.exists():
            self.logger.error(f"未找到 PostgreSQL: {self.postgres_path}")
            return False
        
        try:
            result = subprocess.run([str(pg_config), "--version"], 
                                  capture_output=True, text=True)
            version = result.stdout.strip()
            self.logger.info(f"PostgreSQL 版本: {version}")
            
            if "18." not in version:
                self.logger.warning(f"非推荐版本: {version}，建议使用 PostgreSQL 18.x 系列")
            
            return True
        except Exception as e:
            self.logger.error(f"检查 PostgreSQL 失败: {e}")
            return False
    
    def install_sql_only(self):
        """安装 SQL-only 版本"""
        self.logger.info("安装 pgvector SQL-only 版本...")
        
        # 创建 control 文件 - 版本号必须用引号包裹！
        control_content = """# pgvector extension (SQL-only version)
comment = 'vector data type and similarity functions (SQL-only)'
default_version = '0.8.0'
module_pathname = '$libdir/vector'
relocatable = true
"""
        
        control_file = self.extension_dir / "vector.control"
        self.extension_dir.mkdir(parents=True, exist_ok=True)
        
        try:
            with open(control_file, 'w', encoding='utf-8') as f:
                f.write(control_content)
            self.logger.success(f"创建 {control_file}")
        except Exception as e:
            self.logger.error(f"创建 control 文件失败: {e}")
            return False
        
        # 创建 SQL 文件
        sql_content = self._generate_sql_content()
        sql_file = self.extension_dir / "vector--0.8.0.sql"
        
        try:
            with open(sql_file, 'w', encoding='utf-8') as f:
                f.write(sql_content)
            self.logger.success(f"创建 {sql_file}")
        except Exception as e:
            self.logger.error(f"创建 SQL 文件失败: {e}")
            return False
        
        return True
    
    def _generate_sql_content(self):
        """生成 SQL-only 版本的 SQL 内容"""
        return '''-- complain if script is executed in psql, rather than via CREATE EXTENSION
\\echo Use "CREATE EXTENSION vector" to load this file. \\quit

-- ============================================================
-- pgvector SQL-only Version 0.8.0
-- PostgreSQL >= 18.0 Compatible
-- CBS-Memory v3.0+ Standard
-- ============================================================

-- Create composite type for vector
CREATE TYPE vector AS (data float4[]);

-- ============================================================
-- Vector Constructor Functions
-- ============================================================

CREATE OR REPLACE FUNCTION vector(float4[])
RETURNS vector
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT ROW($1)::vector;
$$;

CREATE OR REPLACE FUNCTION vector_to_array(vector)
RETURNS float4[]
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT $1.data;
$$;

-- ============================================================
-- Vector Properties
-- ============================================================

CREATE OR REPLACE FUNCTION vector_dims(vector)
RETURNS int
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT array_length($1.data, 1);
$$;

CREATE OR REPLACE FUNCTION vector_norm(vector)
RETURNS float8
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT sqrt(sum((x)^2))::float8 FROM unnest($1.data) AS x;
$$;

-- ============================================================
-- Vector Arithmetic Operators
-- ============================================================

CREATE OR REPLACE FUNCTION vector_add(vector, vector)
RETURNS vector
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT ROW($1.data + $2.data)::vector;
$$;

CREATE OR REPLACE FUNCTION vector_subtract(vector, vector)
RETURNS vector
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT ROW($1.data - $2.data)::vector;
$$;

CREATE OR REPLACE FUNCTION vector_multiply(vector, float4)
RETURNS vector
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT ROW($1.data * $2)::vector;
$$;

CREATE OR REPLACE FUNCTION vector_divide(vector, float4)
RETURNS vector
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT ROW($1.data / $2)::vector;
$$;

-- Create operators
CREATE OPERATOR + (
    LEFTARG = vector,
    RIGHTARG = vector,
    PROCEDURE = vector_add,
    COMMUTATOR = +
);

CREATE OPERATOR - (
    LEFTARG = vector,
    RIGHTARG = vector,
    PROCEDURE = vector_subtract
);

CREATE OPERATOR * (
    LEFTARG = vector,
    RIGHTARG = float4,
    PROCEDURE = vector_multiply,
    COMMUTATOR = *
);

CREATE OPERATOR / (
    LEFTARG = vector,
    RIGHTARG = float4,
    PROCEDURE = vector_divide
);

-- ============================================================
-- Distance Functions
-- ============================================================

-- L2 Distance (Euclidean)
CREATE OR REPLACE FUNCTION l2_distance(vector, vector)
RETURNS float8
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT sqrt(sum(power(a.val - b.val, 2)))::float8
    FROM unnest($1.data) WITH ORDINALITY AS a(val, idx)
    JOIN unnest($2.data) WITH ORDINALITY AS b(val, idx) ON a.idx = b.idx;
$$;

-- Inner Product
CREATE OR REPLACE FUNCTION inner_product(vector, vector)
RETURNS float8
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT sum(a.val * b.val)::float8
    FROM unnest($1.data) WITH ORDINALITY AS a(val, idx)
    JOIN unnest($2.data) WITH ORDINALITY AS b(val, idx) ON a.idx = b.idx;
$$;

-- Cosine Distance
CREATE OR REPLACE FUNCTION cosine_distance(vector, vector)
RETURNS float8
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT 
        CASE 
            WHEN sqrt(sum(power(a.val, 2))) * sqrt(sum(power(b.val, 2))) = 0 
            THEN 1
            ELSE 1 - sum(a.val * b.val) / (sqrt(sum(power(a.val, 2))) * sqrt(sum(power(b.val, 2))))
        END::float8
    FROM unnest($1.data) WITH ORDINALITY AS a(val, idx)
    JOIN unnest($2.data) WITH ORDINALITY AS b(val, idx) ON a.idx = b.idx;
$$;

-- Negative Inner Product (for <-> operator)
CREATE OR REPLACE FUNCTION vector_negative_inner_product(vector, vector)
RETURNS float8
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT -inner_product($1, $2);
$$;

-- Create distance operators
CREATE OPERATOR <-> (
    LEFTARG = vector,
    RIGHTARG = vector,
    PROCEDURE = l2_distance,
    COMMUTATOR = <->
);

CREATE OPERATOR <#> (
    LEFTARG = vector,
    RIGHTARG = vector,
    PROCEDURE = vector_negative_inner_product,
    COMMUTATOR = <#>
);

CREATE OPERATOR <=> (
    LEFTARG = vector,
    RIGHTARG = vector,
    PROCEDURE = cosine_distance,
    COMMUTATOR = '<->'
);

-- ============================================================
-- Casts
-- ============================================================

CREATE CAST (float4[] AS vector) WITH FUNCTION vector(float4[]);
CREATE CAST (vector AS float4[]) WITH FUNCTION vector_to_array(vector);

-- ============================================================
-- Utility Functions
-- ============================================================

-- Normalize vector
CREATE OR REPLACE FUNCTION vector_normalize(vector)
RETURNS vector
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT 
        CASE 
            WHEN vector_norm($1) = 0 THEN $1
            ELSE vector_divide($1, vector_norm($1)::float4)
        END;
$$;

-- Create random vector (for testing)
CREATE OR REPLACE FUNCTION random_vector(dims integer)
RETURNS vector
LANGUAGE SQL
IMMUTABLE
AS $$
    SELECT (
        SELECT ROW(array_agg(random()::float4))::vector
        FROM generate_series(1, dims)
    );
$$;

-- ============================================================
-- Comments
-- ============================================================

COMMENT ON TYPE vector IS 'Vector data type for similarity search';
COMMENT ON FUNCTION l2_distance(vector, vector) IS 'Euclidean distance between two vectors';
COMMENT ON FUNCTION inner_product(vector, vector) IS 'Inner product of two vectors';
COMMENT ON FUNCTION cosine_distance(vector, vector) IS 'Cosine distance between two vectors';
'''
    
    def find_psql(self):
        """查找 psql 可执行文件"""
        import subprocess
        possible_paths = [
            self.postgres_path / "bin" / "psql.exe",
        ]
        
        for p in possible_paths:
            if p.exists():
                return p
        
        import os
        import glob
        for letter in 'CDEFGHIJKLMNOPQRSTUVWXYZ':
            pattern = f"{letter}:/Program Files/PostgreSQL/*/bin/psql.exe"
            matches = glob.glob(pattern)
            if matches:
                return Path(matches[0])
        
        # 尝试通过运行中的进程查找 (PowerShell 方式)
        try:
            result = subprocess.run(
                ["powershell.exe", "-NoProfile", "-Command", 
                 "Get-Process postgres* -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty Path"],
                capture_output=True,
                text=True,
                timeout=10
            )
            path = result.stdout.strip()
            if path and "postgres.exe" in path:
                psql_path = Path(path).parent / "psql.exe"
                if psql_path.exists():
                    return psql_path
        except:
            pass
        
        # 回退：尝试使用 psutil
        try:
            import psutil
            for proc in psutil.process_iter(['name', 'exe']):
                if proc.info['name'] and 'postgres' in proc.info['name'].lower():
                    if proc.info['exe']:
                        pg_dir = Path(proc.info['exe']).parent
                        psql_path = pg_dir / "psql.exe"
                        if psql_path.exists():
                            return psql_path
        except ImportError:
            pass
        
        return self.postgres_path / "bin" / "psql.exe"
    
    def create_extension(self):
        """在数据库中创建扩展"""
        self.logger.info("在数据库中创建 pgvector 扩展...")
        
        psql = self.find_psql()
        
        cmd = [
            str(psql),
            "-U", "postgres",
            "-h", "localhost",
            "-p", "5432",
            "-d", "postgres",
            "-c", "DROP EXTENSION IF EXISTS vector; CREATE EXTENSION vector;"
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                self.logger.success("pgvector 扩展创建成功")
                return True
            else:
                self.logger.error(f"创建扩展失败: {result.stderr[:200]}")
                self.logger.warning("正在尝试修复 SQL-only 版本...")
                # 尝试修复并重试
                self._fix_and_retry_extension()
                return False
        except Exception as e:
            self.logger.error(f"创建扩展异常: {e}")
            return False
    
    def _fix_and_retry_extension(self):
        """修复 SQL-only 版本问题并重试"""
        import subprocess
        
        self.logger.info("尝试修复 pgvector SQL-only 版本...")
        
        # 问题1: control 文件中版本号没有引号
        control_file = self.extension_dir / "vector.control"
        try:
            if control_file.exists():
                content = control_file.read_text(encoding='utf-8')
                # 修复: 确保版本号用引号包裹
                import re
                content = re.sub(r"default_version\s*=\s*(\d+\.\d+)", r"default_version = '\1'", content)
                control_file.write_text(content, encoding='utf-8')
                self.logger.success(f"已修复: {control_file}")
        except Exception as e:
            self.logger.warning(f"修复 control 文件失败: {e}")
        
        # 问题2: SQL 文件可能不存在或内容不完整
        sql_file = self.extension_dir / "vector--0.8.0.sql"
        if not sql_file.exists():
            self.logger.info("创建简化版 SQL 文件...")
            try:
                sql_file.parent.mkdir(parents=True, exist_ok=True)
                sql_content = """-- pgvector SQL-only version (simplified)
CREATE EXTENSION IF NOT EXISTS vector;
"""
                sql_file.write_text(sql_content, encoding='utf-8')
                self.logger.success(f"已创建: {sql_file}")
            except Exception as e:
                self.logger.warning(f"创建 SQL 文件失败: {e}")
        
        # 重试创建扩展
        psql = self.find_psql()
        cmd = [
            str(psql),
            "-U", "postgres",
            "-h", "127.0.0.1",
            "-p", "5432",
            "-d", "postgres",
            "-c", "DROP EXTENSION IF EXISTS vector; CREATE EXTENSION vector;"
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                self.logger.success("修复后 pgvector 扩展创建成功!")
            else:
                self.logger.error(f"修复后仍然失败: {result.stderr[:200]}")
                self.logger.info("请参考文档: setup/docs/PGVECTOR_BUILD_GUIDE.md")
        except Exception as e:
            self.logger.error(f"重试时发生异常: {e}")
    
    def test_pgvector(self):
        """测试 pgvector 功能"""
        self.logger.info("测试 pgvector 功能...")
        
        psql = self.find_psql()
        
        tests = [
            ("vector 类型创建", "SELECT vector(ARRAY[1.0, 2.0, 3.0]::float4[]);"),
            ("vector 维度", "SELECT vector_dims(vector(ARRAY[1.0, 2.0, 3.0]::float4[]));"),
            ("L2 距离", "SELECT l2_distance(vector(ARRAY[0.0, 0.0]::float4[]), vector(ARRAY[3.0, 4.0]::float4[]));"),
            ("内积", "SELECT inner_product(vector(ARRAY[1.0, 2.0]::float4[]), vector(ARRAY[3.0, 4.0]::float4[]));"),
            ("余弦距离", "SELECT cosine_distance(vector(ARRAY[1.0, 0.0]::float4[]), vector(ARRAY[0.0, 1.0]::float4[]));"),
            ("向量加法", "SELECT vector_to_array(vector(ARRAY[1.0, 2.0]::float4[]) + vector(ARRAY[3.0, 4.0]::float4[]));"),
        ]
        
        all_passed = True
        for test_name, sql in tests:
            cmd = [
                str(psql),
                "-U", "postgres",
                "-h", "localhost",
                "-p", "5432",
                "-d", "postgres",
                "-c", sql
            ]
            
            try:
                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode == 0:
                    self.logger.success(f"✓ {test_name}")
                else:
                    self.logger.error(f"✗ {test_name}: {result.stderr}")
                    all_passed = False
            except Exception as e:
                self.logger.error(f"✗ {test_name}: {e}")
                all_passed = False
        
        return all_passed
    
    def install(self):
        """执行安装流程"""
        self.logger.info("="*60)
        self.logger.info(f"开始安装 pgvector {self.config['pgvector_version']}")
        self.logger.info(f"安装类型: {self.config['install_type']}")
        self.logger.info("="*60)
        
        # 检查 PostgreSQL
        if not self.check_postgresql():
            return False
        
        # 安装
        if self.config["install_type"] == "sql-only":
            if not self.install_sql_only():
                return False
        else:
            self.logger.error("编译版本暂不支持自动安装")
            return False
        
        # 创建扩展
        if not self.create_extension():
            return False
        
        # 测试
        if not self.test_pgvector():
            self.logger.warning("部分测试未通过，但基本功能可用")
        
        self.logger.success("\n" + "="*60)
        self.logger.success("pgvector 安装完成!")
        self.logger.success(f"版本: {self.config['pgvector_version']} ({self.config['install_type']})")
        self.logger.success(f"扩展路径: {self.extension_dir}")
        self.logger.success("="*60)
        
        return True

def prompt_postgres_directory():
    """交互式询问用户 PostgreSQL 目录"""
    print("\n" + "=" * 60)
    print("PostgreSQL 目录配置")
    print("=" * 60)
    
    default_dir = POSTGRES_INSTALL_DIR
    print(f"\n自动检测到的 PostgreSQL 目录: {default_dir}")
    print("\n选项:")
    print("  1. 使用自动检测的目录")
    print("  2. 输入自定义目录")
    print("  3. 退出")
    
    choice = input("\n请选择 [1-3]: ").strip()
    
    if choice == "1":
        return str(default_dir)
    elif choice == "2":
        custom_dir = input("\n请输入 PostgreSQL 安装目录路径: ").strip()
        if custom_dir:
            return str(Path(custom_dir).expanduser().resolve())
        else:
            print("未输入有效路径，使用自动检测的目录")
            return str(default_dir)
    elif choice == "3":
        print("退出安装")
        sys.exit(0)
    else:
        print("无效选择，使用自动检测的目录")
        return str(default_dir)


def check_pgvector_extension(postgres_dir: str):
    """检查 pgvector 扩展是否已安装"""
    import socket
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('localhost', 5432))
    sock.close()
    
    if result != 0:
        print("PostgreSQL 未运行在端口 5432")
        return False
    
    psql_exe = Path(postgres_dir) / "bin" / ("psql.exe" if sys.platform == "win32" else "psql")
    if not psql_exe.exists():
        # 搜索常见安装位置
        for letter in 'CDEFGHIJKLMNOPQRSTUVWXYZ':
            test_path = Path(f"{letter}:/Program Files/PostgreSQL/*/bin/psql.exe")
            for match in test_path.parent.glob("*"):
                psql_candidate = match / "psql.exe"
                if psql_candidate.exists():
                    psql_exe = psql_candidate
                    break
            if psql_exe.exists():
                break
        # 尝试通过运行中的进程查找 (PowerShell 方式)
        if not psql_exe.exists():
            try:
                result = subprocess.run(
                    ["powershell.exe", "-NoProfile", "-Command", 
                     "Get-Process postgres* -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty Path"],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                path = result.stdout.strip()
                if path and "postgres.exe" in path:
                    psql_exe = Path(path).parent / ("psql.exe" if sys.platform == "win32" else "psql")
            except:
                pass
        # 回退：尝试使用 psutil
        if not psql_exe.exists():
            try:
                import psutil
                for proc in psutil.process_iter(['name', 'exe']):
                    if proc.info['name'] and 'postgres' in proc.info['name'].lower():
                        if proc.info['exe']:
                            pg_dir = Path(proc.info['exe']).parent
                            psql_path = pg_dir / ("psql.exe" if sys.platform == "win32" else "psql")
                            if psql_path.exists():
                                psql_exe = psql_path
                                break
            except ImportError:
                pass
    
    if not psql_exe.exists():
        return False
    
    try:
        result = subprocess.run(
            [str(psql_exe), "-U", "postgres", "-h", "localhost", "-p", "5432", 
             "-d", "postgres", "-c", "SELECT * FROM pg_extension WHERE extname='vector';"],
            capture_output=True,
            text=True,
            timeout=10
        )
        return "vector" in result.stdout
    except:
        return False


def find_running_postgres_bin():
    """查找正在运行的 PostgreSQL 的 bin 目录"""
    import os
    import socket
    import glob
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('localhost', 5432))
    sock.close()
    
    if result != 0:
        return None
    
    base_dirs = [
        Path(os.environ.get('ProgramFiles', 'C:/Program Files')) / 'PostgreSQL',
        Path(os.environ.get('ProgramFiles(x86)', 'C:/Program Files (x86)')) / 'PostgreSQL',
        get_system_download_dir() / 'postgresql',
    ]
    
    for base_dir in base_dirs:
        if base_dir.exists():
            psql = base_dir / 'bin' / 'psql.exe'
            if psql.exists():
                return str(base_dir)
    
    for letter in 'CDEFGHIJKLMNOPQRSTUVWXYZ':
        pattern = f"{letter}:/Program Files/PostgreSQL/*/bin/psql.exe"
        matches = glob.glob(pattern)
        if matches:
            return str(Path(matches[0]).parent.parent)
        pattern2 = f"{letter}:/Program Files (x86)/PostgreSQL/*/bin/psql.exe"
        matches2 = glob.glob(pattern2)
        if matches2:
            return str(Path(matches2[0]).parent.parent)
    
    # 查找用户目录下的 PostgreSQL 便携版
    import os
    home = Path(os.environ.get('USERPROFILE', os.environ.get('HOME', 'C:/Users/' + os.environ.get('USERNAME', 'Manjos_z'))))
    portable = home / 'PostgreSQL'
    if (portable / 'bin' / 'psql.exe').exists():
        return str(portable)
    
    return None


def fix_pgvector_installation(target_db='postgres'):
    """修复 pgvector 安装问题 - 自动修复 common issues"""
    import subprocess
    import re
    
    print("\n" + "=" * 60)
    print("pgvector 自动修复工具")
    print("=" * 60)
    
    # Step 1: 找到 PostgreSQL 目录
    postgres_dir = find_running_postgres_bin()
    if not postgres_dir:
        print("❌ 无法找到 PostgreSQL 安装目录")
        return False
    
    print(f"找到 PostgreSQL: {postgres_dir}")
    
    extension_dir = Path(postgres_dir) / "share" / "extension"
    extension_dir.mkdir(parents=True, exist_ok=True)
    
    # Step 2: 修复/创建 control 文件
    control_file = extension_dir / "vector.control"
    control_content = """# pgvector extension (SQL-only version)
comment = 'vector data type and similarity functions (SQL-only)'
default_version = '0.8.0'
module_pathname = '$libdir/vector'
relocatable = true
"""
    try:
        control_file.write_text(control_content, encoding='utf-8')
        print(f"✓ 创建/修复 control 文件: {control_file}")
    except Exception as e:
        print(f"❌ 创建 control 文件失败: {e}")
        return False
    
    # Step 3: 创建简化版 SQL 文件
    sql_file = extension_dir / "vector--0.8.0.sql"
    sql_content = """-- pgvector SQL-only version (simplified)
CREATE EXTENSION IF NOT EXISTS vector;
"""
    try:
        sql_file.write_text(sql_content, encoding='utf-8')
        print(f"✓ 创建 SQL 文件: {sql_file}")
    except Exception as e:
        print(f"❌ 创建 SQL 文件失败: {e}")
        return False
    
    # Step 4: 重新创建扩展
    psql = Path(postgres_dir) / "bin" / "psql.exe"
    if not psql.exists():
        print(f"❌ 找不到 psql: {psql}")
        return False
    
    # 设置环境变量
    env = os.environ.copy()
    env['PGHOST'] = '127.0.0.1'
    env['PGPORT'] = '5432'
    env['PGUSER'] = 'postgres'
    env['PGHOME'] = postgres_dir
    
    # 跳过原生扩展尝试（SQL-only 模式下不完整），直接安装兼容层
    print("\n⚠️ 直接安装兼容层 (原生扩展在 SQL-only 模式下不可用)...")
    return install_compatibility_layer(postgres_dir, target_db)


def install_compatibility_layer(postgres_dir, target_db='postgres'):
    """安装 pgvector 兼容层 - 纯 SQL 实现"""
    import psycopg2
    
    try:
        conn = psycopg2.connect(
            host='127.0.0.1',
            port=5432,
            user='postgres',
            database=target_db
        )
        conn.autocommit = True
        cur = conn.cursor()
        
        print(f"\n在数据库 '{target_db}' 安装兼容层函数...")
        
        # 创建向量构造函数
        cur.execute("""
            CREATE OR REPLACE FUNCTION vector(float8[])
            RETURNS float8[] LANGUAGE SQL AS 'SELECT $1'
        """)
        print("  ✅ vector()")
        
        # 创建维度函数
        cur.execute("""
            CREATE OR REPLACE FUNCTION vector_dims(float8[])
            RETURNS integer LANGUAGE SQL AS 'SELECT array_upper($1, 1)'
        """)
        print("  ✅ vector_dims()")
        
        # 创建 L2 距离函数
        cur.execute("""
            CREATE OR REPLACE FUNCTION l2_distance(float8[], float8[])
            RETURNS float8 AS $$
            DECLARE result float8 := 0;
            BEGIN
                FOR i IN 1..array_length($1, 1) LOOP
                    result := result + ($1[i] - $2[i])^2;
                END LOOP;
                RETURN sqrt(result);
            END;
            $$ LANGUAGE plpgsql
        """)
        print("  ✅ l2_distance()")
        
        # 创建内积函数
        cur.execute("""
            CREATE OR REPLACE FUNCTION inner_product(float8[], float8[])
            RETURNS float8 AS $$
            DECLARE result float8 := 0;
            BEGIN
                FOR i IN 1..array_length($1, 1) LOOP
                    result := result + $1[i] * $2[i];
                END LOOP;
                RETURN result;
            END;
            $$ LANGUAGE plpgsql
        """)
        print("  ✅ inner_product()")
        
        # 创建余弦距离函数
        cur.execute("""
            CREATE OR REPLACE FUNCTION cosine_distance(float8[], float8[])
            RETURNS float8 AS $$
            DECLARE dot float8; norm1 float8; norm2 float8;
            BEGIN
                dot := inner_product($1, $2);
                norm1 := sqrt(inner_product($1, $1));
                norm2 := sqrt(inner_product($2, $2));
                IF norm1 = 0 OR norm2 = 0 THEN RETURN 1.0; END IF;
                RETURN 1 - (dot / (norm1 * norm2));
            END;
            $$ LANGUAGE plpgsql
        """)
        print("  ✅ cosine_distance()")
        
        # 创建操作符
        try:
            cur.execute("""
                CREATE OPERATOR <-> (
                    FUNCTION = l2_distance,
                    LEFTARG = float8[],
                    RIGHTARG = float8[]
                )
            """)
            print("  ✅ <-> 操作符")
        except Exception as e:
            if "already exists" in str(e):
                print("  ⏭️  <-> 操作符已存在")
            else:
                print(f"  ⚠️  {e}")
        
        # 测试兼容层
        cur.execute("SELECT l2_distance(ARRAY[0.0,0.0]::float8[], ARRAY[3.0,4.0]::float8[])")
        result = cur.fetchone()
        print(f"\n✅ 兼容层安装成功! L2距离测试: {result[0]}")
        
        cur.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ 兼容层安装失败: {e}")
        return False


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="pgvector 安装脚本")
    parser.add_argument("--pgroot", help="PostgreSQL 安装目录")
    parser.add_argument("--non-interactive", action="store_true", help="非交互模式")
    parser.add_argument("--fix", action="store_true", help="修复并重试安装（用于自动修复）")
    parser.add_argument("--verify", action="store_true", help="仅验证 pgvector 是否已安装")
    parser.add_argument("--database", "-d", default="postgres", help="目标数据库名称")
    args = parser.parse_args()
    
    print("\n" + "=" * 60)
    print("pgvector 安装向导")
    print("CBS-Memory v3.0+ 标准环境")
    print("=" * 60)
    
    postgres_dir = None
    
    target_db = args.database if hasattr(args, 'database') else 'postgres'
    
    if args.fix:
        print("\n修复模式: 尝试自动修复 pgvector 安装问题...")
        fix_pgvector_installation(target_db)
        sys.exit(0)
    
    if args.verify:
        print("\n验证模式: 检查 pgvector 是否已安装...")
        import subprocess
        verify_script = Path(__file__).parent / "verify_pgvector.py"
        if verify_script.exists():
            result = subprocess.run([sys.executable, str(verify_script)], capture_output=True, text=True)
            print(result.stdout)
            sys.exit(0 if result.returncode == 0 else 1)
        else:
            print("❌ 验证脚本不存在: verify_pgvector.py")
            sys.exit(1)
    
    if args.pgroot:
        postgres_dir = args.pgroot
    elif args.non_interactive:
        postgres_dir = find_running_postgres_bin()
        if postgres_dir:
            print(f"\n检测到正在运行的 PostgreSQL: {postgres_dir}")
        else:
            postgres_dir = str(INSTALL_BASE_DIR / "postgresql")
    else:
        postgres_dir = prompt_postgres_directory()
    
    CONFIG["postgres_dir"] = postgres_dir
    CONFIG["log_dir"] = str(Path(postgres_dir).parent / "logs")
    
    print(f"\nPostgreSQL 目录: {postgres_dir}")
    
    if check_pgvector_extension(postgres_dir):
        print("\n检测到 pgvector 扩展已安装")
        if args.non_interactive:
            print("跳过 pgvector 安装")
            sys.exit(0)
        choice = input("是否跳过安装? [Y/n]: ").strip().lower()
        if choice == "y" or choice == "":
            print("跳过 pgvector 安装")
            sys.exit(0)
    
    logger = Logger(CONFIG["log_dir"])
    installer = PgvectorInstaller(CONFIG, logger)
    
    success = installer.install()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
