#!/usr/bin/env python3
"""
Skill Fixer - LNS Skill 修复器
自动修复缺失的强制文件夹和辅助文件
遵循 skill-protocol.md 规范
"""

import os
import argparse
import subprocess
import sys
from pathlib import Path
from datetime import datetime

# 强制文件夹结构
REQUIRED_DIRECTORIES = [
    'scripts',
    'references',
    'assets/data',
    'assets/examples'
]

# 目录 README 模板
DIRECTORY_README_TEMPLATE = """# {directory_name}

## 说明
{description}

## 用途
{purpose}

## 注意
此文件夹为强制创建，即使不使用也必须存在。
"""

# 目录说明映射
DIRECTORY_DESCRIPTIONS = {
    'scripts': ('脚本目录', '存放 Agent 调用的工具脚本和自动化程序'),
    'references': ('参考资料目录', '存放标准、指南、API 文档等参考材料'),
    'data': ('数据目录', '存放运行时数据、配置文件和输出结果'),
    'examples': ('示例目录', '存放使用示例、样例文件和模板')
}


def fix_directories(skill_path, skill_name):
    """修复缺失的文件夹和 README"""
    fixed_dirs = []
    
    for dir_path in REQUIRED_DIRECTORIES:
        full_path = skill_path / dir_path
        
        if not full_path.exists():
            full_path.mkdir(parents=True, exist_ok=True)
            fixed_dirs.append(dir_path)
            
            # 创建目录 README
            readme_path = full_path / "README.md"
            dir_name = dir_path.split('/')[-1]
            desc, purpose = DIRECTORY_DESCRIPTIONS.get(
                dir_name, 
                ('目录', '存放相关文件')
            )
            
            with open(readme_path, 'w', encoding='utf-8') as f:
                f.write(DIRECTORY_README_TEMPLATE.format(
                    directory_name=dir_name,
                    description=desc,
                    purpose=purpose
                ))
        else:
            # 检查 README 是否存在
            readme_path = full_path / "README.md"
            if not readme_path.exists():
                dir_name = dir_path.split('/')[-1]
                desc, purpose = DIRECTORY_DESCRIPTIONS.get(
                    dir_name, 
                    ('目录', '存放相关文件')
                )
                
                with open(readme_path, 'w', encoding='utf-8') as f:
                    f.write(DIRECTORY_README_TEMPLATE.format(
                        directory_name=dir_name,
                        description=desc,
                        purpose=purpose
                    ))
                fixed_dirs.append(f"{dir_path}/README.md")
    
    return fixed_dirs


