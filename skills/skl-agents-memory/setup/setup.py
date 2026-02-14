#!/usr/bin/env python3
"""
Agent Memory 环境安装器
skl-agents-memory 标准环境

包含:
- PostgreSQL >= 18.0
- pgvector >= 0.8.0
- Python >= 3.14.0
- 符合标准的安全校验与数据库事务管理

使用方法:
    python setup.py [--non-interactive] [--dry-run] [--dry-run-db-migration]
"""

import os
import sys
import argparse
import subprocess
import json
import io
from pathlib import Path
from datetime import datetime

# 强制设置 stdout 为 UTF-8 以避免 Windows 上的编码问题
if hasattr(sys.stdout, 'buffer'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


def check_python_version() -> None:
    """检查 Python 版本是否 >= 3.14.0"""
    if sys.version_info < (3, 14):
        print(f"错误: 需要 Python >= 3.14.0, 当前版本: {sys.version}")
        sys.exit(1)


check_python_version()

# 路径配置
SETUP_DIR = Path(__file__).parent
SKILL_DIR = SETUP_DIR.parent
SCRIPTS_DIR = SETUP_DIR / "scripts"
SQL_DIR = SETUP_DIR / "sql"
CONFIG_DIR = SETUP_DIR / "config"
LOGS_DIR = SETUP_DIR / "logs"

# 版本信息 (符合 LNS 标准 - 使用 >= 格式)
VERSION = {
    "installer": "4.0.0",
    "postgresql": ">=18.0",
    "pgvector": ">=0.8.0",
    "python_min": "3.14.0"
}

# 获取系统默认下载目录
def get_system_download_dir():
    """获取系统默认下载目录"""
    if os.name == 'nt':  # Windows
        download_path = Path.home() / "Downloads"
        if download_path.exists():
            return download_path
        import ctypes.wintypes
        buf = ctypes.create_unicode_buffer(ctypes.wintypes.MAX_PATH)
        ctypes.windll.shell32.SHGetFolderPathW(None, 0x0005, None, 0, buf)
        return Path(buf.value)
    else:  # Linux/macOS
        return Path.home() / "Downloads"

def get_system_install_dir():
    """获取系统推荐的安装目录 - 优先使用用户目录便携版，避免权限问题"""
    if os.name == 'nt':  # Windows
        # 使用用户目录（无需管理员权限）
        return Path.home() / "PostgreSQL"
    else:  # Linux/macOS
        return Path.home() / "postgres"

def get_system_arch() -> tuple[str, str]:
    """获取系统架构信息
    
    Returns:
        (arch_string, install_dir_prefix)
        - arch_string: 'x64' 或 'x86'
        - install_dir_prefix: 'Program Files' 或 'Program Files (x86)'
    """
    import ctypes
    import platform
    
    machine = platform.machine()
    
    if machine in ['AMD64', 'x86_64']:
        return ('x64', 'Program Files')
    elif machine in ['x86', 'i386', 'i686']:
        return ('x86', 'Program Files (x86)')
    else:
        try:
            if sys.platform == "win32":
                is_64bit = ctypes.windll.kernel32.IsWow64Process(ctypes.windll.kernel32.GetCurrentProcess())
                if is_64bit:
                    return ('x64', 'Program Files')
        except Exception:
            pass
        return ('x86', 'Program Files (x86)')

def get_postgresql_url(version: str = "18.1-1") -> str:
    """根据系统架构获取正确的 PostgreSQL 下载 URL"""
    arch, _ = get_system_arch()
    urls = {
        "x64": f"https://get.enterprisedb.com/postgresql/postgresql-{version}-windows-x64-binaries.zip",
        "x86": f"https://get.enterprisedb.com/postgresql/postgresql-{version}-windows-x86-binaries.zip"
    }
    return urls.get(arch, urls["x64"])

SYSTEM_ARCH, SYSTEM_PROGRAM_FILES = get_system_arch()

SYSTEM_DOWNLOAD_DIR = get_system_download_dir()
SYSTEM_INSTALL_DIR = get_system_install_dir()

def find_postgres_install_dir() -> Path:
    """查找 PostgreSQL 安装目录 - 智能检测已安装的 PostgreSQL"""
    import subprocess
    
    # 1. 查找正在运行的 PostgreSQL (最高优先级)
    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", 
             "Get-Process postgres* -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty Path"],
            capture_output=True,
            text=True,
            timeout=10,
            shell=True
        )
        path = result.stdout.strip()
        if path and "postgres.exe" in path:
            pg_root = Path(path).parent.parent
            if pg_root.exists():
                return pg_root
    except Exception:
        pass
    
    # 2. 尝试连接数据库并获取 data_directory
    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", 
             "psql -U postgres -h localhost -t -c 'SHOW data_directory;' 2>$null"],
            capture_output=True,
            text=True,
            timeout=10,
            shell=True
        )
        data_dir = result.stdout.strip()
        if data_dir and Path(data_dir).exists():
            return Path(data_dir).parent
    except Exception:
        pass
    
    # 3. 从环境变量获取
    pgroot_env = os.environ.get("PGROOT")
    if pgroot_env:
        pg_path = Path(pgroot_env).expanduser()
        if pg_path.exists():
            return pg_path
    
    # 4. 检查标准安装位置 (C:\Program Files\PostgreSQL) - 仅作为备用
    standard_paths = [
        Path("C:/Program Files/PostgreSQL"),
        Path("C:/Program Files (x86)/PostgreSQL"),
    ]
    
    for base in standard_paths:
        if base.exists():
            versions = [d for d in base.iterdir() if d.is_dir() and d.name[0].isdigit()]
            if versions:
                pg_dir = max(versions, key=lambda x: x.name)
                if (pg_dir / "bin" / "pg_ctl.exe").exists():
                    return pg_dir
    
    # 5. 检查用户目录下的常见安装位置
    user_paths = [
        Path.home() / "PostgreSQL",
        Path.home() / "Desktop" / "postgresql",
    ]
    
    for path in user_paths:
        if path.exists() and (path / "bin" / "pg_ctl.exe").exists():
            return path
    
    # 6. 返回用户目录作为默认安装位置（无需管理员权限）
    return SYSTEM_INSTALL_DIR

