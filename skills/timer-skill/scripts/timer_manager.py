#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""定时器任务管理器 - 管理所有定时任务的核心模块"""

import threading
import time
import uuid
from typing import Dict, Callable, Optional, List, Any

class TimerTask:
    """定时任务类"""
    
    def __init__(self, task_id: str, name: str, interval_ms: int, callback: Callable):
        self.task_id = task_id
        self.name = name
        self.interval_ms = interval_ms
        self.callback = callback
        self.running = True
        self.thread = None
        self._lock = threading.Lock()
    
    def start(self):
        """启动定时任务"""
        def run():
            while self.running:
                try:
                    self.callback()
                except Exception as e:
                    print(f"定时任务 {self.name} 执行失败: {e}")
                time.sleep(self.interval_ms / 1000.0)
        
        self.thread = threading.Thread(target=run, daemon=True)
        self.thread.start()
    
    def stop(self):
        """停止定时任务"""
        with self._lock:
            self.running = False
        if self.thread:
            self.thread.join(timeout=1.0)

class TimerManager:
    """定时器管理器 - 单例模式"""
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._tasks: Dict[str, TimerTask] = {}
                    cls._instance._name_to_id: Dict[str, str] = {}
                    cls._instance._max_tasks = 100
                    cls._instance._lock = threading.Lock()
        return cls._instance
    
    def create_task(self, name: str, interval_ms: int, callback: Callable) -> str:
        """创建定时任务
        
        Args:
            name: 任务名称（必须唯一）
            interval_ms: 执行间隔（毫秒）
            callback: 执行回调函数
        
        Returns:
            任务ID
        
        Raises:
            ValueError: 如果任务名称已存在或超过最大任务数
        """
        with self._lock:
            if name in self._name_to_id:
                raise ValueError(f"任务名称 '{name}' 已存在")
            
            if len(self._tasks) >= self._max_tasks:
                raise ValueError(f"已达到最大任务数限制 ({self._max_tasks})")
            
            task_id = str(uuid.uuid4())[:8]
            task = TimerTask(task_id, name, interval_ms, callback)
            
            self._tasks[task_id] = task
            self._name_to_id[name] = task_id
            
            task.start()
            return task_id
    
    def cancel_task(self, task_id: Optional[str] = None, name: Optional[str] = None) -> bool:
        """取消定时任务
        
        Args:
            task_id: 任务ID（与name二选一）
            name: 任务名称（与task_id二选一）
        
        Returns:
            是否成功取消
        """
        with self._lock:
            if name:
                if name not in self._name_to_id:
                    return False
                task_id = self._name_to_id[name]
            
            if task_id not in self._tasks:
                return False
            
            task = self._tasks[task_id]
            task.stop()
            
            del self._tasks[task_id]
            if task.name in self._name_to_id:
                del self._name_to_id[task.name]
            
            return True
    
    def get_task_list(self) -> List[Dict[str, Any]]:
        """获取所有任务列表"""
        with self._lock:
            result = []
            for task_id, task in self._tasks.items():
                result.append({
                    'task_id': task_id,
                    'name': task.name,
                    'interval_ms': task.interval_ms,
                    'running': task.running
                })
            return result
    
    def clear_all_tasks(self) -> int:
        """清空所有任务
        
        Returns:
            取消的任务数量
        """
        with self._lock:
            count = len(self._tasks)
            for task in list(self._tasks.values()):
                task.stop()
            self._tasks.clear()
            self._name_to_id.clear()
            return count
    
    def get_task_count(self) -> int:
        """获取当前任务数量"""
        with self._lock:
            return len(self._tasks)

# 全局定时器管理器实例
timer_manager = TimerManager()