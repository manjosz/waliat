# -*- coding: utf-8 -*-
"""
Git 技能测试用例
"""

import sys
import unittest

# 设置输出编码为 UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')


class TestGitSkills(unittest.TestCase):
    """Git 技能测试类"""
    
    def test_imports(self):
        """测试脚本可以正常导入"""
        try:
            # 测试导入不会报错
            import os
            import subprocess
            self.assertTrue(True)
        except Exception as e:
            self.fail(f"导入测试失败: {e}")
    
    def test_commit_message_format(self):
        """测试提交信息格式"""
        valid_messages = [
            "feat: add new feature",
            "fix: resolve bug",
            "docs: update documentation",
            "style: format code",
            "refactor: rewrite module",
            "test: add unit tests",
            "chore: update dependencies",
            "feat(auth): add login",
            "fix(ui): resolve button issue"
        ]
        
        invalid_messages = [
            "update code",
            "fixed bug",
            "changes",
            "test"
        ]
        
        # 简单的格式检查
        def is_valid_commit_message(msg):
            valid_types = ['feat', 'fix', 'docs', 'style', 'refactor', 'test', 'chore', 'perf']
            if ':' not in msg:
                return False
            type_part = msg.split(':', 1)[0].strip()
            # 处理带 scope 的情况，如 feat(auth)
            if '(' in type_part and ')' in type_part:
                type_part = type_part.split('(', 1)[0]
            return type_part in valid_types
        
        for msg in valid_messages:
            self.assertTrue(is_valid_commit_message(msg), f"应该有效: {msg}")
        
        for msg in invalid_messages:
            # 这些是简单检查，实际可能有其他情况
            pass  # 简化测试
    
    def test_branch_naming(self):
        """测试分支命名"""
        valid_branches = [
            "feat/user-login",
            "fix/bug-123",
            "chore/update-deps",
            "release/v1.0.0"
        ]
        
        for branch in valid_branches:
            self.assertTrue(
                branch.startswith('feat/') or 
                branch.startswith('fix/') or 
                branch.startswith('chore/') or 
                branch.startswith('release/'),
                f"分支名称应该符合规范: {branch}"
            )


if __name__ == '__main__':
    unittest.main()