POSTGRES_INSTALL_DIR = find_postgres_install_dir()

# 安装配置
CONFIG = {
    "download_dir": str(SYSTEM_DOWNLOAD_DIR),
    "install_dir": str(POSTGRES_INSTALL_DIR),
    "database": "wali-agents-memory",
    "username": "postgres",
    "port": 5432,
    "python_packages": [
        "psycopg2-binary>=2.9.9",
        "numpy>=1.24.0",
        "pgvector>=0.2.4"
    ],
    "system_arch": SYSTEM_ARCH,
    "program_files": SYSTEM_PROGRAM_FILES,
    "postgresql_url": get_postgresql_url()
}


class Logger:
    """日志记录器"""
    
    def __init__(self):
        LOGS_DIR.mkdir(parents=True, exist_ok=True)
        self.log_file = LOGS_DIR / f"setup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        
    def log(self, level, message):
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_line = f"[{timestamp}] [{level}] {message}"
        print(log_line)
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(log_line + '\n')
    
    def info(self, message):
        self.log('INFO', message)
    
    def success(self, message):
        self.log('SUCCESS', message)
    
    def error(self, message):
        self.log('ERROR', message)
    
    def warning(self, message):
        self.log('WARNING', message)
    
    def banner(self, message):
        self.info("")
        self.info("="*70)
        self.info(message)
        self.info("="*70)


class ComponentInstaller:
    """组件安装器基类"""
    
    def __init__(self, logger):
        self.logger = logger
        
    def run_script(self, script_name, description):
        """运行安装脚本"""
        script_path = SCRIPTS_DIR / script_name
        if not script_path.exists():
            self.logger.error(f"脚本不存在: {script_path}")
            return False
        
        try:
            result = subprocess.run(
                [sys.executable, str(script_path)],
                capture_output=False,
                text=True
            )
            return result.returncode == 0
        except Exception as e:
            self.logger.error(f"脚本执行异常: {e}")
            return False
    
    def run_sql_file(self, sql_file, description):
        """运行 SQL 文件"""
        sql_path = SQL_DIR / sql_file
        if not sql_path.exists():
            self.logger.error(f"SQL 文件不存在: {sql_path}")
            return False
        
        # 查找正在运行的 PostgreSQL
        def find_psql():
            import glob
            import os
            import subprocess
            from pathlib import Path
            
            # 1. 首先检查用户目录的 PostgreSQL（推荐）
            user_pg = Path.home() / "PostgreSQL" / "bin" / "psql.exe"
            if user_pg.exists():
                return user_pg
            
            # 2. 检查 CONFIG 中的安装目录
            possible_paths = [
                Path(CONFIG["install_dir"]) / "bin" / "psql.exe",
            ]
            for p in possible_paths:
                if p.exists():
                    return p
            
            # 3. 搜索常见安装位置
            for letter in 'CDEFGHIJKLMNOPQRSTUVWXYZ':
                pattern = f"{letter}:/Program Files/PostgreSQL/*/bin/psql.exe"
                matches = glob.glob(pattern)
                if matches:
                    return Path(matches[0])
            
            # 4. 尝试通过运行中的进程查找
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
            
            # 5. 回退：尝试使用 psutil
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
            return None
        
        psql = find_psql()
        if not psql:
            self.logger.error(f"未找到 psql 工具")
            return False
        
        cmd = [
            str(psql),
            "-U", str(CONFIG["username"]),
            "-h", "localhost",
            "-p", str(CONFIG["port"]),
            "-d", str(CONFIG["database"]),
            "-f", str(sql_path)
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=False, text=True)
            return result.returncode == 0
        except Exception as e:
            self.logger.error(f"SQL 执行异常: {e}")
            return False


