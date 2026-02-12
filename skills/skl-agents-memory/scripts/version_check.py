#!/usr/bin/env python3
"""
version_check.py - Python 版本检查装饰器

遵循 wali-lns STANDARDS 规范
"""

import sys
from functools import wraps
from typing import Callable, Any

REQUIRED_VERSION = (3, 14, 0)


def require_python_version(func: Callable) -> Callable:
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        if sys.version_info < REQUIRED_VERSION:
            raise RuntimeError(
                f"Python {REQUIRED_VERSION[0]}.{REQUIRED_VERSION[1]}.{REQUIRED_VERSION[2]}+ required, "
                f"found {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
            )
        return func(*args, **kwargs)
    return wrapper


def check_python_version() -> bool:
    if sys.version_info < REQUIRED_VERSION:
        print(
            f"ERROR: Python {REQUIRED_VERSION[0]}.{REQUIRED_VERSION[1]}.{REQUIRED_VERSION[2]}+ required",
            file=sys.stderr
        )
        sys.exit(1)
    return True


if __name__ == '__main__':
    check_python_version()
