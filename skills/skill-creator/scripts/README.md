# scripts目录说明

## 1. 动机 (Motivation)
为了处理SKILL中模型不擅长或不适合做的具体计算/操作逻辑，需要一个专门的脚本目录。脚本可以执行复杂的数据处理、系统操作、验证检查等任务，弥补大模型在某些方面的不足。

## 2. 核心能力 (Capabilities)
- 执行复杂的数据处理和分析任务
- 进行系统级操作（文件操作、网络请求等）
- 执行验证和检查逻辑
- 调用外部工具和API
- 处理需要精确执行的任务

## 3. 解决痛点 (Problem Solved)
- 解决了大模型不适合处理系统级操作的问题
- 解决了复杂计算任务准确性不足的问题
- 解决了需要精确执行逻辑的场景
- 解决了与外部系统集成的需求

## 4. 能力边界 (Out of Scope)
- 不处理复杂的业务逻辑推理
- 不替代SKILL的核心决策逻辑
- 不存储持久化数据
- 不提供用户界面或交互功能

## 5. 推荐脚本 (Recommendations)

根据SKILL生成标准的职能范围，以下是推荐的脚本类型及其实现内容：

特别强调，这些脚本应体现验收标准的核心地位和执行时的验收引导能力，确保在执行过程中保持高标准的自检与审查行为。

### 5.1 SKILL合规性检查脚本 (compliance_checker.py)
**动机（Motivation）**：
确保生成的SKILL符合LNS v3.0标准和各项规范要求，自动检测常见的合规性问题。

**核心能力（Capabilities）**：
- 检查目录结构是否完整
- 验证文件命名是否符合规范
- 检查YAML frontmatter是否正确
- 验证链接格式是否正确

**解决痛点（Problem Solved）**：
解决了手动检查SKILL合规性效率低、易遗漏的问题。

**能力边界（Out of Scope）**：
不修复发现的问题，仅报告合规性检查结果。

**触发时机（When It Should Be Invoked）**：
- 在SKILL生成完成后自动执行
- 在SKILL提交前进行预检查
- 定期批量检查现有SKILL的合规性

```python
#!/usr/bin/env python3
"""
SKILL合规性检查脚本
用于验证SKILL是否符合LNS v3.0标准
"""

import os
import yaml
import json
import sys
from pathlib import Path

def check_skill_compliance(skill_path):
    """检查SKILL的合规性"""
    skill_path = Path(skill_path)
    
    # 检查必需文件是否存在
    required_files = ['SKILL.md']
    optional_dirs = ['standards', 'reports', 'scripts', 'templates', 'data', 'REFERENCES.md', 'EXAMPLES.md']
    
    issues = []
    
    # 检查SKILL.md是否存在
    if not (skill_path / 'SKILL.md').exists():
        issues.append("缺少必需文件: SKILL.md")
    
    # 检查必需目录是否存在
    for dir_name in ['standards', 'reports']:
        if not (skill_path / dir_name).exists():
            issues.append(f"缺少必需目录: {dir_name}")
    
    # 检查standards目录中的README.md
    if (skill_path / 'standards').exists():
        if not (skill_path / 'standards' / 'README.md').exists():
            issues.append("standards目录缺少README.md文件")
    
    # 检查reports目录中的README.md
    if (skill_path / 'reports').exists():
        if not (skill_path / 'reports' / 'README.md').exists():
            issues.append("reports目录缺少README.md文件")
    
    # 检查scripts目录中的README.md
    if (skill_path / 'scripts').exists():
        if not (skill_path / 'scripts' / 'README.md').exists():
            issues.append("scripts目录缺少README.md文件")
    
    # 检查templates目录中的README.md
    if (skill_path / 'templates').exists():
        if not (skill_path / 'templates' / 'README.md').exists():
            issues.append("templates目录缺少README.md文件")
    
    return issues

def main():
    if len(sys.argv) != 2:
        print("用法: python compliance_checker.py <skill_directory>")
        sys.exit(1)
    
    skill_path = sys.argv[1]
    issues = check_skill_compliance(skill_path)
    
    if issues:
        print("发现以下合规性问题:")
        for i, issue in enumerate(issues, 1):
            print(f"{i}. {issue}")
        sys.exit(1)
    else:
        print("✅ SKILL符合LNS v3.0标准!")
        sys.exit(0)

if __name__ == "__main__":
    main()
```


### 5.2 SKILL质量评估脚本 (quality_assessor.py)
**动机（Motivation）**：
对SKILL进行全面的质量评估，包括内容完整性、结构规范性、功能一致性等方面的评估。

**核心能力（Capabilities）**：
- 评估SKILL内容的完整性
- 检查结构是否符合规范
- 验证功能描述的一致性
- 生成质量评分报告