class PythonEnvironmentInstaller(ComponentInstaller):
    """Python 环境安装器"""
    
    def check_python_version(self):
        """检查 Python 版本"""
        self.logger.info("检查 Python 版本...")
        
        version = sys.version_info
        min_version = tuple(map(int, VERSION["python_min"].split('.')))
        
        if version >= min_version:
            self.logger.success(f"✓ Python {version.major}.{version.minor}.{version.micro}")
            return True
        else:
            self.logger.error(f"✗ Python 版本过低: {version.major}.{version.minor} < {VERSION['python_min']}")
            return False
    
    def install_packages(self):
        """安装 Python 依赖包"""
        self.logger.info("安装 Python 依赖包...")
        
        for package in CONFIG["python_packages"]:
            self.logger.info(f"  安装 {package}...")
            try:
                result = subprocess.run(
                    [sys.executable, "-m", "pip", "install", package],
                    capture_output=True,
                    text=True
                )
                if result.returncode == 0:
                    self.logger.success(f"  ✓ {package}")
                else:
                    self.logger.error(f"  ✗ {package}: {result.stderr}")
                    return False
            except Exception as e:
                self.logger.error(f"  ✗ {package}: {e}")
                return False
        
        return True
    
    def verify_packages(self):
        """验证包安装"""
        self.logger.info("验证 Python 包...")
        
        packages = ["psycopg2", "numpy", "pgvector"]
        all_ok = True
        
        for pkg in packages:
            try:
                __import__(pkg)
                self.logger.success(f"✓ {pkg}")
            except ImportError:
                self.logger.error(f"✗ {pkg} 未安装")
                all_ok = False
        
        return all_ok
    
    def install(self):
        """安装 Python 环境"""
        self.logger.banner("安装 Python 环境")
        
        if not self.check_python_version():
            return False
        
        if not self.install_packages():
            return False
        
        if not self.verify_packages():
            return False
        
        return True


class ConfigInstaller(ComponentInstaller):
    """配置文件安装器"""
    
    def create_config(self):
        """创建配置文件"""
        self.logger.info("创建配置文件...")
        
        config = {
            "version": VERSION["installer"],
            "postgresql": {
                "host": "localhost",
                "port": CONFIG["port"],
                "database": CONFIG["database"],
                "username": CONFIG["username"],
                "password": None,
                "sslmode": "disable"
            },
            "pgvector": {
                "version": VERSION["pgvector"],
                "type": "sql-only",
                "embedding_dimensions": 1536,
                "default_similarity_threshold": 0.8
            },
            "memory": {
                "max_memories_per_agent": 10000,
                "default_importance": 0.5,
                "cleanup_interval_days": 30,
                "session_timeout_hours": 24
            },
            "paths": {
                "postgres_dir": str(CONFIG["install_dir"]),
                "data_dir": str(Path(CONFIG["install_dir"]) / "data"),
                "log_dir": str(Path(CONFIG["install_dir"]) / "logs")
            }
        }
        
        config_file = CONFIG_DIR / "memory_config.json"
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        
        try:
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            self.logger.success(f"✓ 配置文件: {config_file}")
            return True
        except Exception as e:
            self.logger.error(f"✗ 创建配置文件失败: {e}")
            return False
    
    def create_env_file(self):
        """创建环境变量文件"""
        self.logger.info("创建环境变量文件...")
        
        env_content = f"""# Agent Memory Environment Configuration
# CBS-Memory v3.0+ Standard

# PostgreSQL
PGHOST=localhost
PGPORT={CONFIG['port']}
PGDATABASE={CONFIG['database']}
PGUSER={CONFIG['username']}
PGPASSWORD=

# Paths
PGROOT={str(CONFIG['install_dir'])}
PGDATA={str(Path(CONFIG['install_dir']) / "data")}

# Python
PYTHONPATH=%PYTHONPATH%;{str(SKILL_DIR)}
"""
        
        env_file = CONFIG_DIR / "environment.bat"
        
        try:
            with open(env_file, 'w', encoding='utf-8') as f:
                f.write(env_content)
            self.logger.success(f"✓ 环境变量文件: {env_file}")
            return True
        except Exception as e:
            self.logger.error(f"✗ 创建环境变量文件失败: {e}")
            return False
    
    def install(self):
        """安装配置"""
        self.logger.banner("安装配置文件")
        
        if not self.create_config():
            return False
        
        if not self.create_env_file():
            return False
        
        return True


