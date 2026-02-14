#!/usr/bin/env python3
"""
PostgreSQL 自动安装脚本
LNS v3.0+ 标准环境
"""

import os
import sys
import argparse
import subprocess
import zipfile
import urllib.request
import shutil
import json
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

def get_system_install_dir():
    """获取系统推荐的安装目录 - 优先使用用户目录便携版，避免权限问题"""
    if sys.platform == "win32":
        # 优先使用用户目录（无需管理员权限）
        user_dir = Path.home() / "PostgreSQL"
        return user_dir
    else:
        return Path("/usr/local")

SYSTEM_DOWNLOAD_DIR = get_system_download_dir()
SYSTEM_INSTALL_DIR = get_system_install_dir()

def find_postgres_install_dir() -> Path:
    """查找 PostgreSQL 安装目录 - 优先使用用户目录便携版"""
    import subprocess
    
    print("\n正在搜索 PostgreSQL 安装...")
    
    # 优先检查用户目录便携版（推荐）
    print("  [1/3] 检查用户目录便携版 PostgreSQL...")
    portable_path = Path.home() / "PostgreSQL"
    if portable_path.exists():
        psql_exe = portable_path / "bin" / "psql.exe"
        if psql_exe.exists():
            print(f"  [找到] 便携版 PostgreSQL: {portable_path}")
            return portable_path
    
    print("  [2/3] 检查运行中的 PostgreSQL 进程...")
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
            pg_dir = Path(path).parent.parent
            print(f"  [找到] 运行中的 PostgreSQL: {pg_dir}")
            return pg_dir
    except Exception as e:
        print(f"  [跳过] 进程检查失败: {e}")
    
    # 兜底：返回用户目录便携版（默认安装位置）
    print(f"  [未找到] 将使用用户目录便携版")
    return portable_path

POSTGRES_INSTALL_DIR = find_postgres_install_dir()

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
            is_64bit = ctypes.windll.kernel32.IsWow64Process(ctypes.windll.kernel32.GetCurrentProcess())
            if is_64bit:
                return ('x64', 'Program Files')
        except Exception:
            pass
        return ('x86', 'Program Files (x86)')

def get_postgresql_url(version: str = "18.1-1") -> str:
    """获取 PostgreSQL 便携版下载链接 (仅 x64)
    
    Args:
        version: PostgreSQL 版本号 (默认 18.1-1)
    
    Returns:
        x64 便携版的下载 URL
    """
    return f"https://get.enterprisedb.com/postgresql/postgresql-{version}-windows-x64-binaries.zip"

SYSTEM_ARCH, SYSTEM_PROGRAM_FILES = get_system_arch()

CONFIG = {
    "postgresql_version": ">=18.0",
    "postgresql_url": get_postgresql_url(),
    "download_dir": str(SYSTEM_DOWNLOAD_DIR),
    "install_dir": str(POSTGRES_INSTALL_DIR),
    "data_dir": str(POSTGRES_INSTALL_DIR / "data"),
    "port": 5432,
    "username": "postgres",
    "database": "wali-agents-memory",
    "log_dir": str(POSTGRES_INSTALL_DIR / "logs"),
    "system_arch": SYSTEM_ARCH,
    "program_files": SYSTEM_PROGRAM_FILES
}

class Logger:
    """日志记录器"""
    def __init__(self, log_dir):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.log_file = self.log_dir / f"install_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        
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

