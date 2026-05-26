#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CHANGELOG.md 版本添加脚本

向现有 CHANGELOG.md 添加新版本条目
"""

import argparse
import re
from pathlib import Path
from datetime import datetime


def add_version(
    changelog_path: str,
    version: str,
    date: str = None,
    change_types: list = None
) -> bool:
    """
    添加新版本条目
    
    Args:
        changelog_path: CHANGELOG.md 文件路径
        version: 版本号 (如 1.2.0)
        date: 发布日期 (YYYY-MM-DD)，默认为今天
        change_types: 要包含的变更类型列表
    
    Returns:
        bool: 添加成功返回 True
    """
    path = Path(changelog_path)
    
    if not path.exists():
        print(f"[ERROR] 文件不存在: {changelog_path}")
        return False
    
    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")
    
    # 验证版本号格式
    if not re.match(r"^\d+\.\d+\.\d+(-[a-zA-Z0-9.]+)?$", version):
        print(f"[ERROR] 版本号格式不正确: {version}")
        print("       应使用语义化版本号格式: X.Y.Z (如 1.0.0, 2.1.0-beta.1)")
        return False
    
    # 验证日期格式
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        print(f"[ERROR] 日期格式不正确: {date}")
        print("       应使用 ISO 8601 格式: YYYY-MM-DD")
        return False
    
    # 读取现有内容
    content = path.read_text(encoding="utf-8")
    
    # 检查版本是否已存在
    if re.search(rf"##\s*\[{re.escape(version)}\]", content):
        print(f"[ERROR] 版本 {version} 已存在")
        return False
    
    # 构建新版本条目
    if change_types is None:
        change_types = ["Added", "Changed", "Fixed"]
    
    new_version = f"\n## [{version}] - {date}\n"
    for change_type in change_types:
        new_version += f"\n### {change_type}\n- \n"
    
    # 找到插入位置（在 [Unreleased] 之后，或文件开头）
    unreleased_match = re.search(r"^##\s*\[Unreleased\].*?(?=^##\s*\[|\Z)", content, re.MULTILINE | re.DOTALL)
    
    if unreleased_match:
        # 在 [Unreleased] 之后插入
        insert_pos = unreleased_match.end()
        new_content = content[:insert_pos] + new_version + content[insert_pos:]
    else:
        # 在第一个版本之前插入
        first_version_match = re.search(r"^##\s*\[", content, re.MULTILINE)
        if first_version_match:
            insert_pos = first_version_match.start()
            new_content = content[:insert_pos] + new_version + "\n" + content[insert_pos:]
        else:
            # 没有现有版本，追加到文件末尾
            new_content = content + new_version
    
    # 写入文件
    path.write_text(new_content, encoding="utf-8")
    print(f"[OK] 已添加版本 {version} ({date})")
    
    return True


def main():
    parser = argparse.ArgumentParser(
        description="向 CHANGELOG.md 添加新版本条目",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python add_version.py --version 2.2.0
  python add_version.py --version 2.2.0 --date 2024-01-20
  python add_version.py --version 2.2.0-beta.1 --types Added,Fixed
        """
    )
    parser.add_argument(
        "--input", "-i",
        default="CHANGELOG.md",
        help="CHANGELOG.md 文件路径 (默认: ./CHANGELOG.md)"
    )
    parser.add_argument(
        "--version", "-v",
        required=True,
        help="版本号 (如 1.2.0, 2.0.0-beta.1)"
    )
    parser.add_argument(
        "--date", "-d",
        default=None,
        help="发布日期 (YYYY-MM-DD，默认为今天)"
    )
    parser.add_argument(
        "--types", "-t",
        default=None,
        help="变更类型，逗号分隔 (默认: Added,Changed,Fixed)"
    )
    
    args = parser.parse_args()
    
    change_types = None
    if args.types:
        change_types = [t.strip() for t in args.types.split(",")]
    
    success = add_version(args.input, args.version, args.date, change_types)
    return 0 if success else 1


if __name__ == "__main__":
    exit(main())
