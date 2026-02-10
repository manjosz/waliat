"""
目录结构验证脚本
功能：验证目录结构是否符合SoloPark规范（根目录英文，分类目录中文）
动机（Motivation）: 确保SoloPark项目目录结构符合预定义的规范，避免结构不一致问题
核心能力（Capabilities）: 验证目录命名规范，检查层级深度，生成合规性报告
解决痛点（Problem Solved）: 自动化验证目录结构合规性，减少人工检查的工作量
能力边界（Out of Scope）: 不修改目录结构，仅进行验证和报告
触发时机（When It Should Be Invoked）: 当需要验证目录结构是否符合SoloPark规范时使用
"""

import os
import sys
from pathlib import Path
import re

def validate_root_directory(directory_path):
    """
    验证根目录是否为英文命名
    """
    root_name = Path(directory_path).name
    # 检查是否只包含英文字母、数字、连字符和下划线
    if re.match(r'^[a-zA-Z0-9_-]+$', root_name):
        return True, f"根目录 '{root_name}' 使用英文命名，符合规范"
    else:
        return False, f"根目录 '{root_name}' 包含非英文字符，不符合规范"

def validate_subdirectories(directory_path):
    """
    验证子目录是否为中文命名
    """
    invalid_dirs = []
    valid_dirs = []
    
    dir_path = Path(directory_path)
    if not dir_path.exists() or not dir_path.is_dir():
        return [], ["指定路径不存在或不是目录"]
    
    for item in dir_path.iterdir():
        if item.is_dir():
            dir_name = item.name
            # 检查目录名是否包含中文字符
            if re.search(r'[\u4e00-\u9fff]', dir_name):
                valid_dirs.append(f"子目录 '{dir_name}' 使用中文命名，符合规范")
            else:
                invalid_dirs.append(f"子目录 '{dir_name}' 未使用中文命名，不符合规范")
    
    return invalid_dirs, valid_dirs

def check_directory_depth(directory_path, max_depth=4):
    """
    检查目录层级深度是否超过限制
    """
    exceeded_paths = []
    
    def scan_depth(current_path, current_depth, base_path):
        if current_depth > max_depth:
            # 计算相对于基础路径的深度
            rel_path = current_path.relative_to(base_path)
            exceeded_paths.append(f"路径 '{rel_path}' 超过最大深度{max_depth}层")
        
        if current_depth <= max_depth and current_path.is_dir():
            for item in current_path.iterdir():
                if item.is_dir():
                    scan_depth(item, current_depth + 1, base_path)
    
    base_path = Path(directory_path)
    if base_path.exists() and base_path.is_dir():
        scan_depth(base_path, 1, base_path)
    
    return exceeded_paths

def validate_structure(target_path):
    """
    执行完整的目录结构验证
    """
    print(f"开始验证目录结构: {target_path}")
    print("="*60)
    
    # 验证根目录
    root_valid, root_msg = validate_root_directory(target_path)
    print(root_msg)
    
    # 验证子目录
    invalid_subdirs, valid_subdirs = validate_subdirectories(target_path)
    
    print("\n子目录验证结果:")
    for msg in valid_subdirs:
        print(f"  ✓ {msg}")
    
    for msg in invalid_subdirs:
        print(f"  ✗ {msg}")
    
    # 检查目录深度
    depth_issues = check_directory_depth(target_path)
    
    if depth_issues:
        print("\n目录深度问题:")
        for issue in depth_issues:
            print(f"  ✗ {issue}")
    else:
        print("\n✓ 目录深度符合规范（不超过4层）")
    
    # 生成总体评估
    print("\n" + "="*60)
    print("总体评估:")
    
    total_checks = 1 + len(valid_subdirs) + len(invalid_subdirs) + (1 if not depth_issues else len(depth_issues))
    passed_checks = (1 if root_valid else 0) + len(valid_subdirs) + (1 if not depth_issues else len(depth_issues))
    
    if invalid_subdirs or not root_valid or depth_issues:
        print(f"✗ 结构验证失败！通过 {passed_checks}/{total_checks} 项检查")
        
        print("\n需要修正的问题:")
        if not root_valid:
            print("  • 根目录需要使用英文命名")
        for issue in invalid_subdirs:
            print(f"  • {issue.split('，')[0]}")  # 只显示问题部分
        for issue in depth_issues:
            print(f"  • {issue}")
    else:
        print(f"✓ 目录结构完全符合SoloPark规范！通过全部 {total_checks} 项检查")
    
    return not (invalid_subdirs or not root_valid or depth_issues)

def main():
    print("SoloPark 目录结构验证工具")
    print("验证目录结构是否符合根目录英文、分类目录中文的规范")
    print("="*60)
    
    if len(sys.argv) != 2:
        print("用法: python validate-structure.py <目标路径>")
        print("示例: python validate-structure.py ./SoloParkAssets")
        sys.exit(1)
    
    target_path = sys.argv[1]
    if not os.path.exists(target_path):
        print(f"错误: 路径 '{target_path}' 不存在")
        sys.exit(1)
    
    if not os.path.isdir(target_path):
        print(f"错误: '{target_path}' 不是一个目录")
        sys.exit(1)
    
    is_valid = validate_structure(target_path)
    
    sys.exit(0 if is_valid else 1)

if __name__ == "__main__":
    main()