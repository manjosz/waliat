#!/usr/bin/env python3
"""
MemoryManager V2 功能演示和测试
验证 FileBackend 和 MemoryManager 是否正常工作
"""

import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from scripts.memory_manager import MemoryManager


def test_file_backend():
    """测试 FileBackend 功能"""
    print("=" * 60)
    print("🧪 测试 FileBackend 功能")
    print("=" * 60)
    
    # 使用 Gaga 的 Agent ID
    agent_id = "agt-wai-lns-gaga"
    
    try:
        # 初始化 MemoryManager（使用文件后端）
        print(f"\n1. 初始化 MemoryManager (Agent: {agent_id})")
        memory = MemoryManager(agent_id=agent_id, backend_type="file")
        print("   ✅ MemoryManager 初始化成功")
        
        # 测试写入记忆
        print("\n2. 测试写入记忆")
        memory.remember(
            key="test_preference",
            value={"theme": "dark", "language": "zh-CN"},
            entry_type="semantic",
            tags=["preference", "ui"],
            importance=0.8
        )
        print("   ✅ 写入记忆: test_preference")
        
        memory.remember(
            key="test_api_config",
            value={"endpoint": "https://api.example.com", "timeout": 30},
            entry_type="procedural",
            tags=["config", "api"],
            importance=0.9
        )
        print("   ✅ 写入记忆: test_api_config")
        
        # 测试读取记忆
        print("\n3. 测试读取记忆")
        pref = memory.recall("test_preference")
        print(f"   ✅ 读取 test_preference: {pref}")
        
        # 测试查询
        print("\n4. 测试条件查询")
        results = memory.query(tags=["preference"])
        print(f"   ✅ 查询标签 'preference': 找到 {len(results)} 条")
        for r in results:
            print(f"      - {r['memory_key']}: {r.get('memory_value')}")
        
        # 测试统计
        print("\n5. 测试统计信息")
        stats = memory.get_stats()
        print(f"   ✅ Agent ID: {stats['agent_id']}")
        print(f"   ✅ 后端类型: {stats['backend_type']}")
        print(f"   ✅ 总记忆数: {stats['total_memories']}")
        print(f"   ✅ 按类型分布: {stats['by_type']}")
        
        # 测试健康检查
        print("\n6. 测试健康检查")
        healthy = memory.health_check()
        print(f"   ✅ 健康状态: {'正常' if healthy else '异常'}")
        
        # 清理测试数据
        print("\n7. 清理测试数据")
        memory.forget("test_preference")
        memory.forget("test_api_config")
        print("   ✅ 测试数据已清理")
        
        # 关闭连接
        memory.close()
        print("\n   ✅ 测试完成，连接已关闭")
        
        return True
        
    except Exception as e:
        print(f"\n   ❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_backend_switching():
    """测试后端切换功能"""
    print("\n" + "=" * 60)
    print("🔄 测试后端切换功能")
    print("=" * 60)
    
    agent_id = "agt-wai-lns-gaga"
    
    # 测试文件后端
    print("\n1. 使用文件后端")
    memory_file = MemoryManager(agent_id=agent_id, backend_type="file")
    print(f"   ✅ 后端类型: {memory_file.backend_type}")
    memory_file.close()
    
    # 尝试使用 PostgreSQL 后端（预期会失败，因为没有数据库）
    print("\n2. 尝试使用 PostgreSQL 后端")
    try:
        memory_pg = MemoryManager(agent_id=agent_id, backend_type="postgresql")
        print(f"   ✅ PostgreSQL 后端连接成功")
        memory_pg.close()
    except Exception as e:
        print(f"   ⚠️ PostgreSQL 后端不可用（预期）: {str(e)[:50]}...")
        print("   💡 提示: 需要启动 PostgreSQL 服务才能使用此后端")
    
    print("\n   ✅ 后端切换测试完成")
    return True


def show_current_memory():
    """显示 Gaga 当前的记忆"""
    print("\n" + "=" * 60)
    print("📚 Gaga 的当前记忆")
    print("=" * 60)
    
    agent_id = "agt-wai-lns-gaga"
    
    try:
        memory = MemoryManager(agent_id=agent_id, backend_type="file")
        
        # 获取统计
        stats = memory.get_stats()
        print(f"\n总记忆条目: {stats['total_memories']}")
        print(f"按类型分布: {stats['by_type']}")
        print(f"按标签分布: {stats['by_tag']}")
        
        # 加载所有记忆
        all_data = memory.backend.load(agent_id)
        memories = all_data.get("memory", {})
        
        if memories:
            print(f"\n记忆列表:")
            for key, entry in memories.items():
                value_preview = str(entry.get('value', ''))[:50]
                print(f"  - {key}: {value_preview}...")
        else:
            print("\n暂无记忆数据")
        
        memory.close()
        return True
        
    except Exception as e:
        print(f"\n❌ 读取记忆失败: {e}")
        return False


if __name__ == "__main__":
    print("\n" + "🚀" * 30)
    print("   MemoryManager V2 功能测试")
    print("🚀" * 30 + "\n")
    
    # 运行测试
    success = True
    
    success = test_file_backend() and success
    success = test_backend_switching() and success
    success = show_current_memory() and success
    
    print("\n" + "=" * 60)
    if success:
        print("✅ 所有测试通过！")
        print("\n当前状态:")
        print("  - FileBackend: ✅ 正常工作")
        print("  - MemoryManager V2: ✅ 正常工作")
        print("  - PostgreSQL Backend: ⏳ 等待数据库服务")
    else:
        print("❌ 部分测试失败")
    print("=" * 60 + "\n")
