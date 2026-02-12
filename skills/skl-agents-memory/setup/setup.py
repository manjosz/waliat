#!/usr/bin/env python3
"""
Agent Memory 完整环境安装器
CBS-Memory v3.1.0+ 标准环境

包含:
- PostgreSQL 18.1 数据库
- pgvector 0.8.0 向量扩展
- Python 依赖环境
- 配置文件初始化
- 数据库表结构初始化

Python 版本要求: >= 3.14.0

使用方法:
    python setup.py [--skip-postgres] [--skip-pgvector] [--skip-python] [--skip-config] [--verify-only]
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

# 版本信息
VERSION = {
    "installer": "3.1.0",
    "postgresql": "18.1",
    "pgvector": "0.8.0",
    "python_min": "3.14"
}

# 获取系统默认下载目录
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
INSTALL_BASE_DIR = SYSTEM_DOWNLOAD_DIR / "wali-lns-install"

# 安装配置
CONFIG = {
    "download_dir": str(SYSTEM_DOWNLOAD_DIR),
    "install_dir": str(INSTALL_BASE_DIR / "postgresql"),
    "database": "agent_memory",
    "username": "postgres",
    "port": 5432,
    "python_packages": [
        "psycopg2-binary>=2.9.9",
        "numpy>=1.24.0",
        "pgvector>=0.2.4"
    ]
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
        
        psql_cmd = "psql.exe" if sys.platform == "win32" else "psql"
        psql = Path(CONFIG["install_dir"]) / "bin" / psql_cmd
        if not psql.exists():
            # 尝试从系统路径寻找
            import shutil
            psql_in_path = shutil.which(psql_cmd)
            if psql_in_path:
                psql = Path(psql_in_path)
            else:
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
                "log_dir": str(Path(CONFIG["install_dir"]) / "log")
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
    
    def run_script(self, script_name, description):
        """运行脚本"""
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


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="Agent Memory 完整环境安装器",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python setup.py                    # 完整安装
  python setup.py --skip-postgres    # 跳过 PostgreSQL
  python setup.py --skip-python      # 跳过 Python 包
  python setup.py --verify-only      # 仅验证
        """
    )
    
    parser.add_argument("--skip-postgres", action="store_true", help="跳过 PostgreSQL 安装")
    parser.add_argument("--skip-pgvector", action="store_true", help="跳过 pgvector 安装")
    parser.add_argument("--skip-python", action="store_true", help="跳过 Python 环境")
    parser.add_argument("--skip-config", action="store_true", help="跳过配置文件")
    parser.add_argument("--skip-init", action="store_true", help="跳过数据库初始化")
    parser.add_argument("--verify-only", action="store_true", help="仅验证安装")
    parser.add_argument("--version", action="version", version=f"%(prog)s v{VERSION['installer']}")
    
    args = parser.parse_args()
    
    # 初始化日志
    logger = Logger()
    
    logger.banner("Agent Memory 完整环境安装器")
    logger.info(f"版本: v{VERSION['installer']}")
    logger.info(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("")
    
    # 仅验证模式
    if args.verify_only:
        logger.info("模式: 仅验证")
        installer = MainInstaller(logger)
        success = installer.verify_installation()
        sys.exit(0 if success else 1)
    
    # 创建主安装器
    installer = MainInstaller(logger)
    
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
        if not installer.run_script("install_postgres.py", "安装 PostgreSQL 18.1"):
            logger.error("PostgreSQL 安装失败")
            success = False
    
    # 2. pgvector
    if success and not args.skip_pgvector:
        if not installer.run_script("install_pgvector.py", "安装 pgvector 0.8.0"):
            logger.error("pgvector 安装失败")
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
        logger.banner("初始化数据库结构")
        sql_path = SQL_DIR / "init_database.sql"
        if sql_path.exists():
            if not installer.run_sql_file(sql_path):
                logger.error("数据库初始化失败")
                success = False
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
