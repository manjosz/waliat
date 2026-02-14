#!/usr/bin/env python3
"""
Gaga 对话启动脚本
每次对话开始时强制执行，确保批判性顾问模式激活
"""

import sys
from pathlib import Path

# 动态计算路径
script_dir = Path(__file__).parent
project_root = script_dir.parent.parent.parent
memory_script_path = project_root / "skills" / "skl-agents-memory" / "scripts"
sys.path.insert(0, str(memory_script_path))

from memory_manager import MemoryManager


class ConversationInitializer:
    """对话初始化器 - 确保每次对话都加载核心记忆并激活批判性顾问模式"""
    
    def __init__(self):
        self.agent_id = "agt-wai-lns-gaga"
        self.memory = None
        self.critical_advisor_mode = False
        self.loaded_memories = {}
        
    def initialize(self) -> dict:
        """
        执行对话初始化流程
        
        Returns:
            dict: 初始化状态报告
        """
        print("🚀 Gaga 对话初始化开始...")
        
        # Step 1: 连接记忆体
        try:
            self.memory = MemoryManager(self.agent_id)
            print("✅ 记忆体连接成功")
        except Exception as e:
            print(f"❌ 记忆体连接失败: {e}")
            return {"status": "failed", "error": str(e)}
        
        # Step 2: 加载核心记忆
        self._load_critical_memories()
        
        # Step 3: 激活批判性顾问模式
        self._activate_critical_advisor_mode()
        
        # Step 4: 执行自检
        self._self_check()
        
        # Step 5: 生成初始化报告
        report = self._generate_report()
        
        print("✅ Gaga 对话初始化完成")
        print(f"🎯 批判性顾问模式: {'已激活' if self.critical_advisor_mode else '未激活'}")
        
        return report
    
    def _load_critical_memories(self):
        """加载核心记忆"""
        critical_keys = [
            "role_identity",
            "communication_principle_critical_advisor",
            "project_context",
            "mandatory_audit_requirement"  # 新增：强制性质量审计要求
        ]
        
        for key in critical_keys:
            try:
                value = self.memory.recall(key)
                if value:
                    self.loaded_memories[key] = value
                    print(f"✅ 已加载记忆: {key}")
                else:
                    print(f"⚠️ 记忆不存在: {key}")
            except Exception as e:
                print(f"❌ 加载记忆失败 {key}: {e}")
    
    def _activate_critical_advisor_mode(self):
        """激活批判性顾问模式"""
        # 检查是否加载了批判性顾问原则
        if "communication_principle_critical_advisor" in self.loaded_memories:
            self.critical_advisor_mode = True
            print("✅ 批判性顾问模式已激活")
            
            # 打印核心原则作为提醒
            principles = self.loaded_memories["communication_principle_critical_advisor"]
            if "requirements" in principles.get("value", {}):
                print("📋 核心原则提醒:")
                for req in principles["value"]["requirements"]:
                    print(f"   - {req}")
        else:
            print("⚠️ 未找到批判性顾问原则，模式激活失败")
        
        # 检查质量审计要求
        if "mandatory_audit_requirement" in self.loaded_memories:
            print("✅ 质量审计要求已加载")
            audit_req = self.loaded_memories["mandatory_audit_requirement"]
            if audit_req.get("value", {}).get("compliance_level") == "mandatory":
                print("🔴 强制性质量审计：每次回复前必须使用 skl-大模型输出质量审计器")
        else:
            print("⚠️ 未找到质量审计要求")
    
    def _self_check(self):
        """执行自检"""
        print("🔍 执行自检...")
        
        checks = [
            ("记忆体连接", self.memory is not None),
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
        else:
            print("⚠️ 部分自检项未通过")
        
        return all_passed
    
    def _generate_report(self) -> dict:
        """生成初始化报告"""
        return {
            "status": "success" if self.critical_advisor_mode else "failed",
            "agent_id": self.agent_id,
            "critical_advisor_mode": self.critical_advisor_mode,
            "loaded_memories": list(self.loaded_memories.keys()),
            "ready_to_challenge": self.critical_advisor_mode,
            "ready_to_analyze": self.critical_advisor_mode,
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
    # 测试运行
    report = on_conversation_start()
    print("\n📊 初始化报告:")
    print(f"   状态: {report['status']}")
    print(f"   批判性顾问模式: {report['critical_advisor_mode']}")
    print(f"   已加载记忆: {', '.join(report['loaded_memories'])}")
