"""
目录结构转换脚本
功能：将不符合规范的目录结构转换为符合SoloPark规范的结构
动机（Motivation）: 自动化转换现有目录结构，使其符合SoloPark根目录英文、分类目录中文的规范
核心能力（Capabilities）: 
  - 验证现有结构并识别不符合规范的部分
  - 将不符合规范的目录名转换为符合规范的形式
  - 支持预览模式，确保转换安全
解决痛点（Problem Solved）: 自动化处理整个目录结构的规范化，减少手动操作的复杂性
能力边界（Out of Scope）: 
  - 不处理文件内容的修改
  - 不处理目录内容的验证
  - 仅关注目录结构和命名的转换
触发时机（When It Should Be Invoked）: 当需要将现有结构转换为符合规范的结构时使用
"""

import os
import sys
import re
from pathlib import Path


def validate_and_convert_structure(target_path, preview=True):
    """
    验证并转换目录结构
    :param target_path: 目标路径
    :param preview: 是否预览模式
    """
    print(f"开始转换目录结构: {target_path}")
    print("=" * 60)
    
    target_dir = Path(target_path)
    
    if not target_dir.exists():
        print(f"错误: 目标路径 '{target_path}' 不存在")
        return False

    if not target_dir.is_dir():
        print(f"错误: '{target_path}' 不是一个目录")
        return False

    # 定义英文到中文的映射
    english_to_chinese_map = {
        # 产品需求文档类
        "PRD_Documents": "产品需求文档",
        "Product_Requirements": "产品需求文档",
        "prd-documents": "产品需求文档",
        "ProductRequirements": "产品需求文档",
        
        # 架构设计文档类
        "Architecture_Design": "架构设计文档",
        "ArchitectureDocuments": "架构设计文档",
        "arch-design": "架构设计文档",
        "Architecture": "架构设计文档",
        
        # 流程设计文档类
        "Process_Design": "流程设计文档",
        "ProcessDocuments": "流程设计文档",
        "process-design": "流程设计文档",
        "Processes": "流程设计文档",
        
        # 类设计文档类
        "Class_Design": "类设计文档",
        "ClassDocuments": "类设计文档",
        "class-design": "类设计文档",
        "Classes": "类设计文档",
        
        # 开发规范类
        "Development_Standards": "开发规范",
        "Dev_Standards": "开发规范",
        "DevelopmentStandards": "开发规范",
        "dev-standards": "开发规范",
        
        # 测试文档类
        "Testing_Documents": "测试文档",
        "Test_Documents": "测试文档",
        "TestingDocs": "测试文档",
        "test-docs": "测试文档",
        
        # 项目管理类
        "Project_Management": "项目管理",
        "ProjectManagement": "项目管理",
        "ProjMgmt": "项目管理",
        "project-mgmt": "项目管理",
        
        # 其他资料类
        "Other_Resources": "其他资料",
        "Additional_Resources": "其他资料",
        "Extra_Resources": "其他资料",
        "other-resources": "其他资料",
        
        # 更具体的子目录映射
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
        "Market_Research": "市场调研",
        "User_Stories": "用户故事",
        "Strategy": "战略规划",
    }

    conversion_operations = []
    skipped_items = []
    errors = []

    # 遍历第一层子目录（分类目录）
    for item in target_dir.iterdir():
        if item.is_dir():
            dir_name = item.name
            
            # 检查是否需要转换
            converted_name = None
            if dir_name in english_to_chinese_map:
                converted_name = english_to_chinese_map[dir_name]
            elif not re.search(r'[\u4e00-\u9fff]', dir_name):
                # 如果目录名不含中文，尝试智能推断
                # 这里可以根据常见英文术语进行推断
                lower_name = dir_name.lower()
                
                # 常见的英文到中文映射
                if 'product' in lower_name and ('requirement' in lower_name or 'req' in lower_name):
                    converted_name = "产品需求文档"
                elif 'architect' in lower_name:
                    converted_name = "架构设计文档"
                elif 'process' in lower_name:
                    converted_name = "流程设计文档"
                elif 'class' in lower_name or 'design' in lower_name:
                    converted_name = "类设计文档"
                elif 'develop' in lower_name or 'standard' in lower_name:
                    converted_name = "开发规范"
                elif 'test' in lower_name:
                    converted_name = "测试文档"
                elif 'project' in lower_name and 'manage' in lower_name:
                    converted_name = "项目管理"
            
            if converted_name:
                new_path = target_dir / converted_name
                
                if new_path.exists():
                    message = f"目录 '{new_path}' 已存在，无法重命名 '{dir_name}'"
                    print(f"⚠️  {message}")
                    skipped_items.append((dir_name, converted_name, "目标已存在"))
                else:
                    conversion_operations.append((item, new_path))
                    
                    if preview:
                        print(f"🔍 预览: 将重命名 '{dir_name}' -> '{converted_name}'")
            else:
                # 检查根目录是否为英文
                if re.match(r'^[a-zA-Z0-9_-]+$', dir_name):
                    print(f"✅ 根目录 '{dir_name}' 使用英文命名，符合规范")
                else:
                    print(f"⚠️  根目录 '{dir_name}' 包含非英文字符，不符合规范")
    
    print(f"\n📊 转换分析完成:")
    print(f"   - 需要转换的目录: {len(conversion_operations)} 个")
    print(f"   - 跳过的目录: {len(skipped_items)} 个")
    
    if conversion_operations:
        if preview:
            print(f"\n💡 执行转换后，将会有 {len(conversion_operations)} 个目录被重命名")
            confirm = input("\n是否执行实际转换？(y/N): ")
            if confirm.lower() == 'y':
                return validate_and_convert_structure(target_path, preview=False)
        else:
            # 执行实际转换
            successful_conversions = 0
            for old_path, new_path in conversion_operations:
                try:
                    old_path.rename(new_path)
                    print(f"✅ 已转换: '{old_path.name}' -> '{new_path.name}'")
                    successful_conversions += 1
                except Exception as e:
                    error_msg = f"❌ 转换失败: '{old_path.name}' -> '{new_path.name}', 错误: {str(e)}"
                    print(error_msg)
                    errors.append((old_path, new_path, str(e)))
            
            print(f"\n📈 转换结果:")
            print(f"   - 成功转换: {successful_conversions} 个")
            print(f"   - 失败数量: {len(errors)} 个")
    else:
        print("\n✅ 无需转换，目录结构已符合规范")
    
    print("=" * 60)
    return len(errors) == 0


