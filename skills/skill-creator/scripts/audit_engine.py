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
import shutil

class SkillAuditor:
    def __init__(self, skill_path):
        self.skill_path = Path(skill_path)
        self.skill_name = self.skill_path.name
        self.reports_dir = self.skill_path / "data" / "audit_reports"
        self.audit_results = {
            "skill_name": self.skill_name,
            "audit_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "score": 0,
            "passed_checks": [],
            "failed_checks": [],
            "warnings": [],
            "fixes_applied": []  # 记录已应用的修复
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
        
        # 检查并修复非标准目录
        self._check_and_fix_nonstandard_directories()
        
        # 计算最终分数
        self._calculate_final_score()
        
        # 生成审计报告
        self._generate_audit_report()
        
        return self.audit_results

    def _check_directory_structure(self):
        """检查目录结构是否完整"""
        required_dirs = ['references', 'examples']
        optional_dirs = ['scripts', 'templates', 'data']
        
        # 检查必需目录是否存在
        for dir_name in required_dirs:
            dir_path = self.skill_path / dir_name
            if dir_path.exists():
                self.audit_results["passed_checks"].append(f"✅ 必需目录存在: {dir_name}")
            else:
                self.audit_results["failed_checks"].append(f"❌ 缺少必需目录: {dir_name}")
        
        # 检查是否有非标准目录
        all_items = [item for item in self.skill_path.iterdir() if item.is_dir()]
        standard_dirs = set(required_dirs + optional_dirs)
        
        for item in all_items:
            # 检查是否是标准目录
            if item.name not in standard_dirs:
                self.audit_results["warnings"].append(f"⚠️ 检测到非标准目录: {item.name}")
        
        # 特别检查是否有多余的非标准目录
        extra_dirs = [item.name for item in all_items if item.name not in standard_dirs]
        if extra_dirs:
            for extra_dir in extra_dirs:
                self.audit_results["warnings"].append(f"⚠️ 发现非标准目录 '{extra_dir}'，应使用标准目录名: references, examples, scripts, templates, data")

    def _check_and_fix_nonstandard_directories(self):
        """检查并修复非标准目录"""
        required_dirs = ['references', 'examples']
        optional_dirs = ['scripts', 'templates', 'data']
        standard_dirs = set(required_dirs + optional_dirs)
        
        all_items = [item for item in self.skill_path.iterdir() if item.is_dir()]
        extra_dirs = [item for item in all_items if item.name not in standard_dirs]
        
        if extra_dirs:
            for extra_dir in extra_dirs:
                print(f"🔄 处理非标准目录: {extra_dir.name}")
                self._migrate_contents_to_standard_directory(extra_dir)
                
                # 记录修复操作
                self.audit_results["fixes_applied"].append(f"已处理非标准目录 '{extra_dir.name}'，内容已迁移到标准目录")

    def _migrate_contents_to_standard_directory(self, nonstandard_dir):
        """将非标准目录的内容迁移到合适的标准目录"""
        # 分析非标准目录中的文件类型，决定迁移到哪个标准目录
        for item in nonstandard_dir.iterdir():
            if item.is_file():
                # 根据文件扩展名和内容决定迁移到哪个标准目录
                dest_dir = self._determine_destination_directory(item)
                
                # 创建目标目录（如果不存在）
                dest_path = self.skill_path / dest_dir
                dest_path.mkdir(exist_ok=True)
                
                # 移动文件
                dest_file = dest_path / item.name
                if not dest_file.exists():  # 避免覆盖已存在的文件
                    shutil.move(str(item), str(dest_file))
                    print(f"📁 已将文件 {item.name} 从 {nonstandard_dir.name} 迁移到 {dest_dir}/")
                else:
                    # 如果目标文件已存在，添加数字后缀
                    counter = 1
                    stem = dest_file.stem
                    suffix = dest_file.suffix
                    while dest_file.exists():
                        new_name = f"{stem}_{counter}{suffix}"
                        dest_file = dest_path / new_name
                        counter += 1
                    
                    shutil.move(str(item), str(dest_file))
                    print(f"📁 已将文件 {item.name} 从 {nonstandard_dir.name} 迁移到 {dest_dir}/{dest_file.name}")
        
        # 删除空的非标准目录
        try:
            nonstandard_dir.rmdir()  # 只有在目录为空时才会删除
            print(f"🗑️ 已删除空的非标准目录: {nonstandard_dir.name}")
        except OSError:
            # 如果目录不为空（可能有无法处理的文件），给出警告
            remaining_items = list(nonstandard_dir.iterdir())
            print(f"⚠️ 非标准目录 {nonstandard_dir.name} 仍有 {len(remaining_items)} 个项目无法处理")

    def _determine_destination_directory(self, file_path):
        """确定文件应迁移到哪个标准目录"""
        extension = file_path.suffix.lower()
        content_type = self._analyze_file_content(file_path)
        
        # 根据文件类型决定目标目录
        if extension in ['.py', '.js', '.sh', '.bat', '.ps1', '.rb', '.php']:
            return 'scripts'
        elif extension in ['.md', '.txt', '.rst']:
            # 分析内容进一步细化
            if '规范' in content_type or '标准' in content_type or '约束' in content_type:
                return 'references'
            elif '报告' in content_type or '分析' in content_type:
                return 'data'
            elif '模板' in content_type or 'template' in content_type.lower():
                return 'templates'
            else:
                return 'references'  # 默认放入规范目录
        elif extension in ['.json', '.yaml', '.yml', '.xml', '.csv', '.sql']:
            return 'data'
        elif extension in ['.html', '.css']:
            return 'templates'
        else:
            # 根据文件名和内容判断
            file_name = file_path.name.lower()
            if any(keyword in file_name for keyword in ['规范', '标准', '约束', 'rule', 'standard']):
                return 'references'
            elif any(keyword in file_name for keyword in ['报告', '分析', 'audit', 'report']):
                return 'data'
            elif any(keyword in file_name for keyword in ['模板', 'template', 'tpl']):
                return 'templates'
            elif any(keyword in file_name for keyword in ['脚本', 'script', 'tool']):
                return 'scripts'
            else:
                # 默认放入规范目录
                return 'references'

    def _analyze_file_content(self, file_path):
        """分析文件内容以确定类型"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read(1024)  # 只读取前1024个字符用于分析
                return content.lower()
        except:
            return ""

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
                    
                    # 检查name字段是否符合规范
                    name = frontmatter['name']
                    if re.match(r'^[a-z0-9-]+$', name):
                        self.audit_results["passed_checks"].append("✅ name 字段符合 kebab-case 规范")
                    else:
                        self.audit_results["failed_checks"].append(f"❌ name 字段 '{name}' 不符合 kebab-case 规范 (应只包含小写字母、数字和连字符)")
                    
                    # 检查description字段是否符合中英文双文格式规范
                    description = frontmatter['description']
                    self._check_multilingual_description_format(description)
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
            # 额外检查：验证边界定义是否具体明确
            if self._check_boundary_specificity(content):
                self.audit_results["passed_checks"].append("✅ 能力边界定义具体明确")
            else:
                self.audit_results["warnings"].append("⚠️ 能力边界定义可能不够具体")
        else:
            self.audit_results["failed_checks"].append("❌ 缺少能力边界")
            
        # 检查内容与边界的匹配度
        boundary_alignment_issues = self._check_content_boundary_alignment(content)
        if boundary_alignment_issues:
            for issue in boundary_alignment_issues:
                self.audit_results["warnings"].append(issue)
        else:
            self.audit_results["passed_checks"].append("✅ 内容与边界定义匹配")

    def _check_boundary_specificity(self, content):
        """
        检查能力边界定义是否具体明确
        """
        import re
        
        # 查找边界定义部分
        boundary_patterns = [
            r'能力边界[\s\S]*?(?=##|$)',
            r'Out of Scope[\s\S]*?(?=##|$)',
            r'不涉及[\s\S]*?(?=##|$)',
            r'非职责[\s\S]*?(?=##|$)'
        ]
        
        for pattern in boundary_patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                boundary_text = match.group(0)
                # 检查边界定义是否足够具体（至少包含2个具体的排除项）
                exclusion_keywords = re.findall(r'不涉及[^。]*|非职责[^。]*|不处理[^。]*|不包含[^。]*|除.*之外|除.*以外', boundary_text)
                if len(exclusion_keywords) >= 2:
                    return True
                elif len(boundary_text) > 50:  # 如果边界部分长度超过50个字符，认为是比较详细的
                    return True
        return False

    def _check_content_boundary_alignment(self, content):
        """
        检查内容与边界的匹配度
        """
        import re
        issues = []
        
        # 提取边界定义
        boundary_start = re.search(r'##\s*[46]\.|##\s*约束|##\s*边界|##\s*能力边界|##\s*Out of Scope|##\s*Violation', content)
        if boundary_start:
            boundary_end = re.search(r'##\s*\d+\.', content[boundary_start.end():])
            if boundary_end:
                boundary_section = content[boundary_start.start():boundary_start.end() + boundary_end.start()]
            else:
                boundary_section = content[boundary_start.start():]
            
            # 查找边界中声明为排除的内容
            exclusion_patterns = [
                r'不涉及\s*([^。；\n]+)',
                r'非职责\s*([^。；\n]+)',
                r'不处理\s*([^。；\n]+)',
                r'不包含\s*([^。；\n]+)',
                r'除([^。；\n]*)之外',
                r'除([^。；\n]*)以外',
                r'Out of Scope[:：]?\s*([^。；\n]+)'
            ]
            
            for pattern in exclusion_patterns:
                matches = re.findall(pattern, boundary_section)
                for match in matches:
                    if len(match.strip()) > 0 and len(match.strip()) < 100:  # 排除太长的内容
                        # 检查这些被排除的内容是否在其他部分出现
                        other_content = content.replace(boundary_section, "")
                        if match.lower().strip() in other_content.lower():
                            issues.append(f"⚠️ 内容与边界不符: '{match.strip()}' 被声明为不在范围内但在其他部分使用")
        
        return issues

    def _check_directory_content_alignment(self, dir_name, content):
        """
        检查特定目录内容是否符合其职责
        """
        issues = []
        
        # 根据目录名称检查内容是否符合职责
        expected_content_map = {
            'references': ['标准', '规范', '准则', '规则', 'guidelines', 'specifications', 'requirements', 'reference'],
            'examples': ['示例', 'example', 'demo', 'sample', 'case'],
            'scripts': ['脚本', '自动化', '工具', 'script', 'automation', 'utility', 'code'],
            'templates': ['模板', '格式', 'structure', 'template', 'format', 'example'],
            'data': ['数据', '配置', 'config', 'data', 'settings', 'report', 'audit']
        }
        
        if dir_name in expected_content_map:
            expected_keywords = expected_content_map[dir_name]
            content_lower = content.lower()
            
            # 检查是否包含相关关键词
            has_expected_content = any(keyword.lower() in content_lower for keyword in expected_keywords)
            
            if not has_expected_content:
                issues.append(f"⚠️ {dir_name}/ 目录内容可能不符合其职责")
        
        return issues

    def _check_multilingual_description_format(self, description):
        """
        检查description是否符合中英文双文格式规范
        格式：[Eng Verb] [Eng Object] ([中文语义锚点]) to [Eng Goal] ([中文目标]). Use when [Eng Context] ([中文触发场景]).
        """
        import re
            
        # 检查是否包含中英文混合内容
        has_english = bool(re.search(r'[a-zA-Z]+', description))
        has_chinese = bool(re.search(r'[\u4e00-\u9fff]+', description))
            
        if not has_english:
            self.audit_results["failed_checks"].append("❌ description 缺少英文内容")
            return
            
        if not has_chinese:
            self.audit_results["failed_checks"].append("❌ description 缺少中文内容")
            return
            
        # 更精确地检查混合语言语义锚点格式
        # 检查是否符合 [Eng Verb] [Eng Object] ([中文语义锚点]) to [Eng Goal] ([中文目标]). Use when [Eng Context] ([中文触发场景]). 格式
            
        # 检查是否有 "to" 和 "Use when" 模式
        if 'to' not in description or 'Use when' not in description:
            self.audit_results["failed_checks"].append("❌ description 缺少 'to ... Use when' 标准格式")
            return
            
        # 检查括号中的中文内容
        parenthetical_contents = re.findall(r'\(([^)]+)\)', description)
        chinese_in_parentheses = [content for content in parenthetical_contents if re.search(r'[\u4e00-\u9fff]', content)]
            
        if len(chinese_in_parentheses) < 2:
            self.audit_results["failed_checks"].append(f"❌ description 括号中中文内容不足，需要至少2个中文语义锚点，当前找到 {len(chinese_in_parentheses)} 个")
            return
            
        # 验证格式结构
        # 检查是否大致符合 [Eng Verb] [Eng Object] ([中文语义锚点]) to [Eng Goal] ([中文目标]). Use when [Eng Context] ([中文触发场景]).
        # 分割句子并检查结构
        sentences = re.split(r'\.\s+', description)
        if len(sentences) < 2:
            self.audit_results["failed_checks"].append("❌ description 应该包含两个句子（用句号分隔）")
            return
            
        first_sentence = sentences[0].strip()
            
        # 检查第一个句子是否包含英文动词+对象+中文括号+to结构
        if ' to ' in first_sentence:
            parts = first_sentence.split(' to ')
            if len(parts) >= 2:
                before_to = parts[0]
                after_to = parts[1]
                    
                # 检查to前面是否有英文单词和中文括号
                if re.search(r'[a-zA-Z]+', before_to) and re.search(r'[\u4e00-\u9fff]', before_to):
                    # 检查to后面是否有英文单词和中文括号
                    if re.search(r'[a-zA-Z]+', after_to) and re.search(r'[\u4e00-\u9fff]', after_to):
                        self.audit_results["passed_checks"].append("✅ description 符合中英文双文格式规范")
                        return
            
        self.audit_results["failed_checks"].append("❌ description 格式不符合中英文双文规范要求")

    def _check_subdirectory_readmes(self):
        """检查子目录的README.md文件"""
        dirs_to_check = ['references', 'examples', 'scripts', 'templates', 'data']
        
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
                        # 额外检查：验证各子目录内容与其职责的匹配度
                        content_alignment_issues = self._check_directory_content_alignment(dir_name, content)
                        if content_alignment_issues:
                            for issue in content_alignment_issues:
                                self.audit_results["warnings"].append(issue)
                        else:
                            self.audit_results["passed_checks"].append(f"✅ {dir_name}/README.md 内容与职责匹配")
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
        # 计算基础分数（仅基于通过/失败检查）
        total_checks = len(self.audit_results["passed_checks"]) + len(self.audit_results["failed_checks"])
        if total_checks > 0:
            passed_count = len(self.audit_results["passed_checks"])
            base_score = int((passed_count / total_checks) * 100)
        else:
            base_score = 0
        
        # 根据警告数量调整分数
        warning_count = len(self.audit_results["warnings"])
        # 每个警告扣减1分，最多扣减10分
        warning_deduction = min(warning_count, 10)
        
        final_score = max(0, base_score - warning_deduction)
        self.audit_results["score"] = final_score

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
        
        if self.audit_results['fixes_applied']:
            report_content += f"\n### 已应用的修复 ({len(self.audit_results['fixes_applied'])})\n"
            for fix in self.audit_results['fixes_applied']:
                report_content += f"- {fix}\n"
        
        report_content += f"""
## 总结
- 通过检查: {len(self.audit_results['passed_checks'])}
- 失败检查: {len(self.audit_results['failed_checks'])}
- 总检查数: {len(self.audit_results['passed_checks']) + len(self.audit_results['failed_checks'])}

建议根据失败项进行修复，然后重新审计。
"""

        # 确保reports目录存在
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        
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
    print(f"   得分: {results['score']}")
    
    if results['score'] < 80:
        sys.exit(1)
    else:
        sys.exit(0)

if __name__ == "__main__":
    main()