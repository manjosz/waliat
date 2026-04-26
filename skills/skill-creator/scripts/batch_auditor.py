#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Batch Skill Auditor（组织增强版）
批量审计目录下所有 Skill，生成汇总报告
高度跨平台支持：Windows、Linux、macOS
"""

import os
import sys
import argparse
import subprocess
import platform
from pathlib import Path
from datetime import datetime

# 平台检测
PLATFORM = platform.system()
IS_WINDOWS = PLATFORM == "Windows"
IS_LINUX = PLATFORM == "Linux"
IS_MACOS = PLATFORM == "Darwin"

# 设置控制台编码为 UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

def batch_audit(skills_dir):
    skills_dir = Path(skills_dir).resolve()
    
    if not skills_dir.exists():
        print(f"❌ 目录不存在: {skills_dir}")
        return 1
    
    # 查找所有 Skill 目录
    skill_dirs = []
    for item in skills_dir.iterdir():
        if item.is_dir() and (item / "SKILL.md").exists():
            skill_dirs.append(item)
    
    if not skill_dirs:
        print("❌ 未找到任何 Skill 目录")
        return 1
    
    print(f"🔍 发现 {len(skill_dirs)} 个 Skill，开始批量审计...")
    
    audit_results = []
    total_score = 0
    passed_count = 0
    failed_count = 0
    
    for skill_dir in sorted(skill_dirs):
        print(f"\n{'='*60}")
        print(f"审计: {skill_dir.name}")
        print('='*60)
        
        cmd = [sys.executable, str(Path(__file__).parent / "audit_engine.py"), "--target", str(skill_dir)]
        result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
        
        print(result.stdout)
        if result.stderr:
            print(result.stderr)
        
        # 解析得分
        score = 0
        for line in result.stdout.split('\n'):
            if '最终得分:' in line:
                match = __import__('re').search(r'(\d+)/100', line)
                if match:
                    score = int(match.group(1))
                    break
        
        audit_results.append({
            'name': skill_dir.name,
            'score': score,
            'passed': score == 100 and result.returncode == 0
        })
        
        total_score += score
        if score == 100 and result.returncode == 0:
            passed_count += 1
        else:
            failed_count += 1
    
    # 生成汇总报告
    print("\n" + "="*70)
    print("📊 批量审计汇总报告")
    print("="*70)
    
    print(f"\n审计时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"审计目录: {skills_dir}")
    print(f"协议版本: 组织增强版")
    print(f"\n技能总数: {len(skill_dirs)}")
    print(f"✅ 通过（100/100）: {passed_count}")
    print(f"❌ 未通过: {failed_count}")
    
    if skill_dirs:
        avg_score = total_score // len(skill_dirs)
        print(f"\n平均分: {avg_score}/100")
    
    print("\n📋 详细结果:")
    for result in audit_results:
        status = "✅" if result['passed'] else "❌"
        print(f"  {status} {result['name']}: {result['score']}/100")
    
    # 生成报告文件
    report_path = skills_dir / f"batch_audit_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write("# 批量审计汇总报告\n\n")
        f.write(f"**审计时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"**审计目录**: {skills_dir}\n")
        f.write(f"**协议版本**: 组织增强版\n\n")
        f.write("## 汇总统计\n\n")
        f.write(f"- 技能总数: {len(skill_dirs)}\n")
        f.write(f"- ✅ 通过（100/100）: {passed_count}\n")
        f.write(f"- ❌ 未通过: {failed_count}\n")
        if skill_dirs:
            f.write(f"- 平均分: {avg_score}/100\n\n")
        
        f.write("## 详细结果\n\n")
        f.write("| Skill | 得分 | 状态 |\n")
        f.write("|-------|------|------|\n")
        for result in audit_results:
            status = "✅ 通过" if result['passed'] else "❌ 未通过"
            f.write(f"| {result['name']} | {result['score']}/100 | {status} |\n")
    
    print(f"\n📝 汇总报告已保存: {report_path}")
    
    return 0 if failed_count == 0 else 1

def main():
    parser = argparse.ArgumentParser(description="批量审计目录下所有 Skill")
    parser.add_argument("--target", required=True, help="包含 Skill 的目录路径")
    args = parser.parse_args()
    
    exit_code = batch_audit(args.target)
    sys.exit(exit_code)

if __name__ == "__main__":
    main()