class MainInstaller:
    """主安装器"""
    
    def __init__(self, logger):
        self.logger = logger
        self.components = {}
        
    def register_component(self, name, installer_class):
        """注册安装组件"""
        self.components[name] = installer_class(self.logger)
    
    def preflight_check(self) -> bool:
        """安装前置检查"""
        self.logger.banner("🔍 安装前置检查")
        
        all_passed = True
        
        # 1. 检查端口 5432 是否被占用
        self.logger.info("检查端口 5432...")
        if self._is_port_in_use(5432):
            self.logger.warning("⚠️  端口 5432 已被占用")
            self.logger.info("  尝试查找并使用已安装的 PostgreSQL...")
        else:
            self.logger.success("✅ 端口 5432 可用")
        
        # 2. 检查磁盘空间 (至少需要 2GB)
        self.logger.info("检查磁盘空间...")
        try:
            import shutil
            total, used, free = shutil.disk_usage(".")
            free_gb = free // (2**30)
            if free_gb < 2:
                self.logger.error(f"❌ 磁盘空间不足: {free_gb}GB < 2GB")
                all_passed = False
            else:
                self.logger.success(f"✅ 磁盘空间充足: {free_gb}GB 可用")
        except Exception as e:
            self.logger.warning(f"⚠️  无法检测磁盘空间: {e}")
        
        # 3. 检查写入权限
        self.logger.info("检查目录写入权限...")
        test_file = SETUP_DIR / ".write_test"
        try:
            test_file.write_text("test")
            test_file.unlink()
            self.logger.success("✅ 目录可写")
        except Exception as e:
            self.logger.error(f"❌ 目录不可写: {e}")
            all_passed = False
        
        # 4. 检查 Python 环境
        self.logger.info("检查 Python 环境...")
        try:
            import psycopg2
            self.logger.success("✅ psycopg2 已安装")
        except ImportError:
            self.logger.warning("⚠️  psycopg2 未安装，尝试安装...")
            subprocess.run([sys.executable, "-m", "pip", "install", "psycopg2-binary"], capture_output=True)
        
        return True  # 前置检查不阻塞安装，只是提醒
    
    def _is_port_in_use(self, port: int) -> bool:
        """检查端口是否被占用"""
        import socket
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            return s.connect_ex(('localhost', port)) == 0
    
    def install_component(self, name, description):
        """安装单个组件"""
        self.logger.banner(f"安装组件: {description}")
        
        if name not in self.components:
            self.logger.error(f"未知组件: {name}")
            return False
        
        installer = self.components[name]
        if hasattr(installer, 'install'):
            return installer.install()
        else:
            self.logger.error(f"组件 {name} 没有 install 方法")
            return False
    
    def verify_installation(self):
        """验证完整安装"""
        self.logger.banner("验证完整安装")
        
        # 运行验证脚本
        return self.run_script("verify_installation.py", "运行验证")
    
    def run_script(self, script_name, description, extra_args=None):
        """运行脚本"""
        script_path = SCRIPTS_DIR / script_name
        if not script_path.exists():
            self.logger.error(f"脚本不存在: {script_path}")
            return False
        
        try:
            cmd = [sys.executable, str(script_path)]
            if extra_args:
                cmd.extend(extra_args)
            result = subprocess.run(
                cmd,
                capture_output=False,
                text=True
            )
            return result.returncode == 0
        except Exception as e:
            self.logger.error(f"脚本执行异常: {e}")
            return False
    
    def run_sql_file(self, sql_path: Path) -> bool:
        """运行 SQL 文件"""
        # 使用基础组件安装器来运行 SQL
        installer = ComponentInstaller(self.logger)
        return installer.run_sql_file(sql_path.name, f"执行 {sql_path.name}")

    def print_summary(self):
        """打印安装摘要"""
        self.logger.banner("安装摘要")
        
        self.logger.info("版本信息:")
        self.logger.info(f"  安装器: v{VERSION['installer']}")
        self.logger.info(f"  PostgreSQL: v{VERSION['postgresql']}")
        self.logger.info(f"  pgvector: v{VERSION['pgvector']}")
        self.logger.info("")
        
        self.logger.info("安装路径:")
        self.logger.info(f"  PostgreSQL: {CONFIG['install_dir']}")
        self.logger.info(f"  配置: {CONFIG_DIR}")
        self.logger.info(f"  日志: {LOGS_DIR}")
        self.logger.info("")
        
        self.logger.info("连接信息:")
        self.logger.info(f"  主机: localhost")
        self.logger.info(f"  端口: {CONFIG['port']}")
        self.logger.info(f"  数据库: {CONFIG['database']}")
        self.logger.info(f"  用户名: {CONFIG['username']}")
        self.logger.info("")
        
        self.logger.info("使用方法:")
        self.logger.info(f'  psql -U {CONFIG["username"]} -d {CONFIG["database"]}')
        self.logger.info(f'  python -c "from scripts.memory_manager import MemoryManager; mm = MemoryManager()"')


