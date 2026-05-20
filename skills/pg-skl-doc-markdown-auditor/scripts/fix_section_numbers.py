#!/usr/bin/env python3
"""Markdown 章节编号修复脚本"""

import argparse
import re
from pathlib import Path


def fix_section_numbers(content: str) -> str:
    """修复章节编号"""
    lines = content.split('\n')
    result = []
    main_counter = 0

    for line in lines:
        # 匹配主章节标题 ## 数字.
        main_match = re.match(r'^(##)\s*(\d+)\.', line)
        if main_match:
            main_counter += 1
            # 替换为新的编号
            new_line = re.sub(r'^(##)\s*\d+\.', f'## {main_counter}.', line)
            result.append(new_line)
        else:
            result.append(line)

    return '\n'.join(result)


def main():
    parser = argparse.ArgumentParser(description="修复 Markdown 文档章节编号")
    parser.add_argument("--file", required=True, help="要修复的 Markdown 文件路径")
    args = parser.parse_args()

    file_path = Path(args.file)

    try:
        content = file_path.read_text(encoding='utf-8')
        fixed_content = fix_section_numbers(content)
        file_path.write_text(fixed_content, encoding='utf-8')
        print(f"✅ 已成功修复章节编号: {file_path}")
    except Exception as e:
        print(f"❌ 修复失败: {e}")


if __name__ == "__main__":
    main()
