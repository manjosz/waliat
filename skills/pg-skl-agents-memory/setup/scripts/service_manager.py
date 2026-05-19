#!/usr/bin/env python3
r"""
PostgreSQL 服务管理器
支持 Windows/Linux/macOS 跨平台服务管理

CBS-Memory v3.0+ 标准环境

安装目录策略:
- 默认: C:\wali-lns-install\postgresql 或最大剩余空间盘符下的 \wali-lns-install\postgresql
- 支持用户自定义目录

Python 版本要求: >= 3.12.0
"""

import os
import sys
import subprocess
import platform
from pathlib import Path
from typing import Optional, Tuple


def check_python_version() -> None:
    """检查 Python 版本是否 >= 3.14.0"""
    if sys.version_info < (3, 14):
        print(f"错误: 需要 Python >= 3.14.0, 当前版本: {sys.version}")
        sys.exit(1)


check_python_version()

# 导入安装路径配置
SCRIPTS_DIR = Path(__file__).parent
sys.path.insert(0, str(SCRIPTS_DIR))
from install_paths import (
    get_default_install_dir,
    get_postgres_dir,
    get_data_dir,
    get_logs_dir,
    find_existing_installation,
    INSTALL_DIR_NAME
)


class ServiceManager:
    """
    跨平台 PostgreSQL 服务管理器
    
    功能:
    - 注册/卸载系统服务
    - 启动/停止/重启服务
    - 配置开机自启动
    - 检查服务状态
    - 自动检测已运行的 PostgreSQL
    """
    
    @staticmethod
    def find_running_postgres() -> Optional[Path]:
        """
        查找正在运行的 PostgreSQL 安装目录（快速检测）
        
        Returns:
            PostgreSQL 安装目录路径，如果未找到返回 None
        """
        import socket
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(0.5)
            result = sock.connect_ex(('localhost', 5432))
            sock.close()
            if result != 0:
                return None
        except Exception:
            return None
        
        try:
            result = subprocess.run(
                ["powershell.exe", "-NoProfile", "-Command", 
                 "Get-Process postgres* | Select-Object -First 1 -ExpandProperty Path"],
                capture_output=True,
                text=True,
                timeout=3
            )
            
            path = result.stdout.strip()
            if path and path.endswith("postgres.exe"):
                return Path(path).parent.parent
        except Exception:
            pass
        
        return None
    
    def __init__(self, install_dir: Optional[Path] = None):
        """
        初始化服务管理器
        
        Args:
            install_dir: 安装根目录，默认自动检测
        """
        self.platform = platform.system().lower()
        
        self._config = self._load_config()
        
        self.service_name = self._config.get("service_name", "postgresql-agentmemory")
        
        if install_dir is None:
            install_dir = self._config.get("install_dir")
            if install_dir:
                install_dir = Path(install_dir)
            else:
                existing = find_existing_installation()
                if existing:
                    install_dir = existing
                else:
                    install_dir = get_default_install_dir()
        
        self.install_dir = Path(install_dir)
        self.pg_root = get_postgres_dir(self.install_dir)
        self.data_dir = get_data_dir(self.install_dir)
        
        data_dir_config = self._config.get("data_dir")
        if data_dir_config:
            self.data_dir = Path(data_dir_config)
        
        self.logs_dir = get_logs_dir(self.install_dir)
        
        self.pg_ctl = self.pg_root / "bin" / "pg_ctl"
        
        if self.platform == 'windows':
            self.pg_ctl = self.pg_ctl.with_suffix('.exe')
        
        port_config = self._config.get("port")
        if port_config:
            self._port = int(port_config)
        else:
            self._port = self._read_pg_port()
    
    def _load_config(self) -> dict:
        """加载 service_config.json 配置文件"""
        config_path = Path(__file__).parent / "service_config.json"
        if config_path.exists():
            try:
                import json
                full_config = json.loads(config_path.read_text(encoding='utf-8'))
                return full_config.get("postgresql", {})
            except Exception:
                pass
        return {}
    
    def _read_pg_port(self) -> int:
        """从 postgresql.conf 读取实际端口"""
        conf_path = self.data_dir / "postgresql.conf"
        if conf_path.exists():
            try:
                content = conf_path.read_text(encoding='utf-8', errors='ignore')
                for line in content.splitlines():
                    line = line.strip()
                    if line.startswith('#'):
                        continue
                    if '=' in line and 'port' in line.lower():
                        parts = line.split('=', 1)
                        if len(parts) == 2:
                            port_str = parts[1].strip()
                            return int(port_str)
            except Exception:
                pass
        return 5432
    
    @property
    def port(self) -> int:
        """获取 PostgreSQL 端口"""
        return self._port
    
    def is_admin(self) -> bool:
        """检查是否以管理员权限运行"""
        try:
            if self.platform == 'windows':
                import ctypes
                return ctypes.windll.shell32.IsUserAnAdmin()
            else:
                return os.getuid() == 0
        except:
            return False
    
    def install(self) -> Tuple[bool, str]:
        """
        安装并注册为系统服务
        
        Returns:
            (成功标志, 消息)
        """
        if not self.is_admin():
            return False, "需要管理员权限来注册系统服务"
        
        if self.platform == 'windows':
            return self._install_windows()
        elif self.platform == 'linux':
            return self._install_linux()
        elif self.platform == 'darwin':
            return self._install_macos()
        else:
            return False, f"不支持的平台: {self.platform}"
    
    def uninstall(self) -> Tuple[bool, str]:
        """卸载系统服务"""
        if not self.is_admin():
            return False, "需要管理员权限来卸载系统服务"
        
        # 先停止服务
        self.stop()
        
        if self.platform == 'windows':
            return self._uninstall_windows()
        elif self.platform == 'linux':
            return self._uninstall_linux()
        elif self.platform == 'darwin':
            return self._uninstall_macos()
        else:
            return False, f"不支持的平台: {self.platform}"
    
    def start(self) -> Tuple[bool, str]:
        """启动服务 - 优先使用 pg_ctl 直接启动（便携模式）"""
        try:
            if self.pg_ctl.exists() and self.data_dir.exists():
                self.logs_dir.mkdir(parents=True, exist_ok=True)
                log_file = self.logs_dir / "startup.log"
                
                status_result = subprocess.run(
                    [str(self.pg_ctl), 'status', '-D', str(self.data_dir)],
                    capture_output=True,
                    encoding='utf-8',
                    errors='ignore',
                    timeout=5
                )
                if status_result.returncode == 0:
                    return True, "PostgreSQL 已在运行"
                
                result = subprocess.run(
                    [str(self.pg_ctl), 'start', '-D', str(self.data_dir), 
                     '-l', str(log_file), '-w', '-t', '30'],
                    capture_output=True,
                    encoding='utf-8',
                    errors='ignore',
                    timeout=60
                )
                if result.returncode == 0:
                    return True, "PostgreSQL 启动成功（便携模式）"
                elif result.returncode == 1:
                    import socket
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(0.2)
                    r = sock.connect_ex(('127.0.0.1', self.port))
                    sock.close()
                    if r == 0:
                        return True, "PostgreSQL 已在运行"
            
            if self.platform == 'windows':
                result = subprocess.run(
                    ['sc', 'start', self.service_name],
                    capture_output=True,
                    encoding='utf-8',
                    errors='ignore',
                    timeout=10
                )
                if result.returncode == 0:
                    import socket
                    for _ in range(15):
                        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                        sock.settimeout(0.2)
                        r = sock.connect_ex(('127.0.0.1', self.port))
                        sock.close()
                        if r == 0:
                            return True, "服务启动成功（系统服务，端口确认）"
                        import time
                        time.sleep(0.2)
                    return False, "服务启动命令成功，但端口未就绪"
            
            if self.platform == 'linux':
                result = subprocess.run(
                    ['sudo', 'systemctl', 'start', self.service_name],
                    capture_output=True,
                    encoding='utf-8',
                    errors='ignore',
                    timeout=10
                )
                if result.returncode == 0:
                    import socket
                    for _ in range(15):
                        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                        sock.settimeout(0.2)
                        r = sock.connect_ex(('127.0.0.1', self.port))
                        sock.close()
                        if r == 0:
                            return True, "服务启动成功（系统服务，端口确认）"
                        import time
                        time.sleep(0.2)
                    return False, "服务启动命令成功，但端口未就绪"
            
            return False, f"启动失败: pg_ctl 或服务均不可用"
        except subprocess.TimeoutExpired:
            return False, "启动超时"
        except Exception as e:
            return False, f"启动异常: {e}"
    
    def stop(self) -> Tuple[bool, str]:
        """停止服务 - 优先使用 pg_ctl 直接停止（便携模式）"""
        try:
            if self.pg_ctl.exists() and self.data_dir.exists():
                status_result = subprocess.run(
                    [str(self.pg_ctl), 'status', '-D', str(self.data_dir)],
                    capture_output=True,
                    encoding='utf-8',
                    errors='ignore',
                    timeout=5
                )
                if status_result.returncode != 0:
                    return True, "PostgreSQL 未运行"
                
                result = subprocess.run(
                    [str(self.pg_ctl), 'stop', '-D', str(self.data_dir), '-m', 'fast'],
                    capture_output=True,
                    encoding='utf-8',
                    errors='ignore',
                    timeout=10
                )
                if result.returncode == 0:
                    import socket
                    import time
                    for _ in range(10):
                        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                        sock.settimeout(0.2)
                        r = sock.connect_ex(('127.0.0.1', self.port))
                        sock.close()
                        if r != 0:
                            return True, "PostgreSQL 停止成功（便携模式）"
                        time.sleep(0.1)
                    return False, "PostgreSQL 停止命令成功，但端口仍被占用"
            
            if self.platform == 'windows':
                result = subprocess.run(
                    ['sc', 'stop', self.service_name],
                    capture_output=True,
                    encoding='utf-8',
                    errors='ignore',
                    timeout=10
                )
                if result.returncode == 0:
                    return True, "服务停止成功"
            
            if self.platform == 'linux':
                result = subprocess.run(
                    ['sudo', 'systemctl', 'stop', self.service_name],
                    capture_output=True,
                    encoding='utf-8',
                    errors='ignore',
                    timeout=10
                )
                if result.returncode == 0:
                    return True, "服务停止成功"
            
            return False, f"停止失败: pg_ctl 或服务均不可用"
        except Exception as e:
            return False, f"停止异常: {e}"
    
    def restart(self) -> Tuple[bool, str]:
        """重启服务"""
        success, msg = self.stop()
        if not success:
            return False, f"停止失败: {msg}"
        
        import time
        time.sleep(0.5)
        
        return self.start()
    
    def status(self) -> Tuple[bool, str]:
        """
        检查服务状态
        
        检测策略（按准确性优先）：
        1. pg_ctl status（最准确，明确知道是哪个数据目录的实例）
        2. 端口检测（快速，但不特异）
        3. 进程检测（作为兜底）
        
        Returns:
            (是否运行, 状态信息)
        """
        try:
            if self.pg_ctl.exists() and self.data_dir.exists():
                result = subprocess.run(
                    [str(self.pg_ctl), 'status', '-D', str(self.data_dir)],
                    capture_output=True,
                    encoding='utf-8',
                    errors='ignore',
                    timeout=5
                )
                
                if result.returncode == 0:
                    return True, "PostgreSQL 正在运行（pg_ctl 确认）"
                if result.returncode == 3:
                    return False, "PostgreSQL 未运行（pg_ctl 确认）"
        except Exception:
            pass
        
        import socket
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(0.2)
            result = sock.connect_ex(('127.0.0.1', self.port))
            sock.close()
            if result == 0:
                return True, "PostgreSQL 端口可连接（可能正在运行）"
        except Exception:
            pass
        
        try:
            if self.platform == 'windows':
                result = subprocess.run(
                    ['powershell.exe', '-NoProfile', '-Command', 
                     'Get-Process postgres* -ErrorAction SilentlyContinue | Select-Object -First 1'],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                if result.stdout.strip():
                    return True, "PostgreSQL 进程存在（进程检测）"
            elif self.platform == 'darwin':
                for proc_name in ['postgres', 'postgresql']:
                    result = subprocess.run(
                        ['pgrep', '-x', proc_name],
                        capture_output=True,
                        text=True,
                        timeout=5
                    )
                    if result.stdout.strip():
                        return True, f"PostgreSQL 进程存在（进程检测: {proc_name}）"
            else:
                result = subprocess.run(
                    ['pgrep', '-x', 'postgres'],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                if result.stdout.strip():
                    return True, "PostgreSQL 进程存在（进程检测）"
        except Exception:
            pass
        
        return False, "PostgreSQL 未运行"
    
    def create_startup_script(self) -> Tuple[bool, str]:
        """创建启动脚本到用户启动目录（便携模式开机自启）"""
        try:
            if self.platform == 'windows':
                startup_dir = Path.home() / "AppData" / "Roaming" / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup"
                startup_dir.mkdir(parents=True, exist_ok=True)
                
                script_path = startup_dir / "start_postgresql.bat"
                log_path = self.pg_root / "logs"
                log_path.mkdir(parents=True, exist_ok=True)
                
                script_content = f'''@echo off
REM PostgreSQL Auto-Start Script for Agent Memory
REM Generated by pg-skl-agents-memory setup

cd /d "{self.pg_root}"
"{self.pg_ctl}" start -D "{self.data_dir}" -l "{log_path / 'startup.log'}" -w
'''
                script_path.write_text(script_content, encoding='utf-8')
                return True, f"启动脚本已创建: {script_path}"
            
            elif self.platform == 'linux':
                # 创建 systemd 用户服务
                service_content = f"""[Unit]
Description=PostgreSQL for Agent Memory (Portable)
After=network.target

[Service]
Type=forking
ExecStart={self.pg_ctl} start -D {self.data_dir} -l {self.pg_root}/logs/startup.log -w
ExecStop={self.pg_ctl} stop -D {self.data_dir} -m fast
Restart=on-failure

[Install]
WantedBy=default.target
"""
                service_path = Path.home() / ".config" / "systemd" / "user" / "postgresql-agentmemory.service"
                service_path.parent.mkdir(parents=True, exist_ok=True)
                service_path.write_text(service_content)
                
                subprocess.run(['systemctl', '--user', 'daemon-reload'], capture_output=True)
                subprocess.run(['systemctl', '--user', 'enable', 'postgresql-agentmemory'], capture_output=True)
                
                return True, f"用户服务已创建: {service_path}"
            
            elif self.platform == 'darwin':
                return self._install_macos()
            
            return False, f"不支持的平台: {self.platform}"
        except Exception as e:
            return False, f"创建启动脚本失败: {e}"
    
    def remove_startup_script(self) -> Tuple[bool, str]:
        """移除启动脚本"""
        try:
            if self.platform == 'windows':
                startup_dir = Path.home() / "AppData" / "Roaming" / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup"
                script_path = startup_dir / "start_postgresql.bat"
                if script_path.exists():
                    script_path.unlink()
                return True, "启动脚本已移除"
            
            elif self.platform == 'linux':
                service_path = Path.home() / ".config" / "systemd" / "user" / "postgresql-agentmemory.service"
                if service_path.exists():
                    subprocess.run(['systemctl', '--user', 'disable', 'postgresql-agentmemory'], capture_output=True)
                    service_path.unlink()
                    subprocess.run(['systemctl', '--user', 'daemon-reload'], capture_output=True)
                return True, "用户服务已移除"
            
            elif self.platform == 'darwin':
                return self._uninstall_macos()
            
            return False, f"不支持的平台: {self.platform}"
        except Exception as e:
            return False, f"移除启动脚本失败: {e}"
    
    def enable_auto_start(self) -> Tuple[bool, str]:
        """配置开机自启动 - 优先使用便携模式（无需管理员权限）"""
        # 优先尝试便携模式（无需管理员权限）
        success, msg = self.create_startup_script()
        if success:
            return True, f"已配置开机自启动（便携模式）: {msg}"
        
        # 回退：尝试系统服务方式（需要管理员权限）
        if not self.is_admin():
            return False, "需要管理员权限来配置系统服务自启动"
        
        try:
            if self.platform == 'windows':
                result = subprocess.run(
                    ['sc', 'config', self.service_name, 'start=', 'auto'],
                    capture_output=True,
                    text=True
                )
            elif self.platform == 'linux':
                result = subprocess.run(
                    ['sudo', 'systemctl', 'enable', self.service_name],
                    capture_output=True,
                    text=True
                )
            elif self.platform == 'darwin':
                return True, "macOS 服务已在 plist 中配置为自动启动"
            else:
                return False, f"不支持的平台: {self.platform}"
            
            if result.returncode == 0:
                return True, "已配置为开机自启动"
            else:
                return False, f"配置失败: {result.stderr}"
        except Exception as e:
            return False, f"配置异常: {e}"
    
    def disable_auto_start(self) -> Tuple[bool, str]:
        """禁用开机自启动 - 优先移除便携模式启动脚本"""
        # 优先移除便携模式启动脚本（无需管理员权限）
        success, msg = self.remove_startup_script()
        if success:
            return True, f"已禁用开机自启动（便携模式）: {msg}"
        
        # 回退：尝试系统服务方式（需要管理员权限）
        if not self.is_admin():
            return False, "需要管理员权限来禁用系统服务自启动"
        
        try:
            if self.platform == 'windows':
                result = subprocess.run(
                    ['sc', 'config', self.service_name, 'start=', 'demand'],
                    capture_output=True,
                    text=True
                )
            elif self.platform == 'linux':
                result = subprocess.run(
                    ['sudo', 'systemctl', 'disable', self.service_name],
                    capture_output=True,
                    text=True
                )
            elif self.platform == 'darwin':
                plist_path = Path.home() / "Library/LaunchAgents/com.agentmemory.postgresql.plist"
                if plist_path.exists():
                    content = plist_path.read_text()
                    content = content.replace('<true/>', '<false/>')
                    plist_path.write_text(content)
                    return True, "已禁用自动启动"
                return False, "plist 文件不存在"
            else:
                return False, f"不支持的平台: {self.platform}"
            
            if result.returncode == 0:
                return True, "已禁用开机自启动"
            else:
                return False, f"配置失败: {result.stderr}"
        except Exception as e:
            return False, f"配置异常: {e}"
    
    def is_auto_start(self) -> Tuple[bool, str]:
        """检查是否配置为开机自启动"""
        try:
            # 优先检查便携模式启动脚本
            if self.platform == 'windows':
                startup_dir = Path.home() / "AppData" / "Roaming" / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup"
                script_path = startup_dir / "start_postgresql.bat"
                if script_path.exists():
                    return True, "已配置为自动启动（便携模式）"
            
            elif self.platform == 'linux':
                service_path = Path.home() / ".config" / "systemd" / "user" / "postgresql-agentmemory.service"
                if service_path.exists():
                    return True, "已配置为自动启动（便携模式）"
            
            # 检查系统服务
            if self.platform == 'windows':
                result = subprocess.run(
                    ['sc', 'qc', self.service_name],
                    capture_output=True,
                    text=True
                )
                if 'AUTO_START' in result.stdout:
                    return True, "已配置为自动启动（系统服务）"
                else:
                    return False, "未配置为自动启动"
            elif self.platform == 'linux':
                result = subprocess.run(
                    ['systemctl', 'is-enabled', self.service_name],
                    capture_output=True,
                    text=True
                )
                if 'enabled' in result.stdout:
                    return True, "已配置为自动启动（系统服务）"
                else:
                    return False, "未配置为自动启动"
            elif self.platform == 'darwin':
                plist_path = Path.home() / "Library/LaunchAgents/com.agentmemory.postgresql.plist"
                if plist_path.exists():
                    content = plist_path.read_text()
                    if '<true/>' in content and 'RunAtLoad' in content:
                        return True, "已配置为自动启动"
                return False, "未配置为自动启动"
            else:
                return False, f"不支持的平台: {self.platform}"
        except Exception as e:
            return False, f"检查异常: {e}"
    
    # ==================== Windows 实现 ====================
    
    def _install_windows(self) -> Tuple[bool, str]:
        """Windows: 注册为 Windows Service"""
        try:
            # 使用 pg_ctl 注册服务
            result = subprocess.run(
                [
                    str(self.pg_ctl),
                    'register',
                    '-N', self.service_name,
                    '-D', str(self.data_dir),
                    '-S', 'auto'  # 自动启动
                ],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                return True, f"Windows 服务 '{self.service_name}' 注册成功"
            else:
                return False, f"注册失败: {result.stderr}"
        except Exception as e:
            return False, f"注册异常: {e}"
    
    def _uninstall_windows(self) -> Tuple[bool, str]:
        """Windows: 卸载服务"""
        try:
            result = subprocess.run(
                [str(self.pg_ctl), 'unregister', '-N', self.service_name],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                return True, f"Windows 服务 '{self.service_name}' 已卸载"
            else:
                return False, f"卸载失败: {result.stderr}"
        except Exception as e:
            return False, f"卸载异常: {e}"
    
    # ==================== Linux 实现 ====================
    
    def _install_linux(self) -> Tuple[bool, str]:
        """Linux: 创建 systemd 服务单元"""
        try:
            service_content = f"""[Unit]
Description=PostgreSQL for Agent Memory
After=network.target

[Service]
Type=forking
User={os.getenv('USER', 'postgres')}
Group={os.getenv('USER', 'postgres')}
ExecStart={self.pg_ctl} start -D {self.data_dir}
ExecStop={self.pg_ctl} stop -D {self.data_dir}
ExecReload={self.pg_ctl} reload -D {self.data_dir}
Restart=on-failure

[Install]
WantedBy=multi-user.target
"""
            
            service_path = Path(f"/etc/systemd/system/{self.service_name}.service")
            
            # 写入服务文件（需要 sudo）
            result = subprocess.run(
                ['sudo', 'tee', str(service_path)],
                input=service_content,
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                return False, f"创建服务文件失败: {result.stderr}"
            
            # 重新加载 systemd
            subprocess.run(['sudo', 'systemctl', 'daemon-reload'], check=True)
            
            # 启用服务
            subprocess.run(['sudo', 'systemctl', 'enable', self.service_name], check=True)
            
            return True, f"systemd 服务 '{self.service_name}' 创建成功"
        except Exception as e:
            return False, f"创建异常: {e}"
    
    def _uninstall_linux(self) -> Tuple[bool, str]:
        """Linux: 删除 systemd 服务"""
        try:
            # 禁用服务
            subprocess.run(
                ['sudo', 'systemctl', 'disable', self.service_name],
                capture_output=True
            )
            
            # 删除服务文件
            service_path = Path(f"/etc/systemd/system/{self.service_name}.service")
            if service_path.exists():
                subprocess.run(['sudo', 'rm', str(service_path)], check=True)
            
            # 重新加载 systemd
            subprocess.run(['sudo', 'systemctl', 'daemon-reload'], check=True)
            
            return True, f"systemd 服务 '{self.service_name}' 已删除"
        except Exception as e:
            return False, f"删除异常: {e}"
    
    # ==================== macOS 实现 ====================
    
    def _install_macos(self) -> Tuple[bool, str]:
        """macOS: 创建 launchd plist"""
        try:
            plist_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.agentmemory.postgresql</string>
    <key>ProgramArguments</key>
    <array>
        <string>{self.pg_root}/bin/postgres</string>
        <string>-D</string>
        <string>{self.data_dir}</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>StandardOutPath</key>
    <string>/tmp/postgresql-agentmemory.out</string>
    <key>StandardErrorPath</key>
    <string>/tmp/postgresql-agentmemory.err</string>
</dict>
</plist>
"""
            
            plist_path = Path.home() / "Library/LaunchAgents/com.agentmemory.postgresql.plist"
            plist_path.parent.mkdir(parents=True, exist_ok=True)
            plist_path.write_text(plist_content)
            
            # 加载服务
            subprocess.run(['launchctl', 'load', str(plist_path)], check=True)
            
            return True, f"launchd 服务已创建并加载"
        except Exception as e:
            return False, f"创建异常: {e}"
    
    def _uninstall_macos(self) -> Tuple[bool, str]:
        """macOS: 删除 launchd plist"""
        try:
            plist_path = Path.home() / "Library/LaunchAgents/com.agentmemory.postgresql.plist"
            
            if plist_path.exists():
                # 卸载服务
                subprocess.run(['launchctl', 'unload', str(plist_path)], capture_output=True)
                # 删除文件
                plist_path.unlink()
            
            return True, "launchd 服务已删除"
        except Exception as e:
            return False, f"删除异常: {e}"


def main():
    """命令行入口"""
    import argparse
    
    if sys.platform == "win32":
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    
    parser = argparse.ArgumentParser(description='PostgreSQL 服务管理器')
    parser.add_argument('action', choices=[
        'install', 'uninstall', 'start', 'stop', 'restart', 
        'status', 'enable', 'disable', 'is-auto',
        'create-startup', 'remove-startup'
    ], help='操作')
    parser.add_argument('--install-dir', help='安装根目录 (默认: C:\\wali-lns-install)')
    
    args = parser.parse_args()
    
    install_dir = Path(args.install_dir) if args.install_dir else None
    manager = ServiceManager(install_dir)
    
    actions = {
        'install': manager.install,
        'uninstall': manager.uninstall,
        'start': manager.start,
        'stop': manager.stop,
        'restart': manager.restart,
        'status': manager.status,
        'enable': manager.enable_auto_start,
        'disable': manager.disable_auto_start,
        'is-auto': manager.is_auto_start,
        'create-startup': manager.create_startup_script,
        'remove-startup': manager.remove_startup_script
    }
    
    success, message = actions[args.action]()
    
    if success:
        print(f"✓ {message}")
        sys.exit(0)
    else:
        print(f"✗ {message}")
        sys.exit(1)


if __name__ == "__main__":
    main()