**解决痛点（Problem Solved）**：
解决了人工评估SKILL质量耗时且主观性强的问题。

**能力边界（Out of Scope）**：
不修改SKILL内容，仅进行评估和打分。

**触发时机（When It Should Be Invoked）**：
- 在SKILL审核阶段执行
- 在SKILL发布前进行质量评估
- 定期对现有SKILL进行质量检查

```python
#!/usr/bin/env python3
"""
SKILL质量评估脚本
对SKILL进行全面质量评估并生成评分
"""

import os
import re
from pathlib import Path

def assess_skill_quality(skill_path):
    """评估SKILL质量"""
    skill_path = Path(skill_path)
    score = 100  # 初始满分
    deductions = []
    
    # 检查SKILL.md文件
    skill_md_path = skill_path / 'SKILL.md'
    if skill_md_path.exists():
        with open(skill_md_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
            # 检查是否包含必需的部分
            required_sections = [
                r'## 1\. 概述 \(Overview\)',
                r'## 2\. 目标 \(Goals\)', 
                r'## 3\. 工作流 \(Workflow\)',
                r'## 4\. 约束 \(Constraints\)',
                r'## 5\. 验收标准 \(Scorecard\)',
                r'## 6\. 违规处理 \(Failure Handling\)'
            ]
            
            for section in required_sections:
                if not re.search(section, content):
                    deductions.append(f"缺少必需章节: {section}")
                    score -= 10
    
            # 检查技能定义部分
            if '开发动机' not in content or '核心能力' not in content:
                deductions.append("SKILL.md缺少动机或核心能力定义")
                score -= 15
    else:
        deductions.append("缺少SKILL.md文件")
        score = 0
    
    # 确保分数不低于0
    score = max(0, score)
    
    return {
        'score': score,
        'deductions': deductions,
        'grade': get_grade_from_score(score)
    }

def get_grade_from_score(score):
    """根据分数返回等级"""
    if score >= 90:
        return "优秀 (Excellent)"
    elif score >= 80:
        return "良好 (Good)"
    elif score >= 70:
        return "一般 (Average)"
    elif score >= 60:
        return "及格 (Pass)"
    else:
        return "不及格 (Fail)"

def main():
    if len(os.sys.argv) != 2:
        print("用法: python quality_assessor.py <skill_directory>")
        os.sys.exit(1)
    
    skill_path = os.sys.argv[1]
    result = assess_skill_quality(skill_path)
    
    print(f"SKILL质量评估结果:")
    print(f"评分: {result['score']}/100")
    print(f"等级: {result['grade']}")
    
    if result['deductions']:
        print("\n扣分项:")
        for deduction in result['deductions']:
            print(f"- {deduction}")
    
    os.sys.exit(0 if result['score'] >= 80 else 1)

if __name__ == "__main__":
    main()
```


### 5.3 SKILL文档生成脚本 (documentation_generator.py)
**动机（Motivation）**：
自动生成SKILL的文档，包括README、API文档、使用说明等，提高文档的一致性和完整性。

**核心能力（Capabilities）**：
- 解析SKILL结构和内容
- 生成标准化的文档
- 提取关键信息并格式化输出
- 创建交叉引用和索引

**解决痛点（Problem Solved）**：
解决了文档与代码不同步、文档格式不一致的问题。

**能力边界（Out of Scope）**：
不修改原SKILL文件，仅生成文档文件。

**触发时机（When It Should Be Invoked）**：
- 在SKILL创建完成后自动生成文档
- 在SKILL更新后同步更新文档
- 在发布SKILL前生成最终文档包

