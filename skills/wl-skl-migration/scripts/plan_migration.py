#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
迁移计划生成脚本
根据审计报告生成分批迁移计划
跨平台支持：Windows、Linux、macOS
"""

import sys
import argparse
import json
from pathlib import Path
from datetime import datetime

# 设置控制台编码为 UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

def parse_audit_report(report_path):
    """解析审计报告，提取违规信息"""
    report_path = Path(report_path)
    if not report_path.exists():
        print(f"错误: 审计报告不存在: {report_path}")
        return None
    
    content = report_path.read_text(encoding='utf-8')
    violations = []
    
    # 简单解析 Markdown 报告中的违规项
    lines = content.splitlines()
    for line in lines:
        if line.startswith('- ') and ('❌' in line or '🔴' in line or '🟡' in line):
            # 提取优先级
            if '❌' in line:
                priority = 'P0'
            elif '🔴' in line:
                priority = 'P1'
            elif '🟡' in line:
                priority = 'P2'
            else:
                priority = 'P2'
            
            # 提取类别和路径
            parts = line.split(':')
            if len(parts) >= 2:
                category = parts[0].strip().replace('- ❌ ', '').replace('- 🔴 ', '').replace('- 🟡 ', '').strip()
                path_part = parts[1].strip()
                # 提取反引号中的路径
                if '`' in path_part:
                    path = path_part.split('`')[1]
                else:
                    path = path_part
                violations.append({
                    'priority': priority,
                    'category': category,
                    'path': path
                })
    
    return violations

def generate_migration_plan(violations, batch_size=5):
    """生成分批迁移计划"""
    if not violations:
        return []
    
    # 按优先级排序
    priority_order = {'P0': 0, 'P1': 1, 'P2': 2}
    sorted_violations = sorted(violations, key=lambda x: priority_order[x['priority']])
    
    # 分批
    batches = []
    current_batch = []
    current_priority = None
    
    for violation in sorted_violations:
        # 如果优先级变化或达到批次大小，新建批次
        if current_priority != violation['priority'] or len(current_batch) >= batch_size:
            if current_batch:
                batches.append(current_batch)
            current_batch = []
            current_priority = violation['priority']
        
        current_batch.append(violation)
    
    if current_batch:
        batches.append(current_batch)
    
    return batches

def print_migration_plan(batches):
    """打印迁移计划"""
    if not batches:
        print("✅ 没有需要迁移的违规项")
        return
    
    print("=" * 60)
    print("迁移计划")
    print("=" * 60)
    print(f"\n总批次数: {len(batches)}")
    print(f"总违规数: {sum(len(b) for b in batches)}")
    
    for i, batch in enumerate(batches, 1):
        priority = batch[0]['priority']
        print(f"\n--- 批次 {i} (优先级 {priority}) ---")
        print(f"违规数: {len(batch)}")
        for j, violation in enumerate(batch, 1):
            print(f"  {j}. [{violation['category']}] {violation['path']}")
        print(f"  预计时间: 30-60 分钟")

def save_migration_plan(batches, output_path):
    """保存迁移计划到文件"""
    plan = {
        'generated_at': datetime.now().isoformat(),
        'total_batches': len(batches),
        'total_violations': sum(len(b) for b in batches),
        'batches': []
    }
    
    for i, batch in enumerate(batches, 1):
        plan['batches'].append({
            'batch_number': i,
            'priority': batch[0]['priority'],
            'violations': batch,
            'estimated_time_minutes': 30
        })
    
    output_file = Path(output_path)
    output_file.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f"\n迁移计划已保存到: {output_file}")

def main():
    parser = argparse.ArgumentParser(description="根据审计报告生成迁移计划")
    parser.add_argument("--report", required=True, help="审计报告路径")
    parser.add_argument("--batch-size", type=int, default=5, help="每批处理的违规数量")
    parser.add_argument("--output", help="计划输出路径（可选）")
    
    args = parser.parse_args()
    
    # 解析审计报告
    violations = parse_audit_report(args.report)
    if violations is None:
        sys.exit(1)
    
    if not violations:
        print("✅ 审计报告中没有违规项")
        sys.exit(0)
    
    # 生成迁移计划
    batches = generate_migration_plan(violations, args.batch_size)
    
    # 输出计划
    print_migration_plan(batches)
    
    # 保存计划
    if args.output:
        save_migration_plan(batches, args.output)
    
    sys.exit(0)

if __name__ == "__main__":
    main()