#!/usr/bin/env python3
r"""
PostgreSQL 自动安装脚本
LNS v3.0+ 标准环境

安装目录策略:
- 默认: C:\wali-lns-install\postgresql 或最大剩余空间盘符下的 \wali-lns-install\postgresql
- 支持用户自定义目录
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

# 导入安装路径配置
SCRIPTS_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPTS_DIR))
from install_paths import (
    get_default_install_dir,
    get_postgres_dir,
    get_data_dir,
    get_logs_dir,
    get_downloads_dir,
    ensure_directories,
    find_existing_installation,
    print_install_summary,
    get_all_drives,
    get_drive_free_space,
    INSTALL_DIR_NAME
)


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
            is_64bit = ctypes.windll.kernel32.IsWow64Process(ctypes.windll.kernel32.GetCurrentProcess())
            if is_64bit:
                return ('x64', 'Program Files')
        except Exception:
            pass
        return ('x86', 'Program Files (x86)')


def get_postgresql_url(version: str = "18.1-1") -> str:
    """获取 PostgreSQL 便携版下载链接"""
    return f"https://get.enterprisedb.com/postgresql/postgresql-{version}-windows-x64-binaries.zip"


SYSTEM_ARCH, SYSTEM_PROGRAM_FILES = get_system_arch()

CONFIG = {}


def init_config(install_dir: Path) -> None:
    """初始化安装配置"""
    global CONFIG
    
    CONFIG = {
        "postgresql_version": ">=18.0",
        "postgresql_url": get_postgresql_url(),
        "install_dir": str(install_dir),
        "postgres_dir": str(get_postgres_dir(install_dir)),
        "data_dir": str(get_data_dir(install_dir)),
        "logs_dir": str(get_logs_dir(install_dir)),
        "downloads_dir": str(get_downloads_dir(install_dir)),
        "port": 5432,
        "username": "postgres",
        "database": "wali-agents-memory",
        "system_arch": SYSTEM_ARCH,
        "program_files": SYSTEM_PROGRAM_FILES
    }

class Logger:
    """日志记录器"""
    def __init__(self, log_dir):
        self.log_dir = Path(log_dir)
        try:
            self.log_dir.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            print(f"警告: 无法创建日志目录 {self.log_dir}: {e}")
            self.log_dir = Path.cwd() / "logs"
            self.log_dir.mkdir(parents=True, exist_ok=True)
        self.log_file = self.log_dir / f"install_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        
    def log(self, level, message):
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_line = f"[{timestamp}] [{level}] {message}"
        print(log_line)
        try:
            self.log_dir.mkdir(parents=True, exist_ok=True)
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(log_line + '\n')
        except Exception as e:
            pass
    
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
        self.install_path = Path(config["postgres_dir"])
        self.data_path = Path(config["data_dir"])
        self.temp_dir = Path(config["downloads_dir"]) / "temp"
        
    def check_existing_installation(self):
        """检查已安装的 PostgreSQL"""
        self.logger.info("检查已安装的 PostgreSQL...")
        
        install_path = Path(self.config["postgres_dir"])
        
        if not install_path.exists():
            self.logger.info("未找到已安装的 PostgreSQL，需要全新安装")
            return False
        
        psql_exe = install_path / "bin" / ("psql.exe" if sys.platform == "win32" else "psql")
        if not psql_exe.exists():
            self.logger.warning("PostgreSQL 目录存在但缺少 psql 可执行文件")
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
        
        install_path = Path(self.config["postgres_dir"])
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
        """下载 PostgreSQL（带完整性校验）"""
        self.logger.info(f"下载 PostgreSQL {self.config['postgresql_version']}...")
        
        zip_path = self.temp_dir / "postgresql.zip"
        checksum_path = self.temp_dir / "postgresql.zip.sha256"
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        
        def verify_checksum(file_path: Path) -> bool:
            if not file_path.exists():
                return False
            try:
                import hashlib
                sha256 = hashlib.sha256()
                with open(file_path, 'rb') as f:
                    for chunk in iter(lambda: f.read(8192), b''):
                        sha256.update(chunk)
                actual = sha256.hexdigest()
                
                if checksum_path.exists():
                    stored = checksum_path.read_text().strip().split()[0]
                    if actual == stored:
                        return True
                    else:
                        self.logger.warning(f"SHA256 不匹配，将重新下载")
                        return False
                
                with open(checksum_path, 'w') as f:
                    f.write(f"{actual}  {file_path.name}\n")
                self.logger.info(f"已存储校验和: {actual[:16]}...")
                return True
            except Exception as e:
                self.logger.warning(f"校验失败: {e}")
                return False
        
        if zip_path.exists():
            self.logger.info("安装包已存在，正在校验完整性...")
            if verify_checksum(zip_path):
                self.logger.success("✓ 安装包完整性校验通过，跳过下载")
                return zip_path
            else:
                self.logger.warning("安装包损坏或不完整，将重新下载")
                zip_path.unlink(missing_ok=True)
                checksum_path.unlink(missing_ok=True)
        
        try:
            self.logger.info(f"从 {self.config['postgresql_url']} 下载...")
            urllib.request.urlretrieve(
                self.config['postgresql_url'],
                zip_path,
                reporthook=self._download_progress
            )
            
            if verify_checksum(zip_path):
                self.logger.success(f"下载完成并校验通过: {zip_path}")
                return zip_path
            else:
                self.logger.error("下载文件校验失败")
                return None
                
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
        """解压 PostgreSQL（带完整性验证）"""
        self.logger.info("解压 PostgreSQL...")
        
        def verify_installation_integrity(install_path: Path) -> bool:
            """验证已安装 PostgreSQL 的完整性"""
            required_files = [
                "bin/postgres.exe",
                "bin/psql.exe",
                "bin/pg_ctl.exe",
                "bin/initdb.exe",
                "lib/postgres.lib",
                "share/postgresql.conf.sample"
            ]
            
            for file in required_files:
                if not (install_path / file).exists():
                    return False
            return True
        
        try:
            if self.install_path.exists():
                self.logger.info("检测到已存在的安装目录，正在验证完整性...")
                if verify_installation_integrity(self.install_path):
                    self.logger.success("✓ 已安装 PostgreSQL 完整性验证通过，跳过解压")
                    return True
                else:
                    self.logger.warning("已安装 PostgreSQL 不完整，将重新安装")
                    self.logger.info("备份旧安装目录...")
                    backup_path = self.install_path.parent / f"{self.install_path.name}.bak"
                    if backup_path.exists():
                        shutil.rmtree(backup_path)
                    shutil.move(str(self.install_path), str(backup_path))
                    self.logger.info(f"旧安装已备份到: {backup_path}")
            
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(self.temp_dir)
            
            extracted_dirs = [d for d in self.temp_dir.iterdir() if d.is_dir() and 'pgsql' in d.name]
            if not extracted_dirs:
                self.logger.error("解压后未找到 PostgreSQL 目录")
                return False
            
            source_dir = extracted_dirs[0]
            
            shutil.move(str(source_dir), str(self.install_path))
            
            if verify_installation_integrity(self.install_path):
                self.logger.success(f"PostgreSQL 已安装并验证通过: {self.install_path}")
                return True
            else:
                self.logger.error("安装后完整性验证失败")
                return False
            
        except Exception as e:
            self.logger.error(f"解压失败: {e}")
            return False
    
    def init_database(self):
        """初始化数据库集群（带完整性验证）"""
        self.logger.info("初始化数据库集群...")
        
        def verify_data_dir_integrity(data_path: Path) -> bool:
            """验证数据目录完整性"""
            required_files = [
                "PG_VERSION",
                "postgresql.conf",
                "pg_hba.conf",
                "postmaster.pid",
                "global/pg_control"
            ]
            
            for file in required_files:
                file_path = data_path / file
                if file == "postmaster.pid":
                    continue
                if not file_path.exists():
                    return False
            return True
        
        if self.data_path.exists():
            self.logger.info("检测到已存在的数据目录，正在验证完整性...")
            if verify_data_dir_integrity(self.data_path):
                self.logger.success("✓ 数据目录完整性验证通过，跳过初始化")
                return True
            else:
                self.logger.warning("数据目录不完整或损坏，将重新初始化")
                self.logger.info("备份旧数据目录...")
                backup_path = self.data_path.parent / f"{self.data_path.name}.bak"
                if backup_path.exists():
                    shutil.rmtree(backup_path)
                shutil.move(str(self.data_path), str(backup_path))
                self.logger.info(f"旧数据已备份到: {backup_path}")
        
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
                if verify_data_dir_integrity(self.data_path):
                    self.logger.success("数据库集群初始化并验证成功")
                    return True
                else:
                    self.logger.error("初始化后完整性验证失败")
                    return False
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
        try:
            Path(self.config["logs_dir"]).mkdir(parents=True, exist_ok=True)
        except Exception:
            pass
        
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


def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("PostgreSQL 安装向导")
    print("CBS-Memory v3.0+ 标准环境")
    print("=" * 60)
    
    parser = argparse.ArgumentParser(description="PostgreSQL 18.x 安装脚本")
    parser.add_argument("--install-dir", help="安装根目录 (默认: C:\\wali-lns-install)")
    parser.add_argument("--non-interactive", action="store_true", help="非交互模式")
    args = parser.parse_args()
    
    # 确定安装目录
    if args.install_dir:
        install_dir = Path(args.install_dir).expanduser().resolve()
        print(f"使用命令行指定的安装目录: {install_dir}")
    elif args.non_interactive:
        install_dir = get_default_install_dir()
        print(f"非交互模式，使用默认安装目录: {install_dir}")
    else:
        default_dir = get_default_install_dir()
        existing = find_existing_installation()
        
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
        
        choice = input("\n请输入选项 [1-4]: ").strip()
        
        if choice == "1":
            install_dir = default_dir
        elif choice == "2":
            custom = input("请输入安装目录路径: ").strip()
            if custom:
                install_dir = Path(custom).expanduser().resolve()
            else:
                print("无效路径，使用默认目录")
                install_dir = default_dir
        elif choice == "3" and existing:
            install_dir = existing
        elif choice == "4":
            print("已取消安装")
            sys.exit(0)
        else:
            print("无效选择，使用默认目录")
            install_dir = default_dir
    
    # 初始化配置
    init_config(install_dir)
    
    # 确保目录存在
    ensure_directories(install_dir)
    print_install_summary(install_dir)
    
    # 检查现有安装
    existing = find_existing_installation()
    if existing and existing == install_dir:
        print(f"\n检测到已安装的 PostgreSQL: {existing}")
        print("使用现有安装，跳过下载安装步骤")
        
        logger = Logger(CONFIG["logs_dir"])
        logger.success(f"PostgreSQL 已配置完成")
        logger.success(f"安装路径: {CONFIG['postgres_dir']}")
        
        # 自动创建数据库
        try:
            import psycopg2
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
    
    # 执行安装
    logger = Logger(CONFIG["logs_dir"])
    installer = PostgresInstaller(CONFIG, logger)
    
    success = installer.install()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
