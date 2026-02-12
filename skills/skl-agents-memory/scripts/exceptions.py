#!/usr/bin/env python3
"""
记忆体异常定义
"""


class MemoryError(Exception):
    """记忆体操作基础异常"""
    
    def __init__(self, message: str, error_code: str = "E1000"):
        super().__init__(message)
        self.error_code = error_code
        self.message = message
    
    def to_dict(self):
        return {
            "error_code": self.error_code,
            "error_message": self.message,
            "error_type": self.__class__.__name__
        }


class MemoryNotFoundError(MemoryError):
    """记忆不存在"""
    
    def __init__(self, key: str = None):
        message = f"Memory not found: {key}" if key else "Memory not found"
        super().__init__(message, error_code="E1001")
        self.key = key


class MemorySizeExceeded(MemoryError):
    """记忆大小超出限制"""
    
    def __init__(self, current_size: int, max_size: int = 10 * 1024):
        message = f"Memory size {current_size} bytes exceeds limit {max_size} bytes"
        super().__init__(message, error_code="E1002")
        self.current_size = current_size
        self.max_size = max_size


class MemoryQuotaExceeded(MemoryError):
    """记忆配额超出限制"""
    
    def __init__(self, current_count: int, max_count: int = 50):
        message = f"Memory quota exceeded: {current_count}/{max_count}"
        super().__init__(message, error_code="E1003")
        self.current_count = current_count
        self.max_count = max_count


class MemoryCorruptedError(MemoryError):
    """记忆数据损坏"""
    
    def __init__(self, key: str = None, detail: str = ""):
        message = f"Memory corrupted: {key}" if key else "Memory corrupted"
        if detail:
            message += f" ({detail})"
        super().__init__(message, error_code="E1004")
        self.key = key
        self.detail = detail


class MemoryInitError(MemoryError):
    """记忆体初始化失败"""
    
    def __init__(self, agent_id: str, detail: str = ""):
        message = f"Failed to initialize memory for agent: {agent_id}"
        if detail:
            message += f" ({detail})"
        super().__init__(message, error_code="E1005")
        self.agent_id = agent_id
        self.detail = detail


class MemoryPermissionError(MemoryError):
    """记忆体权限不足"""
    
    def __init__(self, operation: str, key: str = None):
        message = f"Permission denied for operation: {operation}"
        if key:
            message += f" on key: {key}"
        super().__init__(message, error_code="E1006")
        self.operation = operation
        self.key = key