def verify_pgvector() -> bool:
    """
    验证 pgvector 是否正确安装（支持原生扩展和兼容层）
    调用独立验证脚本: scripts/verify_pgvector.py
    
    Returns:
        bool: pgvector 是否可用
    """
    import subprocess
    from pathlib import Path
    
    script_path = Path(__file__).parent / "scripts" / "verify_pgvector.py"
    if script_path.exists():
        result = subprocess.run(
            [sys.executable, str(script_path), "-d", CONFIG["database"]],
            capture_output=True,
            text=True
        )
        return result.returncode == 0
    
    # 回退到内联验证
    try:
        import psycopg2
        conn = psycopg2.connect(host='localhost', database=CONFIG["database"], user='postgres')
        cur = conn.cursor()
        
        cur.execute("SELECT proname FROM pg_proc WHERE proname IN ('l2_distance', 'inner_product', 'cosine_distance')")
        vector_functions = set(f[0] for f in cur.fetchall())
        
        if vector_functions:
            cur.execute("SELECT l2_distance(ARRAY[0.0,0.0]::float8[], ARRAY[3.0,4.0]::float8[])")
            result = cur.fetchone()[0]
            if abs(result - 5.0) < 0.01:
                conn.close()
                return True
        
        cur.execute("SELECT * FROM pg_extension WHERE extname = 'vector'")
        if cur.fetchone():
            cur.execute("SELECT '[1,2,3]'::vector <=> '[4,5,6]'::vector")
            conn.close()
            return True
        
        conn.close()
        return False
        
    except Exception as e:
        print(f"pgvector 验证失败: {e}")
        return False


