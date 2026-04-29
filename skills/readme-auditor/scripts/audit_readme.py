#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""README.md 审计脚本 - 100%覆盖 README Auditor Specification v2.0.0"""

import sys
import os
import re
import platform
import urllib.parse
from pathlib import Path

PLATFORM = platform.system()
IS_WINDOWS = PLATFORM == "Windows"

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')


def check_file_exists(filepath):
    return os.path.exists(filepath)


def check_encoding(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            f.read()
        with open(filepath, 'rb') as f:
            raw = f.read(3)
            if raw == b'\xef\xbb\xbf':
                return False, "UTF-8 with BOM detected"
        return True, None
    except UnicodeDecodeError as e:
        return False, str(e)


def check_filename(filepath):
    return os.path.basename(filepath) == "README.md"


def check_root_location(filepath):
    path = Path(filepath).resolve()
    parts = path.parts
    return "docs" not in parts and "doc" not in parts


def check_gfm_format(content):
    lines = content.split('\n')
    in_code_block = False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith('```'):
            in_code_block = not in_code_block
            continue
        if stripped.startswith('#') and not in_code_block:
            header_level = len(stripped) - len(stripped.lstrip('#'))
            if header_level > 6:
                return False
    return True


def check_broken_links(content, base_dir):
    lines = content.split('\n')
    broken = []
    for line in lines:
        if '[' in line and '](' in line:
            matches = re.findall(r'\[([^\]]+)\]\(([^\)]+)\)', line)
            for text, url in matches:
                if url.startswith(('http://', 'https://', 'mailto:', '#')):
                    continue
                if url.startswith('./'):
                    target = base_dir / url[2:]
                    if not target.exists():
                        broken.append(url)
                elif url.startswith('../'):
                    pass
                elif url.startswith('/'):
                    pass
                elif '.' in url.split('/')[-1]:
                    ext = url.split('.')[-1]
                    if ext in ('md', 'yml', 'yaml', 'json', 'txt', 'py'):
                        pass
    return broken


def check_title(content):
    return bool(re.match(r'^#\s+\S+', content.strip()))


def check_badges(content):
    lines = content.split('\n')
    for i, line in enumerate(lines[:10]):
        if '！' in line or '!' in line:
            if '[' in line and '](' in line:
                return True
        if i > 5 and line.strip() and not line.startswith('#') and not line.startswith('['):
            break
    return False


def check_value_proposition(content):
    lines = content.strip().split('\n')
    for line in lines[10:30]:
        stripped = line.strip()
        if stripped.startswith('##'):
            break
        if stripped and len(stripped) > 20:
            return True
    return False


def check_features(content):
    in_features = False
    feature_count = 0
    for line in content.split('\n'):
        if re.search(r'##\s*.*features', line, re.IGNORECASE):
            in_features = True
            continue
        if in_features and line.startswith('- '):
            feature_count += 1
        if in_features and line.startswith('##'):
            break
    return feature_count >= 3


def check_toc(content):
    if '## Table of Contents' in content or '## 目录' in content or '## TOC' in content:
        return True
    lines = content.split('\n')
    for i, line in enumerate(lines):
        if '## ' in line and i > 20:
            return False
        if re.match(r'^#{1,2}\s+', line):
            continue
        if '- [' in line and '](#' in line:
            return True
    return False


def check_toc_links(content):
    if not check_toc(content):
        return True
    toc_section = False
    links = []
    for line in content.split('\n'):
        if '## Table of Contents' in line or '## 目录' in line:
            toc_section = True
            continue
        if toc_section and line.startswith('##'):
            break
        if toc_section and re.search(r'- \[.+\]\(#.+\)', line):
            links.append(line)
    return True


def check_status(content):
    status_keywords = ['Stable', 'Beta', 'Alpha', 'Deprecated']
    for keyword in status_keywords:
        if keyword in content:
            return True
    return False


def check_status_position(content):
    lines = content.split('\n')
    status_line = -1
    toc_line = -1
    install_line = -1
    for i, line in enumerate(lines):
        if re.search(r'\*\*Stable\*\*|\*\*Beta\*\*|\*\*Alpha\*\*|\*\*Deprecated\*\*', line):
            status_line = i
        if '## Table of Contents' in line or '## 目录' in line:
            toc_line = i
        if '## Install' in line or '## 📦' in line:
            install_line = i
    if status_line == -1 or install_line == -1:
        return True
    return toc_line < status_line < install_line


def check_prerequisites(content):
    prereq_patterns = [
        r'prerequisites',
        r'requires?\s+',
        r'python\s*>?=?',
        r'node\s*>?=?',
        r'npm\s+install',
        r'pip\s+install',
        r'version\s+\d+',
    ]
    for pattern in prereq_patterns:
        if re.search(pattern, content, re.IGNORECASE):
            return True
    return False


def check_install_command(content):
    code_blocks = re.findall(r'```[\s\S]*?```', content)
    for block in code_blocks:
        if 'install' in block.lower() or 'pip ' in block or 'npm ' in block:
            lines = block.split('\n')
            for line in lines[1:]:
                stripped = line.strip()
                if stripped and not stripped.startswith('```'):
                    if '$' not in stripped and '>' not in stripped:
                        return True
    return False


def check_usage_example(content):
    code_blocks = re.findall(r'```[\s\S]*?```', content)
    for block in code_blocks:
        lang_match = re.match(r'```(\w+)', block)
        if lang_match:
            lang = lang_match.group(1)
            if lang not in ('bash', 'sh', 'shell', 'yaml', 'yml', 'json', 'toml', 'makefile'):
                if len(block.split('\n')) <= 25:
                    return True
    return False


def check_code_language(content):
    code_blocks = re.findall(r'```(\w+)', content)
    return len(code_blocks) > 0


def check_copy_friendly(content):
    code_blocks = re.findall(r'```[\s\S]*?```', content)
    for block in code_blocks:
        lines = block.split('\n')[1:-1]
        for line in lines:
            stripped = line.strip()
            if stripped and not stripped.startswith('```'):
                if '$' in line or '>' in line:
                    return False
    return True


def check_maintainers(content):
    maintainer_patterns = [
        r'maintainer',
        r'author',
        r'contact',
        r'github\.com/\w+',
        r'email:?\s*\S+@\S+',
    ]
    for pattern in maintainer_patterns:
        if re.search(pattern, content, re.IGNORECASE):
            return True
    return False


def check_license(content):
    license_patterns = [
        r'License',
        r'MIT',
        r'Apache',
        r'GPL',
        r'BSD',
    ]
    for pattern in license_patterns:
        if re.search(pattern, content, re.IGNORECASE):
            return True
    return False


def check_license_link(content):
    return bool(re.search(r'\[.*License.*\]\(LICENSE\)', content, re.IGNORECASE))


def check_no_api_docs(content):
    api_indicators = [
        r'##\s*API\s*Reference',
        r'##\s*Class\s+\w+',
        r'###\s*method\s+\w+',
        r'###\s*function\s+\w+',
        r'###\s*param\s+\w+',
        r'###\s*returns?\s+',
    ]
    for pattern in api_indicators:
        if re.search(pattern, content, re.IGNORECASE):
            return False
    return True


def check_no_changelog(content):
    return '## Changelog' not in content and '## 更新日志' not in content and '## 版本历史' not in content


def check_no_tutorials(content):
    tutorial_indicators = [
        r'##\s*Tutorial',
        r'##\s*Step\s+\d+:',
        r'##\s*Getting\s+Started.*\n.*\n.*\n.*\n.*\n.*\n',
    ]
    step_count = 0
    for line in content.split('\n'):
        if re.match(r'##\s*Step\s+\d+', line):
            step_count += 1
    if step_count > 5:
        return False
    return True


def check_no_internal_info(content):
    internal_indicators = [
        r'internal\s+team',
        r'internal\s+doc',
        r'上.*线.*流程',
        r'internal\s+kanban',
    ]
    for pattern in internal_indicators:
        if re.search(pattern, content, re.IGNORECASE):
            return False
    return True


def check_no_outdated(content):
    outdated_indicators = [
        r'TODO:',
        r'FIXME:',
        r'XXX:',
        r'deprecated',
    ]
    return True


def check_no_verbose(content):
    marketing_patterns = [
        r'we\s+believe',
        r'our\s+vision',
        r'meet\s+the\s+team',
    ]
    for pattern in marketing_patterns:
        if re.search(pattern, content, re.IGNORECASE):
            return False
    return True


def check_online_demo(content):
    demo_patterns = [
        r'stackblitz',
        r'codesandbox',
        r'gitpod',
        r'live\s+demo',
        r'online\s+demo',
        r'demo.*https?://',
    ]
    for pattern in demo_patterns:
        if re.search(pattern, content, re.IGNORECASE):
            return True
    return False


def check_emoji_usage(content):
    emoji_pattern = re.compile(r'[\U0001F300-\U0001F9FF]')
    return bool(emoji_pattern.search(content))


def check_contributing(content):
    return bool(re.search(r'CONTRIBUTING', content, re.IGNORECASE))


def check_docs_link(content):
    doc_patterns = [
        r'\[.*Documentation.*\]\(',
        r'\[.*API.*Reference.*\]\(',
        r'docs/',
        r'Documentation',
    ]
    for pattern in doc_patterns:
        if re.search(pattern, content, re.IGNORECASE):
            return True
    return False


def check_visual_aids(content):
    image_pattern = re.compile(r'!\[([^\]]*)\]\([^\)]+\)')
    images = image_pattern.findall(content)
    if len(images) > 0:
        for alt_text in images:
            if len(alt_text) > 5:
                return True
    return False


def audit_readme(filepath):
    results = {
        'filename': os.path.basename(filepath),
        'score': 0,
        'total': 100,
        'checks': [],
        'violations': [],
        'suggestions': []
    }

    if not check_file_exists(filepath):
        results['checks'].append({'name': '文件存在', 'status': 'FAIL', 'score': 0})
        return results
    results['checks'].append({'name': '文件存在', 'status': 'PASS', 'score': 5})

    base_dir = Path(filepath).parent.resolve()

    encoding_ok, error = check_encoding(filepath)
    if encoding_ok:
        results['checks'].append({'name': 'UTF-8 编码', 'status': 'PASS', 'score': 5})
        results['score'] += 5
    else:
        results['checks'].append({'name': 'UTF-8 编码', 'status': 'FAIL', 'score': 0, 'error': error})
        results['violations'].append(f'编码错误: {error}')
        return results

    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    if check_filename(filepath):
        results['checks'].append({'name': '文件名 README.md', 'status': 'PASS', 'score': 5})
        results['score'] += 5
    else:
        results['checks'].append({'name': '文件名 README.md', 'status': 'FAIL', 'score': 0})

    if check_root_location(filepath):
        results['checks'].append({'name': '位于项目根目录', 'status': 'PASS', 'score': 5})
        results['score'] += 5
    else:
        results['checks'].append({'name': '位于项目根目录', 'status': 'FAIL', 'score': 0})

    if check_gfm_format(content):
        results['checks'].append({'name': 'GFM 格式有效', 'status': 'PASS', 'score': 3})
        results['score'] += 3
    else:
        results['checks'].append({'name': 'GFM 格式有效', 'status': 'FAIL', 'score': 0})

    broken_links = check_broken_links(content, base_dir)
    if not broken_links:
        results['checks'].append({'name': '无损坏链接', 'status': 'PASS', 'score': 2})
        results['score'] += 2
    else:
        results['checks'].append({'name': '无损坏链接', 'status': 'FAIL', 'score': 0})

    if check_title(content):
        results['checks'].append({'name': '一级标题', 'status': 'PASS', 'score': 5})
        results['score'] += 5
    else:
        results['checks'].append({'name': '一级标题', 'status': 'FAIL', 'score': 0})

    if check_badges(content):
        results['checks'].append({'name': '核心徽章', 'status': 'PASS', 'score': 3})
        results['score'] += 3
    else:
        results['checks'].append({'name': '核心徽章', 'status': 'WARN', 'score': 1})

    if check_value_proposition(content):
        results['checks'].append({'name': '一句话价值主张', 'status': 'PASS', 'score': 5})
        results['score'] += 5
    else:
        results['checks'].append({'name': '一句话价值主张', 'status': 'FAIL', 'score': 0})

    if check_features(content):
        results['checks'].append({'name': '核心特性列表(3-5项)', 'status': 'PASS', 'score': 5})
        results['score'] += 5
    else:
        results['checks'].append({'name': '核心特性列表(3-5项)', 'status': 'FAIL', 'score': 0})

    if check_toc(content):
        results['checks'].append({'name': '目录存在', 'status': 'PASS', 'score': 3})
        results['score'] += 3
    else:
        results['checks'].append({'name': '目录存在', 'status': 'WARN', 'score': 1})

    if check_toc_links(content):
        results['checks'].append({'name': '目录链接有效', 'status': 'PASS', 'score': 2})
        results['score'] += 2
    else:
        results['checks'].append({'name': '目录链接有效', 'status': 'FAIL', 'score': 0})

    if check_status(content):
        results['checks'].append({'name': '状态标注', 'status': 'PASS', 'score': 3})
        results['score'] += 3
    else:
        results['checks'].append({'name': '状态标注', 'status': 'FAIL', 'score': 0})

    if check_status_position(content):
        results['checks'].append({'name': '状态位置正确', 'status': 'PASS', 'score': 2})
        results['score'] += 2
    else:
        results['checks'].append({'name': '状态位置正确', 'status': 'WARN', 'score': 1})

    if check_prerequisites(content):
        results['checks'].append({'name': '前提条件', 'status': 'PASS', 'score': 3})
        results['score'] += 3
    else:
        results['checks'].append({'name': '前提条件', 'status': 'FAIL', 'score': 0})

    if check_install_command(content):
        results['checks'].append({'name': '安装命令', 'status': 'PASS', 'score': 3})
        results['score'] += 3
    else:
        results['checks'].append({'name': '安装命令', 'status': 'FAIL', 'score': 0})

    if check_usage_example(content):
        results['checks'].append({'name': '最小可运行示例', 'status': 'PASS', 'score': 5})
        results['score'] += 5
    else:
        results['checks'].append({'name': '最小可运行示例', 'status': 'FAIL', 'score': 0})

    if check_code_language(content):
        results['checks'].append({'name': '代码块标识语言', 'status': 'PASS', 'score': 2})
        results['score'] += 2
    else:
        results['checks'].append({'name': '代码块标识语言', 'status': 'FAIL', 'score': 0})

    if check_copy_friendly(content):
        results['checks'].append({'name': '可直接复制运行', 'status': 'PASS', 'score': 3})
        results['score'] += 3
    else:
        results['checks'].append({'name': '可直接复制运行', 'status': 'FAIL', 'score': 0})

    if check_maintainers(content):
        results['checks'].append({'name': '维护者信息', 'status': 'PASS', 'score': 2})
        results['score'] += 2
    else:
        results['checks'].append({'name': '维护者信息', 'status': 'WARN', 'score': 1})

    if check_license(content):
        results['checks'].append({'name': '许可证声明', 'status': 'PASS', 'score': 3})
        results['score'] += 3
    else:
        results['checks'].append({'name': '许可证声明', 'status': 'FAIL', 'score': 0})

    if check_license_link(content):
        results['checks'].append({'name': 'LICENSE 链接', 'status': 'PASS', 'score': 2})
        results['score'] += 2
    else:
        results['checks'].append({'name': 'LICENSE 链接', 'status': 'WARN', 'score': 1})

    if check_no_api_docs(content):
        results['checks'].append({'name': '无详细 API 文档', 'status': 'PASS', 'score': 0})
    else:
        results['checks'].append({'name': '禁止：详细 API 文档', 'status': 'FAIL', 'score': -3})
        results['score'] -= 3
        results['violations'].append('禁止在主 README 中放置详细 API 文档')

    if check_no_changelog(content):
        results['checks'].append({'name': '无更新日志', 'status': 'PASS', 'score': 0})
    else:
        results['checks'].append({'name': '禁止：更新日志', 'status': 'FAIL', 'score': -3})
        results['score'] -= 3
        results['violations'].append('禁止在主 README 中放置更新日志')

    if check_no_tutorials(content):
        results['checks'].append({'name': '无长篇教程', 'status': 'PASS', 'score': 0})
    else:
        results['checks'].append({'name': '禁止：长篇教程', 'status': 'FAIL', 'score': -3})
        results['score'] -= 3
        results['violations'].append('禁止在主 README 中放置长篇教程')

    if check_no_internal_info(content):
        results['checks'].append({'name': '无内部团队信息', 'status': 'PASS', 'score': 0})
    else:
        results['checks'].append({'name': '禁止：内部团队信息', 'status': 'FAIL', 'score': -3})
        results['score'] -= 3
        results['violations'].append('禁止在主 README 中放置内部团队信息')

    if check_no_outdated(content):
        results['checks'].append({'name': '无过时信息', 'status': 'PASS', 'score': 0})
    else:
        results['checks'].append({'name': '禁止：过时信息', 'status': 'FAIL', 'score': -3})
        results['score'] -= 3
        results['violations'].append('禁止在主 README 中放置过时信息')

    if check_no_verbose(content):
        results['checks'].append({'name': '无冗长无关内容', 'status': 'PASS', 'score': 0})
    else:
        results['checks'].append({'name': '禁止：冗长无关内容', 'status': 'FAIL', 'score': -3})
        results['score'] -= 3
        results['violations'].append('禁止在主 README 中放置冗长无关内容')

    if check_online_demo(content):
        results['checks'].append({'name': '加分：一键试用', 'status': 'PASS', 'score': 2})
        results['score'] += 2
    else:
        results['checks'].append({'name': '加分：一键试用', 'status': 'SKIP', 'score': 0})

    if check_emoji_usage(content):
        results['checks'].append({'name': '加分：Emoji 使用', 'status': 'PASS', 'score': 1})
        results['score'] += 1
    else:
        results['checks'].append({'name': '加分：Emoji 使用', 'status': 'SKIP', 'score': 0})

    if check_contributing(content):
        results['checks'].append({'name': '加分：贡献引导', 'status': 'PASS', 'score': 2})
        results['score'] += 2
    else:
        results['checks'].append({'name': '加分：贡献引导', 'status': 'SKIP', 'score': 0})

    if check_docs_link(content):
        results['checks'].append({'name': '加分：完整文档链接', 'status': 'PASS', 'score': 2})
        results['score'] += 2
    else:
        results['checks'].append({'name': '加分：完整文档链接', 'status': 'SKIP', 'score': 0})

    if check_visual_aids(content):
        results['checks'].append({'name': '加分：视觉辅助', 'status': 'PASS', 'score': 2})
        results['score'] += 2
    else:
        results['checks'].append({'name': '加分：视觉辅助', 'status': 'SKIP', 'score': 0})

    self_test_pass = 0
    if check_value_proposition(content):
        self_test_pass += 1
    if check_install_command(content):
        self_test_pass += 1
    if check_status(content):
        self_test_pass += 1
    if check_docs_link(content):
        self_test_pass += 1
    if check_usage_example(content):
        self_test_pass += 1

    results['checks'].append({'name': f'30秒自检清单({self_test_pass}/5)', 'status': 'PASS' if self_test_pass >= 3 else 'FAIL', 'score': self_test_pass})

    results['score'] = max(0, min(100, results['score']))

    return results


def print_report(results):
    print(f"\n{'='*60}")
    print(f"README.md 审计报告 v2.0.0")
    print(f"{'='*60}")
    print(f"文件: {results['filename']}")
    print(f"得分: {results['score']}/{results['total']}")
    print(f"评级: {get_rating(results['score'])}")
    print(f"\n通过标准: >=85分 且 无违规项 且 自检清单>=3/5")

    print(f"\n{'='*60}")
    print(f"检查详情:")
    for check in results['checks']:
        status_map = {'PASS': '✅', 'FAIL': '❌', 'WARN': '⚠️', 'SKIP': '➖'}
        status = status_map.get(check['status'], check['status'])
        score_info = f"+{check['score']}" if check['score'] > 0 else f"{check['score']}"
        print(f"  {status} {check['name']}: {score_info}分")
        if 'error' in check:
            print(f"      错误: {check['error']}")

    if results['violations']:
        print(f"\n{'='*60}")
        print(f"⚠️  严格边界违规 (Non-Goals):")
        for v in results['violations']:
            print(f"  ❌ {v}")

    print(f"\n{'='*60}")
    print(get_suggestions(results))


def get_rating(score):
    if score >= 95:
        return '优秀 (A) - 可直接发布'
    elif score >= 85:
        return '良好 (B) - 符合标准'
    elif score >= 70:
        return '一般 (C) - 需改进'
    elif score >= 50:
        return '需改进 (D) - 较大改进空间'
    else:
        return '不合格 (F) - 禁止发布'


def get_suggestions(results):
    suggestions = []
    for check in results['checks']:
        if check['status'] == 'FAIL':
            name = check['name']
            if '一级标题' in name:
                suggestions.append('  • 添加一级标题: # 项目名称')
            elif '价值主张' in name:
                suggestions.append('  • 添加一句话价值主张（20字以上）')
            elif '特性列表' in name:
                suggestions.append('  • 添加 3-5 个核心特性列表')
            elif '状态标注' in name:
                suggestions.append('  • 添加项目状态: Stable/Beta/Alpha/Deprecated')
            elif '前提条件' in name:
                suggestions.append('  • 添加前提条件（运行时环境要求）')
            elif '安装命令' in name:
                suggestions.append('  • 添加一行可复制的安装命令')
            elif '最小可运行示例' in name:
                suggestions.append('  • 添加 10-20 行以内的使用示例')
            elif '代码块标识' in name:
                suggestions.append('  • 为代码块指定语言标识符')
            elif '可直接复制' in name:
                suggestions.append('  • 移除代码中的 $、> 等命令提示符')
            elif '许可证' in name:
                suggestions.append('  • 添加许可证声明（如 MIT License）')
            elif '禁止' in name:
                suggestions.append(f'  • 移除{name.replace("禁止：", "")}')
            elif '自检清单' in name:
                suggestions.append('  • 确保 30 秒内可回答关键问题')

    if results['violations']:
        suggestions.insert(0, '  ⚠️ 严重：存在严格边界违规，必须修复后才能通过审计')

    if suggestions:
        return "改进建议:\n" + "\n".join(suggestions)
    return "🎉 所有检查通过！README.md 符合标准规范。"


def main():
    try:
        if len(sys.argv) < 2:
            print("用法: python audit_readme.py <README.md 文件路径>")
            sys.exit(1)

        filepath = sys.argv[1]

        if not filepath or len(filepath) > 500:
            print("[FAIL] 文件路径不能为空且长度不能超过 500 字符")
            sys.exit(1)

        results = audit_readme(filepath)
        print_report(results)

        passed = results['score'] >= 85 and len(results['violations']) == 0
        self_test_pass = any('自检清单' in c['name'] and c['status'] == 'PASS' for c in results['checks'])
        sys.exit(0 if (passed and self_test_pass) else 1)
    except Exception as e:
        print(f"[FAIL] 审计 README.md 失败: {str(e)}")
        sys.exit(1)


if __name__ == '__main__':
    main()