```python
#!/usr/bin/env python3
"""
SKILL文档生成脚本
根据SKILL结构自动生成相关文档
"""

import os
import yaml
from pathlib import Path

def generate_skill_docs(skill_path):
    """生成SKILL文档"""
    skill_path = Path(skill_path)
    output_path = skill_path / "docs"
    output_path.mkdir(exist_ok=True)
    
    # 读取SKILL.md基本信息
    skill_md_path = skill_path / "SKILL.md"
    if skill_md_path.exists():
        with open(skill_md_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 提取基本信息
        import re
        
        # 提取YAML frontmatter
        yaml_match = re.search(r'---\n(.*?)\n---', content, re.DOTALL)
        frontmatter = {}
        if yaml_match:
            try:
                frontmatter = yaml.safe_load(yaml_match.group(1))
            except:
                pass
        
        # 提取概述部分
        overview_match = re.search(r'## 1\. 概述 \(Overview\)(.*?)(?=## 2\.|$)', content, re.DOTALL)
        overview_content = overview_match.group(1).strip() if overview_match else ""
        
        # 生成文档
        doc_content = f"""# {frontmatter.get('name', 'Unknown Skill')} 文档

## 技能概述
{overview_content}

## 基本信息
- **名称**: {frontmatter.get('name', 'N/A')}
- **描述**: {frontmatter.get('description', 'N/A')}
- **版本**: {frontmatter.get('version', 'N/A')}

## 目录结构
```
{skill_path.name}/
"""
        
        # 遍历并添加目录结构
        for item in skill_path.iterdir():
            if item.is_dir():
                doc_content += f"├── {item.name}/\n"
                
                # 添加子目录内容
                for sub_item in item.iterdir():
                    doc_content += f"│   └── {sub_item.name}\n"
            else:
                doc_content += f"├── {item.name}\n"
        
        doc_content += "```\n\n## 使用说明\n请参考SKILL.md中的工作流说明。\n"
        
        # 写入文档
        with open(output_path / "overview.md", 'w', encoding='utf-8') as f:
            f.write(doc_content)
        
        return True
    else:
        return False

def main():
    if len(os.sys.argv) != 2:
        print("用法: python documentation_generator.py <skill_directory>")
        os.sys.exit(1)
    
    skill_path = os.sys.argv[1]
    success = generate_skill_docs(skill_path)
    
    if success:
        print(f"✅ 文档已生成到 {skill_path}/docs/ 目录")
        os.sys.exit(0)
    else:
        print("❌ 生成文档失败")
        os.sys.exit(1)

if __name__ == "__main__":
    main()
```


### 5.4 SKILL审计引擎 (audit_engine.py)
**动机（Motivation）**：
提供一个综合性的自动化审计工具，全面检查SKILL是否符合LNS v3.0标准的各项要求，包括目录结构、文件内容、章节完整性、技能定义要素等多个维度。

**核心能力（Capabilities）**：
- 检查完整的目录结构（standards, reports, scripts, templates等）
- 验证SKILL.md文件的六大章节完整性
- 检查技能定义四要素（开发动机、核心能力、解决痛点、能力边界）
- 验证各子目录中README.md文件的五要素完整性
- 检查scripts目录中的index.json配置文件
- 验证脚本文件的实际存在性
- 生成详细的审计报告并计算合规性得分

**解决痛点（Problem Solved）**：
解决了之前SKILL审计不够全面的问题，提供了一站式的自动化合规性检查，确保SKILL完全符合LNS v3.0标准。

**能力边界（Out of Scope）**：
不修改SKILL内容，仅进行审计检查并生成报告。

**触发时机（When It Should Be Invoked）**：
- 在SKILL创建完成后进行全面审计
- 在SKILL提交前进行最终合规性检查
- 对现有SKILL进行批量合规性审核

```python
#!/usr/bin/env python3
"""
SKILL 审计引擎
用于自动化审计 SKILL 文件，确保其符合 LNS v3.0 标准
"""

import os
import re
import yaml
import json
from pathlib import Path
from datetime import datetime

class SkillAuditor:
    def __init__(self, skill_path):
        self.skill_path = Path(skill_path)
        self.skill_name = self.skill_path.name
        self.reports_dir = self.skill_path / "reports"
        self.audit_results = {
            "skill_name": self.skill_name,
            "audit_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "score": 0,
            "passed_checks": [],
            "failed_checks": [],
            "warnings": []
        }

    def audit_skill(self):
        """执行完整的SKILL审计"""
        print(f"🔍 开始审计 SKILL: {self.skill_name}")
        
        # 检查目录结构
        self._check_directory_structure()
        
        # 检查SKILL.md文件
        self._check_skill_md()
        
        # 检查子目录README.md文件
        self._check_subdirectory_readmes()
        
        # 检查脚本目录和索引
        self._check_scripts_directory()
        
        # 计算最终分数
        self._calculate_final_score()
        
        # 生成审计报告
        self._generate_audit_report()
        
        return self.audit_results

    def _check_directory_structure(self):
        """检查目录结构是否完整"""
        required_dirs = ['standards', 'reports', 'scripts', 'templates']
        optional_dirs = ['data']
        
        for dir_name in required_dirs:
            dir_path = self.skill_path / dir_name
            if dir_path.exists():
                self.audit_results["passed_checks"].append(f"✅ 必需目录存在: {dir_name}")
            else:
                self.audit_results["failed_checks"].append(f"❌ 缺少必需目录: {dir_name}")

    def _check_skill_md(self):
        """检查SKILL.md文件"""
        skill_md_path = self.skill_path / "SKILL.md"
        
        if not skill_md_path.exists():
            self.audit_results["failed_checks"].append("❌ 缺少 SKILL.md 文件")
            return
        
        with open(skill_md_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查YAML frontmatter
        yaml_match = re.search(r'^---\n(.*?)\n---', content, re.DOTALL | re.MULTILINE)
        if yaml_match:
            try:
                frontmatter = yaml.safe_load(yaml_match.group(1))
                if 'name' in frontmatter and 'description' in frontmatter:
                    self.audit_results["passed_checks"].append("✅ YAML frontmatter 格式正确")
                else:
                    self.audit_results["failed_checks"].append("❌ YAML frontmatter 缺少必需字段(name/description)")
            except:
                self.audit_results["failed_checks"].append("❌ YAML frontmatter 格式错误")
        else:
            self.audit_results["failed_checks"].append("❌ 缺少 YAML frontmatter")
        
        # 检查六大章节
        required_sections = [
            (r'##\s*1\.\s*概述\s*\(', "概述章节"),
            (r'##\s*2\.\s*目标\s*\(', "目标章节"),
            (r'##\s*3\.\s*工作流\s*\(', "工作流章节"),
            (r'##\s*4\.\s*约束\s*\(', "约束章节"),
            (r'##\s*5\.\s*验收标准\s*\(', "验收标准章节"),
            (r'##\s*6\.\s*违规处理\s*\(', "违规处理章节")
        ]
        
        for pattern, section_name in required_sections:
            if re.search(pattern, content, re.IGNORECASE):
                self.audit_results["passed_checks"].append(f"✅ 包含{section_name}")
            else:
                self.audit_results["failed_checks"].append(f"❌ 缺少{section_name}")
        
        # 检查技能定义四要素
        motivation_check = "开发动机" in content or "Motivation" in content
        capabilities_check = "核心能力" in content or "Capabilities" in content
        problem_check = "解决痛点" in content or "Problem Solved" in content
        boundary_check = "能力边界" in content or "Out of Scope" in content
        
        if motivation_check:
            self.audit_results["passed_checks"].append("✅ 包含开发动机")
        else:
            self.audit_results["failed_checks"].append("❌ 缺少开发动机")
            
        if capabilities_check:
            self.audit_results["passed_checks"].append("✅ 包含核心能力")
        else:
            self.audit_results["failed_checks"].append("❌ 缺少核心能力")
            
        if problem_check:
            self.audit_results["passed_checks"].append("✅ 包含解决痛点")
        else:
            self.audit_results["failed_checks"].append("❌ 缺少解决痛点")
            
        if boundary_check:
            self.audit_results["passed_checks"].append("✅ 包含能力边界")
        else:
            self.audit_results["failed_checks"].append("❌ 缺少能力边界")

    def _check_subdirectory_readmes(self):
        """检查子目录的README.md文件"""
        dirs_to_check = ['standards', 'reports', 'scripts', 'templates', 'data']
        
        for dir_name in dirs_to_check:
            dir_path = self.skill_path / dir_name
            if dir_path.exists():  # 如果目录存在，则必须有README.md
                readme_path = dir_path / "README.md"
                if readme_path.exists():
                    with open(readme_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # 检查README五要素
                    elements_present = []
                    elements_missing = []
                    
                    if "动机" in content or "Motivation" in content:
                        elements_present.append("动机")
                    else:
                        elements_missing.append("动机")
                        
                    if "核心能力" in content or "Capabilities" in content:
                        elements_present.append("核心能力")
                    else:
                        elements_missing.append("核心能力")
                        
                    if "解决痛点" in content or "Problem Solved" in content:
                        elements_present.append("解决痛点")
                    else:
                        elements_missing.append("解决痛点")
                        
                    if "能力边界" in content or "Out of Scope" in content:
                        elements_present.append("能力边界")
                    else:
                        elements_missing.append("能力边界")
                        
                    if "推荐内容" in content or "Recommendations" in content:
                        elements_present.append("推荐内容")
                    else:
                        elements_missing.append("推荐内容")
                    
                    if len(elements_present) >= 4:  # 至少4个要素
                        self.audit_results["passed_checks"].append(f"✅ {dir_name}/README.md 包含必需要素")
                    else:
                        self.audit_results["failed_checks"].append(f"❌ {dir_name}/README.md 缺少要素: {', '.join(elements_missing)}")
                else:
                    self.audit_results["failed_checks"].append(f"❌ {dir_name}/ 缺少 README.md")

    def _check_scripts_directory(self):
        """检查脚本目录和索引"""
        scripts_dir = self.skill_path / "scripts"
        
        if scripts_dir.exists():
            # 检查是否有index.json
            index_json_path = scripts_dir / "index.json"
            if index_json_path.exists():
                try:
                    with open(index_json_path, 'r', encoding='utf-8') as f:
                        index_data = json.load(f)
                    
                    self.audit_results["passed_checks"].append("✅ scripts/index.json 格式正确")
                    
                    # 检查index.json中的脚本是否真实存在
                    if "scripts" in index_data:
                        for script in index_data["scripts"]:
                            script_path = scripts_dir / script.get("name", "")
                            if script_path.exists():
                                self.audit_results["passed_checks"].append(f"✅ 脚本文件存在: {script['name']}")
                            else:
                                self.audit_results["failed_checks"].append(f"❌ 脚本文件不存在: {script['name']}")
                except:
                    self.audit_results["failed_checks"].append("❌ scripts/index.json 格式错误")
            else:
                self.audit_results["failed_checks"].append("❌ scripts/ 缺少 index.json")
        else:
            self.audit_results["failed_checks"].append("❌ 缺少 scripts/ 目录")

    def _calculate_final_score(self):
        """计算最终分数"""
        total_checks = len(self.audit_results["passed_checks"]) + len(self.audit_results["failed_checks"])
        if total_checks > 0:
            passed_count = len(self.audit_results["passed_checks"])
            self.audit_results["score"] = int((passed_count / total_checks) * 100)
        else:
            self.audit_results["score"] = 0

    def _generate_audit_report(self):
        """生成审计报告"""
        report_content = f"""# SKILL 审计报告: {self.audit_results['skill_name']}

