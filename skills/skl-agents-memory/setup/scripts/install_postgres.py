#!/usr/bin/env python3
"""
PostgreSQL 18.1 自动安装脚本
CBS-Memory v3.0+ 标准环境
"""

import os
import sys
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

# 自动检测路径
SCRIPT_DIR = Path(__file__).parent
SETUP_DIR = SCRIPT_DIR.parent
PROJECT_ROOT = SETUP_DIR.parent.parent.parent  # setup/scripts/ -> setup/ -> skl-agents-memory/ -> skills/ -> wali-lns/

# 配置
CONFIG = {
    "postgresql_version": "18.1",
    "postgresql_url": "https://get.enterprisedb.com/postgresql/postgresql-18.1-1-windows-x64-binaries.zip",
    "install_dir": str(PROJECT_ROOT / "tools" / "postgresql"),
    "data_dir": str(PROJECT_ROOT / "tools" / "postgresql" / "data"),
    "port": 5432,
    "username": "postgres",
    "database": "agent_memory",
    "log_dir": str(SETUP_DIR / "logs")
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
        total, used, free = shutil.disk_usage("e:\\")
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
        self.logger.info("开始安装 PostgreSQL 18.1")
        self.logger.info("="*60)
        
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
        self.logger.success("PostgreSQL 18.1 安装完成!")
        self.logger.success(f"安装路径: {self.install_path}")
        self.logger.success(f"数据路径: {self.data_path}")
        self.logger.success(f"数据库: {self.config['database']}")
        self.logger.success(f"端口: {self.config['port']}")
        self.logger.success("="*60)
        
        return True

def main():
    """主函数"""
    logger = Logger(CONFIG["log_dir"])
    installer = PostgresInstaller(CONFIG, logger)
    
    success = installer.install()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
