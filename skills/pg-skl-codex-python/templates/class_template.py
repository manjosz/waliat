#!/usr/bin/env python3
"""
类模板
符合 PANGGOU Python Codex 编码规范
"""

from typing import Optional, List, Dict


class DataManager:
    """数据管理器。

    负责数据的创建、读取、更新和删除操作。

    Attributes:
        max_items: 最大数据项数量。
        _storage: 内部存储。
    """

    def __init__(self, max_items: int = 1000) -> None:
        """初始化数据管理器。

        Args:
            max_items: 最大数据项数量限制。
        """
        self.max_items = max_items
        self._storage: Dict[str, dict] = {}

    def create(self, key: str, value: dict) -> bool:
        """创建数据项。

        Args:
            key: 数据键。
            value: 数据值。

        Returns:
            创建是否成功。

        Raises:
            ValueError: 当数据已存在或达到上限时。
        """
        if key in self._storage:
            raise ValueError(f"数据键已存在: {key}")

        if len(self._storage) >= self.max_items:
            raise ValueError("已达到数据项上限")

        self._storage[key] = value
        return True

    def read(self, key: str) -> Optional[dict]:
        """读取数据项。

        Args:
            key: 数据键。

        Returns:
            数据值，不存在时返回 None。
        """
        return self._storage.get(key)

    def update(self, key: str, value: dict) -> bool:
        """更新数据项。

        Args:
            key: 数据键。
            value: 新数据值。

        Returns:
            更新是否成功。
        """
        if key not in self._storage:
            return False

        self._storage[key] = value
        return True

    def delete(self, key: str) -> bool:
        """删除数据项。

        Args:
            key: 数据键。

        Returns:
            删除是否成功。
        """
        if key not in self._storage:
            return False

        del self._storage[key]
        return True

    def list_keys(self) -> List[str]:
        """列出所有数据键。

        Returns:
            数据键列表。
        """
        return list(self._storage.keys())

    def clear(self) -> int:
        """清空所有数据。

        Returns:
            删除的数据项数量。
        """
        count = len(self._storage)
        self._storage.clear()
        return count
