#!/usr/bin/env python3
"""
批量SKILL审计工具
用于同时审计多个SKILL，并检查内容与职能边界的匹配度
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime
from audit_engine import SkillAuditor

def batch_audit_skills(skills_directory):
    """
    批量审计多个SKILL
    """
    skills_dir = Path(skills_directory)
    results = []
    
    # 查找所有SKILL目录
    for item in skills_dir.iterdir():
        if item.is_dir():
            # 检查是否是SKILL目录（包含SKILL.md）
            skill_md_path = item / "SKILL.md"
            if skill_md_path.exists():
                print(f"🔍 正在审计 SKILL: {item.name}")
                
                # 使用原有的审计引擎进行审计
                auditor = SkillAuditor(item)
                result = auditor.audit_skill()
                
                # 额外检查内容与职能边界的匹配度
                content_boundary_alignment = check_content_boundary_alignment(item)
                result["content_boundary_alignment"] = content_boundary_alignment
                
                results.append(result)
    
    # 生成批量审计报告
    generate_batch_report(results)
    
    return results

def check_content_boundary_alignment(skill_path):
    """
    检查SKILL内容与职能边界的匹配度
    """
    skill_path = Path(skill_path)
    alignment_issues = []
    
    # 读取SKILL.md内容
    skill_md_path = skill_path / "SKILL.md"
    if skill_md_path.exists():
        with open(skill_md_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 提取边界信息
        boundary_start = content.find("## 4.")
        boundary_end = content.find("## 5.", boundary_start)
        if boundary_start != -1:
            if boundary_end == -1:
                boundary_section = content[boundary_start:]
            else:
                boundary_section = content[boundary_start:boundary_end]
            
            # 检查边界定义中是否包含"Out of Scope"或"能力边界"等关键词
            if "Out of Scope" in boundary_section or "能力边界" in boundary_section:
                # 检查内容是否超出了边界定义
                # 检查其他部分是否包含边界中声明为"超出范围"的内容
                for line in boundary_section.split('\n'):
                    if "Out of Scope" in line or "能力边界" in line or "不涉及" in line or "非职责" in line:
                        # 提取边界声明的关键词
                        import re
                        out_of_scope_matches = re.findall(r'不涉及[^。]*|非职责[^。]*|Out of Scope[^.]*', boundary_section)
                        for match in out_of_scope_matches:
                            # 检查SKILL的其他部分是否包含这些被排除的内容
                            for excluded_term in extract_excluded_terms(match):
                                if excluded_term.lower() in content.lower() and excluded_term.strip():
                                    # 检查是否在非边界声明部分出现
                                    if content.lower().count(excluded_term.lower()) > boundary_section.lower().count(excluded_term.lower()):
                                        alignment_issues.append(f"⚠️ 内容与边界不符: '{excluded_term}' 被声明为不在范围内但在其他部分使用")
    
    # 检查各目录内容是否符合其职责
    alignment_issues.extend(check_directory_content_alignment(skill_path))
    
    return alignment_issues

def extract_excluded_terms(boundary_text):
    """
    从边界定义中提取被排除的术语
    """
    import re
    # 简单提取被排除的术语
    terms = []
    # 匹配 "不涉及XXX" 或 "非职责YYY" 模式
    matches = re.findall(r'不涉及\s*([^.，,;；]*)|非职责\s*([^.，,;；]*)', boundary_text)
    for match in matches:
        for term in match:
            if term.strip():
                # 分割可能的多个术语
                sub_terms = re.split(r'[、,，]', term)
                for sub_term in sub_terms:
                    sub_term = sub_term.strip()
                    if sub_term:
                        terms.append(sub_term)
    return terms

def check_directory_content_alignment(skill_path):
    """
    检查各目录内容是否符合其职责
    """
    issues = []
    skill_path = Path(skill_path)
    
    # 检查standards目录
    standards_dir = skill_path / "standards"
    if standards_dir.exists():
        # 检查standards目录内容是否与技能核心能力匹配
        standards_content = ""
        for file_path in standards_dir.rglob("*"):
            if file_path.suffix in ['.md', '.txt', '.py', '.js', '.json']:
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        standards_content += f.read() + "\n"
                except:
                    pass  # 忽略无法读取的文件
        
        # 检查是否包含与技能核心能力相关的标准
        skill_md_path = skill_path / "SKILL.md"
        if skill_md_path.exists():
            with open(skill_md_path, 'r', encoding='utf-8') as f:
                skill_content = f.read()
            
            # 检查standards内容是否与技能描述匹配
            if "description" in skill_content or "Description" in skill_content:
                # 这里可以添加更复杂的匹配逻辑
                pass
    
    # 类似地检查其他目录...
    reports_dir = skill_path / "assets" / "data" / "reports"
    if reports_dir.exists():
        # reports应该包含分析、报告相关内容
        pass
    
    scripts_dir = skill_path / "scripts"
    if scripts_dir.exists():
        # scripts应该包含自动化、处理等脚本
        pass
    
    templates_dir = skill_path / "assets" / "templates"
    if templates_dir.exists():
        # templates应该包含文档、格式等模板
        pass
    
    return issues

def generate_batch_report(results):
    """
    生成批量审计报告
    """
    report_dir = Path("batch_reports")
    report_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    report_filename = f"batch_audit_report_{timestamp}.md"
    report_path = report_dir / report_filename
    
    total_skills = len(results)
    passed_skills = sum(1 for r in results if r["score"] >= 80)
    failed_skills = total_skills - passed_skills
    
    # 计算通过率，避免除零错误
    pass_rate = (passed_skills/total_skills*100) if total_skills > 0 else 0
    
    report_content = f"""# 批量SKILL审计报告
