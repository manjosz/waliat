#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CHANGELOG.md 创建脚本

基于 Keep a Changelog 规范创建新的 CHANGELOG.md 文件
"""

import argparse
from pathlib import Path
from datetime import datetime


TEMPLATE = '''# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- 

### Changed
- 

### Fixed
- 

## [1.0.0] - {date}

### Added
- Initial release with core features.
'''


def create_changelog(output_path: str = None) -> bool:
    """
    创建 CHANGELOG.md 文件
    
    Args:
        output_path: 输出路径，默认为当前目录的 CHANGELOG.md
    
    Returns:
        bool: 创建成功返回 True
    """
    if output_path is None:
        output_path = "CHANGELOG.md"
    
    output_file = Path(output_path)
    
    # 检查文件是否已存在
    if output_file.exists():
        print(f"[ERROR] {output_path} 已存在，请使用 audit_changelog.py 进行审计")
        return False
    
    # 生成内容
    content = TEMPLATE.format(date=datetime.now().strftime("%Y-%m-%d"))
    
    # 写入文件
    output_file.write_text(content, encoding="utf-8")
    print(f"[OK] 已创建 {output_path}")
    
    return True


def main():
    parser = argparse.ArgumentParser(
        description="创建 CHANGELOG.md 文件",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python create_changelog.py
  python create_changelog.py --output /path/to/project/CHANGELOG.md
        """
    )
    parser.add_argument(
        "--output", "-o",
        default=None,
        help="输出路径 (默认: ./CHANGELOG.md)"
    )
    
    args = parser.parse_args()
    
    success = create_changelog(args.output)
    return 0 if success else 1


if __name__ == "__main__":
    exit(main())
