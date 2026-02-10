"""
目录重命名脚本
功能：将指定目录下的英文目录名重命名为对应的中文目录名
动机（Motivation）: 解决SoloPark项目中英文分类目录不符合规范的问题，确保目录结构符合根目录英文、分类目录中文的规范
核心能力（Capabilities）: 批量重命名目录，支持预览模式，确保转换过程中不丢失文件
解决痛点（Problem Solved）: 自动化处理目录重命名，避免手动操作的繁琐和错误
能力边界（Out of Scope）: 不处理文件内容的修改，仅处理目录名称的转换
触发时机（When It Should Be Invoked）: 当需要将现有英文分类目录转换为中文目录时使用
"""

import os
import sys
from pathlib import Path

def get_default_target_path():
    """获取默认的目标路径（上级目录中的SoloParkAssets）"""
    current_dir = Path.cwd()
    parent_dir = current_dir.parent
    
    # 查找名为 SoloParkAssets 的目录
    for item in parent_dir.iterdir():
        if item.is_dir() and item.name.lower() == "soloparkassets":
            return str(item)
    
    # 如果在当前目录下查找
    if current_dir.name.lower() == "soloparkassets":
        return str(current_dir)
        
    return None

def rename_directories(target_path, preview=True):
    """
    重命名目录
    :param target_path: 目标路径
    :param preview: 是否预览模式（不实际执行重命名）
    """
    # 定义目录映射关系
    dir_mapping = {
        "PRD_Documents": "产品需求文档",
        "Architecture_Design": "架构设计文档", 
        "Process_Design": "流程设计文档",
        "Class_Design": "类设计文档",
        "Development_Standards": "开发规范",
        "Testing_Documents": "测试文档",
        "Project_Management": "项目管理",
        "Other_Resources": "其他资料",
        "Strategy": "战略规划",
        "Market_Research": "市场调研",
        "User_Stories": "用户故事",
        "System_Architecture": "系统架构",
        "Technology_Selection": "技术选型",
        "Deployment_Architecture": "部署架构",
        "Business_Processes": "业务流程",
        "Workflows": "工作流",
        "Operation_Manuals": "操作手册",
        "UML_Diagrams": "UML图",
        "Interface_Definitions": "接口定义",
        "Data_Models": "数据模型",
        "Coding_Standards": "编码规范",
        "Testing_Standards": "测试规范",
        "Deployment_Standards": "部署规范",
        "Test_Plans": "测试计划",
        "Test_Cases": "测试用例",
        "Test_Reports": "测试报告",
        "Milestones": "里程碑",
        "Meeting_Minutes": "会议纪要",
        "Risk_Assessments": "风险评估",
        "References": "参考文献",
        "Training_Materials": "培训材料",
        "Regulations": "相关法规",
        "Project_Definitions": "项目定义",
        "Architecture_Principles": "架构设计原理",
        "Process_Principles": "流程设计原理",
        "Class_Principles": "类设计原理",
        "Miscellaneous": "其他杂项"
    }

    target_dir = Path(target_path)
    
    if not target_dir.exists():
        print(f"错误: 目标路径 '{target_path}' 不存在")
        return False

    if not target_dir.is_dir():
        print(f"错误: '{target_path}' 不是一个目录")
        return False

    # 查找需要重命名的目录
    renamed_dirs = []
    skipped_dirs = []
    
    for item in target_dir.iterdir():
        if item.is_dir():
            dir_name = item.name
            if dir_name in dir_mapping:
                new_name = dir_mapping[dir_name]
                old_path = item
                new_path = target_dir / new_name
                
                if new_path.exists():
                    print(f"警告: 目录 '{new_path}' 已存在，跳过 '{dir_name}'")
                    skipped_dirs.append((dir_name, new_name))
                    continue
                
                renamed_dirs.append((str(old_path), str(new_path)))
                
                if preview:
                    print(f"预览: 将重命名 '{dir_name}' -> '{new_name}'")
                else:
                    try:
                        old_path.rename(new_path)
                        print(f"已重命名: '{dir_name}' -> '{new_name}'")
                    except Exception as e:
                        print(f"错误: 重命名 '{dir_name}' 失败: {e}")
                        skipped_dirs.append((dir_name, new_name))

    if preview:
        if renamed_dirs:
            print(f"\n预览完成: 找到 {len(renamed_dirs)} 个需要重命名的目录")
            confirm = input("是否执行实际重命名？(y/N): ")
            if confirm.lower() == 'y':
                return rename_directories(target_path, preview=False)
        else:
            print("未找到需要重命名的目录")
    else:
        print(f"\n重命名完成: {len(renamed_dirs)} 个目录被重命名")
        if skipped_dirs:
            print(f"跳过的目录数: {len(skipped_dirs)}")

    return True

def main():
    print("SoloPark 目录重命名工具")
    print("此脚本将英文目录名转换为中文目录名，符合SoloPark目录结构规范")
    print("="*60)
    
    # 获取目标路径
    if len(sys.argv) > 1:
        target_path = sys.argv[1]
    else:
        target_path = get_default_target_path()
        if target_path is None:
            print("用法: python rename-dirs.py <目标路径>")
            print("或者确保在SoloParkAssets目录的子目录中运行此脚本")
            return
        
        print(f"使用默认路径: {target_path}")
    
    # 执行重命名
    rename_directories(target_path, preview=True)

if __name__ == "__main__":
    main()