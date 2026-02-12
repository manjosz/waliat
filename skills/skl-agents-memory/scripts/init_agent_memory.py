#!/usr/bin/env python3
"""
Agent 记忆初始化脚本 (v3.1.0 标准)
确立 DB-First 原则：优先尝试数据库初始化，失败后降级至文件系统。
"""

import os
import sys
import json
import argparse
from datetime import datetime
from pathlib import Path

# 添加项目根目录到路径
SKILL_ROOT = Path(__file__).parent.parent
sys.path.append(str(SKILL_ROOT))

from scripts.memory_manager import MemoryManager


def init_agent_memory(agent_id: str, force: bool = False, backend: str = None) -> bool:
    """
    初始化 Agent 记忆 (支持多后端)
    """
    print(f"🚀 开始初始化 Agent '{agent_id}' 的记忆体 (后端: {backend or '自动选择'})...")
    
    try:
        # 使用 MemoryManager 进行代理初始化
        # 如果 backend 为 None，MemoryManager 会根据环境变量自动选择
        with MemoryManager(agent_id=agent_id, backend_type=backend) as mm:
            # 检查是否已存在
            if not force:
                # 简单的存在性检查：尝试 recall 一个元数据键
                if mm.has_key("_meta"):
                    print(f"✅ Agent '{agent_id}' 的记忆已存在，跳过初始化")
                    return True
            
            # 创建默认记忆内容
            now = datetime.utcnow().isoformat() + "Z"
            default_meta = {
                "schema_version": "3.1.0",
                "owner": agent_id,
                "created_at": now,
                "last_modified": now,
                "access_count": 0
            }
            
            # 写入基础元数据
            success = mm.remember(
                key="_meta", 
                value=default_meta, 
                entry_type="system",
                importance=1.0,
                trigger_type="SYSTEM_INIT",
                trigger_reason="初始化 Agent 记忆体元数据"
            )
            
            if success:
                print(f"✅ Agent '{agent_id}' 记忆体初始化成功 (后端: {mm.backend_type})")
                return True
            else:
                print(f"❌ 初始化失败: 后端写入返回 False")
                return False
                
    except Exception as e:
        print(f"❌ 初始化异常: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="初始化 Agent 记忆体 (跨平台/多后端版)")
    parser.add_argument("--agent-id", required=True, help="Agent 标识符")
    parser.add_argument("--force", action="store_true", help="强制重新初始化")
    parser.add_argument("--backend", choices=["postgresql", "file"], help="显式指定存储后端")
    
    args = parser.parse_args()
    
    if not args.agent_id or '/' in args.agent_id or '\\' in args.agent_id:
        print("❌ 错误: Agent ID 非法")
        sys.exit(1)
    
    success = init_agent_memory(args.agent_id, args.force, args.backend)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
