#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
知识活性注入工具
扫描 knowledge/ 目录，根据任务关键词匹配 tags，输出可注入 LLM 上下文的知识摘要。
跨平台支持：Windows、Linux、macOS（纯 Python 标准库，无第三方依赖）
"""

import sys
import argparse
import re
from pathlib import Path

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')


def parse_frontmatter(content):
    """解析 YAML frontmatter，提取 tags"""
    if not content.startswith('---'):
        return {}
    end = content.find('---', 3)
    if end == -1:
        return {}
    header = content[3:end].strip()
    tags = []
    for line in header.split('\n'):
        line = line.strip()
        if line.startswith('tags:'):
            tag_str = line[5:].strip()
            # support both [tag1, tag2] and [tag1, tag2] formats
            tag_str = tag_str.strip('[]').strip()
            tags = [t.strip().strip("'").strip('"') for t in tag_str.split(',') if t.strip()]
    return {'tags': tags}


def find_knowledge_base(knowledge_dir):
    """从 knowledge/ 目录起始，向上查找项目根（包含 AGENTS.md 的目录）"""
    knowledge_dir = Path(knowledge_dir).resolve()
    
    # Check if this is actually a knowledge directory
    if not (knowledge_dir / '..' / 'AGENTS.md').exists():
        # Try to find project root
        for parent in knowledge_dir.parents:
            if (parent / 'AGENTS.md').exists():
                return parent / 'knowledge'
    
    if (knowledge_dir / 'AGENTS.md').exists():
        return knowledge_dir / 'knowledge'
    
    return knowledge_dir


def inject_knowledge(knowledge_path, keywords, max_results=5, max_lines_per_file=15):
    """
    根据关键词在 knowledge/ 中检索匹配的知识文档，返回结构化摘要。
    
    Args:
        knowledge_path: knowledge/ 目录路径
        keywords: 关键词列表
        max_results: 最大返回文档数
        max_lines_per_file: 每篇文档最大摘要行数
    
    Returns:
        结构化的知识上下文文本
    """
    knowledge_dir = Path(knowledge_path)
    if not knowledge_dir.exists() or not knowledge_dir.is_dir():
        return f"# 知识检索结果\n\n知识目录不存在: {knowledge_path}\n"
    
    # Normalize keywords: split any combined keywords on spaces
    expanded = set()
    for k in keywords:
        for sub in k.split():
            sub = sub.strip().lower()
            if sub:
                expanded.add(sub)
    kw_lower = expanded
    if not kw_lower:
        return "# 知识检索结果\n\n未提供关键词，跳过知识检索。\n"
    
    matches = []
    
    for md_file in sorted(knowledge_dir.rglob('*.md')):
        try:
            content = md_file.read_text(encoding='utf-8', errors='replace')
        except Exception:
            continue
        
        # Parse frontmatter tags
        meta = parse_frontmatter(content)
        file_tags = [t.lower() for t in meta.get('tags', [])]
        
        # Also derive tags from path
        rel_path = str(md_file.relative_to(knowledge_dir)).lower()
        path_parts = set(rel_path.replace('\\', '/').replace('-', ' ').replace('_', ' ').split('/'))
        
        # Score relevance: tag match + path match
        score = 0
        matched_kw = set()
        for kw in kw_lower:
            if kw in file_tags:
                score += 3
                matched_kw.add(kw)
            if kw in rel_path:
                score += 1
                matched_kw.add(kw)
            # Check filename
            if kw in md_file.stem.lower():
                score += 1
        
        if score > 0:
            # Extract summary (first meaningful lines after frontmatter)
            lines = content.split('\n')
            summary_lines = []
            in_frontmatter = content.startswith('---')
            skip = in_frontmatter
            line_count = 0
            
            for line in lines:
                if skip:
                    if line.strip() == '---':
                        skip = False
                    continue
                if line.strip() and not line.startswith('#'):
                    summary_lines.append(line.strip()[:200])
                    line_count += 1
                    if line_count >= max_lines_per_file:
                        break
            
            # Get title
            title_line = ''
            for line in lines:
                if line.startswith('# ') and not line.startswith('##'):
                    title_line = line[2:].strip()
                    break
            
            matches.append({
                'path': rel_path,
                'title': title_line or md_file.stem,
                'tags': file_tags,
                'score': score,
                'summary': ' '.join(summary_lines) if summary_lines else '(无摘要)',
            })
    
    # Sort by score
    matches.sort(key=lambda x: -x['score'])
    matches = matches[:max_results]
    
    # Build output
    output = []
    output.append(f"# 知识检索结果")
    output.append(f"")
    output.append(f"**检索关键词**: {', '.join(sorted(kw_lower))}")
    output.append(f"**匹配文档数**: {len(matches)}/{sum(1 for _ in knowledge_dir.rglob('*.md'))}")
    output.append(f"")
    
    if not matches:
        output.append(f"未找到匹配的知识文档。")
    else:
        for i, m in enumerate(matches, 1):
            output.append(f"## [{i}] {m['title']}")
            output.append(f"")
            output.append(f"- **路径**: `{m['path']}`")
            output.append(f"- **标签**: [{', '.join(m['tags'])}]")
            output.append(f"- **匹配分**: {m['score']}")
            output.append(f"")
            output.append(m['summary'])
            output.append(f"")
    
    return '\n'.join(output)


def main():
    parser = argparse.ArgumentParser(
        description="知识活性注入工具 — 根据关键词从 knowledge/ 检索相关知识",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python scripts/inject_knowledge.py --keywords "cpp streaming"
  python scripts/inject_knowledge.py --keywords "srs rtmp" --max-results 3
  python scripts/inject_knowledge.py --keywords "python memory" --max-lines 10
        """
    )
    parser.add_argument('--knowledge-dir', default=None,
                        help='knowledge/ 目录路径（默认自动查找）')
    parser.add_argument('--keywords', required=True, nargs='+',
                        help='检索关键词（如 cpp streaming rtmp）')
    parser.add_argument('--max-results', type=int, default=5,
                        help='最大返回文档数（默认 5）')
    parser.add_argument('--max-lines', type=int, default=15,
                        help='每篇文档最大摘要行数（默认 15）')
    
    args = parser.parse_args()
    
    # Determine knowledge directory
    if args.knowledge_dir:
        kd = Path(args.knowledge_dir)
    else:
        # Auto-detect from script location
        script_dir = Path(__file__).resolve().parent
        # compliance-checker is at skills/00-wl-skl-compliance-checker/scripts/
        # knowledge is at project-root/knowledge/
        for parent in script_dir.parents:
            if (parent / 'knowledge').exists() and (parent / 'AGENTS.md').exists():
                kd = parent / 'knowledge'
                break
        else:
            kd = script_dir / '..' / '..' / '..' / 'knowledge'
    
    result = inject_knowledge(kd, args.keywords, args.max_results, args.max_lines)
    print(result)
    
    # Exit with match count
    match_count = result.count('## [')
    sys.exit(0 if match_count > 0 else 1)


if __name__ == '__main__':
    main()
