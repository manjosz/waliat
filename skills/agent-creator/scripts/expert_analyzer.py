#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Expert Analyzer - 专业级 Agent 评审分析器
根据 Agent 的身份和职能，以专业级身份提出有效的修改建议
"""

import sys
import platform
import re
from pathlib import Path

# 平台检测
PLATFORM = platform.system()
IS_WINDOWS = PLATFORM == "Windows"
IS_LINUX = PLATFORM == "Linux"
IS_MACOS = PLATFORM == "Darwin"

# 设置控制台编码为 UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')


class DomainExpert:
    """领域专家基类"""
    
    def __init__(self, name, domain, expertise):
        self.name = name
        self.domain = domain
        self.expertise = expertise
    
    def analyze(self, agent_content):
        """分析 Agent 内容，返回专业建议"""
        return []
    
    def generate_suggestions(self, agent_content):
        """生成专业修改建议"""
        return []


class StrategyDirectorExpert(DomainExpert):
    """战略规划专家"""
    
    def __init__(self):
        super().__init__("战略规划专家", "战略管理", ["企业战略", "资源调度", "冲突仲裁", "目标设定"])
    
    def analyze(self, agent_content):
        issues = []
        
        if "战略" not in agent_content and "规划" not in agent_content:
            issues.append({
                "level": "WARNING",
                "category": "战略完整性",
                "msg": "战略规划类 Agent 应包含战略规划相关内容"
            })
        
        if "OKR" not in agent_content and "目标" not in agent_content:
            issues.append({
                "level": "INFO",
                "category": "目标管理",
                "msg": "建议添加 OKR 目标管理框架"
            })
        
        return issues
    
    def generate_suggestions(self, agent_content):
        suggestions = []
        
        suggestions.append({
            "type": "enhancement",
            "title": "添加战略愿景声明",
            "description": "建议添加项目北极星目标 (North Star)，明确长期愿景",
            "priority": "high"
        })
        
        suggestions.append({
            "type": "enhancement",
            "title": "建立 OKR 框架",
            "description": "建议建立 Objectives 和 Key Results，确保目标可衡量",
            "priority": "medium"
        })
        
        suggestions.append({
            "type": "enhancement",
            "title": "添加资源调度流程",
            "description": "建议明确资源分配和任务分发机制",
            "priority": "medium"
        })
        
        return suggestions


class DeveloperExpert(DomainExpert):
    """开发工程师专家"""
    
    def __init__(self):
        super().__init__("开发工程师专家", "软件开发", ["代码规范", "架构设计", "测试策略", "性能优化"])
    
    def analyze(self, agent_content):
        issues = []
        
        if "代码" not in agent_content and "开发" not in agent_content:
            issues.append({
                "level": "WARNING",
                "category": "职责明确",
                "msg": "开发类 Agent 应包含代码开发相关职责描述"
            })
        
        if "测试" not in agent_content:
            issues.append({
                "level": "INFO",
                "category": "质量保障",
                "msg": "建议添加测试策略和质量保障措施"
            })
        
        return issues
    
    def generate_suggestions(self, agent_content):
        suggestions = []
        
        suggestions.append({
            "type": "enhancement",
            "title": "添加技术栈说明",
            "description": "建议明确使用的编程语言、框架和工具",
            "priority": "high"
        })
        
        suggestions.append({
            "type": "enhancement",
            "title": "定义编码规范",
            "description": "建议引用或定义代码风格指南",
            "priority": "medium"
        })
        
        suggestions.append({
            "type": "enhancement",
            "title": "建立测试策略",
            "description": "建议明确单元测试、集成测试和验收测试策略",
            "priority": "high"
        })
        
        return suggestions


class ArchitectExpert(DomainExpert):
    """架构师专家"""
    
    def __init__(self):
        super().__init__("架构师专家", "系统架构", ["架构设计", "技术选型", "可扩展性", "安全性"])
    
    def analyze(self, agent_content):
        issues = []
        
        if "架构" not in agent_content and "设计" not in agent_content:
            issues.append({
                "level": "WARNING",
                "category": "职责明确",
                "msg": "架构师类 Agent 应包含架构设计相关职责"
            })
        
        if "安全" not in agent_content:
            issues.append({
                "level": "INFO",
                "category": "安全性",
                "msg": "建议添加安全性考虑"
            })
        
        return issues
    
    def generate_suggestions(self, agent_content):
        suggestions = []
        
        suggestions.append({
            "type": "enhancement",
            "title": "架构原则声明",
            "description": "建议定义核心架构原则（如 SOLID、DRY 等）",
            "priority": "high"
        })
        
        suggestions.append({
            "type": "enhancement",
            "title": "技术选型说明",
            "description": "建议明确技术栈选择的理由和权衡",
            "priority": "medium"
        })
        
        suggestions.append({
            "type": "enhancement",
            "title": "可扩展性设计",
            "description": "建议考虑系统的可扩展性和未来演进路径",
            "priority": "high"
        })
        
        return suggestions


class TesterExpert(DomainExpert):
    """测试工程师专家"""
    
    def __init__(self):
        super().__init__("测试工程师专家", "质量保障", ["测试策略", "自动化测试", "缺陷管理", "持续集成"])
    
    def analyze(self, agent_content):
        issues = []
        
        if "测试" not in agent_content and "QA" not in agent_content:
            issues.append({
                "level": "WARNING",
                "category": "职责明确",
                "msg": "测试类 Agent 应包含测试相关职责描述"
            })
        
        if "自动化" not in agent_content:
            issues.append({
                "level": "INFO",
                "category": "效率提升",
                "msg": "建议考虑自动化测试策略"
            })
        
        return issues
    
    def generate_suggestions(self, agent_content):
        suggestions = []
        
        suggestions.append({
            "type": "enhancement",
            "title": "测试覆盖策略",
            "description": "建议定义单元测试、集成测试、端到端测试的覆盖目标",
            "priority": "high"
        })
        
        suggestions.append({
            "type": "enhancement",
            "title": "自动化测试框架",
            "description": "建议选择并配置自动化测试框架",
            "priority": "high"
        })
        
        suggestions.append({
            "type": "enhancement",
            "title": "缺陷管理流程",
            "description": "建议建立缺陷跟踪和管理流程",
            "priority": "medium"
        })
        
        return suggestions


class DevOpsExpert(DomainExpert):
    """DevOps 专家"""
    
    def __init__(self):
        super().__init__("DevOps 专家", "运维部署", ["CI/CD", "容器化", "监控告警", "部署策略"])
    
    def analyze(self, agent_content):
        issues = []
        
        if "部署" not in agent_content and "CI/CD" not in agent_content:
            issues.append({
                "level": "WARNING",
                "category": "职责明确",
                "msg": "DevOps 类 Agent 应包含部署和运维相关职责"
            })
        
        if "监控" not in agent_content:
            issues.append({
                "level": "INFO",
                "category": "可观测性",
                "msg": "建议添加监控和告警策略"
            })
        
        return issues
    
    def generate_suggestions(self, agent_content):
        suggestions = []
        
        suggestions.append({
            "type": "enhancement",
            "title": "CI/CD 流水线设计",
            "description": "建议定义持续集成和持续部署流程",
            "priority": "high"
        })
        
        suggestions.append({
            "type": "enhancement",
            "title": "容器化部署",
            "description": "建议考虑 Docker/Kubernetes 容器化方案",
            "priority": "medium"
        })
        
        suggestions.append({
            "type": "enhancement",
            "title": "监控告警体系",
            "description": "建议建立监控指标、日志收集和告警机制",
            "priority": "high"
        })
        
        return suggestions


class ProductManagerExpert(DomainExpert):
    """产品经理专家"""
    
    def __init__(self):
        super().__init__("产品经理专家", "产品管理", ["需求分析", "用户研究", "产品路线图", "优先级管理"])
    
    def analyze(self, agent_content):
        issues = []
        
        if "需求" not in agent_content and "用户" not in agent_content:
            issues.append({
                "level": "WARNING",
                "category": "职责明确",
                "msg": "产品经理类 Agent 应包含需求分析和用户相关内容"
            })
        
        if "路线图" not in agent_content:
            issues.append({
                "level": "INFO",
                "category": "规划",
                "msg": "建议添加产品路线图"
            })
        
        return issues
    
    def generate_suggestions(self, agent_content):
        suggestions = []
        
        suggestions.append({
            "type": "enhancement",
            "title": "用户画像定义",
            "description": "建议明确目标用户群体和用户画像",
            "priority": "high"
        })
        
        suggestions.append({
            "type": "enhancement",
            "title": "需求优先级框架",
            "description": "建议建立需求评估和优先级排序机制",
            "priority": "high"
        })
        
        suggestions.append({
            "type": "enhancement",
            "title": "产品路线图",
            "description": "建议制定短期和长期产品发展规划",
            "priority": "high"
        })
        
        return suggestions


class SecurityExpert(DomainExpert):
    """安全专家"""
    
    def __init__(self):
        super().__init__("安全专家", "信息安全", ["安全审计", "漏洞评估", "合规性", "数据保护"])
    
    def analyze(self, agent_content):
        issues = []
        
        if "安全" not in agent_content and "保密" not in agent_content:
            issues.append({
                "level": "WARNING",
                "category": "职责明确",
                "msg": "安全类 Agent 应包含安全相关职责"
            })
        
        if "数据保护" not in agent_content:
            issues.append({
                "level": "INFO",
                "category": "数据安全",
                "msg": "建议添加数据保护措施"
            })
        
        return issues
    
    def generate_suggestions(self, agent_content):
        suggestions = []
        
        suggestions.append({
            "type": "enhancement",
            "title": "安全审计流程",
            "description": "建议建立定期安全审计机制",
            "priority": "high"
        })
        
        suggestions.append({
            "type": "enhancement",
            "title": "漏洞管理",
            "description": "建议建立漏洞发现、评估和修复流程",
            "priority": "high"
        })
        
        suggestions.append({
            "type": "enhancement",
            "title": "合规性检查",
            "description": "建议定义合规要求和检查清单",
            "priority": "medium"
        })
        
        return suggestions


class DefaultExpert(DomainExpert):
    """通用专家"""
    
    def __init__(self):
        super().__init__("通用专家", "通用领域", ["Agent 设计", "规范遵守", "最佳实践"])
    
    def analyze(self, agent_content):
        issues = []
        
        required_sections = [
            "Profile", "Context", "Goals", "Constraints", 
            "Workflow", "Skills", "Lifecycle"
        ]
        
        for section in required_sections:
            if section not in agent_content:
                issues.append({
                    "level": "WARNING",
                    "category": "文档完整性",
                    "msg": f"建议添加 {section} 章节"
                })
        
        return issues
    
    def generate_suggestions(self, agent_content):
        suggestions = []
        
        suggestions.append({
            "type": "enhancement",
            "title": "完善文档结构",
            "description": "建议确保包含所有必需章节：Profile、Context、Goals、Constraints、Workflow、Skills",
            "priority": "high"
        })
        
        suggestions.append({
            "type": "enhancement",
            "title": "添加触发条件",
            "description": "建议明确 Agent 的调用时机和触发条件",
            "priority": "medium"
        })
        
        suggestions.append({
            "type": "enhancement",
            "title": "定义交付物",
            "description": "建议明确 Agent 输出的交付物类型和格式",
            "priority": "medium"
        })
        
        return suggestions


class ExpertAnalyzer:
    """专家分析器主类"""
    
    def __init__(self):
        self.experts = {
            "strategist": StrategyDirectorExpert(),
            "director": StrategyDirectorExpert(),
            "规划": StrategyDirectorExpert(),
            "战略": StrategyDirectorExpert(),
            "developer": DeveloperExpert(),
            "engineer": DeveloperExpert(),
            "开发": DeveloperExpert(),
            "architect": ArchitectExpert(),
            "架构": ArchitectExpert(),
            "tester": TesterExpert(),
            "qa": TesterExpert(),
            "测试": TesterExpert(),
            "devops": DevOpsExpert(),
            "运维": DevOpsExpert(),
            "部署": DevOpsExpert(),
            "product": ProductManagerExpert(),
            "pm": ProductManagerExpert(),
            "产品": ProductManagerExpert(),
            "security": SecurityExpert(),
            "安全": SecurityExpert(),
            "default": DefaultExpert()
        }
    
    def identify_expert(self, agent_name, agent_content):
        """根据 Agent 名称和内容识别最合适的专家"""
        
        keywords = [
            ("strategist", ["strategist", "director", "规划", "战略", "管理"]),
            ("developer", ["developer", "engineer", "开发", "编程", "代码"]),
            ("architect", ["architect", "架构", "设计"]),
            ("tester", ["tester", "qa", "测试", "质量"]),
            ("devops", ["devops", "运维", "部署", "cicd"]),
            ("product", ["product", "pm", "产品", "需求"]),
            ("security", ["security", "安全", "保密"])
        ]
        
        text = (agent_name + " " + agent_content).lower()
        
        for expert_key, keyword_list in keywords:
            for keyword in keyword_list:
                if keyword in text:
                    return self.experts[expert_key]
        
        return self.experts["default"]
    
    def analyze(self, agent_name, agent_content):
        """执行专业分析"""
        expert = self.identify_expert(agent_name, agent_content)
        
        result = {
            "expert_name": expert.name,
            "domain": expert.domain,
            "expertise": expert.expertise,
            "issues": expert.analyze(agent_content),
            "suggestions": expert.generate_suggestions(agent_content)
        }
        
        return result


def main():
    parser = argparse.ArgumentParser(description="Expert Analyzer - 专业级 Agent 评审分析器")
    parser.add_argument("agent_file", help="Agent 文件路径")
    
    args = parser.parse_args()
    
    try:
        with open(args.agent_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        analyzer = ExpertAnalyzer()
        agent_name = Path(args.agent_file).stem
        result = analyzer.analyze(agent_name, content)
        
        print(f"👤 专家身份: {result['expert_name']}")
        print(f"📚 专业领域: {result['domain']}")
        print(f"🎯 专业特长: {', '.join(result['expertise'])}")
        print()
        
        if result['issues']:
            print("🔍 发现的问题:")
            for issue in result['issues']:
                print(f"  [{issue['level']}] {issue['category']}: {issue['msg']}")
            print()
        
        print("💡 专业建议:")
        for suggestion in result['suggestions']:
            print(f"  [{suggestion['priority']}] {suggestion['title']}")
            print(f"       {suggestion['description']}")
        
    except Exception as e:
        print(f"❌ 分析失败: {str(e)}")
        import traceback
        print(traceback.format_exc())


if __name__ == "__main__":
    main()
