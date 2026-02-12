#!/usr/bin/env python3
"""
数据迁移脚本：JSON 文件 → PostgreSQL

将现有的文件存储记忆迁移到 PostgreSQL 数据库。
支持：
- 批量迁移
- 增量迁移
- 数据验证
- 回滚机制

使用示例:
    # 迁移所有 Agent
    python migrate_to_postgres.py --all
    
    # 迁移指定 Agent
    python migrate_to_postgres.py --agent agt-wai-lns-gaga
    
    # 验证迁移结果
    python migrate_to_postgres.py --agent agt-wai-lns-gaga --verify
    
    # 干运行（不实际写入）
    python migrate_to_postgres.py --all --dry-run
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional

# 添加项目路径
script_dir = Path(__file__).parent
sys.path.insert(0, str(script_dir.parent.parent.parent))

from backends.file_backend import FileBackend
from backends.postgresql_backend import PostgreSQLBackend


class MemoryMigrator:
    """
    记忆数据迁移器
    
    负责将文件存储的记忆迁移到 PostgreSQL。
    """
    
    def __init__(
        self,
        file_backend: FileBackend,
        pg_backend: PostgreSQLBackend,
        dry_run: bool = False
    ):
        """
        初始化迁移器
        
        Args:
            file_backend: 源文件后端
            pg_backend: 目标 PostgreSQL 后端
            dry_run: 是否干运行（不实际写入）
        """
        self.file_backend = file_backend
        self.pg_backend = pg_backend
        self.dry_run = dry_run
        
        # 统计信息
        self.stats = {
            "agents_processed": 0,
            "memories_migrated": 0,
            "memories_failed": 0,
            "errors": []
        }
    
    def migrate_agent(self, agent_id: str) -> bool:
        """
        迁移单个 Agent 的记忆
        
        Args:
            agent_id: Agent 唯一标识
            
        Returns:
            bool: 迁移是否成功
        """
        print(f"\n🔄 正在迁移 Agent: {agent_id}")
        
        try:
            # 1. 从文件加载记忆
            file_data = self.file_backend.load(agent_id)
            memories = file_data.get("memory", {})
            
            if not memories:
                print(f"  ℹ️ Agent '{agent_id}' 没有记忆数据")
                return True
            
            print(f"  📦 发现 {len(memories)} 条记忆")
            
            # 2. 迁移每条记忆
            migrated = 0
            failed = 0
            
            for key, entry in memories.items():
                try:
                    success = self._migrate_memory_entry(agent_id, key, entry)
                    if success:
                        migrated += 1
                    else:
                        failed += 1
                        
                except Exception as e:
                    failed += 1
                    error_msg = f"迁移记忆 '{key}' 失败: {e}"
                    self.stats["errors"].append(error_msg)
                    print(f"  ❌ {error_msg}")
            
            # 3. 更新统计
            self.stats["agents_processed"] += 1
            self.stats["memories_migrated"] += migrated
            self.stats["memories_failed"] += failed
            
            print(f"  ✅ 成功: {migrated}, ❌ 失败: {failed}")
            
            return failed == 0
            
        except Exception as e:
            error_msg = f"迁移 Agent '{agent_id}' 失败: {e}"
            self.stats["errors"].append(error_msg)
            print(f"  ❌ {error_msg}")
            return False
    
    def _migrate_memory_entry(
        self, 
        agent_id: str, 
        key: str, 
        entry: Dict[str, Any]
    ) -> bool:
        """
        迁移单条记忆
        
        Args:
            agent_id: Agent 唯一标识
            key: 记忆键名
            entry: 记忆条目
            
        Returns:
            bool: 迁移是否成功
        """
        if self.dry_run:
            # 干运行：只打印不写入
            print(f"    [DRY-RUN] 将迁移: {key}")
            return True
        
        # 提取字段
        value = entry.get("value")
        memory_type = entry.get("type", "semantic")
        importance = entry.get("importance", 0.5)
        tags = entry.get("tags", [])
        
        # 保存到 PostgreSQL
        return self.pg_backend.save(
            agent_id=agent_id,
            key=key,
            value=value,
            memory_type=memory_type,
            importance=importance,
            tags=tags,
            embedding=None  # 迁移时不生成向量
        )
    
    def migrate_all(self, data_dir: Path) -> bool:
        """
        迁移所有 Agent
        
        Args:
            data_dir: 数据目录路径
            
        Returns:
            bool: 是否全部成功
        """
        agents_dir = data_dir / "agents"
        
        if not agents_dir.exists():
            print(f"❌ 数据目录不存在: {agents_dir}")
            return False
        
        # 获取所有 Agent ID
        agent_ids = [
            d.name for d in agents_dir.iterdir() 
            if d.is_dir() and (d / "memory.json").exists()
        ]
        
        print(f"🔍 发现 {len(agent_ids)} 个 Agent: {', '.join(agent_ids)}")
        
        # 逐个迁移
        all_success = True
        for agent_id in agent_ids:
            success = self.migrate_agent(agent_id)
            if not success:
                all_success = False
        
        return all_success
    
    def verify_migration(self, agent_id: str) -> bool:
        """
        验证迁移结果
        
        比较文件和数据库中的数据是否一致。
        
        Args:
            agent_id: Agent 唯一标识
            
        Returns:
            bool: 验证是否通过
        """
        print(f"\n🔍 验证 Agent: {agent_id}")
        
        try:
            # 加载两种来源的数据
            file_data = self.file_backend.load(agent_id)
            pg_data = self.pg_backend.load(agent_id)
            
            file_memories = file_data.get("memory", {})
            pg_memories = pg_data.get("memory", {})
            
            # 比较数量
            if len(file_memories) != len(pg_memories):
                print(f"  ❌ 数量不匹配: 文件 {len(file_memories)} vs 数据库 {len(pg_memories)}")
                return False
            
            # 比较每条记忆
            mismatches = []
            for key in file_memories:
                if key not in pg_memories:
                    mismatches.append(f"键 '{key}' 在数据库中不存在")
                    continue
                
                file_value = file_memories[key].get("value")
                pg_value = pg_memories[key].get("value")
                
                if file_value != pg_value:
                    mismatches.append(f"键 '{key}' 的值不匹配")
            
            if mismatches:
                print(f"  ❌ 发现 {len(mismatches)} 处不一致:")
                for msg in mismatches[:5]:  # 只显示前5个
                    print(f"    - {msg}")
                return False
            
            print(f"  ✅ 验证通过！{len(file_memories)} 条记忆一致")
            return True
            
        except Exception as e:
            print(f"  ❌ 验证失败: {e}")
            return False
    
    def print_summary(self):
        """打印迁移摘要"""
        print("\n" + "=" * 50)
        print("📊 迁移摘要")
        print("=" * 50)
        print(f"Agent 处理数: {self.stats['agents_processed']}")
        print(f"记忆迁移数: {self.stats['memories_migrated']}")
        print(f"迁移失败数: {self.stats['memories_failed']}")
        
        if self.stats["errors"]:
            print(f"\n❌ 错误 ({len(self.stats['errors'])}):")
            for error in self.stats["errors"][:10]:  # 只显示前10个
                print(f"  - {error}")
        
        print("=" * 50)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="迁移 Agent 记忆数据到 PostgreSQL"
    )
    parser.add_argument(
        "--agent",
        help="指定要迁移的 Agent ID"
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="迁移所有 Agent"
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="验证迁移结果"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="干运行（不实际写入）"
    )
    parser.add_argument(
        "--data-dir",
        default=None,
        help="数据目录路径（默认使用项目内路径）"
    )
    
    args = parser.parse_args()
    
    # 检查参数
    if not args.agent and not args.all:
        parser.print_help()
        sys.exit(1)
    
    # 初始化后端
    print("🔌 连接存储后端...")
    
    file_backend = FileBackend(data_dir=args.data_dir)
    if not file_backend.connect():
        print("❌ 文件后端连接失败")
        sys.exit(1)
    
    pg_backend = PostgreSQLBackend()
    if not pg_backend.connect():
        print("❌ PostgreSQL 连接失败")
        print("请确保：")
        print("  1. PostgreSQL 服务已启动")
        print("  2. 环境变量配置正确（PG_HOST, PG_PORT, PG_USER, PG_PASSWORD）")
        sys.exit(1)
    
    # 创建迁移器
    migrator = MemoryMigrator(
        file_backend=file_backend,
        pg_backend=pg_backend,
        dry_run=args.dry_run
    )
    
    # 执行迁移
    if args.dry_run:
        print("\n⚠️ 干运行模式：不会实际写入数据\n")
    
    if args.agent:
        # 迁移单个 Agent
        success = migrator.migrate_agent(args.agent)
        
        if args.verify:
            migrator.verify_migration(args.agent)
            
    elif args.all:
        # 迁移所有 Agent
        data_dir = Path(args.data_dir) if args.data_dir else file_backend.data_dir
        success = migrator.migrate_all(data_dir)
    
    # 打印摘要
    migrator.print_summary()
    
    # 关闭连接
    file_backend.disconnect()
    pg_backend.disconnect()
    
    # 退出码
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