def fix_skill(skill_path, dry_run=False):
    """
    修复 Skill 结构
    
    Args:
        skill_path: Skill 路径
        dry_run: 仅检查，不实际修复
    """
    skill_path = Path(skill_path)
    skill_name = skill_path.name
    
    if not skill_path.exists():
        print(f"❌ Error: Skill 路径不存在: {skill_path}")
        return False
    
    print(f"🔧 开始修复 Skill: {skill_name}")
    print(f"📁 路径: {skill_path.absolute()}")
    
    if dry_run:
        print("\n⚠️  干运行模式 - 仅检查，不实际修复\n")
    
    # 1. 检查并修复文件夹
    print("📂 检查文件夹...")
    missing_dirs = []
    missing_readmes = []
    
    for dir_path in REQUIRED_DIRECTORIES:
        full_path = skill_path / dir_path
        if not full_path.exists():
            missing_dirs.append(dir_path)
        elif not (full_path / "README.md").exists():
            missing_readmes.append(f"{dir_path}/README.md")
    
    if missing_dirs:
        print(f"  发现 {len(missing_dirs)} 个缺失文件夹:")
        for d in missing_dirs:
            print(f"    - {d}/")
    
    if missing_readmes:
        print(f"  发现 {len(missing_readmes)} 个缺失 README:")
        for r in missing_readmes:
            print(f"    - {r}")
    
    if not missing_dirs and not missing_readmes:
        print("  ✅ 所有文件夹和 README 已存在")
    
    if not dry_run and (missing_dirs or missing_readmes):
        fixed = fix_directories(skill_path, skill_name)
        print(f"\n  ✅ 已修复 {len(fixed)} 项")
    
    # 2. 生成报告
    print("\n" + "="*60)
    if dry_run:
        print(f"📊 干运行报告: {skill_name}")
        print("="*60)
        total_missing = len(missing_dirs) + len(missing_readmes)
        if total_missing > 0:
            print(f"\n⚠️  发现 {total_missing} 个问题")
            print(f"👉 运行以下命令进行修复:")
            print(f"   python scripts/fix_skill.py --target {skill_path}")
        else:
            print(f"\n✅ Skill '{skill_name}' 结构完整，无需修复！")
    else:
        print(f"📊 修复报告: {skill_name}")
        print("="*60)
        total_fixed = len(missing_dirs) + len(missing_readmes)
        if total_fixed > 0:
            print(f"\n✅ 修复完成！共修复 {total_fixed} 项:")
            if missing_dirs:
                print(f"  - 文件夹: {len(missing_dirs)} 个")
            if missing_readmes:
                print(f"  - README: {len(missing_readmes)} 个")
        else:
            print(f"\n✅ Skill '{skill_name}' 结构完整，无需修复！")
    
    # 3. 执行测试（如果存在测试脚本）
    if not dry_run:
        print("\n🧪 执行测试...")
        test_scripts = list(skill_path.glob("scripts/test_*.py"))
        if test_scripts:
            print(f"  发现 {len(test_scripts)} 个测试脚本:")
            for test_script in test_scripts:
                print(f"    - {test_script.name}")
                
                # 执行测试脚本
                cmd = [sys.executable, str(test_script)]
                result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
                
                if result.returncode == 0:
                    print(f"    ✅ {test_script.name} 测试通过")
                else:
                    print(f"    ❌ {test_script.name} 测试失败")
                    print(f"      错误: {result.stderr}")
        else:
            print("  未找到测试脚本，建议添加 test_*.py 测试脚本")
    
    return True


def batch_fix(target_dir, dry_run=False):
    """批量修复目录下的所有 Skill"""
    target_path = Path(target_dir)
    
    if not target_path.exists():
        print(f"❌ Error: 目录不存在: {target_path}")
        return False
    
    print(f"🔧 批量修复模式")
    print(f"📁 目标目录: {target_path.absolute()}")
    print("="*60)
    
    # 查找所有可能的 Skill 目录
    skill_dirs = []
    for item in target_path.iterdir():
        if item.is_dir() and not item.name.startswith('.'):
            # 检查是否包含 SKILL.md
            if (item / "SKILL.md").exists():
                skill_dirs.append(item)
    
    if not skill_dirs:
        print(f"\n⚠️  未找到任何 Skill 目录")
        return False
    
    print(f"\n发现 {len(skill_dirs)} 个 Skill:")
    for i, skill_dir in enumerate(skill_dirs, 1):
        print(f"  {i}. {skill_dir.name}")
    
    print("\n" + "="*60)
    
    # 逐个修复
    fixed_count = 0
    for skill_dir in skill_dirs:
        print(f"\n{'='*60}")
        result = fix_skill(skill_dir, dry_run=dry_run)
        if result:
            fixed_count += 1
    
    print(f"\n{'='*60}")
    print(f"📊 批量修复完成: {fixed_count}/{len(skill_dirs)} 个 Skill 处理成功")
    
    return True


def main():
    parser = argparse.ArgumentParser(
        description='LNS Skill Fixer - 修复缺失的强制文件夹和辅助文件'
    )
    parser.add_argument(
        '--target', '-t',
        required=True,
        help='Skill 路径或目录'
    )
    parser.add_argument(
        '--dry-run', '-d',
        action='store_true',
        help='干运行模式（仅检查，不修复）'
    )
    parser.add_argument(
        '--batch', '-b',
        action='store_true',
        help='批量模式（修复目录下所有 Skill）'
    )
    
    args = parser.parse_args()
    
    if args.batch:
        success = batch_fix(args.target, dry_run=args.dry_run)
    else:
        success = fix_skill(args.target, dry_run=args.dry_run)
    
    return 0 if success else 1


if __name__ == '__main__':
    exit(main())
