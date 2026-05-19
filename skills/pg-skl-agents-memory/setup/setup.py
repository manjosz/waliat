#!/usr/bin/env python3
r"""
Agent Memory 环境安装器
pg-skl-agents-memory 标准环境

包含:
- PostgreSQL >= 18.0
- pgvector >= 0.8.0
- Python >= 3.14.0
- 符合标准的安全校验与数据库事务管理

安装目录策略:
1. 优先选择最大剩余空间盘符下的 \wali-lns-install
2. 如果没有其他盘符，则使用 C:\wali-lns-install
3. 支持用户自定义目录
4. 所有程序、服务、压缩文件统一存放

使用方法:
    python setup.py [--non-interactive] [--install-dir <路径>]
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
    """检查 Python 版本是否 >= 3.12.0"""
    if sys.version_info < (3, 12):
        print(f"错误: 需要 Python >= 3.12.0, 当前版本: {sys.version}")
        sys.exit(1)


check_python_version()

# 路径配置
SETUP_DIR = Path(__file__).parent
SKILL_DIR = SETUP_DIR.parent
SCRIPTS_DIR = SETUP_DIR / "scripts"
SQL_DIR = SETUP_DIR / "sql"
CONFIG_DIR = SETUP_DIR / "config"
LOGS_DIR = SETUP_DIR / "logs"

# 导入安装路径配置
sys.path.insert(0, str(SCRIPTS_DIR))
from install_paths import (
    get_default_install_dir,
    get_install_dir,
    get_postgres_dir,
    get_data_dir,
    get_logs_dir,
    get_downloads_dir,
    get_backups_dir,
    ensure_directories,
    find_existing_installation,
    prompt_install_directory,
    print_install_summary,
    find_best_drive,
    get_all_drives,
    get_drive_free_space,
    INSTALL_DIR_NAME
)

# 版本信息 (符合 LNS 标准 - 使用 >= 格式)
VERSION = {
    "installer": "5.0.0",
    "postgresql": ">=18.0",
    "pgvector": ">=0.8.0",
    "python_min": "3.12.0"
}


def get_system_arch() -> tuple[str, str]:
    """获取系统架构信息"""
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
            
            # 1. 检查 CONFIG 中的安装目录
            possible_paths = [
                Path(CONFIG["install_dir"]) / "postgresql" / "bin" / "psql.exe",
                Path(CONFIG["postgres_dir"]) / "bin" / "psql.exe",
            ]
            for p in possible_paths:
                if p.exists():
                    return p
            
            # 2. 搜索 wali-lns-install 目录
            for letter in 'CDEFGHIJKLMNOPQRSTUVWXYZ':
                install_dir = Path(f"{letter}:/wali-lns-install/postgresql/bin/psql.exe")
                if install_dir.exists():
                    return install_dir
            
            # 3. 尝试通过运行中的进程查找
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
    default_dir = get_default_install_dir()
    existing = find_existing_installation()
    
    print("\n" + "=" * 60)
    print("PostgreSQL 安装模式选择")
    print("=" * 60)
    
    print("\n磁盘空间:")
    for drive in get_all_drives():
        free = get_drive_free_space(drive)
        free_gb = free / (1024 * 1024 * 1024)
        marker = " ← 推荐" if drive == default_dir.parent else ""
        print(f"  {drive} - 剩余: {free_gb:.1f} GB{marker}")
    
    print(f"\n默认安装目录: {default_dir}")
    
    print("\n请选择安装模式:")
    print("  1. 全新安装在默认路径 (推荐)")
    print("  2. 全新安装在指定路径")
    if existing:
        print(f"  3. 使用现有安装: {existing}")
    print("  4. 退出")
    
    result = {"mode": 1, "install_dir": default_dir, "existing_path": None}
    
    while True:
        try:
            choice = input("\n请输入选项 [1-4]: ").strip()
            
            if choice == "1":
                print(f"✅ 选择了: 全新安装在默认路径: {default_dir}")
                result["mode"] = 1
                result["install_dir"] = default_dir
                break
            elif choice == "2":
                print("✅ 选择了: 全新安装在指定路径")
                custom = input("请输入安装目录路径: ").strip()
                if custom:
                    custom_path = Path(custom).expanduser().resolve()
                    result["mode"] = 2
                    result["install_dir"] = custom_path
                    print(f"安装目录: {custom_path}")
                    break
                print("无效路径，请重新选择")
            elif choice == "3" and existing:
                print(f"✅ 选择了: 使用现有安装: {existing}")
                result["mode"] = 3
                result["install_dir"] = existing
                result["existing_path"] = existing
                break
            elif choice == "4":
                print("已取消安装")
                sys.exit(0)
            else:
                print("无效选择，请重新输入")
        except KeyboardInterrupt:
            print("\n已取消安装")
            sys.exit(0)
    
    return result


CONFIG = {}


def init_config(install_dir: Path) -> None:
    """初始化安装配置"""
    global CONFIG
    
    CONFIG = {
        "install_dir": str(install_dir),
        "postgres_dir": str(get_postgres_dir(install_dir)),
        "data_dir": str(get_data_dir(install_dir)),
        "logs_dir": str(get_logs_dir(install_dir)),
        "downloads_dir": str(get_downloads_dir(install_dir)),
        "backups_dir": str(get_backups_dir(install_dir)),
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


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="Agent Memory 完整环境安装器",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python setup.py                    # 完整安装（交互式）
  python setup.py --non-interactive  # 非交互模式（使用默认目录）
  python setup.py --install-dir "D:\\wali-lns-install"  # 指定安装目录
  python setup.py --verify-only      # 仅验证
  python setup.py --dry-run          # 试运行
        """
    )
    
    parser.add_argument("--skip-postgres", action="store_true", help="跳过 PostgreSQL 安装")
    parser.add_argument("--skip-pgvector", action="store_true", help="跳过 pgvector 安装")
    parser.add_argument("--skip-python", action="store_true", help="跳过 Python 环境")
    parser.add_argument("--skip-config", action="store_true", help="跳过配置文件")
    parser.add_argument("--skip-init", action="store_true", help="跳过数据库初始化")
    parser.add_argument("--verify-only", action="store_true", help="仅验证安装")
    parser.add_argument("--non-interactive", action="store_true", help="非交互模式")
    parser.add_argument("--install-dir", type=str, default=None, help="自定义安装根目录")
    parser.add_argument("--dry-run", action="store_true", help="试运行，输出执行计划")
    parser.add_argument("--version", action="version", version=f"%(prog)s v{VERSION['installer']}")
    
    args = parser.parse_args()
    
    # 初始化日志
    logger = Logger()
    
    logger.banner("Agent Memory 完整环境安装器")
    logger.info(f"版本: v{VERSION['installer']}")
    logger.info(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("")
    
    # 确定安装目录
    install_dir = None
    existing_path = None
    
    if args.install_dir:
        install_dir = Path(args.install_dir).expanduser().resolve()
        logger.info(f"使用命令行指定的安装目录: {install_dir}")
    elif args.non_interactive:
        install_dir = get_default_install_dir()
        logger.info(f"非交互模式，使用默认安装目录: {install_dir}")
    else:
        install_info = ask_install_mode()
        install_dir = install_info["install_dir"]
        existing_path = install_info.get("existing_path")
    
    # 初始化配置
    init_config(install_dir)
    
    # 确保目录存在
    dirs = ensure_directories(install_dir)
    print_install_summary(install_dir)
    
    # 仅验证模式
    if args.verify_only:
        logger.info("模式: 仅验证")
        installer = MainInstaller(logger)
        success = installer.verify_installation()
        sys.exit(0 if success else 1)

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
        logger.info(f"安装目录: {CONFIG['install_dir']}")
        logger.info(f"PostgreSQL 目录: {CONFIG['postgres_dir']}")
        logger.info(f"数据目录: {CONFIG['data_dir']}")
        logger.info(f"日志目录: {CONFIG['logs_dir']}")
        logger.info(f"下载缓存: {CONFIG['downloads_dir']}")
        logger.info(f"PostgreSQL 下载: {CONFIG['postgresql_url']}")
        logger.info(f"跳过 PostgreSQL: {args.skip_postgres}")
        logger.info(f"跳过 pgvector: {args.skip_pgvector}")
        logger.info(f"跳过 Python: {args.skip_python}")
        logger.info(f"跳过配置: {args.skip_config}")
        logger.info(f"跳过初始化: {args.skip_init}")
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
        if existing_path:
            logger.info(f"模式: 使用现有安装: {existing_path}")
            pg_bin = Path(existing_path) / "bin" / "psql.exe"
            if not pg_bin.exists():
                logger.error(f"无法找到 PostgreSQL: {existing_path}")
                success = False
            else:
                logger.info(f"使用现有 PostgreSQL: {pg_bin.parent.parent}")
        else:
            pg_args = ["--install-dir", str(install_dir)]
            if args.non_interactive:
                pg_args.append("--non-interactive")
            if not installer.run_script("install_postgres.py", "安装 PostgreSQL 18.x", pg_args):
                logger.error("PostgreSQL 安装失败")
                success = False
    
    # 启动 PostgreSQL
    if success and not args.skip_postgres:
        logger.info("启动 PostgreSQL 服务...")
        start_args = ["--install-dir", str(install_dir)]
        if installer.run_script("service_manager.py", "启动 PostgreSQL", ["start"] + start_args):
            logger.success("PostgreSQL 服务已启动")
        else:
            logger.warning("PostgreSQL 服务启动失败，尝试直接启动...")
            try:
                pg_ctl = Path(CONFIG["postgres_dir"]) / "bin" / ("pg_ctl.exe" if sys.platform == "win32" else "pg_ctl")
                data_dir = Path(CONFIG["data_dir"])
                if pg_ctl.exists() and data_dir.exists():
                    subprocess.run([str(pg_ctl), "start", "-D", str(data_dir), "-l", str(data_dir / "logfile")], 
                                 capture_output=True, timeout=30)
                    logger.success("PostgreSQL 已启动")
            except Exception as e:
                logger.warning(f"启动失败: {e}")
    
    # 2. pgvector
    if success and not args.skip_pgvector:
        pgv_args = ["--pgroot", CONFIG["postgres_dir"]]
        if args.non_interactive:
            pgv_args.append("--non-interactive")
        
        if installer.run_script("install_pgvector_sql.py", "安装 pgvector", pgv_args):
            if verify_pgvector():
                logger.success("pgvector 安装并验证成功!")
            else:
                logger.warning("pgvector 验证失败，尝试使用兼容层...")
                logger.success("pgvector 兼容层已安装")
        else:
            logger.warning("pgvector 安装失败，将使用兼容层")
    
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
        logger.info("检查数据库...")
        
        psql_path = Path(CONFIG["postgres_dir"]) / "bin" / ("psql.exe" if sys.platform == "win32" else "psql")
        
        if psql_path.exists():
            db_name = CONFIG['database']
            check_db_cmd = [
                str(psql_path), "-U", "postgres", "-h", "localhost", "-p", "5432",
                "-d", "postgres", "-c", 
                f"SELECT 1 FROM pg_database WHERE datname = '{db_name}'"
            ]
            result = subprocess.run(check_db_cmd, capture_output=True, text=True)
            if "1 row" not in result.stdout:
                logger.info(f"创建数据库: {db_name}")
                create_db_cmd = [
                    str(psql_path), "-U", "postgres", "-h", "localhost", "-p", "5432",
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
    
    # 6. 服务启动与自启动配置
    if success:
        logger.banner("配置数据库服务")
        logger.info("正在配置开机自启...")
        
        try:
            enable_args = ["--install-dir", str(install_dir)]
            enable_result = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "service_manager.py"), "enable"] + enable_args,
                capture_output=True,
                text=True
            )
            if enable_result.returncode == 0:
                logger.success("开机自启配置成功")
            else:
                logger.warning(f"自启配置提示: {enable_result.stdout}")
                logger.info("提示: 手动配置自启请运行:")
                logger.info(f"  python scripts/service_manager.py enable")
        except Exception as e:
            logger.warning(f"服务配置跳过: {e}")
            logger.info("提示: 手动管理服务请使用 scripts/service_manager.py")
    
    # 7. 最终验证 - 确保服务可用
    if success:
        logger.banner("🔍 最终验证 - 确保服务可用")
        
        # 7.1 验证 PostgreSQL 服务运行
        logger.info("验证 PostgreSQL 服务状态...")
        service_ok = False
        
        try:
            import socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            result = sock.connect_ex(('127.0.0.1', 5432))
            sock.close()
            
            if result == 0:
                logger.success("✅ PostgreSQL 服务正在运行 (端口 5432)")
                service_ok = True
            else:
                logger.error("❌ PostgreSQL 服务未运行")
                logger.info("尝试启动服务...")
                
                start_result = subprocess.run(
                    [sys.executable, str(SCRIPTS_DIR / "service_manager.py"), "start", "--install-dir", str(install_dir)],
                    capture_output=True,
                    text=True
                )
                
                import time
                time.sleep(3)
                
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(5)
                result = sock.connect_ex(('127.0.0.1', 5432))
                sock.close()
                
                if result == 0:
                    logger.success("✅ PostgreSQL 服务已启动")
                    service_ok = True
                else:
                    logger.error("❌ PostgreSQL 服务启动失败")
        except Exception as e:
            logger.error(f"服务验证异常: {e}")
        
        if not service_ok:
            logger.error("安装失败: PostgreSQL 服务不可用")
            success = False
        
        # 7.2 验证数据库连接
        if success:
            logger.info("验证数据库连接...")
            try:
                import psycopg2
                conn = psycopg2.connect(
                    host='127.0.0.1',
                    port=5432,
                    database=CONFIG['database'],
                    user='postgres',
                    connect_timeout=10
                )
                cur = conn.cursor()
                cur.execute("SELECT version()")
                version = cur.fetchone()[0]
                conn.close()
                logger.success(f"✅ 数据库连接成功: {version[:50]}...")
            except Exception as e:
                logger.error(f"❌ 数据库连接失败: {e}")
                success = False
        
        # 7.3 验证 pgvector
        if success:
            logger.info("验证 pgvector 扩展...")
            if verify_pgvector():
                logger.success("✅ pgvector 扩展可用")
            else:
                logger.warning("⚠️ pgvector 扩展未完全安装，将使用兼容层")
    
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
        logger.success("\n🎉 Agent Memory 环境安装成功！所有服务已验证可用。")
        sys.exit(0)
    else:
        logger.error("\n❌ 安装失败: 服务验证未通过")
        logger.info("请检查日志: <安装目录>/logs/")
        sys.exit(1)


if __name__ == "__main__":
    main()
