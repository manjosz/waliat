import os
import sys
from pathlib import Path
from typing import Optional

def get_platform() -> str:
    """获取当前平台"""
    if sys.platform.startswith('win'):
        return 'windows'
    elif sys.platform.startswith('linux'):
        return 'linux'
    elif sys.platform == 'darwin':
        return 'macos'
    return 'unknown'

def is_windows() -> bool:
    """是否 Windows"""
    return sys.platform.startswith('win') or os.name == 'nt'

def is_linux() -> bool:
    """是否 Linux"""
    return sys.platform.startswith('linux')

def is_macos() -> bool:
    """是否 macOS"""
    return sys.platform == 'darwin'

def get_home_dir() -> Path:
    """获取用户主目录"""
    return Path.home()

def get_config_dir() -> Path:
    """获取配置目录"""
    if is_windows():
        return Path(os.environ.get('APPDATA', get_home_dir() / 'AppData' / 'Roaming'))
    elif is_macos():
        return get_home_dir() / 'Library' / 'Application Support'
    else:
        return get_home_dir() / '.config'

def get_data_dir(app_name: str = 'wali-agents-memory') -> Path:
    """获取数据目录"""
    if is_windows():
        return Path(os.environ.get('LOCALAPPDATA', get_home_dir() / 'AppData' / 'Local')) / app_name
    elif is_macos():
        return get_home_dir() / 'Library' / 'Application Support' / app_name
    else:
        return get_home_dir() / '.local' / 'share' / app_name

def get_temp_dir() -> Path:
    """获取临时目录"""
    import tempfile
    return Path(tempfile.gettempdir())

def normalize_path(path: str | Path) -> Path:
    """标准化路径"""
    return Path(path).expanduser().resolve()

def path_exists(path: str | Path) -> bool:
    """检查路径是否存在"""
    return Path(path).exists()

def ensure_dir(path: str | Path) -> Path:
    """确保目录存在"""
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p

def get_postgres_bin_dir() -> Path:
    """获取 PostgreSQL bin 目录"""
    if is_windows():
        return get_home_dir() / 'PostgreSQL' / 'bin'
    else:
        return get_home_dir() / 'postgres' / 'bin'

def get_postgres_data_dir() -> Path:
    """获取 PostgreSQL 数据目录"""
    if is_windows():
        return get_data_dir('PostgreSQL') / 'data'
    else:
        return get_home_dir() / 'postgres' / 'data'

def join_path(*parts: str) -> Path:
    """跨平台路径拼接"""
    return Path(*parts)

def get_separator() -> str:
    """获取路径分隔符"""
    return os.sep