def analyze_directory_structure(target_path):
    """
    分析目录结构是否符合规范
    :param target_path: 目标路径
    """
    print("🔍 执行目录结构分析...")
    
    target_dir = Path(target_path)
    
    if not target_dir.exists() or not target_dir.is_dir():
        print(f"❌ 目标路径无效: {target_path}")
        return False
    
    # 分析根目录
    root_name = target_dir.name
    root_compliant = bool(re.match(r'^[a-zA-Z0-9_-]+$', root_name))
    
    print(f"根目录: {root_name} ({'✅ 符合' if root_compliant else '❌ 不符合'} 规范 - 应为英文)")
    
    # 分析子目录
    subdirs = [item for item in target_dir.iterdir() if item.is_dir()]
    
    compliant_subdirs = []
    non_compliant_subdirs = []
    
    for subdir in subdirs:
        subdir_name = subdir.name
        # 检查是否包含中文字符
        has_chinese = bool(re.search(r'[\u4e00-\u9fff]', subdir_name))
        
        if has_chinese:
            compliant_subdirs.append(subdir_name)
        else:
            non_compliant_subdirs.append(subdir_name)
    
    print(f"\n子目录分析:")
    print(f"  符合规范 (中文): {len(compliant_subdirs)} 个")
    for name in compliant_subdirs:
        print(f"    ✅ {name}")
    
    print(f"  不符合规范 (非中文): {len(non_compliant_subdirs)} 个")
    for name in non_compliant_subdirs:
        print(f"    ❌ {name}")
    
    return {
        'root_compliant': root_compliant,
        'compliant_subdirs': compliant_subdirs,
        'non_compliant_subdirs': non_compliant_subdirs
    }


def main():
    print("🔄 SoloPark 目录结构转换工具")
    print("此工具将分析并转换目录结构，使其符合SoloPark规范（根目录英文，分类目录中文）")
    print("=" * 60)
    
    if len(sys.argv) < 2:
        print("📖 用法: python convert-structure.py <目标路径> [选项]")
        print("   选项:")
        print("     --preview  预览模式（默认）")
        print("     --execute  执行转换")
        print("     --analyze  仅分析结构")
        print("")
        print("💡 示例: python convert-structure.py ./SoloParkAssets --preview")
        sys.exit(1)
    
    target_path = sys.argv[1]
    mode = "preview"  # 默认预览模式
    
    if len(sys.argv) > 2:
        if sys.argv[2] == "--execute":
            mode = "execute"
        elif sys.argv[2] == "--analyze":
            mode = "analyze"
        elif sys.argv[2] == "--preview":
            mode = "preview"
        else:
            print(f"⚠️  未知选项: {sys.argv[2]}，使用默认预览模式")
    
    if not os.path.exists(target_path):
        print(f"❌ 错误: 路径 '{target_path}' 不存在")
        sys.exit(1)
    
    if not os.path.isdir(target_path):
        print(f"❌ 错误: '{target_path}' 不是目录")
        sys.exit(1)
    
    if mode == "analyze":
        analyze_directory_structure(target_path)
    else:
        # 执行转换（预览或实际执行）
        preview = mode == "preview"
        validate_and_convert_structure(target_path, preview)


if __name__ == "__main__":
    main()