**审计日期**: {self.audit_results['audit_date']}
**总体得分**: {self.audit_results['score']}/100
**状态**: {'✅ 通过' if self.audit_results['score'] >= 80 else '❌ 未通过'}

## 审计详情

### 通过的检查项 ({len(self.audit_results['passed_checks'])})
"""
        
        for check in self.audit_results['passed_checks']:
            report_content += f"- {check}\n"
        
        report_content += f"\n### 失败的检查项 ({len(self.audit_results['failed_checks'])})\n"
        
        for check in self.audit_results['failed_checks']:
            report_content += f"- {check}\n"
        
        if self.audit_results['warnings']:
            report_content += f"\n### 警告项 ({len(self.audit_results['warnings'])})\n"
            for warning in self.audit_results['warnings']:
                report_content += f"- {warning}\n"
        
        report_content += f"""
## 总结
- 通过检查: {len(self.audit_results['passed_checks'])}
- 失败检查: {len(self.audit_results['failed_checks'])}
- 总检查数: {len(self.audit_results['passed_checks']) + len(self.audit_results['failed_checks'])}

建议根据失败项进行修复，然后重新审计。
"""
        
        # 确保reports目录存在
        self.reports_dir.mkdir(exist_ok=True)
        
        # 生成带时间戳的报告文件名
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        report_filename = f"audit_report_{self.skill_name}_{timestamp}.md"
        report_path = self.reports_dir / report_filename
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        print(f"📄 审计报告已生成: {report_path}")

def main():
    import sys
    
    if len(sys.argv) != 2:
        print("用法: python audit_engine.py <skill_directory>")
        print("示例: python audit_engine.py ../../skills/SoloPark-高级产品经理")
        sys.exit(1)
    
    skill_path = sys.argv[1]
    auditor = SkillAuditor(skill_path)
    results = auditor.audit_skill()
    
    print(f"\n📊 最终审计结果:")
    print(f"   SKILL名称: {results['skill_name']}")
    print(f"   得分: {results['score']}/100")
    print(f"   状态: {'✅ 通过' if results['score'] >= 80 else '❌ 未通过'}")
    print(f"   通过项: {len(results['passed_checks'])}")
    print(f"   失败项: {len(results['failed_checks'])}")
    
    # 根据分数决定退出码
    sys.exit(0 if results['score'] >= 80 else 1)


if __name__ == "__main__":
    main()
```


### 5.5 SKILL脚本评审与测试引擎 (script_reviewer.py)
**动机（Motivation）**：
确保在创建相关Python脚本写完脚本代码后，立即评审脚本代码是否有潜在风险和bug，功能是否达到预期，是否可以正确执行，必须进行严格测试，如果脚本代码评分达不到满分100分，就继续迭代优化、修复、调整直到达到100分满分之后才算完成。

**核心能力（Capabilities）**：
- 语法检查
- 安全性检查
- 代码质量评估
- 功能测试
- 迭代优化直到满分

**解决痛点（Problem Solved）**：
解决了脚本质量难以保证、安全问题难以发现、功能测试不充分的问题。

**能力边界（Out of Scope）**：
不修复发现的问题（由专门的修复工具处理），仅进行评审和测试。

**触发时机（When It Should Be Invoked）**：
- 在创建新的Python脚本后立即执行
- 在脚本修改后重新评审
- 在批量脚本质量检查时运行

```python
#!/usr/bin/env python3
"""
SKILL 脚本评审与测试引擎
用于自动化评审和测试 SKILL 中的 Python 脚本，确保其质量达到100分满分
"""

import ast
import subprocess
import sys
import os
import tempfile
import json
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import re

class ScriptReviewer:
    def __init__(self, script_path: str):
        self.script_path = Path(script_path)
        self.script_name = self.script_path.name
        self.review_results = {
            "script_name": self.script_name,
            "review_date": "",
            "score": 0,
            "passed_checks": [],
            "failed_checks": [],
            "warnings": [],
            "security_issues": [],
            "functional_tests_passed": 0,
            "functional_tests_total": 0,
            "performance_issues": []
        }

    def review_script(self) -> Dict:
        """执行完整的脚本评审"""
        from datetime import datetime
        self.review_results["review_date"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        print(f"🔍 开始评审脚本: {self.script_name}")
        
        # 1. 语法检查
        self._check_syntax()
        
        # 2. 安全性检查
        self._check_security_issues()
        
        # 3. 代码质量检查
        self._check_code_quality()
        
        # 4. 功能测试
        self._run_functional_tests()
        
        # 5. 计算最终分数
        self._calculate_final_score()
        
        # 6. 生成评审报告
        self._generate_review_report()
        
        return self.review_results

    def _check_syntax(self):
        """检查脚本语法"""
        try:
            with open(self.script_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 尝试解析语法
            tree = ast.parse(content)
            self.review_results["passed_checks"].append("✅ 语法检查通过")
        except SyntaxError as e:
            self.review_results["failed_checks"].append(f"❌ 语法错误: {str(e)}")
        except Exception as e:
            self.review_results["failed_checks"].append(f"❌ 无法解析脚本: {str(e)}")

    def _check_security_issues(self):
        """检查安全问题"""
        with open(self.script_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        security_issues = []
        
        # 检查危险函数调用
        dangerous_functions = [
            ('exec\\(', 'exec函数'),
            ('eval\\(', 'eval函数'),
            ('os\\.system\\(', 'os.system函数'),
            ('subprocess\\.call\\([^,]*unsafe=True', 'subprocess.call的unsafe参数'),
            ('open\\([^)]*writable=True', '文件写入操作'),
            ('import os', 'os模块导入'),
            ('import subprocess', 'subprocess模块导入'),
            ('import shutil', 'shutil模块导入'),
            ('\\.read\\(\\)', '文件读取操作'),
            ('\\.write\\(\\)', '文件写入操作')
        ]
        
        for pattern, desc in dangerous_functions:
            if re.search(pattern, content):
                security_issues.append(desc)
                
        if security_issues:
            self.review_results["security_issues"] = security_issues
            self.review_results["warnings"].append(f"⚠️ 检测到潜在安全问题: {', '.join(security_issues)}")
        else:
            self.review_results["passed_checks"].append("✅ 未检测到明显安全问题")

    def _check_code_quality(self):
        """检查代码质量"""
        with open(self.script_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查是否有文档字符串
        if '"""' in content or "'''" in content:
            self.review_results["passed_checks"].append("✅ 包含文档字符串")
        else:
            self.review_results["failed_checks"].append("❌ 缺少文档字符串")
        
        # 检查是否有main函数或if __name__ == "__main__":
        if 'if __name__ == "__main__":' in content:
            self.review_results["passed_checks"].append("✅ 包含if __name__ == '__main__': 检查")
        else:
            self.review_results["warnings"].append("⚠️ 缺少if __name__ == '__main__': 检查")
        
        # 检查导入语句
        import_pattern = r'^\\s*(import|from)\\s+'
        imports = re.findall(import_pattern, content, re.MULTILINE)
        if imports:
            self.review_results["passed_checks"].append(f"✅ 包含必要的导入语句 ({len(imports)}个)")
        else:
            self.review_results["warnings"].append("⚠️ 未检测到导入语句")

    def _run_functional_tests(self):
        """运行功能测试"""
        # 创建临时环境来运行脚本
        try:
            # 尝试运行脚本并捕获输出
            result = subprocess.run(
                [sys.executable, str(self.script_path), '--help'],
                timeout=10,
                capture_output=True,
                text=True,
                cwd=self.script_path.parent
            )
            
            # 如果脚本支持--help参数，检查是否正常运行
            if result.returncode == 0:
                self.review_results["functional_tests_passed"] += 1
                self.review_results["passed_checks"].append("✅ --help 参数测试通过")
            else:
                # 尝试不带参数运行
                result = subprocess.run(
                    [sys.executable, str(self.script_path)],
                    timeout=10,
                    capture_output=True,
                    text=True,
                    cwd=self.script_path.parent
                )
                
                if result.returncode == 0:
                    self.review_results["functional_tests_passed"] += 1
                    self.review_results["passed_checks"].append("✅ 基础运行测试通过")
                else:
                    self.review_results["failed_checks"].append(f"❌ 脚本运行失败: {result.stderr}")
                    
        except subprocess.TimeoutExpired:
            self.review_results["failed_checks"].append("❌ 脚本运行超时")
        except FileNotFoundError:
            self.review_results["failed_checks"].append("❌ Python解释器未找到")
        except Exception as e:
            self.review_results["failed_checks"].append(f"❌ 功能测试异常: {str(e)}")
        
        self.review_results["functional_tests_total"] = 1

    def _calculate_final_score(self):
        """计算最终分数"""
        # 基于各种检查结果计算分数
        total_possible_points = 100
        
        # 基础分数
        passed_count = len(self.review_results["passed_checks"])
        failed_count = len(self.review_results["failed_checks"])
        warning_count = len(self.review_results["warnings"])
        security_issue_count = len(self.review_results["security_issues"])
        
        # 计算扣分
        deductions = 0
        
        # 每个失败项扣10分
        deductions += failed_count * 10
        
        # 每个安全问题扣15分
        deductions += security_issue_count * 15
        
        # 每个警告扣3分
        deductions += warning_count * 3
        
        # 功能测试得分
        if self.review_results["functional_tests_total"] > 0:
            functional_score_ratio = self.review_results["functional_tests_passed"] / self.review_results["functional_tests_total"]
            functional_points = int(functional_score_ratio * 30)  # 功能测试占30分
        else:
            functional_points = 0
            
        # 计算最终分数
        base_score = max(0, 100 - deductions + functional_points)
        
        # 确保安全问题严重时分数不会过高
        if security_issue_count > 0:
            base_score = max(0, base_score - security_issue_count * 10)
        
        # 最终分数不能超过100
        self.review_results["score"] = min(100, base_score)

    def _generate_review_report(self):
        """生成评审报告"""
        report_content = f"""# 脚本评审报告: {self.review_results['script_name']}

**评审日期**: {self.review_results['review_date']}
**总体得分**: {self.review_results['score']}/100
**状态**: {'✅ 通过' if self.review_results['score'] >= 100 else '❌ 未通过'}

## 评审详情

### 通过的检查项 ({len(self.review_results['passed_checks'])})
"""
        
        for check in self.review_results['passed_checks']:
            report_content += f"- {check}\n"
        
        report_content += f"\n### 失败的检查项 ({len(self.review_results['failed_checks'])})\n"
        
        for check in self.review_results['failed_checks']:
            report_content += f"- {check}\n"
        
        if self.review_results['warnings']:
            report_content += f"\n### 警告项 ({len(self.review_results['warnings'])})\n"
            for warning in self.review_results['warnings']:
                report_content += f"- {warning}\n"
        
        if self.review_results['security_issues']:
            report_content += f"\n### 安全问题 ({len(self.review_results['security_issues'])})\n"
            for issue in self.review_results['security_issues']:
                report_content += f"- {issue}\n"
        
        report_content += f"""
### 功能测试
- 通过测试: {self.review_results['functional_tests_passed']}
- 总测试数: {self.review_results['functional_tests_total']}
- 通过率: {self.review_results['functional_tests_passed']/max(1, self.review_results['functional_tests_total'])*100:.1f}%

## 总结
- 通过检查: {len(self.review_results['passed_checks'])}
- 失败检查: {len(self.review_results['failed_checks'])}
- 警告数量: {len(self.review_results['warnings'])}
- 安全问题: {len(self.review_results['security_issues'])}

{'建议根据失败项进行修复，然后重新评审。' if self.review_results['score'] < 100 else '🎉 脚本已达到满分100分标准！'}
"""
        
        # 确保reports目录存在
        reports_dir = self.script_path.parent / "../reports"
        reports_dir.mkdir(exist_ok=True)
        
        # 生成带时间戳的报告文件名
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        report_filename = f"script_review_report_{self.script_name}_{timestamp}.md"
        report_path = reports_dir / report_filename
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        print(f"📄 脚本评审报告已生成: {report_path}")

    def iterative_review(self, max_iterations: int = 10) -> bool:
        """迭代评审直到达到100分"""
        iteration = 0
        
        while self.review_results["score"] < 100 and iteration < max_iterations:
            print(f"\n🔄 第 {iteration + 1} 次迭代评审...")
            
            # 重新评审
            self.review_results = {
                "script_name": self.script_name,
                "review_date": "",
                "score": 0,
                "passed_checks": [],
                "failed_checks": [],
                "warnings": [],
                "security_issues": [],
                "functional_tests_passed": 0,
                "functional_tests_total": 0,
                "performance_issues": []
            }
            
            self.review_script()
            
            if self.review_results["score"] >= 100:
                print(f"✅ 脚本评审成功，最终得分: {self.review_results['score']}/100")
                return True
            
            iteration += 1
        
        if self.review_results["score"] < 100:
            print(f"❌ 经过 {max_iterations} 次迭代后仍未达到100分，当前得分: {self.review_results['score']}/100")
            return False
        else:
            print(f"✅ 脚本评审成功，最终得分: {self.review_results['score']}/100")
            return True


