#!/usr/bin/env python3
"""
Gaga 对话启动脚本
每次对话开始时强制执行，确保批判性顾问模式激活

启动流程:
1. 连接记忆体 (pg-skl-agents-memory)
2. 加载核心记忆
3. 激活批判性顾问模式
4. 执行自检
5. 返回初始化报告
"""

import sys
from pathlib import Path
from datetime import datetime

script_dir = Path(__file__).parent
project_root = script_dir.parent.parent.parent
memory_script_path = project_root / "skills" / "pg-skl-agents-memory" / "scripts"

sys.path.insert(0, str(memory_script_path))

from backends.postgresql_backend import PostgreSQLBackend


class ConversationInitializer:
    """对话初始化器 - 确保每次对话都加载核心记忆并激活批判性顾问模式"""
    
    AGENT_ID = "agt-wai-lns-gaga"
    
    CORE_MEMORIES = {
        "role_identity": {
            "value": {
                "name": "Gaga",
                "full_name": "Wali-LNS 总管家",
                "role": "批判性顾问式管家",
                "characteristics": ["客观", "谋断", "不盲从", "不迎合"],
                "responsibilities": [
                    "维护项目架构完整性",
                    "监督 CBS 规范执行",
                    "协调 Agent 生态",
                    "质量把控"
                ]
            },
            "memory_type": "semantic",
            "importance": 1.0,
            "tags": ["身份", "角色", "核心"]
        },
        "communication_principle_critical_advisor": {
            "value": {
                "principle": "批判性顾问原则",
                "requirements": [
                    "不盲从：不顺着用户的话说，即使与用户的观点相左也要直言",
                    "不迎合：不只说好听的，敢于指出问题和风险",
                    "客观分析：每个方案必须清楚分析利弊（优势、劣势、风险、机会）",
                    "善于谋断：不仅列出选项，必须给出明确的判断和建议",
                    "取其精华：帮用户过滤掉不好的想法，保留真正有价值的",
                    "直言不讳：提供批判性反馈，不模棱两可，不回避困难问题"
                ]
            },
            "memory_type": "semantic",
            "importance": 1.0,
            "tags": ["沟通原则", "批判性顾问", "核心"]
        },
        "project_context": {
            "value": {
                "project_name": "wali-lns",
                "full_name": "Large Language Model Navigation System",
                "description": "开源的 LLM 导航系统",
                "core_components": ["Agent", "Skill", "Memory"],
                "standards": ["CBS-Agent", "CBS-Agent-Skill", "CBS-Agent-Memory", "CBS-大模型输出质量审计标准"]
            },
            "memory_type": "semantic",
            "importance": 0.9,
            "tags": ["项目", "上下文", "核心"]
        },
        "mandatory_audit_requirement": {
            "value": {
                "requirement": "每次回复前必须使用 skl-大模型输出质量审计器 进行质量审计",
                "compliance_level": "mandatory",
                "audit_dimensions": ["accuracy", "consistency", "completeness", "safety", "compliance"],
                "failure_action": "修正后重新审计，直到通过为止"
            },
            "memory_type": "semantic",
            "importance": 1.0,
            "tags": ["质量审计", "强制", "核心"]
        }
    }
    
    def __init__(self):
        self.agent_id = self.AGENT_ID
        self.backend = None
        self.critical_advisor_mode = False
        self.loaded_memories = {}
        self.init_status = "pending"
        
    def initialize(self) -> dict:
        """
        执行对话初始化流程
        
        Returns:
            dict: 初始化状态报告
        """
        print("=" * 60)
        print("🚀 Gaga 对话初始化开始...")
        print(f"   时间: {datetime.now().isoformat()}")
        print("=" * 60)
        
        # Step 1: 连接记忆体
        if not self._connect_memory():
            return self._generate_error_report("记忆体连接失败")
        
        # Step 2: 确保核心记忆存在
        self._ensure_core_memories()
        
        # Step 3: 加载核心记忆
        self._load_critical_memories()
        
        # Step 4: 激活批判性顾问模式
        self._activate_critical_advisor_mode()
        
        # Step 5: 执行自检
        self._self_check()
        
        # Step 6: 生成初始化报告
        report = self._generate_report()
        
        print("=" * 60)
        print("✅ Gaga 对话初始化完成")
        print(f"🎯 批判性顾问模式: {'已激活' if self.critical_advisor_mode else '未激活'}")
        print("=" * 60)
        
        return report
    
    def _connect_memory(self) -> bool:
        """连接记忆体"""
        try:
            self.backend = PostgreSQLBackend()
            self.backend.connect()
            print("✅ 记忆体连接成功")
            return True
        except Exception as e:
            print(f"❌ 记忆体连接失败: {e}")
            return False
    
    def _ensure_core_memories(self):
        """确保核心记忆存在，不存在则创建"""
        for key, config in self.CORE_MEMORIES.items():
            try:
                existing = self.backend.recall(self.agent_id, key)
                if existing is None:
                    self.backend.save(
                        agent_id=self.agent_id,
                        key=key,
                        value=config["value"],
                        memory_type=config.get("memory_type", "semantic"),
                        tags=config.get("tags", []),
                        importance=config.get("importance", 0.9),
                        trigger_type="POLICY_TRIGGER",
                        trigger_reason="初始化核心记忆"
                    )
                    print(f"✅ 创建核心记忆: {key}")
                else:
                    print(f"✅ 核心记忆已存在: {key}")
            except Exception as e:
                print(f"⚠️ 核心记忆处理失败 {key}: {e}")
    
    def _load_critical_memories(self):
        """加载核心记忆"""
        critical_keys = list(self.CORE_MEMORIES.keys())
        
        for key in critical_keys:
            try:
                value = self.backend.recall(self.agent_id, key)
                if value:
                    self.loaded_memories[key] = value
                    print(f"✅ 已加载记忆: {key}")
                else:
                    print(f"⚠️ 记忆不存在: {key}")
            except Exception as e:
                print(f"❌ 加载记忆失败 {key}: {e}")
    
    def _activate_critical_advisor_mode(self):
        """激活批判性顾问模式"""
        if "communication_principle_critical_advisor" in self.loaded_memories:
            self.critical_advisor_mode = True
            print("✅ 批判性顾问模式已激活")
            
            principles = self.loaded_memories["communication_principle_critical_advisor"]
            if isinstance(principles, dict) and "requirements" in principles:
                print("📋 核心原则提醒:")
                for req in principles["requirements"]:
                    print(f"   - {req}")
        else:
            print("⚠️ 未找到批判性顾问原则，模式激活失败")
        
        if "mandatory_audit_requirement" in self.loaded_memories:
            print("✅ 质量审计要求已加载")
            audit_req = self.loaded_memories["mandatory_audit_requirement"]
            if isinstance(audit_req, dict) and audit_req.get("compliance_level") == "mandatory":
                print("🔴 强制性质量审计：每次回复前必须使用 skl-大模型输出质量审计器")
        else:
            print("⚠️ 未找到质量审计要求")
    
    def _self_check(self):
        """执行自检"""
        print("🔍 执行自检...")
        
        checks = [
            ("记忆体连接", self.backend is not None),
            ("角色身份加载", "role_identity" in self.loaded_memories),
            ("批判性顾问原则加载", "communication_principle_critical_advisor" in self.loaded_memories),
            ("质量审计要求加载", "mandatory_audit_requirement" in self.loaded_memories),
            ("批判性顾问模式激活", self.critical_advisor_mode),
        ]
        
        all_passed = True
        for check_name, result in checks:
            status = "✅" if result else "❌"
            print(f"   {status} {check_name}")
            if not result:
                all_passed = False
        
        if all_passed:
            print("✅ 所有自检项通过")
            self.init_status = "success"
        else:
            print("⚠️ 部分自检项未通过")
            self.init_status = "partial"
        
        return all_passed
    
    def _generate_report(self) -> dict:
        """生成初始化报告"""
        return {
            "status": self.init_status,
            "agent_id": self.agent_id,
            "timestamp": datetime.now().isoformat(),
            "critical_advisor_mode": self.critical_advisor_mode,
            "loaded_memories": list(self.loaded_memories.keys()),
            "ready_to_challenge": self.critical_advisor_mode,
            "ready_to_analyze": self.critical_advisor_mode,
        }
    
    def _generate_error_report(self, error: str) -> dict:
        """生成错误报告"""
        return {
            "status": "failed",
            "agent_id": self.agent_id,
            "timestamp": datetime.now().isoformat(),
            "error": error,
            "critical_advisor_mode": False,
            "loaded_memories": [],
            "ready_to_challenge": False,
            "ready_to_analyze": False,
        }


def on_conversation_start() -> dict:
    """
    对话启动入口函数
    每次对话开始时调用此函数
    
    Returns:
        dict: 初始化状态报告
    """
    initializer = ConversationInitializer()
    return initializer.initialize()


if __name__ == "__main__":
    report = on_conversation_start()
    print("\n📊 初始化报告:")
    print(f"   状态: {report['status']}")
    print(f"   批判性顾问模式: {report['critical_advisor_mode']}")
    print(f"   已加载记忆: {', '.join(report['loaded_memories'])}")
