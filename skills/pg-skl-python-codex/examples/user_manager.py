#!/usr/bin/env python3
"""
用户管理模块示例
展示符合 PANGGOU Python Codex 规范的最佳实践
"""

from typing import Optional, List
from dataclasses import dataclass, field


@dataclass
class User:
    """用户数据类。

    Attributes:
        user_id: 用户 ID。
        name: 用户名。
        email: 邮箱地址。
        is_active: 是否激活。
    """
    user_id: int
    name: str
    email: str
    is_active: bool = True

    def __post_init__(self) -> None:
        """验证数据。"""
        if not self.name:
            raise ValueError("用户名不能为空")
        if "@" not in self.email:
            raise ValueError("邮箱格式无效")


class UserManager:
    """用户管理器。

    负责用户的增删改查操作。

    Attributes:
        max_users: 最大用户数。
    """

    def __init__(self, max_users: int = 100) -> None:
        """初始化用户管理器。

        Args:
            max_users: 最大用户数限制。
        """
        self.max_users = max_users
        self._users: dict[int, User] = {}
        self._next_id: int = 1

    def create_user(self, name: str, email: str) -> User:
        """创建新用户。

        Args:
            name: 用户名。
            email: 邮箱地址。

        Returns:
            创建的用户对象。

        Raises:
            ValueError: 当用户名已存在或达到用户上限时。
        """
        if len(self._users) >= self.max_users:
            raise ValueError("已达到用户数量上限")

        existing = self._find_by_email(email)
        if existing:
            raise ValueError(f"邮箱已被使用: {email}")

        user_id = self._next_id
        self._next_id += 1

        user = User(user_id=user_id, name=name, email=email)
        self._users[user_id] = user
        return user

    def get_user(self, user_id: int) -> Optional[User]:
        """获取用户。

        Args:
            user_id: 用户 ID。

        Returns:
            用户对象，不存在时返回 None。
        """
        return self._users.get(user_id)

    def update_user(
        self,
        user_id: int,
        name: Optional[str] = None,
        email: Optional[str] = None,
        is_active: Optional[bool] = None,
    ) -> bool:
        """更新用户信息。

        Args:
            user_id: 用户 ID。
            name: 新用户名。
            email: 新邮箱。
            is_active: 是否激活。

        Returns:
            更新是否成功。
        """
        user = self._users.get(user_id)
        if not user:
            return False

        if name is not None:
            user.name = name
        if email is not None:
            user.email = email
        if is_active is not None:
            user.is_active = is_active

        return True

    def delete_user(self, user_id: int) -> bool:
        """删除用户。

        Args:
            user_id: 用户 ID。

        Returns:
            删除是否成功。
        """
        if user_id not in self._users:
            return False

        del self._users[user_id]
        return True

    def list_users(self, active_only: bool = False) -> List[User]:
        """列出用户。

        Args:
            active_only: 是否只返回激活的用户。

        Returns:
            用户列表。
        """
        users = self._users.values()
        if active_only:
            users = [u for u in users if u.is_active]
        return list(users)

    def _find_by_email(self, email: str) -> Optional[User]:
        """根据邮箱查找用户。

        Args:
            email: 邮箱地址。

        Returns:
            用户对象，不存在时返回 None。
        """
        for user in self._users.values():
            if user.email == email:
                return user
        return None


def main() -> int:
    """主函数。"""
    manager = UserManager(max_users=10)

    try:
        user1 = manager.create_user("张三", "zhangsan@example.com")
        print(f"创建用户: {user1.name} ({user1.email})")

        user2 = manager.create_user("李四", "lisi@example.com")
        print(f"创建用户: {user2.name} ({user2.email})")

        users = manager.list_users()
        print(f"当前用户数: {len(users)}")

        manager.update_user(user1.user_id, is_active=False)
        active_users = manager.list_users(active_only=True)
        print(f"激活用户数: {len(active_users)}")

    except ValueError as e:
        print(f"错误: {e}")
        return 1

    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