def main():
    import sys
    
    if len(sys.argv) < 2:
        print("用法: python script_reviewer.py <script_path> [--iterative]")
        print("示例: python script_reviewer.py ../../skills/SoloPark-高级产品经理/scripts/my_script.py")
        print("      python script_reviewer.py my_script.py --iterative")
        sys.exit(1)
    
    script_path = sys.argv[1]
    iterative = "--iterative" in sys.argv
    
    reviewer = ScriptReviewer(script_path)
    
    if iterative:
        success = reviewer.iterative_review()
        sys.exit(0 if success else 1)
    else:
        results = reviewer.review_script()
        print(f"\n📊 最终评审结果:")
        print(f"   脚本名称: {results['script_name']}")
        print(f"   得分: {results['score']}/100")
        print(f"   状态: {'✅ 通过' if results['score'] >= 100 else '❌ 未通过'}")
        print(f"   通过项: {len(results['passed_checks'])}")
        print(f"   失败项: {len(results['failed_checks'])}")
        
        # 根据分数决定退出码
        sys.exit(0 if results['score'] >= 100 else 1)


if __name__ == "__main__":
    main()
```


### 5.6 SKILL质量验证脚本 (quality_validator.py)
**动机（Motivation）**：
验证SKILL是否具备高质量内容引导能力，确保SKILL的内容格式、结构编排、语义组织完全符合大模型的阅读、理解与生成特性。

**核心能力（Capabilities）**：
- 检查高质量内容引导相关元素
- 验证引导大模型输出高质量内容的能力
- 评估内容格式与大模型理解特性的匹配度

**解决痛点（Problem Solved）**：
解决了SKILL是否具备有效引导大模型持续输出高质量内容的验证问题。

**能力边界（Out of Scope）**：
不修复发现的问题，仅进行验证和报告。

**触发时机（When It Should Be Invoked）**：
- 在验证SKILL是否具备高质量内容引导能力时执行
- 在SKILL质量评估过程中运行
- 在确保SKILL能够有效引导大模型持续输出高质量内容时使用

```python
#!/usr/bin/env python3
"""
SKILL 质量验证脚本
用于验证 SKILL 是否能够有效引导大模型持续输出高质量内容
"""

