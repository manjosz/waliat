#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""README.md 审计脚本 - 检查 README.md 是否符合 CBS-README规范.md 标准"""

import sys
import os
import re
from pathlib import Path


def check_file_exists(filepath):
    """检查文件是否存在"""
    return os.path.exists(filepath)


def check_encoding(filepath):
    """检查文件编码是否为 UTF-8"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        return True, None
    except UnicodeDecodeError as e:
        return False, str(e)


def check_title(content):
    """检查是否有一级标题"""
    return content.startswith('# ')


def check_description(content):
    """检查是否有简短描述"""
    lines = content.strip().split('\n')
    # 跳过标题行
    if lines[0].startswith('# '):
        lines = lines[1:]
    # 找第一个非空行
    for line in lines:
        if line.strip() and not line.startswith('##') and not line.startswith('[!'):
            return len(line.strip()) > 10
    return False


def check_features(content):
    """检查是否有特性列表"""
    return '- ' in content or '* ' in content


def check_license(content):
    """检查是否有许可证信息"""
    return re.search(r'(License|MIT|Apache|GPL|BSD)', content, re.IGNORECASE) is not None


def audit_readme(filepath):
    """执行完整的 README 审计"""
    results = {
        'filename': os.path.basename(filepath),
        'score': 0,
        'total': 100,
        'checks': []
    }

    # 1. 文件存在
    if check_file_exists(filepath):
        results['checks'].append({'name': '文件存在', 'status': 'PASS', 'score': 10})
        results['score'] += 10
    else:
        results['checks'].append({'name': '文件存在', 'status': 'FAIL', 'score': 0})
        return results

    # 2. 编码检查
    content = ''
    encoding_ok, error = check_encoding(filepath)
    if encoding_ok:
        results['checks'].append({'name': 'UTF-8 编码', 'status': 'PASS', 'score': 10})
        results['score'] += 10
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
    else:
        results['checks'].append({'name': 'UTF-8 编码', 'status': 'FAIL', 'score': 0, 'error': error})
        return results

    # 3. 一级标题
    if check_title(content):
        results['checks'].append({'name': '一级标题', 'status': 'PASS', 'score': 15})
        results['score'] += 15
    else:
        results['checks'].append({'name': '一级标题', 'status': 'FAIL', 'score': 0})

    # 4. 简短描述
    if check_description(content):
        results['checks'].append({'name': '简短描述', 'status': 'PASS', 'score': 15})
        results['score'] += 15
    else:
        results['checks'].append({'name': '简短描述', 'status': 'FAIL', 'score': 0})

    # 5. 特性列表
    if check_features(content):
        results['checks'].append({'name': '特性列表', 'status': 'PASS', 'score': 15})
        results['score'] += 15
    else:
        results['checks'].append({'name': '特性列表', 'status': 'FAIL', 'score': 0})

    # 6. 许可证信息
    if check_license(content):
        results['checks'].append({'name': '许可证信息', 'status': 'PASS', 'score': 15})
        results['score'] += 15
    else:
        results['checks'].append({'name': '许可证信息', 'status': 'FAIL', 'score': 0})

    # 7. 文件名为 README.md
    if os.path.basename(filepath) == 'README.md':
        results['checks'].append({'name': '正确文件名', 'status': 'PASS', 'score': 20})
        results['score'] += 20
    else:
        results['checks'].append({'name': '正确文件名', 'status': 'FAIL', 'score': 0})

    return results


def print_report(results):
    """打印审计报告"""
    print(f"\n{'='*50}")
    print(f"README.md 审计报告")
    print(f"{'='*50}")
    print(f"文件: {results['filename']}")
    print(f"得分: {results['score']}/{results['total']}")
    print(f"评级: {get_rating(results['score'])}")
    print(f"\n检查详情:")
    for check in results['checks']:
        status = '✅' if check['status'] == 'PASS' else '❌'
        print(f"  {status} {check['name']}: {check['score']}分")
        if 'error' in check:
            print(f"     错误: {check['error']}")
    
    print(f"\n{'='*50}")
    print(get_suggestions(results))


def get_rating(score):
    """获取评级"""
    if score >= 90:
        return '优秀 (A)'
    elif score >= 70:
        return '良好 (B)'
    elif score >= 50:
        return '一般 (C)'
    else:
        return '需改进 (D)'


def get_suggestions(results):
    """生成改进建议"""
    suggestions = []
    for check in results['checks']:
        if check['status'] == 'FAIL':
            if check['name'] == '文件存在':
                suggestions.append('  • 创建 README.md 文件')
            elif check['name'] == 'UTF-8 编码':
                suggestions.append('  • 转换文件编码为 UTF-8')
            elif check['name'] == '一级标题':
                suggestions.append('  • 添加一级标题 (# 项目名称)')
            elif check['name'] == '简短描述':
                suggestions.append('  • 添加项目简短描述')
            elif check['name'] == '特性列表':
                suggestions.append('  • 添加项目特性列表')
            elif check['name'] == '许可证信息':
                suggestions.append('  • 添加许可证信息 (如 MIT)')
            elif check['name'] == '正确文件名':
                suggestions.append('  • 将文件名改为 README.md')
    
    if suggestions:
        return "改进建议:\n" + "\n".join(suggestions)
    return "🎉 所有检查通过！README.md 符合标准规范。"


def main():
    if len(sys.argv) < 2:
        print("用法: python audit_readme.py <README.md 文件路径>")
        sys.exit(1)
    
    filepath = sys.argv[1]
    results = audit_readme(filepath)
    print_report(results)
    
    sys.exit(0 if results['score'] == 100 else 1)


if __name__ == '__main__':
    main()