class PostgresInstaller:
    """PostgreSQL 安装器"""
    
    def __init__(self, config, logger):
        self.config = config
        self.logger = logger
        self.install_path = Path(config["install_dir"])
        self.data_path = Path(config["data_dir"])
        self.temp_dir = Path(os.environ.get('TEMP', 'C:\\temp')) / "postgres_install"
        
    def check_existing_installation(self):
        """检查已安装的 PostgreSQL"""
        self.logger.info("检查已安装的 PostgreSQL...")
        
        install_path = Path(self.config["install_dir"])
        
        if not install_path.exists():
            self.logger.info("未找到已安装的 PostgreSQL，需要全新安装")
            return False
        
        psql_exe = install_path / "bin" / ("psql.exe" if sys.platform == "win32" else "psql")
        if not psql_exe.exists():
            self.logger.warning("PostgreSQL 目录存在但缺少 psql，可执行文件")
            return False
        
        try:
            result = subprocess.run(
                [str(psql_exe), "--version"],
                capture_output=True,
                text=True,
                timeout=10
            )
            version_output = result.stdout.strip()
            self.logger.info(f"已安装版本: {version_output}")
            
            if "18." in version_output:
                self.logger.success(f"✓ PostgreSQL 18.x 已安装: {version_output}")
                
                if self.check_database_connection():
                    self.logger.success("✓ 数据库连接正常")
                    return True
                else:
                    self.logger.warning("数据库连接失败，将重新初始化")
                    return False
            else:
                self.logger.warning(f"版本过低: 需要 PostgreSQL >= 18.0，当前 {version_output}")
                return False
                
        except Exception as e:
            self.logger.warning(f"检查已安装版本失败: {e}")
            return False
    
    def check_database_connection(self):
        """检查数据库连接"""
        self.logger.info("检查数据库连接...")
        
        install_path = Path(self.config["install_dir"])
        psql_exe = install_path / "bin" / ("psql.exe" if sys.platform == "win32" else "psql")
        
        if not psql_exe.exists():
            return False
        
        cmd = [
            str(psql_exe),
            "-U", self.config["username"],
            "-h", "localhost",
            "-p", str(self.config["port"]),
            "-d", "postgres",
            "-c", "SELECT 1;"
        ]
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0:
                self.logger.success("数据库连接成功")
                return True
            else:
                self.logger.warning(f"数据库连接失败: {result.stderr}")
                return False
        except Exception as e:
            self.logger.warning(f"连接检查异常: {e}")
            return False
    
    def check_system(self):
        """检查系统环境"""
        self.logger.info("检查系统环境...")
        
        # 检查架构
        import platform
        arch = platform.machine()
        if arch not in ['AMD64', 'x86_64']:
            self.logger.error(f"不支持的架构: {arch}，需要 x64")
            return False
        
        # 检查磁盘空间
        import shutil
        # 获取当前工作目录所在盘符
        cwd = os.getcwd()
        drive = os.path.splitdrive(cwd)[0] if os.name == 'nt' else cwd
        total, used, free = shutil.disk_usage(drive)
        free_gb = free // (2**30)
        if free_gb < 1:
            self.logger.error(f"磁盘空间不足: {free_gb}GB < 1GB")
            return False
        
        self.logger.info(f"系统架构: {arch}")
        self.logger.info(f"可用磁盘空间: {free_gb}GB")
        return True
    
    def download_postgresql(self):
        """下载 PostgreSQL"""
        self.logger.info(f"下载 PostgreSQL {self.config['postgresql_version']}...")
        
        zip_path = self.temp_dir / "postgresql.zip"
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        
        if zip_path.exists():
            self.logger.info("安装包已存在，跳过下载")
            return zip_path
        
        try:
            self.logger.info(f"从 {self.config['postgresql_url']} 下载...")
            urllib.request.urlretrieve(
                self.config['postgresql_url'],
                zip_path,
                reporthook=self._download_progress
            )
            self.logger.success(f"下载完成: {zip_path}")
            return zip_path
        except Exception as e:
            self.logger.error(f"下载失败: {e}")
            return None
    
    def _download_progress(self, block_num, block_size, total_size):
        """下载进度回调"""
        downloaded = block_num * block_size
        percent = min(100, int(downloaded * 100 / total_size))
        if block_num % 100 == 0:  # 每 100 个块更新一次
            print(f"\r下载进度: {percent}% ({downloaded // (1024*1024)}MB / {total_size // (1024*1024)}MB)", end='', flush=True)
    
    def extract_postgresql(self, zip_path):
        """解压 PostgreSQL"""
        self.logger.info("解压 PostgreSQL...")
        
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(self.temp_dir)
            
            # 查找解压后的目录
            extracted_dirs = [d for d in self.temp_dir.iterdir() if d.is_dir() and 'pgsql' in d.name]
            if not extracted_dirs:
                self.logger.error("解压后未找到 PostgreSQL 目录")
                return False
            
            source_dir = extracted_dirs[0]
            
            # 移动到新位置
            if self.install_path.exists():
                self.logger.warning(f"删除已存在的安装目录: {self.install_path}")
                shutil.rmtree(self.install_path)
            
            shutil.move(str(source_dir), str(self.install_path))
            self.logger.success(f"PostgreSQL 已安装到: {self.install_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"解压失败: {e}")
            return False
    
    def init_database(self):
        """初始化数据库集群"""
        self.logger.info("初始化数据库集群...")
        
        if self.data_path.exists():
            self.logger.warning(f"数据目录已存在: {self.data_path}")
            return True
        
        initdb_exe = self.install_path / "bin" / "initdb.exe"
        if not initdb_exe.exists():
            self.logger.error(f"未找到 initdb.exe: {initdb_exe}")
            return False
        
        cmd = [
            str(initdb_exe),
            "-D", str(self.data_path),
            "-U", self.config["username"],
            "--encoding=UTF8",
            "--locale=en_US.UTF-8",
            "--auth=trust"
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                self.logger.success("数据库集群初始化成功")
                return True
            else:
                self.logger.error(f"初始化失败: {result.stderr}")
                return False
        except Exception as e:
            self.logger.error(f"初始化异常: {e}")
            return False
    
    def configure_postgresql(self):
        """配置 PostgreSQL"""
        self.logger.info("配置 PostgreSQL...")
        
        postgresql_conf = self.data_path / "postgresql.conf"
        pg_hba_conf = self.data_path / "pg_hba.conf"
        
        try:
            # 修改 postgresql.conf
            config_lines = [
                "",
                "# CBS-Memory Configuration",
                f"port = {self.config['port']}",
                "listen_addresses = 'localhost'",
                "max_connections = 100",
                "shared_buffers = 128MB",
                "dynamic_shared_memory_type = windows",
                "log_destination = 'stderr'",
                "logging_collector = on",
                f"log_directory = '{(self.install_path / 'log').as_posix()}'",
                "log_filename = 'postgresql-%Y-%m-%d_%H%M%S.log'",
                "log_rotation_age = 1d",
                "log_rotation_size = 100MB",
                "client_min_messages = warning",
                "log_min_messages = warning",
                "log_line_prefix = '%t [%p]: [%l-1] user=%u,db=%d,app=%a,client=%h '",
                "log_timezone = 'Asia/Shanghai'",
                "datestyle = 'iso, mdy'",
                "timezone = 'Asia/Shanghai'",
                "lc_messages = 'en_US.UTF-8'",
                "lc_monetary = 'en_US.UTF-8'",
                "lc_numeric = 'en_US.UTF-8'",
                "lc_time = 'en_US.UTF-8'",
                "default_text_search_config = 'pg_catalog.english'"
            ]
            
            with open(postgresql_conf, 'a', encoding='utf-8') as f:
                f.write('\n'.join(config_lines))
            
            # 修改 pg_hba.conf
            hba_content = """
# CBS-Memory Authentication
# TYPE  DATABASE        USER            ADDRESS                 METHOD
local   all             all                                     trust
host    all             all             127.0.0.1/32            trust
host    all             all             ::1/128                 trust
"""
            with open(pg_hba_conf, 'w', encoding='utf-8') as f:
                f.write(hba_content)
            
            self.logger.success("配置完成")
            return True
            
        except Exception as e:
            self.logger.error(f"配置失败: {e}")
            return False
    
    def start_postgresql(self):
        """启动 PostgreSQL"""
        self.logger.info("启动 PostgreSQL 服务...")
        
        pg_ctl = self.install_path / "bin" / "pg_ctl.exe"
        
        # 确保日志目录存在
        log_dir = self.install_path / "log"
        log_dir.mkdir(parents=True, exist_ok=True)
        
        cmd = [
            str(pg_ctl),
            "start",
            "-D", str(self.data_path),
            "-l", str(log_dir / "startup.log"),
            "-w"
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                self.logger.success("PostgreSQL 启动成功")
                return True
            else:
                # 可能已经启动
                if "already running" in result.stderr:
                    self.logger.info("PostgreSQL 已在运行")
                    return True
                self.logger.error(f"启动失败: {result.stderr}")
                return False
        except Exception as e:
            self.logger.error(f"启动异常: {e}")
            return False
    
    def create_database(self):
        """创建数据库"""
        self.logger.info(f"创建数据库: {self.config['database']}...")
        
        createdb = self.install_path / "bin" / "createdb.exe"
        
        cmd = [
            str(createdb),
            "-U", self.config["username"],
            "-h", "localhost",
            "-p", str(self.config["port"]),
            self.config["database"]
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                self.logger.success(f"数据库 {self.config['database']} 创建成功")
                return True
            elif "already exists" in result.stderr:
                self.logger.info(f"数据库 {self.config['database']} 已存在")
                return True
            else:
                self.logger.error(f"创建数据库失败: {result.stderr}")
                return False
        except Exception as e:
            self.logger.error(f"创建数据库异常: {e}")
            return False
    
    def install(self):
        """执行完整安装流程"""
        self.logger.info("="*60)
        self.logger.info("开始安装 PostgreSQL >= 18.0")
        self.logger.info("="*60)
        
        if self.check_existing_installation():
            self.logger.success("检测到已安装的 PostgreSQL，跳过安装步骤")
            self.logger.success(f"安装路径: {self.config['install_dir']}")
            self.logger.success(f"数据路径: {self.config['data_dir']}")
            self.logger.success("="*60)
            return True
        
        steps = [
            ("系统检查", self.check_system),
            ("下载 PostgreSQL", self.download_postgresql),
            ("解压 PostgreSQL", lambda: self.extract_postgresql(self.temp_dir / "postgresql.zip")),
            ("初始化数据库", self.init_database),
            ("配置 PostgreSQL", self.configure_postgresql),
            ("启动服务", self.start_postgresql),
            ("创建数据库", self.create_database)
        ]
        
        for step_name, step_func in steps:
            self.logger.info(f"\n>>> 步骤: {step_name}")
            result = step_func()
            if not result:
                self.logger.error(f"步骤 '{step_name}' 失败，安装中止")
                return False
        
        self.logger.success("\n" + "="*60)
        self.logger.success("PostgreSQL >= 18.0 安装完成!")
        self.logger.success(f"安装路径: {self.install_path}")
        self.logger.success(f"数据路径: {self.data_path}")
        self.logger.success(f"数据库: {self.config['database']}")
        self.logger.success(f"端口: {self.config['port']}")
        self.logger.success("="*60)
        
        return True

def prompt_install_directory():
    """交互式询问用户安装目录"""
    print("\n" + "=" * 60)
    print("PostgreSQL 安装目录配置")
    print("=" * 60)
    
    default_dir = POSTGRES_INSTALL_DIR
    install_dir = default_dir
    print(f"\n建议安装目录: {default_dir}")
    print(f"\n选项:")
    print("  1. 使用建议目录")
    print("  2. 输入自定义目录")
    print("  3. 退出")
    print("\n安装目录: {install_dir}", flush=True)
    
    choice = input("\n请选择 [1-3]: ").strip()
    
    if choice == "1":
        return str(default_dir)
    elif choice == "2":
        custom_dir = input("\n请输入自定义安装目录路径: ").strip()
        if custom_dir:
            return str(Path(custom_dir).expanduser().resolve())
        else:
            print("未输入有效路径，使用建议目录")
            return str(default_dir)
    elif choice == "3":
        print("退出安装")
        sys.exit(0)
    else:
        print("无效选择，使用建议目录")
        return str(default_dir)


def check_existing_installation(install_dir: str):
    """检查指定目录的 PostgreSQL"""
    install_path = Path(install_dir)
    
    if not install_path.exists():
        return None
    
    psql_exe = install_path / "bin" / ("psql.exe" if sys.platform == "win32" else "psql")
    if not psql_exe.exists():
        return None
    
    try:
        result = subprocess.run(
            [str(psql_exe), "--version"],
            capture_output=True,
            text=True,
            timeout=10
        )
        version_output = result.stdout.strip()
        
        if "18." in version_output:
            return version_output
        return None
    except:
        return None


def verify_existing_postgres(install_dir: str) -> bool:
    """验证现有 PostgreSQL 是否符合标准"""
    print("\n正在验证现有 PostgreSQL...")
    
    install_path = Path(install_dir)
    psql_exe = install_path / "bin" / ("psql.exe" if sys.platform == "win32" else "psql")
    
    if not psql_exe.exists():
        print("  [失败] psql 可执行文件不存在")
        return False
    
    try:
        result = subprocess.run(
            [str(psql_exe), "--version"],
            capture_output=True,
            text=True,
            timeout=10
        )
        version = result.stdout.strip()
        print(f"  版本: {version}")
        
        if "18." not in version:
            print("  [失败] PostgreSQL 版本需要 >= 18.0")
            return False
    except Exception as e:
        print(f"  [失败] 无法获取版本: {e}")
        return False
    
    try:
        result = subprocess.run(
            [str(psql_exe), "-h", "localhost", "-p", "5432", "-U", "postgres", "-c", "SELECT 1"],
            capture_output=True,
            text=True,
            timeout=10,
            env={**os.environ, "PGPASSWORD": "postgres"}
        )
        if result.returncode == 0:
            print("  [通过] 数据库连接正常")
        else:
            print(f"  [警告] 数据库连接测试: {result.stderr}")
    except Exception as e:
        print(f"  [警告] 无法测试数据库连接: {e}")
    
    print("  [通过] PostgreSQL 验证通过")
    return True


def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("PostgreSQL 安装向导")
    print("CBS-Memory v3.0+ 标准环境")
    print("=" * 60)
    
    parser = argparse.ArgumentParser(description="PostgreSQL 18.x 安装脚本")
    parser.add_argument("--pgroot", help="PostgreSQL 安装目录")
    parser.add_argument("--non-interactive", action="store_true", help="非交互模式")
    args = parser.parse_args()
    
    if args.pgroot:
        install_dir = args.pgroot
    elif args.non_interactive:
        install_dir = str(POSTGRES_INSTALL_DIR)
    else:
        install_dir = prompt_install_directory()
    
    if args.non_interactive and args.pgroot:
        test_dir = Path(args.pgroot)
        try:
            test_file = test_dir / ".write_test"
            test_file.touch()
            test_file.unlink()
        except Exception:
            print(f"\n[警告] 无写入权限到 {args.pgroot}")
            print("将使用用户目录进行安装...")
            install_dir = str(Path.home() / "PostgreSQL")
            print(f"新安装目录: {install_dir}")
    
    CONFIG["install_dir"] = install_dir
    CONFIG["data_dir"] = str(Path(install_dir) / "data")
    CONFIG["log_dir"] = str(Path(install_dir) / "logs")
    
    print(f"\n安装目录: {install_dir}")
    print(f"数据目录: {CONFIG['data_dir']}")
    
    existing_version = check_existing_installation(install_dir)
    
    if existing_version:
        print(f"\n检测到已安装的 PostgreSQL: {existing_version}")
        print("\n请选择安装方式:")
        print("  1. 使用现有 PostgreSQL")
        print("  2. 全新安装 PostgreSQL")
        print("  3. 退出")
        
        if args.non_interactive:
            choice = "1"
            print(f"\n[非交互模式] 默认选择: 使用现有 PostgreSQL")
        else:
            choice = input("\n请选择 [1-3]: ").strip()
        
        if choice == "1":
            if not args.non_interactive:
                if not verify_existing_postgres(install_dir):
                    print("\n[错误] 现有 PostgreSQL 不符合标准要求")
                    print("请重新选择...")
                    sys.exit(1)
            print("使用现有安装，跳过下载安装步骤")
            CONFIG["download_dir"] = str(Path(install_dir).parent)
            Path(CONFIG["log_dir"]).mkdir(parents=True, exist_ok=True)
            logger = Logger(CONFIG["log_dir"])
            logger.success(f"PostgreSQL 已配置完成")
            logger.success(f"安装路径: {install_dir}")
            
            # 自动创建数据库
            import psycopg2
            try:
                conn = psycopg2.connect(host='localhost', database='postgres', user='postgres')
                conn.autocommit = True
                cur = conn.cursor()
                cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (CONFIG["database"],))
                if not cur.fetchone():
                    cur.execute(f'CREATE DATABASE "{CONFIG["database"]}"')
                    logger.success(f"数据库 {CONFIG['database']} 创建成功")
                else:
                    logger.info(f"数据库 {CONFIG['database']} 已存在")
                conn.close()
            except Exception as e:
                logger.warning(f"数据库创建跳过: {e}")
            
            logger.success("PostgreSQL 环境配置完成!")
            sys.exit(0)
        elif choice == "2":
            print("将进行全新安装...")
        elif choice == "3":
            print("退出安装")
            sys.exit(0)
        else:
            print("无效选择，退出安装")
            sys.exit(1)
    else:
        print(f"\n未检测到现有 PostgreSQL，将开始全新安装...")
    
    logger = Logger(CONFIG["log_dir"])
    installer = PostgresInstaller(CONFIG, logger)
    
    success = installer.install()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