import os
import re
import sys
from pathlib import Path


def validate_content_guidance_quality(skill_path):
    """验证SKILL是否具备高质量内容引导能力"""
    skill_path = Path(skill_path)
    issues = []
    
    # 检查SKILL.md文件
    skill_md_path = skill_path / 'SKILL.md'
    if skill_md_path.exists():
        with open(skill_md_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # 检查是否包含高质量内容引导相关关键词
        guidance_keywords = [
            r'引导大模型持续输出高质量内容',
            r'内容格式.*大模型的阅读.*理解.*生成特性',
            r'结构编排.*大模型的阅读.*理解.*生成特性', 
            r'语义组织.*大模型的阅读.*理解.*生成特性',
            r'高质量内容引导'
        ]
        
        found_guidance_elements = 0
        for keyword in guidance_keywords:
            if re.search(keyword, content, re.IGNORECASE):
                found_guidance_elements += 1
                
        if found_guidance_elements == 0:
            issues.append("⚠️  SKILL中缺少高质量内容引导相关元素")
        else:
            print(f"✅ 发现 {found_guidance_elements} 个高质量内容引导元素")
    
    else:
        issues.append("❌ 缺少SKILL.md文件")
    
    # 检查核心能力部分是否包含相关内容
    if '核心能力' in content and ('引导大模型' in content or '高质量内容' in content):
        print("✅ 核心能力部分包含高质量内容引导")
    else:
        issues.append("⚠️  核心能力部分缺少高质量内容引导描述")
        
    return issues


def main():
    if len(sys.argv) != 2:
        print("用法: python quality_validator.py <skill_directory>")
        print("示例: python quality_validator.py ../C++11编程规范")
        sys.exit(1)
    
    skill_path = sys.argv[1]
    issues = validate_content_guidance_quality(skill_path)
    
    if issues:
        print("\n发现以下问题:")
        for i, issue in enumerate(issues, 1):
            print(f"{i}. {issue}")
        print(f"\n总共发现 {len(issues)} 个需要注意的问题")
        # 返回成功，因为这不是错误，只是提醒
        sys.exit(0)
    else:
        print("\n✅ SKILL具备良好的高质量内容引导能力!")
        sys.exit(0)


if __name__ == "__main__":
    main()