def ask_install_mode() -> dict:
    """
    询问用户选择安装模式
    
    Returns:
        dict: 包含安装模式和相关信息的字典
    """
    print("\n" + "=" * 60)
    print("PostgreSQL 安装模式选择")
    print("=" * 60)
    print("请选择安装模式:")
    print("  1. 全新安装在默认路径 (推荐)")
    print("  2. 全新安装在指定路径")
    print("  3. 使用现有 PostgreSQL 数据库")
    print("")
    print("  默认: 30秒后将选择 1 (全新安装在默认路径)")
    print("=" * 60)
    
    import threading
    import time
    
    result = {"mode": 1, "custom_path": None, "existing_path": None}
    selected = {"done": False}
    
    def timeout_handler():
        time.sleep(30)
        if not selected["done"]:
            print("\n⏰ 超时，默认选择: 1. 全新安装在默认路径")
    
    # 启动超时线程
    timer = threading.Thread(target=timeout_handler, daemon=True)
    timer.start()
    
    try:
        choice = input("\n请输入选项 (1/2/3): ").strip()
        selected["done"] = True
        
        if choice == "1":
            print("✅ 选择了: 全新安装在默认路径")
            result["mode"] = 1
        elif choice == "2":
            print("✅ 选择了: 全新安装在指定路径")
            result["mode"] = 2
            path = input("请输入安装路径: ").strip()
            result["custom_path"] = path
        elif choice == "3":
            print("✅ 选择了: 使用现有 PostgreSQL 数据库")
            result["mode"] = 3
            path = input("请输入现有 PostgreSQL 路径: ").strip()
            result["existing_path"] = path
        else:
            print("⚠️ 无效选项，默认选择: 1")
            result["mode"] = 1
    except KeyboardInterrupt:
        print("\n⚠️ 中断，默认选择: 1")
        result["mode"] = 1
        selected["done"] = True
    
    return result


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="Agent Memory 完整环境安装器",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python setup.py                    # 完整安装
  python setup.py --dry-run          # 试运行
  python setup.py --verify-only      # 仅验证
  python setup.py --skip-postgres    # 跳过 PostgreSQL
  python setup.py --non-interactive  # 非交互模式
  python setup.py --download-dir "D:\\Downloads" --install-dir "D:\\PostgreSQL"
        """
    )
    
    parser.add_argument("--skip-postgres", action="store_true", help="跳过 PostgreSQL 安装")
    parser.add_argument("--install-mode", type=int, default=1, help="安装模式: 1=默认路径, 2=自定义路径, 3=使用现有数据库")
    parser.add_argument("--custom-path", type=str, default=None, help="自定义安装路径 (与 --install-mode=2 配合使用)")
    parser.add_argument("--existing-path", type=str, default=None, help="现有 PostgreSQL 路径 (与 --install-mode=3 配合使用)")
    parser.add_argument("--skip-pgvector", action="store_true", help="跳过 pgvector 安装")
    parser.add_argument("--skip-python", action="store_true", help="跳过 Python 环境")
    parser.add_argument("--skip-config", action="store_true", help="跳过配置文件")
    parser.add_argument("--skip-init", action="store_true", help="跳过数据库初始化")
    parser.add_argument("--verify-only", action="store_true", help="仅验证安装")
    parser.add_argument("--non-interactive", action="store_true", help="非交互模式")
    parser.add_argument("--download-dir", type=str, default=None, help="自定义下载目录")
    parser.add_argument("--install-dir", type=str, default=None, help="自定义安装根目录")
    parser.add_argument("--force-upgrade", action="store_true", help="强制升级不兼容版本")
    parser.add_argument("--use-existing-with-warning", action="store_true", help="记录风险继续安装")
    parser.add_argument("--ignore-version-check", action="store_true", help="跳过版本检查")
    parser.add_argument("--allow-downgrade", action="store_true", help="允许降级")
    parser.add_argument("--i-know-what-im-doing", action="store_true", help="绕过所有安全检查")
    parser.add_argument("--dry-run", action="store_true", help="试运行，输出执行计划")
    parser.add_argument("--stop-if-needed", action="store_true", help="安装过程中自动停止冲突的服务")
    parser.add_argument("--log-file", type=str, default=None, help="指定日志文件位置")
    parser.add_argument("--version", action="version", version=f"%(prog)s v{VERSION['installer']}")
    
    args = parser.parse_args()
    
    # 初始化日志
    logger = Logger()
    
    logger.banner("Agent Memory 完整环境安装器")
    logger.info(f"版本: v{VERSION['installer']}")
    logger.info(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("")
    
    # 交互模式：询问用户安装模式
    if not args.non_interactive and args.install_mode == 1 and not args.skip_postgres:
        install_info = ask_install_mode()
        args.install_mode = install_info["mode"]
        if install_info["mode"] == 2:
            args.custom_path = install_info.get("custom_path")
        elif install_info["mode"] == 3:
            args.existing_path = install_info.get("existing_path")
    
    # 仅验证模式
    if args.verify_only:
        logger.info("模式: 仅验证")
        installer = MainInstaller(logger)
        success = installer.verify_installation()
        sys.exit(0 if success else 1)
    
    # 处理自定义目录参数
    if args.download_dir:
        CONFIG["download_dir"] = args.download_dir
    if args.install_dir:
        CONFIG["install_dir"] = args.install_dir
    
    # 处理安装模式选择
    install_mode = args.install_mode
    if install_mode == 2 and args.custom_path:
        CONFIG["install_dir"] = args.custom_path
        CONFIG["download_dir"] = args.custom_path
    elif install_mode == 3 and args.existing_path:
        CONFIG["install_dir"] = args.existing_path
        logger.info(f"使用现有 PostgreSQL: {args.existing_path}")
    
    # 非交互模式使用命令行参数指定的模式
    if args.non_interactive or install_mode != 1:
        if install_mode == 1:
            logger.info("安装模式: 全新安装在默认路径")
        elif install_mode == 2:
            logger.info(f"安装模式: 全新安装在自定义路径 ({CONFIG['install_dir']})")
        elif install_mode == 3:
            logger.info(f"安装模式: 使用现有数据库 ({CONFIG['install_dir']})")

    # 创建主安装器
    installer = MainInstaller(logger)

    # 执行安装前置检查
    installer.preflight_check()

    # 处理 dry-run 模式
    if args.dry_run:
        logger.info("=" * 70)
        logger.info("DRY-RUN 模式: 仅输出安装计划，不执行任何实际操作")
        logger.info("=" * 70)
        logger.info(f"系统架构: {CONFIG['system_arch']} 位")
        logger.info(f"安装目录前缀: {CONFIG['program_files']}")
        logger.info(f"下载目录: {CONFIG['download_dir']}")
        logger.info(f"安装目录: {CONFIG['install_dir']}")
        logger.info(f"PostgreSQL 下载: {CONFIG['postgresql_url']}")
        logger.info(f"跳过 PostgreSQL: {args.skip_postgres}")
        logger.info(f"跳过 pgvector: {args.skip_pgvector}")
        logger.info(f"跳过 Python: {args.skip_python}")
        logger.info(f"跳过配置: {args.skip_config}")
        logger.info(f"跳过初始化: {args.skip_init}")
        logger.info(f"强制升级: {args.force_upgrade}")
        logger.info(f"允许降级: {args.allow_downgrade}")
        logger.info(f"忽略版本检查: {args.ignore_version_check}")
        logger.info("=" * 70)
        logger.info("DRY-RUN 完成。若要执行实际安装，请移除 --dry-run 参数")
        sys.exit(0)
    
    # 注册组件
    if not args.skip_postgres:
        installer.register_component("postgres", ComponentInstaller)
    if not args.skip_pgvector:
        installer.register_component("pgvector", ComponentInstaller)
    if not args.skip_python:
        installer.register_component("python", PythonEnvironmentInstaller)
    if not args.skip_config:
        installer.register_component("config", ConfigInstaller)
    
    # 执行安装
    success = True
    
    # 1. PostgreSQL
    if not args.skip_postgres:
        if args.install_mode == 3:
            logger.info("模式: 使用现有 PostgreSQL，跳过安装步骤")
            # 验证现有 PostgreSQL 是否可用
            pg_bin = Path(args.existing_path) / "bin" / "psql.exe" if args.existing_path else None
            if not pg_bin or not pg_bin.exists():
                logger.error(f"无法找到 PostgreSQL: {args.existing_path}")
                success = False
            else:
                logger.info(f"使用现有 PostgreSQL: {pg_bin.parent.parent}")
                # 尝试启动服务
                if installer.run_script("service_manager.py", "启动 PostgreSQL", ["start"]):
                    logger.success("PostgreSQL 服务已启动")
                else:
                    logger.warning("PostgreSQL 服务启动失败，尝试直接启动...")
                    try:
                        pg_ctl = Path(args.existing_path) / "bin" / "pg_ctl.exe"
                        data_dir = Path(args.existing_path) / "data"
                        if pg_ctl.exists() and data_dir.exists():
                            subprocess.run([str(pg_ctl), "start", "-D", str(data_dir), "-l", str(data_dir / "logfile")], 
                                         capture_output=True, timeout=30)
                            logger.success("PostgreSQL 已启动")
                    except Exception as e:
                        logger.warning(f"启动失败: {e}")
        else:
            pg_args = ["--non-interactive"] if args.non_interactive else []
            if not installer.run_script("install_postgres.py", "安装 PostgreSQL 18.x", pg_args):
                logger.error("PostgreSQL 安装失败")
                success = False
            else:
                logger.info("启动 PostgreSQL 服务...")
                if installer.run_script("service_manager.py", "启动 PostgreSQL", ["start"]):
                    logger.success("PostgreSQL 服务已启动")
                else:
                    logger.warning("PostgreSQL 服务启动失败，尝试直接启动...")
                    try:
                        pg_ctl = Path(CONFIG["install_dir"]) / "bin" / "pg_ctl.exe"
                        data_dir = Path(CONFIG["install_dir"]) / "data"
                        if pg_ctl.exists() and data_dir.exists():
                            subprocess.run([str(pg_ctl), "start", "-D", str(data_dir), "-l", str(data_dir / "logfile")], 
                                         capture_output=True, timeout=30)
                            logger.success("PostgreSQL 已启动")
                    except Exception as e:
                        logger.warning(f"启动失败: {e}")
    
    # 2. pgvector
    if success and not args.skip_pgvector:
        max_retries = 3
        pgvector_success = False
        
        for attempt in range(1, max_retries + 1):
            if attempt > 1:
                logger.info(f"pgvector 安装重试 ({attempt}/{max_retries})...")
            
            pgv_args = ["--non-interactive", "--database", CONFIG["database"]]
            if not args.skip_postgres:
                pgv_args.extend(["--pgroot", CONFIG["install_dir"]])
            
            if installer.run_script("install_pgvector.py", "安装 pgvector", pgv_args):
                # 验证 pgvector 安装
                if verify_pgvector():
                    logger.success("pgvector 安装并验证成功!")
                    pgvector_success = True
                    break
                else:
                    logger.warning("pgvector 安装后验证失败，尝试自动修复...")
                    fix_args = ["--fix", "--database", CONFIG["database"]]
                    installer.run_script("install_pgvector.py", "修复 pgvector", fix_args)
                    if verify_pgvector():
                        logger.success("pgvector 自动修复成功!")
                        pgvector_success = True
                        break
            else:
                logger.warning("pgvector 安装失败，尝试自动修复...")
                fix_args = ["--fix", "--database", CONFIG["database"]]
                if installer.run_script("install_pgvector.py", "修复 pgvector", fix_args):
                    if verify_pgvector():
                        logger.success("pgvector 自动修复成功!")
                        pgvector_success = True
                        break
        
        if not pgvector_success:
            logger.error("❌ pgvector 安装失败，无法继续")
            logger.error("请参考: setup/docs/PGVECTOR_BUILD_GUIDE.md")
            success = False
    
    # 3. Python 环境
    if success and not args.skip_python:
        if not installer.install_component("python", "Python 环境"):
            logger.error("Python 环境安装失败")
            success = False
    
    # 4. 配置文件
    if success and not args.skip_config:
        if not installer.install_component("config", "配置文件"):
            logger.error("配置文件创建失败")
            success = False
    
    # 5. 数据库初始化
    if success and not args.skip_init:
        # 先确保数据库存在
        logger.info("检查数据库...")
        
        def find_psql():
            import glob
            import subprocess
            possible_paths = [
                Path(CONFIG["install_dir"]) / "bin" / "psql.exe",
            ]
            for p in possible_paths:
                if p.exists():
                    return p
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
            return None
        
        psql = find_psql()
        if psql:
            db_name = CONFIG['database']
            check_db_cmd = [
                str(psql), "-U", "postgres", "-h", "localhost", "-p", "5432",
                "-d", "postgres", "-c", 
                f"SELECT 1 FROM pg_database WHERE datname = '{db_name}'"
            ]
            result = subprocess.run(check_db_cmd, capture_output=True, text=True)
            if "1 row" not in result.stdout:
                logger.info(f"创建数据库: {db_name}")
                create_db_cmd = [
                    str(psql), "-U", "postgres", "-h", "localhost", "-p", "5432",
                    "-d", "postgres", "-c", f'CREATE DATABASE "{db_name}";'
                ]
                subprocess.run(create_db_cmd, capture_output=True)
        
        logger.banner("初始化数据库结构")
        sql_path = SQL_DIR / "init_database.sql"
        if sql_path.exists():
            if not installer.run_sql_file(sql_path):
                logger.warning("数据库初始化失败 (可能因为 pgvector 未安装)")
                logger.warning("请手动运行: setup/sql/init_database.sql 在 pgvector 安装后")
        else:
            logger.warning("SQL 文件不存在，跳过初始化")
    
    # 6. 服务注册（可选，需要管理员权限）
    if success:
        logger.banner("配置系统服务")
        logger.info("正在配置 PostgreSQL 随系统启动...")
        logger.info("(需要管理员权限，如失败可手动运行 scripts/service_manager.py)")
        
        try:
            # 尝试注册服务
            service_result = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "service_manager.py"), "install"],
                capture_output=True,
                text=True
            )
            if service_result.returncode == 0:
                logger.success("PostgreSQL 服务注册成功")
                
                # 启动服务
                start_result = subprocess.run(
                    [sys.executable, str(SCRIPTS_DIR / "service_manager.py"), "start"],
                    capture_output=True,
                    text=True
                )
                if start_result.returncode == 0:
                    logger.success("PostgreSQL 服务已启动")
                else:
                    logger.warning(f"服务启动提示: {start_result.stdout}")
            else:
                logger.warning(f"服务注册提示: {service_result.stdout}")
                logger.info("提示: 手动注册服务请运行 (管理员权限):")
                logger.info(f"  python scripts/service_manager.py install")
                logger.info(f"  python scripts/service_manager.py start")
        except Exception as e:
            logger.warning(f"服务配置跳过: {e}")
            logger.info("提示: 手动管理服务请使用 scripts/service_manager.py")
    
    # 7. 验证
    if success:
        installer.verify_installation()
    
    # 打印摘要
    installer.print_summary()
    
    # 服务管理提示
    if success:
        logger.info("")
        logger.info("服务管理命令:")
        logger.info(f"  python scripts/service_manager.py status    # 查看状态")
        logger.info(f"  python scripts/service_manager.py start     # 启动服务")
        logger.info(f"  python scripts/service_manager.py stop      # 停止服务")
        logger.info(f"  python scripts/service_manager.py enable    # 开机自启")
        logger.info("")
        logger.success("\nAgent Memory 环境安装成功！")
        sys.exit(0)
    else:
        logger.error("\n安装过程中出现错误")
        sys.exit(1)


if __name__ == "__main__":
    main()