**生成时间**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
**审计总数**: {total_skills} 个SKILL
**通过数量**: {passed_skills} 个
**失败数量**: {failed_skills} 个
**整体通过率**: {pass_rate:.1f}%

---

## 详细审计结果

"""
    
    for result in results:
        report_content += f"### SKILL: {result['skill_name']}\n"
        report_content += f"- **得分**: {result['score']}/100 ({'✅ 通过' if result['score'] >= 80 else '❌ 未通过'})\n"
        report_content += f"- **通过检查**: {len(result['passed_checks'])} 项\n"
        report_content += f"- **失败检查**: {len(result['failed_checks'])} 项\n"
        
        # 添加内容与边界匹配度信息
        if result.get("content_boundary_alignment"):
            alignment_issues = result["content_boundary_alignment"]
            if alignment_issues:
                report_content += f"- **边界匹配问题**: {len(alignment_issues)} 项\n"
                for issue in alignment_issues[:3]:  # 只显示前3个问题，避免报告过长
                    report_content += f"  - {issue}\n"
                if len(alignment_issues) > 3:
                    report_content += f"  - ... 还有 {len(alignment_issues)-3} 个问题\n"
            else:
                report_content += f"- **边界匹配**: ✅ 内容与边界定义匹配\n"
        
        report_content += "\n"
    
    # 添加总结和建议
    report_content += f"""
## 总结与建议

本次批量审计共检查了 {total_skills} 个SKILL，其中 {passed_skills} 个通过了基本合规性检查，{failed_skills} 个未通过。

**主要问题**:
1. 合规性问题：{sum(len(r['failed_checks']) for r in results)} 项不合规
2. 边界匹配问题：{sum(len(r.get('content_boundary_alignment', [])) for r in results)} 项内容与边界不符

**改进建议**:
1. 针对失败的SKILL进行逐一修复
2. 检查内容与职能边界的匹配度
3. 确保所有目录和文件都符合LNS v3.0标准
"""

    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report_content)
    
    print(f"📄 批量审计报告已生成: {report_path}")

def main():
    if len(sys.argv) < 2:
        print("用法: python batch_auditor.py <skills_directory> [skill_name1] [skill_name2] ...")
        print("示例: python batch_auditor.py ../../skills")
        print("示例: python batch_auditor.py ../../skills 'SoloPark-高级产品经理' 'C++11编程规范'")
        sys.exit(1)
    
    skills_directory = sys.argv[1]
    specific_skills = sys.argv[2:] if len(sys.argv) > 2 else None
    
    print(f"🔍 开始批量审计 SKILL，目录: {skills_directory}")
    
    if specific_skills:
        # 审计特定的几个SKILL
        results = []
        skills_dir = Path(skills_directory)
        for skill_name in specific_skills:
            # 修复路径逻辑：如果技能目录不存在于给定的skills_directory下，则尝试直接作为完整路径
            skill_path = skills_dir / skill_name
            if not skill_path.exists():
                # 尝试作为绝对路径或相对路径直接访问
                direct_path = Path(skill_name)
                if direct_path.exists() and (direct_path / "SKILL.md").exists():
                    skill_path = direct_path
                else:
                    # 如果直接路径也不存在，尝试构造完整路径
                    # 当前工作目录是 .qoder/skills/SKILL Creator/scripts
                    # 如果传入的是相对路径如 ../../SoloPark-高级产品经理
                    alt_path = Path(skill_name)
                    if alt_path.exists() and (alt_path / "SKILL.md").exists():
                        skill_path = alt_path
                    else:
                        print(f"❌ 未找到SKILL: {skill_name} (路径: {skill_path})")
                        continue
            
            if skill_path.exists():
                print(f"🔍 正在审计 SKILL: {skill_name}")
                
                auditor = SkillAuditor(skill_path)
                result = auditor.audit_skill()
                
                # 额外检查内容与职能边界的匹配度
                content_boundary_alignment = check_content_boundary_alignment(skill_path)
                result["content_boundary_alignment"] = content_boundary_alignment
                
                results.append(result)
            else:
                print(f"❌ 未找到SKILL: {skill_name}")
        
        if results:  # 只有在有结果时才生成报告
            generate_batch_report(results)
        else:
            print("⚠️  没有找到任何有效的SKILL进行审计")
    else:
        # 审计目录下所有SKILL
        batch_audit_skills(skills_directory)

if __name__ == "__main__":
    main()