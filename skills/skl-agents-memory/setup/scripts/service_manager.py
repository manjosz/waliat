#!/usr/bin/env python3
"""
PostgreSQL 服务管理器
支持 Windows/Linux/macOS 跨平台服务管理

CBS-Memory v3.0+ 标准环境

Python 版本要求: >= 3.14.0
"""

import os
import sys
import subprocess
import platform
from pathlib import Path
from typing import Optional, Tuple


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


def check_python_version() -> None:
    """检查 Python 版本是否 >= 3.14.0"""
    if sys.version_info < (3, 14):
        print(f"错误: 需要 Python >= 3.14.0, 当前版本: {sys.version}")
        sys.exit(1)


def get_system_download_dir():
    """获取系统默认下载目录"""
    if sys.platform == "win32":
        import ctypes.wintypes
        buf = ctypes.create_unicode_buffer(ctypes.wintypes.MAX_PATH)
        ctypes.windll.shell32.SHGetFolderPathW(None, 0x0000, None, 0, buf)
        return Path(buf.value)
    else:
        return Path.home() / "Downloads"


check_python_version()

# 添加父目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))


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
        查找正在运行的 PostgreSQL 安装目录
        
        Returns:
            PostgreSQL 安装目录路径，如果未找到返回 None
        """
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
        
        common_paths = [
            Path("C:/Program Files/PostgreSQL"),
            Path("C:/Program Files (x86)/PostgreSQL"),
            Path("C:/PostgreSQL"),
        ]
        
        for base in common_paths:
            if base.exists():
                for item in sorted(base.iterdir(), key=lambda x: x.name, reverse=True):
                    if item.is_dir() and item.name[0].isdigit():
                        bin_path = item / "bin" / "pg_ctl.exe"
                        if bin_path.exists():
                            return item
        
        return None
    
    def __init__(self, pg_root: Optional[Path] = None):
        """
        初始化服务管理器
        
        Args:
            pg_root: PostgreSQL 安装目录，默认自动检测
        """
        self.platform = platform.system().lower()
        self.service_name = "postgresql-agentmemory"
        
        # 获取 PostgreSQL 路径
        if pg_root is None:
            # 优先查找已运行的 PostgreSQL
            found = self.find_running_postgres()
            if found and found.exists():
                pg_root = found
                print(f"✓ 检测到正在运行的 PostgreSQL: {pg_root}")
            else:
                # 回退到默认安装目录
                pg_root = get_system_download_dir() / "postgresql"
        
        self.pg_root = Path(pg_root)
        self.pg_ctl = self.pg_root / "bin" / "pg_ctl"
        self.data_dir = self.pg_root / "data"
        
        # Windows 下添加 .exe 后缀
        if self.platform == 'windows':
            self.pg_ctl = self.pg_ctl.with_suffix('.exe')
    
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
        """启动服务"""
        try:
            if self.platform == 'windows':
                result = subprocess.run(
                    ['sc', 'start', self.service_name],
                    capture_output=True,
                    text=True
                )
            else:
                result = subprocess.run(
                    ['sudo', 'systemctl', 'start', self.service_name],
                    capture_output=True,
                    text=True
                )
            
            if result.returncode == 0:
                return True, "服务启动成功"
            else:
                # 尝试使用 pg_ctl 直接启动
                result = subprocess.run(
                    [str(self.pg_ctl), 'start', '-D', str(self.data_dir)],
                    capture_output=True,
                    text=True
                )
                if result.returncode == 0:
                    return True, "服务启动成功（使用 pg_ctl）"
                return False, f"启动失败: {result.stderr}"
        except Exception as e:
            return False, f"启动异常: {e}"
    
    def stop(self) -> Tuple[bool, str]:
        """停止服务"""
        try:
            if self.platform == 'windows':
                result = subprocess.run(
                    ['sc', 'stop', self.service_name],
                    capture_output=True,
                    text=True
                )
            else:
                result = subprocess.run(
                    ['sudo', 'systemctl', 'stop', self.service_name],
                    capture_output=True,
                    text=True
                )
            
            if result.returncode == 0:
                return True, "服务停止成功"
            else:
                # 尝试使用 pg_ctl 直接停止
                result = subprocess.run(
                    [str(self.pg_ctl), 'stop', '-D', str(self.data_dir)],
                    capture_output=True,
                    text=True
                )
                if result.returncode == 0:
                    return True, "服务停止成功（使用 pg_ctl）"
                return False, f"停止失败: {result.stderr}"
        except Exception as e:
            return False, f"停止异常: {e}"
    
    def restart(self) -> Tuple[bool, str]:
        """重启服务"""
        success, msg = self.stop()
        if not success:
            return False, f"停止失败: {msg}"
        
        import time
        time.sleep(2)  # 等待服务完全停止
        
        return self.start()
    
    def status(self) -> Tuple[bool, str]:
        """
        检查服务状态
        
        Returns:
            (是否运行, 状态信息)
        """
        try:
            # 使用 pg_ctl 检查状态
            result = subprocess.run(
                [str(self.pg_ctl), 'status', '-D', str(self.data_dir)],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                return True, "PostgreSQL 正在运行"
            else:
                return False, "PostgreSQL 未运行"
        except Exception as e:
            return False, f"检查状态异常: {e}"
    
    def enable_auto_start(self) -> Tuple[bool, str]:
        """配置开机自启动"""
        if not self.is_admin():
            return False, "需要管理员权限"
        
        try:
            if self.platform == 'windows':
                # Windows 服务默认就是自动启动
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
                # macOS launchd 在 plist 中配置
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
        """禁用开机自启动"""
        if not self.is_admin():
            return False, "需要管理员权限"
        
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
                # 需要修改 plist 文件
                plist_path = Path.home() / "Library/LaunchAgents/com.agentmemory.postgresql.plist"
                if plist_path.exists():
                    # 读取并修改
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
            if self.platform == 'windows':
                result = subprocess.run(
                    ['sc', 'qc', self.service_name],
                    capture_output=True,
                    text=True
                )
                if 'AUTO_START' in result.stdout:
                    return True, "已配置为自动启动"
                else:
                    return False, "未配置为自动启动"
            elif self.platform == 'linux':
                result = subprocess.run(
                    ['systemctl', 'is-enabled', self.service_name],
                    capture_output=True,
                    text=True
                )
                if 'enabled' in result.stdout:
                    return True, "已配置为自动启动"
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
    
    parser = argparse.ArgumentParser(description='PostgreSQL 服务管理器')
    parser.add_argument('action', choices=[
        'install', 'uninstall', 'start', 'stop', 'restart', 
        'status', 'enable', 'disable', 'is-auto'
    ], help='操作')
    parser.add_argument('--pg-root', help='PostgreSQL 安装目录')
    
    args = parser.parse_args()
    
    # 创建管理器
    pg_root = Path(args.pg_root) if args.pg_root else None
    manager = ServiceManager(pg_root)
    
    # 执行操作
    actions = {
        'install': manager.install,
        'uninstall': manager.uninstall,
        'start': manager.start,
        'stop': manager.stop,
        'restart': manager.restart,
        'status': manager.status,
        'enable': manager.enable_auto_start,
        'disable': manager.disable_auto_start,
        'is-auto': manager.is_auto_start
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
