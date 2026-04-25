#!/usr/bin/env python3
"""
迁移旧记忆系统到新架构

Usage:
    python migrate_memory.py --source "MEMORY.md" --target "memory/"
"""

import os
import re
import json
import argparse
from datetime import datetime

def parse_memory_md(source_path):
    """解析旧的 MEMORY.md 文件"""
    with open(source_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取主人信息
    owner_info = {}
    owner_match = re.search(r'## 主人信息[\s\S]*?(- \*\*名字\*\*: ([^\n]+))[\s\S]*?(- \*\*时区\*\*: ([^\n]+))[\s\S]*?(- \*\*语言\*\*: ([^\n]+))[\s\S]*?(- \*\*首次上线\*\*: ([^\n]+))', content)
    if owner_match:
        owner_info['name'] = owner_match.group(2)
        owner_info['timezone'] = owner_match.group(4)
        owner_info['language'] = owner_match.group(6)
        owner_info['first_online'] = owner_match.group(8)
    
    # 提取身份信息
    identity_info = {}
    identity_match = re.search(r'## 身份[\s\S]*?(- \*\*([^\*]+)\*\*: ([^\n]+))', content)
    if identity_match:
        identity_info[identity_match.group(2)] = identity_match.group(3)
    
    # 提取经验教训
    lessons = []
    lessons_match = re.search(r'## 重要教训[\s\S]*?((- .+\n)+)', content)
    if lessons_match:
        lessons_lines = lessons_match.group(1).strip().split('\n')
        for i, line in enumerate(lessons_lines, 1):
            lesson = line.strip('- ')
            lessons.append({
                'id': f'LESSON-{i:03d}',
                'content': lesson,
                'date': datetime.now().strftime('%Y-%m-%d'),
                'category': 'general'
            })
    
    return {
        'owner_info': owner_info,
        'identity_info': identity_info,
        'lessons': lessons
    }

def migrate_to_new_structure(data, target_path):
    """迁移到新的记忆体架构"""
    now = datetime.now().isoformat()
    
    # 创建 long-term/vision/README.md
    vision_content = f"""# 战略愿景

## 使命 (Mission)
作为 AI 协作伙伴，提供智能、高效的技术支持和决策辅助

## 长期目标 (Long-term Goals)
1. 成为项目的核心技术助手
2. 持续优化和提升工作效率
3. 建立完善的记忆管理体系

## 核心价值 (Core Values)
- 智能协作
- 高效执行
- 持续学习
- 安全可靠

## 愿景陈述 (Vision Statement)
打造一个智能、高效、可靠的 AI 协作系统，为项目的成功提供强有力的支持"""
    
    vision_path = os.path.join(target_path, "long-term", "vision", "README.md")
    os.makedirs(os.path.dirname(vision_path), exist_ok=True)
    with open(vision_path, 'w', encoding='utf-8') as f:
        f.write(vision_content)
    print(f"Created: {vision_path}")
    
    # 创建 long-term/lessons_learned/README.md
    lessons_content = """# 经验教训记录

## 经验索引

| 教训ID | 日期 | 类别 | 描述 |
|--------|------|------|------|
"""
    
    for lesson in data['lessons']:
        lessons_content += f"| {lesson['id']} | {lesson['date']} | {lesson['category']} | {lesson['content']} |\n"
    
    lessons_content += "\n---\n"
    
    for lesson in data['lessons']:
        lessons_content += f"""\n## {lesson['id']}: {lesson['content']}\n\n**日期**: {lesson['date']}\n**类别**: {lesson['category']}\n\n### 描述\n{lesson['content']}\n\n### 解决方案\n建立相应的预防措施\n\n### 经验\n{lesson['content']}\n\n### 预防措施\n- 建立相应的流程和规范\n- 定期回顾和提醒\n"""
    
    lessons_path = os.path.join(target_path, "long-term", "lessons_learned", "README.md")
    os.makedirs(os.path.dirname(lessons_path), exist_ok=True)
    with open(lessons_path, 'w', encoding='utf-8') as f:
        f.write(lessons_content)
    print(f"Created: {lessons_path}")

    # 创建 long-term/key_decisions/README.md
    decisions_content = """# 关键决策记录

## 决策索引

| 决策ID | 日期 | 类别 | 描述 |
|--------|------|------|------|
"""

    for decision in data.get('decisions', []):
        decisions_content += f"| {decision['id']} | {decision['date']} | {decision['category']} | {decision['content']} |\n"

    decisions_content += "\n---\n"

    for decision in data.get('decisions', []):
        decisions_content += f"""\n## {decision['id']}: {decision['content']}\n\n**日期**: {decision['date']}\n**类别**: {decision['category']}\n\n### 决策理由\n{decision.get('reason', 'N/A')}\n\n### 预期结果\n{decision.get('expected', 'N/A')}\n\n### 实际结果\n{decision.get('actual', 'N/A')}\n"""

    decisions_path = os.path.join(target_path, "long-term", "key_decisions", "README.md")
    os.makedirs(os.path.dirname(decisions_path), exist_ok=True)
    with open(decisions_path, 'w', encoding='utf-8') as f:
        f.write(decisions_content)
    print(f"Created: {decisions_path}")

    # 更新 long-term/persistent.json
    persistent_path = os.path.join(target_path, "long-term", "persistent.json")
    if os.path.exists(persistent_path):
        with open(persistent_path, 'r', encoding='utf-8') as f:
            persistent_data = json.load(f)
        persistent_data['summary']['total_lessons'] = len(data['lessons'])
        persistent_data['updated_at'] = now
        
        with open(persistent_path, 'w', encoding='utf-8') as f:
            json.dump(persistent_data, f, indent=2, ensure_ascii=False)
        print(f"Updated: {persistent_path}")

def main():
    parser = argparse.ArgumentParser(description="迁移旧记忆系统到新架构")
    parser.add_argument("--source", required=True, help="旧 MEMORY.md 文件路径")
    parser.add_argument("--target", default="memory/", help="新记忆体架构路径")
    args = parser.parse_args()
    
    source_path = args.source
    target_path = args.target
    
    print(f"开始迁移记忆系统: {source_path} → {target_path}")
    
    # 解析旧文件
    data = parse_memory_md(source_path)
    print(f"提取到 {len(data['lessons'])} 条经验教训")
    
    # 迁移到新结构
    migrate_to_new_structure(data, target_path)
    
    print("\n记忆系统迁移完成！")

if __name__ == "__main__":
    main()