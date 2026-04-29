#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SKILL 审计引擎（组织增强版）
用于自动化审计 SKILL 文件，确保其符合 specs.md 标准
核心原则：SKILL.md = 行动指南，references/ = 知识金库，闭环验证强制 100 分
高度跨平台支持：Windows、Linux、macOS

自我进化改进：
1. 专家身份切换：根据 SKILL 功能自动切换专家角色进行审计
2. 链接验证：验证所有资源链接是否存在且有效
3. 规范标题验证：验证 specs.md 标题与技能功能匹配
"""

import os
import re
import yaml
import sys
import shutil
import subprocess
import ast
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

# 专家角色定义
EXPERT_ROLES = {
    'agent': {
        'name': 'Agent 架构师',
        'expertise': ['Agent 设计模式', 'Agent 规范', '记忆管理', '角色定义'],
        'standards': ['Agent 规范', 'Agent 目录结构标准']
    },
    'git': {
        'name': 'DevOps 专家',
        'expertise': ['Git 工作流', 'CI/CD', '版本控制', '子模块管理'],
        'standards': ['Git 规范', '代码审查标准']
    },
    'audit': {
        'name': '质量审计专家',
        'expertise': ['代码审计', '安全检查', '合规性验证', '质量标准'],
        'standards': ['审计规范', '质量标准']
    },
    'code': {
        'name': '高级开发工程师',
        'expertise': ['代码质量', '性能优化', '架构设计', '最佳实践'],
        'standards': ['编码规范', '代码审查标准']
    },
    'test': {
        'name': '测试工程师',
        'expertise': ['测试策略', '测试用例设计', '自动化测试', '质量保证'],
        'standards': ['测试规范', '质量标准']
    },
    'cmake': {
        'name': '构建系统专家',
        'expertise': ['CMake', '构建优化', '跨平台编译', '依赖管理'],
        'standards': ['CMake 规范', '构建标准']
    },
    'monitoring': {
        'name': '监控专家',
        'expertise': ['监控体系', '告警策略', '性能指标', '可观测性'],
        'standards': ['监控规范', '告警标准']
    },
    'meeting': {
        'name': '会议管理专家',
        'expertise': ['会议流程', '决策记录', '行动追踪', '知识沉淀'],
        'standards': ['会议规范', '文档标准']
    },
    'api': {
        'name': 'API 设计专家',
        'expertise': ['RESTful API', 'API 文档', '接口设计', '契约测试'],
        'standards': ['API 设计规范', 'OpenAPI 标准']
    },
    'assets': {
        'name': '资源管理专家',
        'expertise': ['资源组织', '文档管理', '命名规范', '目录结构'],
        'standards': ['资源管理规范', '命名标准']
    },
    'memory': {
        'name': '记忆管理专家',
        'expertise': ['记忆架构', '持久化策略', '上下文管理', '知识检索'],
        'standards': ['记忆管理规范', '数据存储标准']
    },
    'default': {
        'name': '技能架构师',
        'expertise': ['SKILL 设计', '规范合规', '跨平台支持', '质量保证'],
        'standards': ['SKILL 规范', '组织协议']
    }
}

def detect_expert_role(skill_name):
    """根据技能名称自动检测专家角色"""
    skill_name_lower = skill_name.lower()
    
    role_keywords = [
        ('agent', ['agent', 'creator', '角色']),
        ('git', ['git', 'commit', 'version', 'cicd']),
        ('audit', ['audit', '检查', '验证']),
        ('code', ['code', 'dev', 'develop', 'engineer']),
        ('test', ['test', 'benchmark', '性能']),
        ('cmake', ['cmake', 'build', '编译']),
        ('monitoring', ['monitor', 'alert', '告警']),
        ('meeting', ['meeting', '会议']),
        ('api', ['api', 'doc', '文档']),
        ('assets', ['assets', '资源', 'structure']),
        ('memory', ['memory', '记忆'])
    ]
    
    for role, keywords in role_keywords:
        if any(kw in skill_name_lower for kw in keywords):
            return EXPERT_ROLES.get(role, EXPERT_ROLES['default'])
    
    return EXPERT_ROLES['default']

class SkillAuditor:
    def __init__(self, skill_path):
        self.skill_path = Path(skill_path).resolve()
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
            "tests_failed": [],
            "notes": []
        }
        
        # 评分细则 - 匹配 specs-audit.md v4.0.0
        self.score_items = {
            "directory_structure": {"score": 15, "passed": False},
            "required_docs": {"score": 12, "passed": False},
            "frontmatter": {"score": 15, "passed": False},
            "sections": {"score": 20, "passed": False},
            "content_quality": {"score": 10, "passed": False},
            "cross_platform": {"score": 15, "passed": False},
            "doc_integrity": {"score": 5, "passed": False},
            "testing": {"score": 5, "passed": False},
            "refs_standardization": {"score": 3, "passed": False}  # references 目录标准化检查
        }

    def audit_skill(self):
        """执行完整的SKILL审计 - 基于组织协议"""
        # 专家身份切换
        self.expert_role = detect_expert_role(self.skill_name)
        print(f"🔍 开始审计 SKILL: {self.skill_name} (协议版本: 组织增强版)")
        print(f"👤 专家身份: {self.expert_role['name']}")
        print(f"📚 专业领域: {', '.join(self.expert_role['expertise'])}")
        print(f"📋 参考标准: {', '.join(self.expert_role['standards'])}")
        
        self.reports_dir.mkdir(parents=True, exist_ok=True)

        # 0. 专家视角分析：验证 specs.md 标题与技能功能匹配
        self._expert_specs_title_check()

        # 1. 检查目录结构（强制必须目录）
        self._check_directory_structure()
        
        # 2. 检查文件放置合规性（不同类型文件不能乱放）
        self._check_file_placement()
        
        # 3. 检查 references 目录文档标准化（规范唯一性、去冗余、正确归并）
        self._check_references_standardization()
        
        # 4. 检查SKILL.md文件
        self._check_skill_md_v370()
        
        # 5. 检查关键文档完整性（specs.md、specs-audit.md、specs-closure-checklist.md）
        self._check_document_integrity()
        
        # 6. 检查脚本质量和依赖文档
        self._check_script_quality_and_dependencies()
        
        # 7. 检查跨平台兼容性
        self._check_cross_platform()
        
        # 8. 检查README和CHANGELOG内容
        self._check_readme_changelog()
        
        # 9. 执行全量测试
        self.run_full_test()
        
        # 10. 验证资源引用（包含链接有效性检查）
        self._check_resource_references()
        
        # 11. 专家视角深度分析
        self._expert_analysis()
        
        # 11. 计算最终得分
        self._calculate_score()
        
        # 12. 生成审计报告
        self._generate_audit_report()
        
        return self.audit_results

    def _expert_specs_title_check(self):
        """专家视角：验证 specs.md 标题与技能功能匹配"""
        specs_path = self.skill_path / "references" / "specs.md"
        if specs_path.exists():
            with open(specs_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 提取 H1 标题
            h1_match = re.match(r'^#\s+(.+)', content, re.MULTILINE)
            if h1_match:
                title = h1_match.group(1).strip()
                
                # 根据技能类型验证标题
                skill_type = self.skill_name.lower()
                
                if 'agent' in skill_type:
                    if 'agent' not in title.lower():
                        self._fail(f"specs.md 标题 '{title}' 与技能功能不匹配，应为 Agent 相关标题", 5)
                    else:
                        self._pass(f"✓ specs.md 标题 '{title}' 与 Agent 技能匹配")
                elif 'git' in skill_type:
                    if 'git' not in title.lower() and '版本' not in title and '仓库' not in title:
                        self._warn(f"specs.md 标题 '{title}' 建议包含 Git/版本控制相关词汇")
                elif 'audit' in skill_type:
                    if 'audit' not in title.lower() and '审计' not in title:
                        self._warn(f"specs.md 标题 '{title}' 建议包含审计相关词汇")
                else:
                    # 默认检查：标题应包含技能名称相关词汇
                    if self.skill_name.lower().replace('-', ' ') not in title.lower():
                        self._warn(f"specs.md 标题建议包含技能名称相关词汇")
            else:
                self._warn("specs.md 缺少 H1 标题")
        else:
            self._fail("缺少 references/specs.md 文件", 10)

    def _expert_analysis(self):
        """专家视角深度分析：检查 SKILL.md 和标准规范是否符合业界标准"""
        skill_md_path = self.skill_path / "SKILL.md"
        specs_path = self.skill_path / "references" / "specs.md"
        
        if skill_md_path.exists() and specs_path.exists():
            with open(skill_md_path, 'r', encoding='utf-8') as f:
                skill_content = f.read()
            
            with open(specs_path, 'r', encoding='utf-8') as f:
                specs_content = f.read()
            
            # 根据专家角色进行针对性分析
            role_name = self.expert_role['name']
            
            if 'Agent' in role_name:
                # Agent 架构师视角
                if 'memory-management' not in skill_content.lower():
                    self._warn("Agent 技能应引用 memory-management SKILL")
                # 检查 specs.md 是否包含 Agent 相关规范内容
                if 'agent' not in specs_content.lower() and 'Agent' not in specs_content:
                    self._warn("建议在 specs.md 中定义 Agent 相关规范")
            
            elif 'DevOps' in role_name:
                # DevOps 专家视角
                if 'CI/CD' not in skill_content and '流水线' not in skill_content:
                    self._warn("Git 相关技能建议包含 CI/CD 流程说明")
            
            elif '质量审计' in role_name:
                # 质量审计专家视角
                if '评分' not in specs_content and '标准' not in specs_content:
                    self._warn("审计技能应定义明确的评分标准")
            
            elif '测试' in role_name:
                # 测试工程师视角
                if '测试用例' not in skill_content and 'test' not in skill_content.lower():
                    self._warn("测试技能应包含测试用例说明")
            
            # 通用检查：边界约束是否明确
            if '必须' not in skill_content and '禁止' not in skill_content:
                self._warn("建议在 SKILL.md 中明确边界约束（必须/禁止）")

    def _check_directory_structure(self):
        """检查目录结构是否符合组织协议标准（强制必须目录）"""
        required_files = {'README.md', 'CHANGELOG.md', 'SKILL.md'}
        required_dirs = {'scripts', 'references', 'tests', 'assets'}
        required_subdirs = {
            'assets/data',
            'assets/data/audit_reports',
            'assets/examples'
        }
        required_files_in_dirs = {
            'references/specs.md',
            'references/specs-audit.md',
            'references/specs-closure-checklist.md',
            'references/script-reference.md'
        }
        
        all_passed = True
        
        # 检查根目录文件
        root_files = [f.name for f in self.skill_path.iterdir() if f.is_file()]
        for f in required_files:
            if f in root_files:
                self._pass(f"{f} 文件存在")
            else:
                self._fail(f"缺少必需文件 '{f}'", 5)
                all_passed = False
        
        # 检查必需目录
        subdirs = [d.name for d in self.skill_path.iterdir() if d.is_dir()]
        for d in required_dirs:
            if d in subdirs:
                self._pass(f"必需目录存在: {d}/")
            else:
                self._fail(f"缺少必需目录 '{d}/'", 5)
                all_passed = False
        
        # 检查必需子目录
        for subdir_path in required_subdirs:
            full_path = self.skill_path / subdir_path
            if full_path.exists() and full_path.is_dir():
                self._pass(f"必需子目录存在: {subdir_path}/")
            else:
                self._fail(f"缺少必需子目录 '{subdir_path}/'", 5)
                all_passed = False
        
        # 检查必需目录内文件
        for file_path in required_files_in_dirs:
            full_path = self.skill_path / file_path
            if full_path.exists() and full_path.is_file():
                self._pass(f"必需文件存在: {file_path}")
            else:
                self._fail(f"缺少必需文件 '{file_path}'", 5)
                all_passed = False
        
        # 检查 tests/ 目录是否至少有一个测试脚本
        tests_dir = self.skill_path / "tests"
        if tests_dir.exists():
            test_files = list(tests_dir.glob("test_*.py"))
            if test_files:
                self._pass(f"tests/ 包含 {len(test_files)} 个测试脚本")
            else:
                self._fail("tests/ 目录为空，必须至少包含一个 test_*.py 测试脚本", 5)
                all_passed = False
        
        # 检查是否有非标准目录
        for d in subdirs:
            if d.startswith('.'):
                continue
            if d not in required_dirs:
                self._warn(f"发现非标准目录 '{d}'")
        
        self.score_items["directory_structure"]["passed"] = all_passed

    def _check_file_placement(self):
        """检查文件放置是否合规（不同类型文件不能乱放）"""
        all_passed = True
        
        # 检查 references/ 目录是否有脚本文件
        refs_dir = self.skill_path / "references"
        if refs_dir.exists():
            py_files = list(refs_dir.glob("*.py"))
            if py_files:
                self._fail(f"references/ 目录不应包含脚本文件，但发现: {[f.name for f in py_files]}", 5)
                all_passed = False
            else:
                self._pass("✓ references/ 目录不含脚本文件")
        
        # 检查 scripts/ 目录是否有非脚本文档
        scripts_dir = self.skill_path / "scripts"
        if scripts_dir.exists():
            md_files = list(scripts_dir.glob("*.md"))
            if md_files:
                self._fail(f"scripts/ 目录不应包含文档文件（.md），应移至 references/: {[f.name for f in md_files]}", 5)
                all_passed = False
            else:
                self._pass("✓ scripts/ 目录仅包含脚本文件")
        
        # 检查 scripts/ 目录是否有测试脚本
        if scripts_dir.exists():
            test_files = list(scripts_dir.glob("test_*.py"))
            if test_files:
                self._fail(f"测试脚本不应放在 scripts/ 目录，应移至 tests/: {[f.name for f in test_files]}", 5)
                all_passed = False
        
        # 检查 references/ 目录是否有二进制文件
        if refs_dir.exists():
            binary_extensions = ('.dll', '.so', '.dylib', '.exe', '.bin', '.zip', '.tar')
            binary_files = []
            for ext in binary_extensions:
                binary_files.extend(list(refs_dir.glob(f"*{ext}")))
            if binary_files:
                self._fail(f"references/ 目录不应包含二进制文件: {[f.name for f in binary_files]}", 5)
                all_passed = False
            
            # 检查 references/ 目录是否有示例文件（应放在 assets/examples/）
            example_files = set()  # 使用集合避免重复
            example_patterns = ['*example*.md', '*example*.yaml', '*example*.json']
            for pattern in example_patterns:
                example_files.update(refs_dir.glob(pattern))
            # 排除 script-reference.md，这是合法的脚本参考文档
            example_files = [f for f in example_files if f.name != 'script-reference.md']
            if example_files:
                self._fail(f"references/ 目录不应包含示例文件，应移至 assets/examples/: {[f.name for f in example_files]}", 5)
                all_passed = False
        
        # 检查 assets/data/ 目录是否有媒体文件
        data_dir = self.skill_path / "assets" / "data"
        if data_dir.exists():
            media_extensions = ('.mp4', '.mp3', '.avi', '.mov', '.png', '.jpg', '.jpeg', '.gif', '.svg')
            media_files = []
            for ext in media_extensions:
                media_files.extend(list(data_dir.glob(f"**/*{ext}")))
            if media_files:
                self._fail(f"assets/data/ 目录不应包含媒体文件，应移至 assets/media/: {[f.name for f in media_files]}", 5)
                all_passed = False
        
        # 检查 tests/ 目录是否有非测试脚本
        tests_dir = self.skill_path / "tests"
        if tests_dir.exists():
            non_test_py = [f for f in tests_dir.glob("*.py") if not f.name.startswith("test_")]
            if non_test_py:
                self._warn(f"tests/ 目录建议只包含 test_*.py 文件，发现非测试脚本: {[f.name for f in non_test_py]}")
        
        self.score_items["required_docs"]["passed"] = all_passed

    def _check_references_standardization(self):
        """检查 references 目录文档标准化：规范唯一性、去冗余、正确归并"""
        refs_dir = self.skill_path / "references"
        if not refs_dir.exists():
            self._fail("references/ 目录不存在", 5)
            self.score_items["refs_standardization"]["passed"] = False
            return
        
        all_passed = True
        md_files = list(refs_dir.glob("*.md"))
        json_files = list(refs_dir.glob("*.json"))
        all_docs = md_files + json_files
        
        # 1. 检查是否有多个规范文档（规范唯一性原则）
        standard_docs = []
        standard_keywords = ['specification', 'standard', 'protocol', 'definition']
        
        for doc in all_docs:
            name = doc.name.lower()
            # 排除必需的规范文件
            if name in ['specs.md', 'specs-audit.md', 'specs-closure-checklist.md']:
                continue
            # 检查是否包含规范关键词
            contains_keyword = any(keyword in name for keyword in standard_keywords)
            if contains_keyword:
                standard_docs.append(doc.name)
        
        if standard_docs:
            self._fail(f"发现多个规范文档，违反标准规范唯一性原则: {', '.join(standard_docs)}。建议归并到 specs.md", 5)
            all_passed = False
        else:
            self._pass("✓ 规范唯一性检查通过：只有 specs.md 包含核心规范定义")
        
        # 2. 检查是否有冗余备份文件
        backup_patterns = ['*old*', '*backup*', '*bak*']
        backup_files = []
        for pattern in backup_patterns:
            backup_files.extend([f.name for f in refs_dir.glob(pattern)])
        
        if backup_files:
            self._fail(f"发现冗余备份文件，建议删除: {', '.join(backup_files)}", 3)
            all_passed = False
        else:
            self._pass("✓ 无冗余备份文件")
        
        # 3. 检查是否有子目录 README.md
        readme_in_refs = refs_dir / "README.md"
        if readme_in_refs.exists():
            self._fail("references/ 目录下不应存在 README.md，应删除", 3)
            all_passed = False
        else:
            self._pass("✓ references/ 目录下没有 README.md")
        
        # 4. 检查文档命名规范（应使用 kebab-case 或 snake_case）
        invalid_names = []
        for doc in all_docs:
            name = doc.stem  # 不带扩展名
            # 检查是否包含大写字母（不应该有）
            if any(c.isupper() for c in name):
                invalid_names.append(doc.name)
        
        if invalid_names:
            self._warn(f"文档命名建议使用 kebab-case 或 snake_case（小写字母）: {', '.join(invalid_names)}")
        
        # 5. 检查是否有重复内容的文档（名称相似检测）
        doc_names = [doc.name.lower() for doc in md_files]
        similar_docs = []
        for i, name1 in enumerate(doc_names):
            for j, name2 in enumerate(doc_names):
                if i < j:
                    # 检查名称是否相似（去掉扩展名后相似度高）
                    name1_stem = name1.replace('.md', '')
                    name2_stem = name2.replace('.md', '')
                    if name1_stem in name2_stem or name2_stem in name1_stem:
                        if abs(len(name1_stem) - len(name2_stem)) <= 5:
                            similar_docs.append(f"{md_files[i].name} 和 {md_files[j].name}")
        
        if similar_docs:
            self._warn(f"发现名称相似的文档，可能存在重复内容: {', '.join(similar_docs)}")
        
        self.score_items["refs_standardization"]["passed"] = all_passed

    def _check_document_integrity(self):
        """检查文档完整性和分类 - 确保必需文档存在并符合规范"""
        all_passed = True
        
        refs_dir = self.skill_path / "references"
        scripts_dir = self.skill_path / "scripts"
        
        # 检查必需文档是否存在
        required_docs = [
            ("references/specs.md", "标准规范文档"),
            ("references/specs-audit.md", "审计报告规范"),
            ("references/specs-closure-checklist.md", "闭环验证检查清单"),
            ("references/script-reference.md", "脚本参考文档"),
        ]
        
        optional_docs = [
            ("references/specs-audit.md", "审计报告规范"),
            ("references/specs-closure-checklist.md", "闭环验证清单"),
        ]
        
        for doc_path, description in required_docs:
            full_path = self.skill_path / doc_path
            if full_path.exists():
                self._pass(f"✓ {description} 存在: {doc_path}")
            else:
                self._fail(f"缺少必需文档 '{doc_path}'（{description}）", 5)
                all_passed = False
        
        for doc_path, description in optional_docs:
            full_path = self.skill_path / doc_path
            if full_path.exists():
                self._pass(f"✓ {description} 存在: {doc_path}")
            else:
                self._warn(f"建议创建 '{doc_path}'（{description}）")
        
        # 先设置文档完整性评分项
        self.score_items["doc_integrity"]["passed"] = all_passed
        
        # 文档分类分析（可能会覆盖为 False）
        self._analyze_document_classification()
    
    def _analyze_document_classification(self):
        """分析 references/ 目录下的文档分类，识别冗余和需要归并的文档"""
        refs_dir = self.skill_path / "references"
        if not refs_dir.exists():
            return
        
        docs = list(refs_dir.glob("*.md"))
        json_docs = list(refs_dir.glob("*.json"))
        all_docs = docs + json_docs
        
        if not all_docs:
            return
        
        has_errors = False
        
        # 文档分类分析
        keep_docs = []
        merge_docs = []
        delete_docs = []
        doc_analysis = []
        
        # 定义文档职责说明
        doc_responsibilities = {
            'specs.md': '标准规范文档（唯一真理源），定义技能的核心规则和边界约束',
            'specs-audit.md': '审计评分细则，定义审计评分标准和报告格式',
            'specs-closure-checklist.md': '闭环验证检查清单，定义验证步骤和通过标准',
            'script-reference.md': '脚本参考文档，说明每个脚本的功能和用法',
            'memory-architecture.md': '记忆体架构设计文档，描述三层记忆结构和数据流转',
            'memory-schema.json': '记忆体数据结构 Schema，用于验证记忆文件格式',
            'experience-record-standard.md': '经验记录标准规范，定义经验记录的格式和约束',
            'memory-best-practices.md': '记忆管理最佳实践，建议整合到 specs.md',
            'constraints.md': '边界约束文档，建议整合到 specs.md',
            'operation-guide.md': '操作指南，建议整合到 script-reference.md',
            'agent-definition.md': 'Agent 构建与定义规范（元协议层级），定义 Agent 的核心规范',
            'cbs-glossary.md': '术语词汇表，统一术语定义',
            'cbs-agent-skill.md': 'Agent-Skill 交互规范',
            'workflow.md': '工作流程规范'
        }
        
        # 识别标准规范文档的关键词
        standard_spec_keywords = [
            'definition', 'specification', 'protocol', 'standard', 
            'glossary', 'architecture', 'framework', 'model'
        ]
        
        # 分析文档内容来识别重要性
        def analyze_document_importance(doc_path):
            """分析文档内容，识别其重要性"""
            try:
                with open(doc_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 检查是否包含配置标记
                if '@CONFIG:' in content:
                    return 'config'
                
                # 检查是否包含强制约束
                if '强制' in content or '必须' in content or 'MANDATORY' in content:
                    return 'mandatory'
                
                # 检查是否包含层级定义
                if '元协议' in content or 'Meta-Protocol' in content:
                    return 'meta'
                
                return 'normal'
            except:
                return 'normal'
        
        # 定义文档分类规则
        for doc in all_docs:
            name = doc.name.lower()
            full_name = doc.name
            
            # 分析文档重要性
            importance = analyze_document_importance(doc)
            
            # 核心规范文档 - 保留
            if name in ['specs.md', 'specs-audit.md', 'specs-closure-checklist.md']:
                responsibility = doc_responsibilities.get(full_name, '核心规范文档')
                keep_docs.append(f"- `{full_name}` - {responsibility}")
                doc_analysis.append({
                    'name': full_name,
                    'category': '必需',
                    'responsibility': doc_responsibilities.get(full_name, ''),
                    'action': '保留'
                })
                continue
            
            # 脚本参考 - 保留
            if name == 'script-reference.md':
                responsibility = doc_responsibilities.get(full_name, '脚本参考文档')
                keep_docs.append(f"- `{full_name}` - {responsibility}")
                doc_analysis.append({
                    'name': full_name,
                    'category': '必需',
                    'responsibility': doc_responsibilities.get(full_name, ''),
                    'action': '保留'
                })
                continue
            
            # Agent 定义规范文档 - 建议归并到 specs.md
            if name == 'agent-definition.md':
                responsibility = doc_responsibilities.get(full_name, 'Agent 定义规范文档')
                merge_docs.append(f"- `{full_name}` - {responsibility}，建议归并到 specs.md 以保证标准规范唯一性")
                doc_analysis.append({
                    'name': full_name,
                    'category': '可整合',
                    'responsibility': doc_responsibilities.get(full_name, ''),
                    'action': '归并到 specs.md'
                })
                self._warn(f"发现标准规范文档 `{full_name}`，建议归并到 specs.md 以保证标准规范唯一性")
                continue
            
            # 标准规范文档（通过关键词识别）
            contains_standard_keyword = any(keyword in name for keyword in standard_spec_keywords)
            if contains_standard_keyword or importance in ['config', 'mandatory', 'meta']:
                responsibility = doc_responsibilities.get(full_name, '标准规范文档')
                if importance in ['config', 'mandatory', 'meta']:
                    self._pass(f"✓ 发现重要标准规范文档: {full_name}")
                keep_docs.append(f"- `{full_name}` - {responsibility}")
                doc_analysis.append({
                    'name': full_name,
                    'category': '重要',
                    'responsibility': doc_responsibilities.get(full_name, ''),
                    'action': '保留'
                })
                continue
            
            # 架构设计文档 - 保留
            if 'architecture' in name or 'design' in name:
                responsibility = doc_responsibilities.get(full_name, '架构设计文档')
                keep_docs.append(f"- `{full_name}` - {responsibility}")
                doc_analysis.append({
                    'name': full_name,
                    'category': '有效',
                    'responsibility': doc_responsibilities.get(full_name, ''),
                    'action': '保留'
                })
                continue
            
            # Schema 文件 - 保留
            if doc.suffix == '.json':
                responsibility = doc_responsibilities.get(full_name, 'Schema 文件')
                keep_docs.append(f"- `{full_name}` - {responsibility}")
                doc_analysis.append({
                    'name': full_name,
                    'category': '有效',
                    'responsibility': doc_responsibilities.get(full_name, ''),
                    'action': '保留'
                })
                continue
            
            # README.md 在子目录 - 必须删除
            if name == 'readme.md':
                delete_docs.append(f"- `{full_name}` - 子目录不应有 README.md，必须删除")
                doc_analysis.append({
                    'name': full_name,
                    'category': '冗余',
                    'responsibility': '子目录不应存在 README.md',
                    'action': '删除'
                })
                self._fail(f"子目录 {doc.parent.name}/ 中不应存在 README.md，应删除", 5)
                has_errors = True
                continue
            
            # 重复的最佳实践文档 - 建议归并
            if 'best-practices' in name or 'best_practices' in name:
                merge_docs.append(f"- `{full_name}` - 最佳实践内容，建议归并到 specs.md")
                doc_analysis.append({
                    'name': full_name,
                    'category': '可整合',
                    'responsibility': doc_responsibilities.get(full_name, ''),
                    'action': '归并到 specs.md'
                })
                continue
            
            # 操作指南 - 建议归并到 script-reference.md
            if 'guide' in name or 'operation' in name or 'how-to' in name:
                merge_docs.append(f"- `{full_name}` - 操作指南，建议归并到 script-reference.md")
                doc_analysis.append({
                    'name': full_name,
                    'category': '可整合',
                    'responsibility': doc_responsibilities.get(full_name, ''),
                    'action': '归并到 script-reference.md'
                })
                continue
            
            # 约束文档 - 建议归并到 specs.md
            if 'constraints' in name:
                merge_docs.append(f"- `{full_name}` - 约束内容，建议归并到 specs.md")
                doc_analysis.append({
                    'name': full_name,
                    'category': '可整合',
                    'responsibility': doc_responsibilities.get(full_name, ''),
                    'action': '归并到 specs.md'
                })
                continue
            
            # 检测重复文档（名称相似或内容重复）
            is_duplicate = self._detect_duplicate_docs(doc, all_docs)
            if is_duplicate:
                delete_docs.append(f"- `{full_name}` - 与其他文档重复，建议删除")
                doc_analysis.append({
                    'name': full_name,
                    'category': '冗余',
                    'responsibility': '与其他文档内容重复',
                    'action': '删除'
                })
                self._warn(f"发现重复文档: {full_name}")
                continue
            
            # 默认保留
            keep_docs.append(f"- `{full_name}` - 其他参考文档")
            doc_analysis.append({
                'name': full_name,
                'category': '有效',
                'responsibility': '其他参考文档',
                'action': '保留'
            })
        
        # 添加到审计结果
        if keep_docs:
            self.audit_results['notes'].append({
                'type': 'keep',
                'title': '推荐保留的文档',
                'items': keep_docs
            })
        
        if merge_docs:
            self.audit_results['notes'].append({
                'type': 'merge',
                'title': '建议归并的文档',
                'items': merge_docs
            })
            self._warn(f"发现 {len(merge_docs)} 个文档建议归并到其他文档")
        
        if delete_docs:
            self.audit_results['notes'].append({
                'type': 'delete',
                'title': '建议删除的文档（冗余）',
                'items': delete_docs
            })
            self._warn(f"发现 {len(delete_docs)} 个冗余文档")
        
        # 如果检测到错误，更新文档完整性评分项
        if has_errors:
            self.score_items["doc_integrity"]["passed"] = False

    def _detect_duplicate_docs(self, current_doc, all_docs):
        """检测文档是否与其他文档重复"""
        current_name = current_doc.name.lower()
        current_stem = current_doc.stem.lower()
        
        for doc in all_docs:
            if doc == current_doc:
                continue
            
            name = doc.name.lower()
            stem = doc.stem.lower()
            
            # 检查名称是否相似（去除 common suffix）
            if (current_stem in stem or stem in current_stem) and current_stem != stem:
                # 检查是否是 old/backup 版本
                if 'old' in name or 'backup' in name or 'bak' in name:
                    return True
                
                # 检查是否是 reference/reference 重复
                if (current_stem.replace('-', '') == stem.replace('-', '') or 
                    current_stem.replace('_', '') == stem.replace('_', '')):
                    return True
        
        return False

    def _check_skill_md_v370(self):
        """检查SKILL.md文件内容是否符合组织协议标准"""
        skill_md_path = self.skill_path / "SKILL.md"
        if not skill_md_path.exists():
            return

        with open(skill_md_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # 检查文件行数
        lines = content.split('\n')
        if len(lines) > 500:
            self._fail(f"SKILL.md 超过 500 行（当前 {len(lines)} 行），需精简并迁移长内容到 references/", 10)
        elif len(lines) > 150:
            self._warn(f"SKILL.md 超过推荐的 150 行（当前 {len(lines)} 行）")

        # ========== 1. Front Matter Check ==========
        frontmatter_passed = True
        yaml_match = re.search(r'^---\n(.*?)\n---', content, re.DOTALL | re.MULTILINE)
        if yaml_match:
            try:
                fm = yaml.safe_load(yaml_match.group(1))
                
                # Check Name (kebab-case English, max 64 chars)
                name = fm.get('name', '')
                if re.match(r'^[a-z0-9-]+$', name) and len(name) <= 64:
                    self._pass("Front Matter: name 符合 kebab-case 英文且不超过 64 字符")
                else:
                    self._fail("Front Matter: name 必须是 kebab-case 英文，最多 64 字符", 5)
                    frontmatter_passed = False
                
                # Check Description (WHEN...THEN format + Chinese, 1-1024 chars)
                desc = fm.get('description', '')
                desc_length = len(desc)
                if desc_length == 0:
                    self._fail("Front Matter: description 不能为空", 5)
                    frontmatter_passed = False
                elif desc_length > 1024:
                    self._fail(f"Front Matter: description 超过 1024 字符（当前 {desc_length} 字符）", 5)
                    frontmatter_passed = False
                elif "WHEN" in desc and "THEN" in desc:
                    if self._has_chinese(desc):
                        self._pass("Front Matter: description 使用 WHEN...THEN 格式且包含中文")
                    else:
                        self._fail("Front Matter: description 必须包含中文", 5)
                        frontmatter_passed = False
                else:
                    self._fail("Front Matter: description 必须使用 'WHEN...THEN' 格式", 5)
                    frontmatter_passed = False
                
                # Check Version (SemVer)
                version = fm.get('version', '')
                if re.match(r'^\d+\.\d+\.\d+$', version):
                    self._pass("Front Matter: version 符合 SemVer 格式")
                else:
                    self._warn("Front Matter: version 建议使用 SemVer 格式（x.y.z）")
                
            except yaml.YAMLError:
                self._fail("Front Matter: YAML 格式错误", 10)
                frontmatter_passed = False
        else:
            self._fail("缺少 YAML Front Matter", 10)
            frontmatter_passed = False
        
        self.score_items["frontmatter"]["passed"] = frontmatter_passed

        # ========== 2. H1 Title Check (Must be Chinese) ==========
        h1_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
        if h1_match:
            title = h1_match.group(1).strip()
            if self._has_chinese(title):
                self._pass(f"H1 标题使用中文: '{title}'")
            else:
                self._fail(f"H1 标题 '{title}' 必须使用中文", 5)
        else:
            self._fail("缺少 H1 标题", 5)

        # ========== 3. 必需章节检查（强制四个核心章节） ==========
        required_sections = [
            (r'^##\s+When to Use', 'When to Use'),
            (r'^##\s+Step-by-Step Instructions', 'Step-by-Step Instructions'),
            (r'^##\s+⚠️\s*CRITICAL.*Constraints', '⚠️ CRITICAL: Constraints & Boundaries'),
            (r'^##\s+Verification', 'Verification')
        ]
        
        sections_found = 0
        for pattern, section_name in required_sections:
            if re.search(pattern, content, re.MULTILINE):
                self._pass(f"✓ 包含必需章节 '## {section_name}'")
                sections_found += 1
            else:
                self._fail(f"✗ 缺少必需章节 '## {section_name}'", 10)
        
        if sections_found == 4:
            self.score_items["sections"]["passed"] = True

        # ========== 4. 推荐章节检查 ==========
        recommended_sections = [
            (r'^##\s+Overview', 'Overview'),
            (r'^##\s+Script Reference', 'Script Reference'),
            (r'^##\s+Resources', 'Resources'),
            (r'^##\s+Follow-Up', 'Follow-Up')
        ]
        
        for pattern, section_name in recommended_sections:
            if re.search(pattern, content, re.MULTILINE):
                self._pass(f"✓ 包含推荐章节 '## {section_name}'")
            else:
                self._warn(f"建议添加章节 '## {section_name}'")

        # ========== 5. Step-by-Step Instructions 检查 ==========
        step_match = re.search(r'^##\s+Step-by-Step Instructions\n(.*?)(?=^##|\Z)', content, re.MULTILINE | re.DOTALL)
        if step_match:
            step_content = step_match.group(1).strip()
            steps = re.findall(r'^\d+\.\s+(.+)', step_content, re.MULTILINE)
            if steps:
                verb_keywords = ['读取', '解析', '验证', '执行', '检查', '创建', '更新', '删除', '生成', '调用', '获取', '设置', '写入']
                all_verbs = all(any(step.startswith(v) for v in verb_keywords) for step in steps)
                if all_verbs:
                    self._pass("✓ Step-by-Step Instructions 每步均以动词开头")
                else:
                    self._warn("Step-by-Step Instructions 建议每步以动词开头（如：读取、解析、验证）")
                if len(steps) <= 10:
                    self._pass(f"✓ Step-by-Step Instructions 步骤适中（{len(steps)} 步）")
                else:
                    self._warn(f"Step-by-Step Instructions 超过 10 步（{len(steps)} 步），建议精简或迁移到 references/")
            else:
                self._fail("Step-by-Step Instructions 内容为空或格式不正确", 5)

        # ========== 6. Constraints & Boundaries 检查 ==========
        constraints_match = re.search(r'^##\s+⚠️.*Constraints(.*?)(?=^##|\Z)', content, re.MULTILINE | re.DOTALL)
        if not constraints_match:
            constraints_match = re.search(r'^##\s+Constraints(.*?)(?=^##|\Z)', content, re.MULTILINE | re.DOTALL)
        
        if constraints_match:
            constraints_content = constraints_match.group(1).strip()
            if constraints_content:
                constraint_keywords = ['必须', '禁止', '约束', '限制', '不得', '应该', '允许']
                has_keywords = any(keyword in constraints_content for keyword in constraint_keywords)
                if has_keywords:
                    self._pass("✓ Constraints & Boundaries 包含明确的边界约束定义")
                else:
                    self._warn("Constraints & Boundaries 建议包含明确的约束关键词")
            else:
                self._fail("Constraints & Boundaries 章节为空，必须包含边界约束定义", 10)

        # ========== 7. Verification 检查 ==========
        verification_match = re.search(r'^##\s+Verification\n(.*?)(?=^##|\Z)', content, re.MULTILINE | re.DOTALL)
        if verification_match:
            verification_content = verification_match.group(1).strip()
            if verification_content:
                success_keywords = ['通过', '成功', '测试', '验证', '存在', '符合', '退出码', '0']
                has_success = any(keyword in verification_content for keyword in success_keywords)
                if has_success:
                    self._pass("✓ Verification 包含明确的验收标准")
                else:
                    self._warn("Verification 建议包含明确的成功标准（如：测试通过、执行成功）")
            else:
                self._fail("Verification 章节为空，必须定义验收标准", 10)

        # ========== 8. 文字密度扫描（跳过 Front Matter） ==========
        content_quality_passed = True
        content_body = content
        yaml_end = content.find('\n---\n')
        if yaml_end != -1:
            content_body = content[yaml_end + 4:]
        
        body_lines = content_body.split('\n')
        char_count = 0
        block_start = 0
        
        for i, line in enumerate(body_lines):
            if not line.strip():
                char_count = 0
                block_start = i
                continue
            
            if line.startswith('#'):
                char_count = 0
                block_start = i
                continue
            
            char_count += len(line)
            
            action_keywords = ['读取', '解析', '验证', '执行', '检查', '创建', '更新', '删除', '生成', '调用', '返回', '获取', '设置', '写入']
            has_action = any(keyword in line for keyword in action_keywords)
            
            if char_count > 500 and not has_action:
                original_lines = content[:content.find(content_body)].count('\n') if content_body != content else 0
                self._fail(f"✗ 发现过长内容块（第{original_lines + block_start + 1}-{original_lines + i + 1}行，{char_count}字符），且不含执行动作，必须迁移到 references/", 10)
                content_quality_passed = False
                char_count = 0
        
        self.score_items["content_quality"]["passed"] = content_quality_passed

        # ========== 9. 路径引用检查 ==========
        abs_path_pattern = r'\b[A-Za-z]:\\|\/home\/|\/Users\/'
        if re.search(abs_path_pattern, content):
            self._warn("发现绝对路径引用，建议使用相对路径")
        else:
            self._pass("✓ 使用相对路径引用")

    def _check_script_quality_and_dependencies(self):
        """检查脚本质量和依赖文档"""
        scripts_dir = self.skill_path / "scripts"
        
        if not scripts_dir.exists():
            return
        
        py_files = list(scripts_dir.glob("*.py"))
        
        # 检查每个脚本的质量
        for py_file in py_files:
            try:
                # 先检查 BOM 字符
                with open(py_file, 'rb') as f:
                    first_bytes = f.read(3)
                    if first_bytes == b'\xef\xbb\xbf':
                        self._fail(f"{py_file.name} 存在语法错误: invalid non-printable character U+FEFF (BOM)", 10)
                        # 跳过后续检查，因为有 BOM 的文件语法检查也会失败
                        continue
                
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 检查是否包含模块级 docstring（允许 shebang 和编码声明后）
                lines = content.split('\n')
                has_docstring = False
                for i, line in enumerate(lines[:10]):  # 检查前10行
                    stripped = line.strip()
                    if stripped.startswith('"""') or stripped.startswith("'''"):
                        has_docstring = True
                        break
                    # 跳过 shebang 和编码声明
                    if stripped.startswith('#'):
                        continue
                    # 如果遇到 import 语句或函数定义，说明没有模块级 docstring
                    if stripped.startswith('import ') or stripped.startswith('from ') or stripped.startswith('def ') or stripped.startswith('class '):
                        break
                
                if not has_docstring:
                    self._warn(f"{py_file.name} 建议添加模块级 docstring")
                
                # 检查是否有异常处理
                if 'try:' not in content and 'except' not in content:
                    self._warn(f"{py_file.name} 建议添加异常处理")
                
                # 检查是否有参数校验
                if 'assert' not in content and 'if not' not in content:
                    self._warn(f"{py_file.name} 建议添加参数校验")
                
                # 检查是否存在潜在安全风险
                security_risks = [
                    ('os.system(', '使用 os.system 可能存在安全风险'),
                    ('subprocess.Popen(', '使用 subprocess.Popen 建议使用列表形式'),
                    ('eval(', '使用 eval 存在安全风险'),
                    ('exec(', '使用 exec 存在安全风险'),
                    ('input(', '使用 input 可能存在注入风险'),
                ]
                
                for pattern, msg in security_risks:
                    if pattern in content:
                        self._warn(f"{py_file.name}: {msg}")
                
                # 检查 open() 是否指定编码（更精确的检测）
                if 'open(' in content and 'encoding=' not in content:
                    self._warn(f"{py_file.name}: 使用 open 建议指定编码")
                
                # 检查语法错误
                try:
                    ast.parse(content)
                except SyntaxError as e:
                    self._fail(f"{py_file.name} 存在语法错误: {e}", 10)
                
                self._pass(f"✓ {py_file.name} 脚本质量检查通过")
                
            except Exception as e:
                self._fail(f"无法读取脚本 {py_file.name}: {e}", 5)
        
        # 检查依赖文档
        requirements_path = self.skill_path / "requirements.txt"
        
        # 检查脚本是否使用第三方库
        third_party_imports = []
        std_lib_modules = {'os', 'sys', 're', 'json', 'yaml', 'pathlib', 'datetime', 'subprocess', 'ast', 'shutil'}
        
        for py_file in py_files:
            with open(py_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 提取导入语句
            imports = re.findall(r'^import (\w+)', content, re.MULTILINE)
            from_imports = re.findall(r'^from (\w+)', content, re.MULTILINE)
            
            all_imports = set(imports + from_imports)
            third_party = all_imports - std_lib_modules
            
            third_party_imports.extend(third_party)
        
        third_party_imports = set(third_party_imports)
        
        if third_party_imports:
            if requirements_path.exists():
                self._pass(f"✓ 使用第三方库 {', '.join(third_party_imports)}，且存在 requirements.txt")
            else:
                self._fail(f"使用第三方库 {', '.join(third_party_imports)}，但缺少 requirements.txt 依赖文档", 5)
        
        # 检查 requirements.txt 格式
        if requirements_path.exists():
            with open(requirements_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            for i, line in enumerate(lines, 1):
                line = line.strip()
                if line and not line.startswith('#'):
                    # 检查格式是否正确
                    if not re.match(r'^[\w\-]+(>=?[\d\.]+)?$', line):
                        self._warn(f"requirements.txt 第 {i} 行格式可能不正确: {line}")
            
            self._pass("✓ requirements.txt 存在且格式检查通过")

    def _check_cross_platform(self):
        """检查脚本跨平台兼容性"""
        scripts_dir = self.skill_path / "scripts"
        tests_dir = self.skill_path / "tests"
        
        if not scripts_dir.exists():
            return
        
        all_passed = True
        py_files = list(scripts_dir.glob("*.py")) + list(tests_dir.glob("*.py")) if tests_dir.exists() else list(scripts_dir.glob("*.py"))
        
        for py_file in py_files:
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 检查 UTF-8 编码声明
                if '# -*- coding: utf-8 -*-' not in content:
                    self._warn(f"{py_file.name} 建议添加 UTF-8 编码声明: # -*- coding: utf-8 -*-")
                
                # 检查平台检测代码
                if 'import platform' not in content and 'platform.system()' not in content:
                    self._warn(f"{py_file.name} 建议添加平台检测代码以支持跨平台")
                
                # 检查路径处理（使用 pathlib）
                if 'os.path.' in content and 'from pathlib import' not in content:
                    self._warn(f"{py_file.name} 建议使用 pathlib 替代 os.path 进行路径处理")
                
                # 检查硬编码路径分隔符
                if r'\\' in content or '/home/' in content.lower() or '/users/' in content.lower():
                    self._fail(f"{py_file.name} 存在硬编码路径分隔符，不支持跨平台", 5)
                    all_passed = False
                
                # 检查 subprocess 调用是否指定编码
                if 'subprocess.run(' in content and 'encoding=' not in content:
                    self._warn(f"{py_file.name} 建议在 subprocess.run 中指定 encoding='utf-8'")
                
                # 检查输出编码设置
                if 'sys.stdout' not in content or 'reconfigure(encoding' not in content:
                    self._warn(f"{py_file.name} 建议设置 sys.stdout.reconfigure(encoding='utf-8')")
                
            except Exception as e:
                self._warn(f"无法检查跨平台兼容性: {py_file.name} - {e}")
        
        # 检查 SKILL.md 中的 platforms 字段
        skill_md_path = self.skill_path / "SKILL.md"
        if skill_md_path.exists():
            with open(skill_md_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if 'platforms:' not in content:
                self._warn("SKILL.md 建议添加 platforms 字段声明支持的平台")
        
        self.score_items["cross_platform"]["passed"] = all_passed
        if all_passed:
            self._pass("✓ 跨平台兼容性检查通过")

    def _check_readme_changelog(self):
        """检查 README.md 和 CHANGELOG.md 内容是否符合标准"""
        # 检查 README.md
        readme_path = self.skill_path / "README.md"
        if readme_path.exists():
            with open(readme_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            required_sections = [
                ('## 介绍', '项目介绍'),
                ('## 功能', '功能特点'),
                ('## 使用', '使用说明'),
                ('## 目录结构', '目录结构说明'),
                ('## 许可证', '许可证信息')
            ]
            
            found_count = 0
            for pattern, desc in required_sections:
                if pattern.lower() in content.lower():
                    self._pass(f"✓ README.md 包含 {desc}")
                    found_count += 1
                else:
                    self._warn(f"README.md 建议添加 '{desc}' 部分")
            
            # 检查是否包含版本号（禁止）
            if re.search(r'\d+\.\d+\.\d+', content):
                self._warn("README.md 不应包含版本号，版本号应放在 SKILL.md 和 CHANGELOG.md 中")
            
            # 检查长度
            if len(content) < 100:
                self._warn("README.md 内容过于简短")
        else:
            self._fail("缺少 README.md", 5)
        
        # 检查 CHANGELOG.md
        changelog_path = self.skill_path / "CHANGELOG.md"
        if changelog_path.exists():
            with open(changelog_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 检查是否有 [Unreleased] 部分
            if '[Unreleased]' in content:
                self._pass("✓ CHANGELOG.md 包含 [Unreleased] 部分")
            else:
                self._warn("CHANGELOG.md 建议添加 [Unreleased] 部分")
            
            # 检查是否有版本号格式
            if re.search(r'## \[\d+\.\d+\.\d+\]', content):
                self._pass("✓ CHANGELOG.md 包含版本记录")
            else:
                self._warn("CHANGELOG.md 建议添加版本记录")
            
            # 检查是否包含分类（Added、Changed、Fixed 等）
            categories = ['Added', 'Changed', 'Fixed', 'Removed', 'Deprecated', 'Security']
            found_categories = sum(1 for cat in categories if cat in content)
            if found_categories >= 2:
                self._pass("✓ CHANGELOG.md 包含变更分类")
            else:
                self._warn("CHANGELOG.md 建议使用标准分类（Added、Changed、Fixed 等）")
        else:
            self._fail("缺少 CHANGELOG.md", 5)

    def _check_subdirectories(self):
        """检查子目录内容（保留原有方法以保持兼容性）"""
        # Check scripts/
        scripts_dir = self.skill_path / "scripts"
        if scripts_dir.exists():
            py_files = list(scripts_dir.glob("*.py"))
            if py_files:
                self._pass(f"✓ scripts/ 包含 {len(py_files)} 个 Python 脚本")
            else:
                self._fail("scripts/ 目录为空，必须至少包含一个 Python 脚本", 5)
            
            pass

        # Check references/
        refs_dir = self.skill_path / "references"
        if refs_dir.exists():
            md_files = list(refs_dir.glob("*.md"))
            if md_files:
                self._pass(f"✓ references/ 包含 {len(md_files)} 个文档")
        else:
            self._fail("✗ 缺少 references/ 目录", 10)

        # Check tests/
        tests_dir = self.skill_path / "tests"
        if tests_dir.exists():
            test_files = list(tests_dir.glob("test_*.py"))
            if test_files:
                self._pass(f"✓ tests/ 包含 {len(test_files)} 个测试脚本")
            else:
                self._fail("✗ tests/ 目录为空", 5)

        # Check assets/
        assets_dir = self.skill_path / "assets"
        if assets_dir.exists():
            self._pass("✓ assets/ 目录存在")
            
            # 检查必需的 assets 子目录
            data_dir = assets_dir / "data"
            if data_dir.exists():
                self._pass("✓ assets/data/ 目录存在")
                audit_reports_dir = data_dir / "audit_reports"
                if audit_reports_dir.exists():
                    self._pass("✓ assets/data/audit_reports/ 目录存在")
                else:
                    self._fail("✗ 缺少 assets/data/audit_reports/ 目录", 5)
            else:
                self._fail("✗ 缺少 assets/data/ 目录", 5)
            
            examples_dir = assets_dir / "examples"
            if examples_dir.exists():
                self._pass("✓ assets/examples/ 目录存在")
            else:
                self._fail("✗ 缺少 assets/examples/ 目录", 5)

    def _check_resource_references(self):
        """检查 Resources 是否链接本协议，并验证所有链接有效性"""
        skill_md_path = self.skill_path / "SKILL.md"
        if not skill_md_path.exists():
            return
        
        with open(skill_md_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        resources_match = re.search(r'^##\s+Resources\n(.*?)(?=^##|\Z)', content, re.MULTILINE | re.DOTALL)
        if resources_match:
            resources_content = resources_match.group(1).strip()
            if resources_content:
                if 'specs.md' in resources_content.lower():
                    self._pass("✓ Resources 包含技能规范链接")
                    self.score_items["testing"]["passed"] = True
                else:
                    self._fail("✗ Resources 缺少技能规范（唯一真理源）链接", 5)
                
                # 验证所有链接有效性
                self._validate_all_links(content, "SKILL.md")
            else:
                self._fail("✗ Resources 章节为空，必须包含本协议链接", 5)
        else:
            self._warn("建议添加 Resources 章节并链接技能规范")
            
            # 即使没有 Resources 章节，也检查整个文档的链接
            self._validate_all_links(content, "SKILL.md")

    def _validate_all_links(self, content, filename):
        """验证文档中所有 Markdown 链接的有效性"""
        # 匹配 Markdown 链接格式: [text](url)
        link_pattern = r'\[([^\]]+)\]\(([^)]+)\)'
        links = re.findall(link_pattern, content)
        
        if not links:
            self._warn(f"{filename} 中未发现 Markdown 链接")
            return
        
        valid_links = 0
        invalid_links = []
        
        for link_text, link_url in links:
            # 跳过外部链接（以 http:// 或 https:// 开头）
            if link_url.startswith('http://') or link_url.startswith('https://'):
                continue
            
            # 构建完整路径
            link_path = self.skill_path / link_url
            
            # 处理相对路径（../../ 等）
            try:
                link_path = link_path.resolve()
            except Exception:
                invalid_links.append(f"[{link_text}]({link_url})")
                continue
            
            if link_path.exists():
                valid_links += 1
            else:
                invalid_links.append(f"[{link_text}]({link_url})")
        
        if invalid_links:
            self._fail(f"✗ {filename} 中存在无效链接: {', '.join(invalid_links)}", 5)
        else:
            self._pass(f"✓ {filename} 中所有 {valid_links} 个链接均有效")

    def run_full_test(self):
        """执行全量测试，验证所有测试脚本是否可执行"""
        tests_dir = self.skill_path / "tests"
        
        all_test_scripts = []
        
        if tests_dir.exists():
            all_test_scripts.extend(list(tests_dir.glob("test_*.py")))
        
        if not all_test_scripts:
            self._fail("未找到测试脚本（test_*.py），必须添加测试用例", 10)
            return
        
        print("\n🔍 执行全量测试...")
        
        self.audit_results['test_details'] = []
        all_passed = True
        
        for test_script in all_test_scripts:
            print(f"   运行测试: {test_script.name}")
            cmd = [sys.executable, str(test_script)]
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
            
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
                all_passed = False
        
        if all_passed and self.audit_results['tests_passed']:
            self._pass(f"✓ 全量测试通过: {len(self.audit_results['tests_passed'])} 个测试脚本执行成功")
            self.score_items["testing"]["passed"] = True
        elif self.audit_results['tests_failed']:
            self._fail(f"测试失败: {len(self.audit_results['tests_failed'])} 个测试脚本执行失败", 10)

    def _calculate_score(self):
        """根据评分细则计算最终得分"""
        # 记录当前已扣减的分数（来自 _fail() 和 _warn()）
        deductions = 100 - self.audit_results['score']
        
        # 基于 score_items 计算基础分数
        total_score = 0
        for item, config in self.score_items.items():
            if config["passed"]:
                total_score += config["score"]
        
        # 应用额外扣减（警告和失败的扣减）
        total_score = max(0, total_score - deductions)
        
        self.audit_results['score'] = round(total_score, 1)

    def _generate_audit_report(self):
        """生成审计报告"""
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        
        # 删除旧报告（保持目录整洁）
        for old_report in self.reports_dir.glob("audit_report_*.md"):
            old_report.unlink()
        
        report_path = self.reports_dir / f"audit_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        
        improvement_suggestions = []
        
        for failed_item in self.audit_results['failed_checks']:
            if "缺少 SKILL.md" in failed_item:
                improvement_suggestions.append("创建 SKILL.md 文件")
            elif "Front Matter: name" in failed_item:
                improvement_suggestions.append("修改 name 字段为 kebab-case 英文，不超过 64 字符")
            elif "Front Matter: description" in failed_item:
                improvement_suggestions.append("使用 'WHEN...THEN' 格式描述，包含中文，不超过 1024 字符")
            elif "缺少必需章节" in failed_item:
                improvement_suggestions.append("添加必需章节：When to Use、Step-by-Step Instructions、⚠️ CRITICAL: Constraints & Boundaries、Verification")
            elif "缺少技能规范" in failed_item:
                improvement_suggestions.append("在 Resources 章节添加技能规范（唯一真理源）链接")
            elif "过长内容块" in failed_item:
                improvement_suggestions.append("精简过长内容，迁移到 references/")
            elif "测试脚本" in failed_item:
                improvement_suggestions.append("修复测试脚本中的错误")
            elif "缺少必需目录" in failed_item:
                improvement_suggestions.append("创建缺少的必需目录")
            elif "缺少必需文件" in failed_item:
                improvement_suggestions.append("创建缺少的必需文件")
            elif "references/ 目录不应包含" in failed_item:
                improvement_suggestions.append("将脚本文件从 references/ 目录移至 scripts/")
            elif "scripts/ 目录不应包含" in failed_item:
                improvement_suggestions.append("将文档从 scripts/ 目录移至 references/")
            elif "测试脚本不应放在" in failed_item:
                improvement_suggestions.append("将测试脚本从 scripts/ 移至 tests/ 目录")
            elif "缺少 requirements.txt" in failed_item:
                improvement_suggestions.append("创建 requirements.txt 依赖文档")
            else:
                improvement_suggestions.append(f"修复：{failed_item}")
        
        for warning in self.audit_results['warnings']:
            if "发现绝对路径" in warning:
                improvement_suggestions.append("将绝对路径改为相对路径")
            elif "未找到测试脚本" in warning:
                improvement_suggestions.append("添加 test_*.py 测试脚本")
            else:
                improvement_suggestions.append(f"注意：{warning}")
        
        # 确定评分等级
        score = self.audit_results['score']
        if score >= 95:
            grade = "🎉 优秀"
        elif score >= 80:
            grade = "✅ 良好"
        else:
            grade = "❌ 需改进"
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(f"# SKILL 审计报告: {self.skill_name}\n\n")
            f.write(f"**审计时间**: {self.audit_results['audit_date']}\n")
            f.write(f"**协议版本**: 组织增强版\n")
            f.write(f"**总分**: {score}/100\n\n")
            f.write(f"**评分等级**: {grade}\n\n")
            
            # 闭环验证状态
            if score == 100 and not self.audit_results['tests_failed']:
                f.write("**闭环状态**: ✅ 闭环验证通过\n\n")
            else:
                f.write("**闭环状态**: ❌ 未完成闭环验证（需达到 100/100 且全量测试通过）\n\n")
            
            f.write("## ✅ 通过项\n\n")
            for item in self.audit_results['passed_checks']:
                f.write(f"- {item}\n")
            
            f.write("\n## ❌ 失败项\n\n")
            for item in self.audit_results['failed_checks']:
                f.write(f"- {item}\n")
            
            f.write("\n## ⚠️ 警告\n\n")
            for item in self.audit_results['warnings']:
                f.write(f"- {item}\n")
            
            # 文档分类分析
            if self.audit_results['notes']:
                f.write("\n## 📁 文档分类分析\n")
                
                # 详细职责分析表格
                f.write("\n### 文件清单与职责分析\n")
                f.write("\n| 文件 | 状态 | 职责说明 | 建议操作 |\n")
                f.write("|------|------|----------|----------|\n")
                
                for note in self.audit_results['notes']:
                    for item in note['items']:
                        # 解析项目
                        if '`' in item:
                            # 提取文件名（去除前面的 - 符号）
                            filename_start = item.find('`')
                            filename_end = item.find('`', filename_start + 1)
                            if filename_start > 0 and filename_end > filename_start:
                                filename = item[filename_start + 1:filename_end]
                                description = item[filename_end + 1:].strip('- ')
                                
                                # 确定状态和建议
                                if '必需' in description or '核心规范' in description or '脚本参考' in description:
                                    status = '✅ 必需'
                                    action = '保留'
                                elif '架构设计' in description or 'Schema' in description or '其他参考' in description:
                                    status = '✅ 有效'
                                    action = '保留'
                                elif '建议归并' in description:
                                    status = '⚠️ 可整合'
                                    if 'specs.md' in description:
                                        action = '归并到 specs.md'
                                    elif 'script-reference.md' in description:
                                        action = '归并到 script-reference.md'
                                    else:
                                        action = '归并到主文档'
                                elif '必须删除' in description:
                                    status = '❌ 冗余'
                                    action = '删除'
                                else:
                                    status = '✅ 有效'
                                    action = '保留'
                                
                                f.write(f"| `{filename}` | {status} | {description} | {action} |\n")
                
                # 分类汇总
                f.write("\n### 分类汇总\n")
                for note in self.audit_results['notes']:
                    f.write(f"\n#### {note['title']}\n")
                    for item in note['items']:
                        f.write(f"{item}\n")
            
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
                
                if 'test_details' in self.audit_results and self.audit_results['test_details']:
                    f.write("\n### 📋 测试详细过程\n")
                    for detail in self.audit_results['test_details']:
                        f.write(f"\n#### {detail['script']}\n")
                        f.write(f"**返回码**: {detail['returncode']}\n")
                        if detail['stdout']:
                            f.write("**输出**:\n```\n{}\n```\n".format(detail['stdout']))
                        if detail['stderr']:
                            f.write("**错误**:\n```\n{}\n```\n".format(detail['stderr']))
            
            if self.audit_results['fixes_applied']:
                f.write("\n## 🔧 自动修复\n\n")
                for fix in self.audit_results['fixes_applied']:
                    f.write(f"- {fix}\n")
            
            if improvement_suggestions:
                f.write("\n## 📝 改进建议\n\n")
                for i, suggestion in enumerate(improvement_suggestions, 1):
                    f.write(f"{i}. {suggestion}\n")
            else:
                f.write("\n## 📝 改进建议\n\n")
                f.write("- 暂无改进建议，技能已符合所有标准\n")
            
            # 闭环验证提示
            if score < 100 or self.audit_results['tests_failed']:
                f.write("\n## ⚠️ 闭环验证未完成\n\n")
                f.write("根据组织协议要求，必须达到以下条件才算完成：\n")
                f.write("- 审计得分 = 100/100\n")
                f.write("- 全量测试通过（所有测试脚本退出码为 0）\n")
                f.write("\n请修复上述问题后重新执行审计。\n")
        
        print(f"\n📊 审计报告已保存: {report_path}")
        print(f"最终得分: {score}/100")
        if score == 100 and not self.audit_results['tests_failed']:
            print("✅ 闭环验证通过！")
        else:
            print("❌ 未完成闭环验证（需达到 100/100 且全量测试通过）")

    def _pass(self, message):
        self.audit_results['passed_checks'].append(message)

    def _fail(self, message, deduction):
        self.audit_results['failed_checks'].append(message)
        self.audit_results['score'] -= deduction

    def _warn(self, message):
        self.audit_results['warnings'].append(message)
        self.audit_results['score'] -= 0.5

    def _has_chinese(self, text):
        return bool(re.search(r'[\u4e00-\u9fff]', text))


def main():
    import argparse
    parser = argparse.ArgumentParser(description="审计 SKILL 合规性 (组织增强版)")
    parser.add_argument("--target", required=True, help="SKILL 路径")
    args = parser.parse_args()
    
    auditor = SkillAuditor(args.target)
    results = auditor.audit_skill()
    
    # 强制：未达 100 分返回非零退出码
    sys.exit(0 if (results['score'] == 100 and not results['tests_failed']) else 1)


if __name__ == "__main__":
    main()