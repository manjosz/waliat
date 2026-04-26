#!/usr/bin/env python3
"""
SKILL 审计引擎 v3.0
用于自动化审计 SKILL 文件，确保其符合 skill-protocol.md 标准
"""

import os
import re
import yaml
import sys
import shutil
import subprocess
from pathlib import Path
from datetime import datetime

class SkillAuditor:
    def __init__(self, skill_path):
        self.skill_path = Path(skill_path)
        self.skill_name = self.skill_path.name
        self.reports_dir = self.skill_path / "assets" / "data" / "audit_reports"
        self.audit_results = {
            "skill_name": self.skill_name,
            "audit_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "score": 100,
            "passed_checks": [],
            "failed_checks": [],
            "warnings": [],
            "fixes_applied": [],
            "tests_passed": [],
            "tests_failed": []
        }

    def audit_skill(self):
        """执行完整的SKILL审计"""
        print(f"🔍 开始审计 SKILL: {self.skill_name}")
        
        self.reports_dir.mkdir(parents=True, exist_ok=True)

        # 1. 检查目录结构
        self._check_directory_structure()
        
        # 2. 检查SKILL.md文件
        self._check_skill_md()
        
        # 3. 检查子目录合规性
        self._check_subdirectories()
        
        # 4. 执行全量测试
        self.run_full_test()
        
        # 5. 生成审计报告
        self._generate_audit_report()
        
        return self.audit_results

    def _check_directory_structure(self):
        """检查目录结构是否符合 skill-protocol.md 标准"""
        allowed_dirs = {'scripts', 'references', 'assets'}
        
        # 检查根目录文件
        root_files = [f.name for f in self.skill_path.iterdir() if f.is_file()]
        if 'SKILL.md' not in root_files:
            self._fail("缺少 SKILL.md 文件", 20)
        else:
            self._pass("SKILL.md 文件存在")
        
        # 检查子目录
        subdirs = [d.name for d in self.skill_path.iterdir() if d.is_dir()]
        for d in subdirs:
            if d.startswith('.'):
                continue
            if d in allowed_dirs:
                self._pass(f"标准目录存在: {d}")
            else:
                self._fail(f"非标准目录 '{d}'，必须使用 scripts/, references/, assets/", 15)

    def _check_skill_md(self):
        """检查SKILL.md文件内容是否符合 skill-protocol.md 标准"""
        skill_md_path = self.skill_path / "SKILL.md"
        if not skill_md_path.exists():
            return

        with open(skill_md_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # 1. Front Matter Check
        yaml_match = re.search(r'^---\n(.*?)\n---', content, re.DOTALL | re.MULTILINE)
        if yaml_match:
            try:
                fm = yaml.safe_load(yaml_match.group(1))
                
                # Check Name (kebab-case English)
                name = fm.get('name', '')
                if re.match(r'^[a-z0-9-]+$', name):
                    self._pass("Front Matter: name 符合 kebab-case 英文")
                else:
                    self._fail("Front Matter: name 必须是 kebab-case 英文", 10)
                
                # Check Description (WHEN...THEN format + Chinese)
                desc = fm.get('description', '')
                if "WHEN" in desc and "THEN" in desc:
                    if self._has_chinese(desc):
                        self._pass("Front Matter: description 使用 WHEN...THEN 格式且包含中文")
                    else:
                        self._fail("Front Matter: description 必须使用中文 (WHEN 场景 THEN 动作)", 15)
                else:
                    self._fail("Front Matter: description 必须使用 'WHEN...THEN' 格式", 10)
                    
            except yaml.YAMLError:
                self._fail("Front Matter: YAML 格式错误", 20)
        else:
            self._fail("缺少 YAML Front Matter", 20)

        # 2. H1 Title Check (Must be Chinese)
        h1_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
        if h1_match:
            title = h1_match.group(1).strip()
            if self._has_chinese(title):
                self._pass(f"H1 标题使用中文: '{title}'")
            else:
                self._fail(f"H1 标题 '{title}' 必须使用中文", 15)
        else:
            self._fail("缺少 H1 标题", 10)

        # 3. Required Sections Check (skill-protocol.md standard)
        required_sections = {
            'Overview': r'^##\s+Overview',
            'Capabilities|Workflow|Index|Topics': r'^##\s+(Capabilities|Workflow|Index|Topics)',
            'Constraints': r'^##\s+Constraints',
            'Resources': r'^##\s+Resources',
            'Verification': r'^##\s+Verification'
        }
        
        for section_name, pattern in required_sections.items():
            if re.search(pattern, content, re.MULTILINE):
                self._pass(f"Structure: 包含标准章节 '## {section_name}'")
            else:
                self._fail(f"Structure: 缺少标准章节 '## {section_name}'", 10)

        # 4. Overview Content Check (Must be Chinese)
        overview_match = re.search(r'^##\s+Overview\n(.*?)(?=^##|\Z)', content, re.MULTILINE | re.DOTALL)
        if overview_match:
            overview_content = overview_match.group(1).strip()
            if overview_content and self._has_chinese(overview_content):
                self._pass("Overview 内容使用中文")
            else:
                self._fail("Overview 内容必须使用中文描述功能", 10)

        # 4.5 Constraints Content Quality Check (边界约束完整性检查)
        constraints_match = re.search(r'^##\s+Constraints\n(.*?)(?=^##|\Z)', content, re.MULTILINE | re.DOTALL)
        if constraints_match:
            constraints_content = constraints_match.group(1).strip()
            if constraints_content:
                # 检查约束内容是否包含明确的边界定义
                if len(constraints_content) >= 20:
                    # 检查是否包含关键字：必须、禁止、约束、限制、不得、应该等
                    constraint_keywords = ['必须', '禁止', '约束', '限制', '不得', '应该', '允许', '不允许', '只能', '不能']
                    has_keywords = any(keyword in constraints_content for keyword in constraint_keywords)
                    if has_keywords:
                        self._pass("Constraints 包含明确的边界约束定义")
                    else:
                        self._warn("Constraints 内容应包含明确的约束关键词（必须、禁止、限制等）")
                else:
                    self._warn("Constraints 内容过于简短，建议添加更详细的边界约束说明")
            else:
                self._fail("Constraints 章节为空，必须包含边界约束定义", 15)

        # 4.6 Resources Content Check
        resources_match = re.search(r'^##\s+Resources\n(.*?)(?=^##|\Z)', content, re.MULTILINE | re.DOTALL)
        if resources_match:
            resources_content = resources_match.group(1).strip()
            if resources_content:
                # 检查是否包含目录引用
                if 'scripts/' in resources_content or 'references/' in resources_content or 'assets/' in resources_content:
                    self._pass("Resources 包含关键目录引用")
                else:
                    self._warn("Resources 应包含 scripts/、references/ 或 assets/ 目录的引用")
            else:
                self._warn("Resources 章节为空，建议添加关键资源引用")

        # 4.7 Verification Content Check
        verification_match = re.search(r'^##\s+Verification\n(.*?)(?=^##|\Z)', content, re.MULTILINE | re.DOTALL)
        if verification_match:
            verification_content = verification_match.group(1).strip()
            if verification_content:
                # 检查是否包含验证标准
                if '通过' in verification_content or '成功' in verification_content or '测试' in verification_content or '验证' in verification_content:
                    self._pass("Verification 包含验证标准说明")
                else:
                    self._warn("Verification 应包含明确的验证标准（如：测试通过、执行成功等）")
            else:
                self._warn("Verification 章节为空，建议添加验证标准")

        # 5. Forbidden Sections Check
        forbidden_sections = ['Motivation', 'Purpose', 'Goal', 'Background', '动机', '目的', '背景', '概览']
        for section in forbidden_sections:
            if re.search(rf'^##\s+.*{section}', content, re.IGNORECASE | re.MULTILINE):
                self._fail(f"Context Hygiene: 发现禁止的章节 '{section}' (请使用标准英文标题)", 10)

        # 6. Path Reference Check (relative paths only)
        abs_path_pattern = r'\b[A-Za-z]:\\|\/home\/|\/Users\/'
        if re.search(abs_path_pattern, content):
            self._warn("发现绝对路径引用，建议使用相对路径")
        else:
            self._pass("使用相对路径引用")

        # 7. Check for content that should be in references directory
        self._check_references_content(content, skill_md_path)

    def _check_subdirectories(self):
        """检查子目录内容"""
        # Check scripts/
        scripts_dir = self.skill_path / "scripts"
        if scripts_dir.exists():
            py_files = list(scripts_dir.glob("*.py"))
            if py_files:
                self._pass(f"scripts/ 包含 {len(py_files)} 个 Python 脚本")
            else:
                self._fail("scripts/ 目录为空且无 Python 脚本", 10)
            
            readme = scripts_dir / "README.md"
            if readme.exists():
                self._pass("scripts/README.md 存在")
            else:
                self._fail("scripts/ 缺少 README.md", 10)

        # Check references/
        refs_dir = self.skill_path / "references"
        if refs_dir.exists():
            md_files = list(refs_dir.glob("*.md"))
            if md_files:
                self._pass(f"references/ 包含 {len(md_files)} 个文档")
            readme = refs_dir / "README.md"
            if readme.exists():
                self._pass("references/README.md 存在")
            else:
                self._fail("references/ 缺少 README.md", 10)

        # Check assets/
        assets_dir = self.skill_path / "assets"
        if assets_dir.exists():
            self._pass("assets/ 目录存在")
            
            # Check assets/README.md
            assets_readme = assets_dir / "README.md"
            if assets_readme.exists():
                self._pass("assets/README.md 存在")
            else:
                self._fail("assets/ 缺少 README.md", 10)
            
            # Check assets subdirectories README.md
            assets_subdirs = ['templates', 'examples', 'data']
            for subdir in assets_subdirs:
                subdir_path = assets_dir / subdir
                if subdir_path.exists():
                    subdir_readme = subdir_path / "README.md"
                    if subdir_readme.exists():
                        self._pass(f"assets/{subdir}/README.md 存在")
                    else:
                        self._fail(f"assets/{subdir}/ 缺少 README.md", 10)

    def run_full_test(self):
        """执行全量测试，验证所有测试脚本是否可执行"""
        scripts_dir = self.skill_path / "scripts"
        if not scripts_dir.exists():
            return
        
        test_scripts = list(scripts_dir.glob("test_*.py"))
        if not test_scripts:
            # 检查是否有其他脚本
            other_scripts = list(scripts_dir.glob("*.py"))
            if other_scripts:
                self._warn("未找到测试脚本，建议添加 test_*.py 测试脚本")
                # 自动创建测试脚本
                self._create_test_script(other_scripts)
            return
        
        print("\n🔍 执行全量测试...")
        
        # 记录测试详细过程
        self.audit_results['test_details'] = []
        
        for test_script in test_scripts:
            print(f"   运行测试: {test_script.name}")
            cmd = [sys.executable, str(test_script)]
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
            
            # 记录测试详细信息
            test_detail = {
                'script': test_script.name,
                'stdout': result.stdout,
                'stderr': result.stderr,
                'returncode': result.returncode
            }
            self.audit_results['test_details'].append(test_detail)
            
            if result.returncode == 0:
                print(f"   ✅ {test_script.name} 测试通过")
                self.audit_results['tests_passed'].append(test_script.name)
            else:
                print(f"   ❌ {test_script.name} 测试失败")
                print(f"     错误: {result.stderr}")
                self._fail(f"测试脚本 {test_script.name} 执行失败", 10)
                self.audit_results['tests_failed'].append(test_script.name)
        
        if self.audit_results['tests_failed']:
            self._fail(f"测试失败: {len(self.audit_results['tests_failed'])} 个测试脚本执行失败", 20)
        elif self.audit_results['tests_passed']:
            self._pass(f"全量测试通过: {len(self.audit_results['tests_passed'])} 个测试脚本执行成功")
    
    def _create_test_script(self, other_scripts):
        """自动创建测试脚本，模拟使用 skill 的所有功能"""
        test_script_path = self.skill_path / "scripts" / f"test_{self.skill_name}.py"
        
        print(f"\n🤖 自动创建测试脚本: {test_script_path.name}")
        
        # 读取 SKILL.md 内容，提取触发条件
        skill_md_path = self.skill_path / "SKILL.md"
        skill_content = ""
        if skill_md_path.exists():
            with open(skill_md_path, 'r', encoding='utf-8') as f:
                skill_content = f.read()
        
        # 提取触发关键词
        trigger_keywords = []
        if "description:" in skill_content:
            # 从 description 中提取关键词
            import re
            desc_match = re.search(r'description:\s*["\'](.*?)["\']', skill_content, re.DOTALL)
            if desc_match:
                desc = desc_match.group(1)
                # 提取 WHEN 后面的触发条件
                when_match = re.search(r'WHEN\s+(.*?)\s+THEN', desc)
                if when_match:
                    trigger_part = when_match.group(1)
                    # 分割触发条件
                    keywords = re.split(r'\s+OR\s+|\s*,\s*', trigger_part)
                    for keyword in keywords:
                        # 提取引号内的内容
                        quoted_match = re.search(r'["\'](.*?)["\']', keyword)
                        if quoted_match:
                            trigger_keywords.append(quoted_match.group(1))
                        else:
                            # 提取关键词
                            if keyword.strip():
                                trigger_keywords.append(keyword.strip())
        
        # 如果没有提取到触发关键词，使用默认触发词
        if not trigger_keywords:
            trigger_keywords = [
                f"使用 {self.skill_name} 技能",
                f"运行 {self.skill_name} 功能",
                f"{self.skill_name} 怎么使用",
                f"调用 {self.skill_name}"
            ]
        
        # 提取脚本信息
        script_info = []
        for script in other_scripts:
            if script.name == test_script_path.name:
                continue
            script_info.append({
                'name': script.name,
                'path': str(script.relative_to(self.skill_path))
            })
        
        # 生成测试脚本内容
        test_script_content = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
{skill_name} Skill Trigger Test
测试 {skill_name} 各个功能是否可以被正确触发
"""

import os
import sys
import subprocess
import tempfile
from pathlib import Path

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

SCRIPTS_DIR = Path(__file__).parent
SKILL_DIR = SCRIPTS_DIR.parent


def run_script(script_name: str, args: list) -> tuple:
    """运行脚本并返回 (returncode, stdout, stderr)"""
    cmd = [sys.executable, str(SCRIPTS_DIR / script_name)] + args
    result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return result.returncode, result.stdout, result.stderr


def test_trigger_conditions():
    """测试触发条件是否精准"""
    print("🔍 测试 1: 触发条件精准性检查...")
    
    # 测试的提示词列表
    test_phrases = [
        # 基础触发词
        {"phrase": "{skill_name}", "expected": True, "type": "基础"},
        {"phrase": "{skill_name} 技能", "expected": True, "type": "基础"},
        {"phrase": "使用 {skill_name}", "expected": True, "type": "基础"},
        {"phrase": "运行 {skill_name}", "expected": True, "type": "基础"},
        {"phrase": "{skill_name} 怎么用", "expected": True, "type": "基础"},
        {"phrase": "调用 {skill_name}", "expected": True, "type": "基础"},
        {"phrase": "启动 {skill_name}", "expected": True, "type": "基础"},
        {"phrase": "执行 {skill_name}", "expected": True, "type": "基础"},
        {"phrase": "{skill_name} 功能", "expected": True, "type": "基础"},
        {"phrase": "{skill_name} 帮助", "expected": True, "type": "基础"},
        
        # 从 SKILL.md 提取的触发词
        {trigger_keywords}
        
        # 边界情况
        {"phrase": "", "expected": False, "type": "边界"},
        {"phrase": "不相关的内容", "expected": False, "type": "边界"},
        {"phrase": "{skill_name}xxx", "expected": False, "type": "边界"},
        {"phrase": "xxx{skill_name}", "expected": False, "type": "边界"},
        {"phrase": "{skill_name}  ", "expected": True, "type": "边界"},
        {"phrase": "  {skill_name}", "expected": True, "type": "边界"},
        
        # 大小写变体
        {"phrase": "{skill_name.upper()}", "expected": True, "type": "变体"},
        {"phrase": "{skill_name.lower()}", "expected": True, "type": "变体"},
        {"phrase": "{skill_name.title()}", "expected": True, "type": "变体"},
    ]
    
    passed = 0
    failed = 0
    
    for test in test_phrases:
        phrase = test["phrase"]
        expected = test["expected"]
        test_type = test.get("type", "其他")
        
        # 模拟触发检查
        # 简单实现：检查提示词是否包含技能名称
        actual = "{skill_name}".lower() in phrase.lower()
        
        if actual == expected:
            print(f"   ✅ [{test_type}] 提示词 '{phrase}' : PASS")
            passed += 1
        else:
            print(f"   ❌ [{test_type}] 提示词 '{phrase}' : FAIL (期望: {expected}, 实际: {actual})")
            failed += 1
    
    print(f"   触发条件测试: {'✅ PASS' if failed == 0 else '❌ FAIL'} ({passed}/{len(test_phrases)} 通过)")
    return failed == 0


def test_scripts_execution():
    """测试脚本是否可以正常执行"""
    print("\n🔍 测试 2: 脚本执行测试...")
    
    scripts_to_test = {script_info}
    
    all_passed = True
    
    for script in scripts_to_test:
        print(f"   测试: {script['name']}")
        
        # 尝试运行脚本（使用 --help 或其他安全参数）
        try:
            returncode, stdout, stderr = run_script(script['name'], ["--help"])
            if returncode == 0:
                print(f"   ✅ {script['name']} 可以正常执行")
                if stdout:
                    print(f"     输出: {stdout.strip()[:100]}...")
            else:
                print(f"   ⚠️  {script['name']} 执行返回非零码: {returncode}")
                print(f"     错误: {stderr[:100]}...")
                all_passed = False
        except Exception as e:
            print(f"   ❌ {script['name']} 执行失败: {e}")
            all_passed = False
    
    print(f"   脚本执行测试: {'✅ PASS' if all_passed else '❌ FAIL'}")
    return all_passed


def main():
    print("=" * 60)
    print(f"{skill_name} Skill 触发测试")
    print("=" * 60)
    print()
    
    success = True
    
    # 测试触发条件
    if not test_trigger_conditions():
        success = False
    
    # 测试脚本执行
    if not test_scripts_execution():
        success = False
    
    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    
    if success:
        print("✅ 所有测试通过！功能可被正确触发。")
        return 0
    else:
        print("❌ 部分测试失败，请检查上述错误。")
        return 1


if __name__ == "__main__":
    sys.exit(main())
'''
        
        # 替换占位符
        test_script_content = test_script_content.replace('{skill_name}', self.skill_name)
        
        # 替换触发关键词
        trigger_keywords_str = """
        # 从 SKILL.md 提取的触发词
"""
        for keyword in trigger_keywords:
            trigger_keywords_str += f"        {{\"phrase\": \"{keyword}\", \"expected\": True, \"type\": \"SKILL.md\"}},\n"
        test_script_content = test_script_content.replace('{trigger_keywords}', trigger_keywords_str)
        
        # 替换脚本信息
        test_script_content = test_script_content.replace('{script_info}', str(script_info))
        
        # 写入测试脚本
        with open(test_script_path, 'w', encoding='utf-8') as f:
            f.write(test_script_content)
        
        print(f"   ✅ 已创建测试脚本: {test_script_path.name}")
        print(f"   📝 测试脚本包含: 触发条件检查 + 脚本执行测试")
        
        # 执行刚创建的测试脚本
        print(f"\n🧪 运行新创建的测试脚本...")
        cmd = [sys.executable, str(test_script_path)]
        result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
        
        if result.returncode == 0:
            print(f"   ✅ 测试脚本执行成功")
            self.audit_results['tests_passed'].append(test_script_path.name)
        else:
            print(f"   ❌ 测试脚本执行失败")
            print(f"     错误: {result.stderr}")
            self._fail(f"自动创建的测试脚本执行失败", 10)
            self.audit_results['tests_failed'].append(test_script_path.name)

    def _generate_audit_report(self):
        """生成审计报告"""
        # 删除旧的审计报告，只保留最新的
        if self.reports_dir.exists():
            for old_report in self.reports_dir.glob("audit_report_*.md"):
                old_report.unlink()
        
        report_path = self.reports_dir / f"audit_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        
        # 生成改进建议
        improvement_suggestions = []
        
        # 基于失败项生成改进建议
        for failed_item in self.audit_results['failed_checks']:
            if "缺少 SKILL.md 文件" in failed_item:
                improvement_suggestions.append("创建 SKILL.md 文件，包含必要的 YAML Front Matter 和标准章节")
            elif "Front Matter: name 必须是 kebab-case 英文" in failed_item:
                improvement_suggestions.append("修改 Front Matter 中的 name 字段，使用 kebab-case 格式的英文名称")
            elif "Front Matter: description 必须使用 'WHEN...THEN' 格式" in failed_item:
                improvement_suggestions.append("修改 Front Matter 中的 description 字段，使用 'WHEN 场景 THEN 动作' 格式")
            elif "Front Matter: description 必须使用中文" in failed_item:
                improvement_suggestions.append("在 Front Matter 的 description 中添加中文描述")
            elif "H1 标题" in failed_item:
                improvement_suggestions.append("添加中文 H1 标题，例如 '# 技能名称'")
            elif "缺少标准章节" in failed_item:
                improvement_suggestions.append("添加缺失的标准章节：Overview、Capabilities/Workflow/Index/Topics、Constraints、Resources、Verification")
            elif "Overview 内容必须使用中文" in failed_item:
                improvement_suggestions.append("在 Overview 章节中添加中文描述")
            elif "scripts/ 缺少 README.md" in failed_item:
                improvement_suggestions.append("在 scripts/ 目录中创建 README.md 文件，说明脚本用途")
            elif "references/ 缺少 README.md" in failed_item:
                improvement_suggestions.append("在 references/ 目录中创建 README.md 文件，说明参考文档")
            elif "assets/ 缺少 README.md" in failed_item:
                improvement_suggestions.append("在 assets/ 目录中创建 README.md 文件，说明资源文件")
            elif "assets/" in failed_item and "缺少 README.md" in failed_item:
                improvement_suggestions.append(f"在 {failed_item.split(' ')[0]} 目录中创建 README.md 文件")
            elif "测试脚本" in failed_item:
                improvement_suggestions.append("确保测试脚本能够正常执行，修复脚本中的错误")
            else:
                improvement_suggestions.append(f"修复：{failed_item}")
        
        # 基于警告生成改进建议
        for warning in self.audit_results['warnings']:
            if "发现绝对路径引用" in warning:
                improvement_suggestions.append("将绝对路径引用改为相对路径")
            elif "未找到测试脚本" in warning:
                improvement_suggestions.append("添加 test_*.py 测试脚本，覆盖所有功能点")
            else:
                improvement_suggestions.append(f"注意：{warning}")
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(f"# SKILL 审计报告: {self.skill_name}\n\n")
            f.write(f"**审计时间**: {self.audit_results['audit_date']}\n")
            f.write(f"**总分**: {self.audit_results['score']}/100\n\n")
            
            # 添加评分等级
            if self.audit_results['score'] >= 90:
                f.write("**评分等级**: 🎉 优秀\n")
            elif self.audit_results['score'] >= 80:
                f.write("**评分等级**: ✅ 良好\n")
            elif self.audit_results['score'] >= 70:
                f.write("**评分等级**: ⚠️ 一般\n")
            else:
                f.write("**评分等级**: ❌ 需改进\n")
            f.write("\n")
            
            f.write("## ✅ 通过项\n\n")
            for item in self.audit_results['passed_checks']:
                f.write(f"- {item}\n")
            
            f.write("\n## ❌ 失败项\n\n")
            for item in self.audit_results['failed_checks']:
                f.write(f"- {item}\n")
            
            f.write("\n## ⚠️ 警告\n\n")
            for item in self.audit_results['warnings']:
                f.write(f"- {item}\n")
            
            # 添加测试结果
            if self.audit_results['tests_passed'] or self.audit_results['tests_failed']:
                f.write("\n## 🧪 测试结果\n\n")
                if self.audit_results['tests_passed']:
                    f.write("### ✅ 通过的测试\n")
                    for test in self.audit_results['tests_passed']:
                        f.write(f"- {test}\n")
                if self.audit_results['tests_failed']:
                    f.write("\n### ❌ 失败的测试\n")
                    for test in self.audit_results['tests_failed']:
                        f.write(f"- {test}\n")
                
                # 添加测试详细过程
                if 'test_details' in self.audit_results and self.audit_results['test_details']:
                    f.write("\n### 📋 测试详细过程\n")
                    for detail in self.audit_results['test_details']:
                        f.write(f"\n#### {detail['script']}\n")
                        f.write(f"**返回码**: {detail['returncode']}\n")
                        if detail['stdout']:
                            f.write("**输出**:\n```\n{}\n```\n".format(detail['stdout']))
                        if detail['stderr']:
                            f.write("**错误**:\n```\n{}\n```\n".format(detail['stderr']))
            
            # 添加改进建议
            if improvement_suggestions:
                f.write("\n## 📝 改进建议\n\n")
                for i, suggestion in enumerate(improvement_suggestions, 1):
                    f.write(f"{i}. {suggestion}\n")
            else:
                f.write("\n## 📝 改进建议\n\n")
                f.write("- 暂无改进建议，技能已符合所有标准\n")
        
        print(f"\n📊 审计报告已保存: {report_path}")
        print(f"最终得分: {self.audit_results['score']}/100")

    def _pass(self, message):
        self.audit_results['passed_checks'].append(message)

    def _fail(self, message, deduction):
        self.audit_results['failed_checks'].append(message)
        self.audit_results['score'] -= deduction

    def _warn(self, message):
        self.audit_results['warnings'].append(message)

    def _has_chinese(self, text):
        return bool(re.search(r'[\u4e00-\u9fff]', text))

    def _check_references_content(self, content, skill_md_path):
        """检查SKILL.md中是否包含应该放在references目录的内容"""
        # 需要迁移到references的内容类型及对应的文件名
        # 原则：SKILL.md 应保持简洁，详细的操作指南、最佳实践、示例等应放在 references 中
        # 注意：标准章节（Overview、Capabilities、Constraints、Resources、Verification）不应被迁移
        # 这些标准章节是SKILL.md的核心组成部分，应保留在SKILL.md中
        
        # 标准章节列表 - 这些章节不应被迁移
        standard_sections = ['Overview', 'Capabilities', 'Constraints', 'Resources', 'Verification']
        
        reference_patterns = [
            # 1. 详细步骤说明 (Step-by-Step Instructions)
            (r'^##\s+Step-by-Step Instructions.*$(.*?)(?=^##|\Z)', '操作指南', 'operation-guide.md'),
            # 2. 最佳实践 (Best Practices)
            (r'^##\s+Best Practices.*$(.*?)(?=^##|\Z)', '最佳实践', 'best-practices.md'),
            # 3. 示例 (Examples)
            (r'^##\s+Examples.*$(.*?)(?=^##|\Z)', '使用示例', 'examples.md'),
            # 4. 脚本参考 (Script Reference)
            (r'^##\s+Script Reference.*$(.*?)(?=^##|\Z)', '脚本参考', 'script-reference.md'),
            # 5. 评估标准
            (r'^###.*评估标准.*$(.*?)(?=^###|^##|\Z)', '评估标准', 'evaluation-standards.md'),
            # 6. 审计逻辑
            (r'^##\s+Audit Logic.*$(.*?)(?=^##|\Z)', '审计逻辑', 'audit-logic.md'),
            # 7. 审计报告模板
            (r'^###.*审计报告模板.*$(.*?)(?=^##|\Z)', '审计报告模板', 'report-template.md'),
            # 8. 详细的架构设计说明
            (r'^##\s+Architecture.*$(.*?)(?=^##|\Z)', '架构设计', 'architecture.md'),
            # 9. 详细的API文档
            (r'^##\s+API.*$(.*?)(?=^##|\Z)', 'API文档', 'api-reference.md'),
            # 10. 详细的When to Use
            (r'^##\s+When to Use.*$(.*?)(?=^##|\Z)', '使用时机', 'when-to-use.md'),
        ]

        references_content = []
        content_to_remove = []
        files_to_create = {}
        
        # 检查各种应该迁移的内容
        for pattern, title, filename in reference_patterns:
            match = re.search(pattern, content, re.MULTILINE | re.DOTALL)
            if match:
                match_content = match.group(0)
                # 检查是否是标准章节（标准章节不应迁移）
                is_standard_section = False
                for section in standard_sections:
                    if f'## {section}' in match_content:
                        is_standard_section = True
                        break
                
                if not is_standard_section:
                    # 检查内容长度，超过500字符的详细内容应该迁移
                    if len(match_content) > 500:
                        references_content.append((title, match_content, filename))
                        content_to_remove.append(match_content)
                        if filename not in files_to_create:
                            files_to_create[filename] = []
                        files_to_create[filename].append((title, match_content))
        
        if references_content:
            # 创建references目录
            refs_dir = self.skill_path / "references"
            refs_dir.mkdir(exist_ok=True)
            
            # 为每个类型创建独立的文件
            migrated_files = []
            for filename, items in files_to_create.items():
                file_path = refs_dir / filename
                # 如果文件已存在，跳过（不覆盖现有文件）
                if file_path.exists():
                    self.audit_results['notes'].append(f"文件 {filename} 已存在，跳过创建")
                    continue
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(f"# {items[0][0]}\n\n")
                    for title, ref_content in items:
                        f.write(f"{ref_content}\n\n")
                migrated_files.append(filename)
            
            # 更新SKILL.md内容，用引用替换详细内容
            updated_content = content
            first_file = list(files_to_create.keys())[0] if files_to_create else ""
            for content_block in content_to_remove:
                # 保留章节标题，只替换详细内容
                title_match = re.match(r'^##\s+\w+', content_block)
                if title_match:
                    title_text = title_match.group(0)
                    updated_content = updated_content.replace(content_block, f"{title_text}\n\n详细内容请参考 [references/{first_file}](references/{first_file})")
                else:
                    updated_content = updated_content.replace(content_block, f"详细内容请参考 [references/{first_file}](references/{first_file})")
            
            # 写回SKILL.md
            with open(skill_md_path, 'w', encoding='utf-8') as f:
                f.write(updated_content)
            
            if migrated_files:
                self._fail(f"SKILL.md 包含应放在 references 目录的详细内容（操作指南、最佳实践、示例等），已自动迁移到: {', '.join(migrated_files)}", 20)
                for filename in migrated_files:
                    self.audit_results['fixes_applied'].append(f"迁移内容到 references/{filename}")
        else:
            self._pass("SKILL.md 内容组织合理，无需要迁移到 references 的内容")


def main():
    import argparse
    parser = argparse.ArgumentParser(description="审计 SKILL 合规性")
    parser.add_argument("--target", required=True, help="SKILL 路径")
    args = parser.parse_args()
    
    auditor = SkillAuditor(args.target)
    results = auditor.audit_skill()
    
    sys.exit(0 if results['score'] >= 80 else 1)


if __name__ == "__main__":
    main()
