#!/usr/bin/env python3
"""
Token Optimizer - 上下文 Token 优化器
通过记忆分层、重要性排序、摘要压缩，让 Agent 用最少 token 做最专业的事
"""

import json
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
from collections import Counter

try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
    POSTGRES_AVAILABLE = True
except ImportError:
    POSTGRES_AVAILABLE = False


class TokenOptimizer:
    """
    Token 优化器
    
    功能：
    - 记忆分层（热点/冷数据）
    - 重要性排序
    - 上下文压缩（摘要）
    - 按需加载（Lazy load）
    - Token 预算管理
    
    使用示例：
        optimizer = TokenOptimizer(host="localhost", database="wali-agents-memory")
        context = optimizer.get_contextual_memories("agent_001", budget=4000)
    """
    
    DEFAULT_TOKEN_RATIOS = {
        "pinned": 0.3,
        "recent": 0.3,
        "high_importance": 0.25,
        "frequent": 0.15
    }
    
    def __init__(
        self,
        host: str = "localhost",
        port: int = 5432,
        database: str = "wali-agents-memory",
        user: str = "postgres",
        password: str = "",
        token_budget: int = 8000
    ):
        self.host = host
        self.port = port
        self.database = database
        self.user = user
        self.password = password
        self.token_budget = token_budget
        
        if not POSTGRES_AVAILABLE:
            raise ImportError("psycopg2 is required. Install: pip install psycopg2-binary")
    
    def _get_connection(self):
        return psycopg2.connect(
            host=self.host,
            port=self.port,
            database=self.database,
            user=self.user,
            password=self.password
        )
    
    def estimate_tokens(self, text: str) -> int:
        """估算 token 数量（中文约 1.5 字符/token，英文约 4 字符/token）"""
        if not text:
            return 0
        
        chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
        english_chars = len(text) - chinese_chars
        
        tokens = chinese_chars / 1.5 + english_chars / 4
        return int(tokens)
    
    def get_contextual_memories(
        self,
        agent_id: str,
        budget: Optional[int] = None,
        ratios: Optional[Dict[str, float]] = None
    ) -> List[Dict]:
        """
        获取上下文记忆（根据 token 预算智能选取）
        
        Args:
            agent_id: Agent ID
            budget: Token 预算（默认 self.token_budget）
            ratios: 各类型记忆占比
        
        Returns:
            选取的记忆列表
        """
        if budget is None:
            budget = self.token_budget
        if ratios is None:
            ratios = self.DEFAULT_TOKEN_RATIOS.copy()
        
        conn = self._get_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        all_memories = []
        
        pinned_budget = int(budget * ratios.get("pinned", 0.3))
        cur.execute("""
            SELECT id, memory_key, memory_value, memory_type, importance, 
                   access_count, created_at, updated_at, is_pinned
            FROM agent_memories
            WHERE agent_id = %s AND is_deleted = false AND is_pinned = true
            ORDER BY importance DESC
        """, (agent_id,))
        
        pinned = []
        pinned_tokens = 0
        for row in cur.fetchall():
            value_str = json.dumps(row["memory_value"])
            tokens = self.estimate_tokens(value_str)
            if pinned_tokens + tokens <= pinned_budget:
                pinned.append({
                    "id": row["id"],
                    "key": row["memory_key"],
                    "value": row["memory_value"],
                    "type": row["memory_type"],
                    "importance": row["importance"],
                    "access_count": row["access_count"],
                    "created_at": row["created_at"].isoformat() if row["created_at"] else None,
                    "updated_at": row["updated_at"].isoformat() if row["updated_at"] else None,
                    "source": "pinned",
                    "tokens": tokens
                })
                pinned_tokens += tokens
        
        all_memories.extend(pinned)
        
        recent_budget = int(budget * ratios.get("recent", 0.3))
        cur.execute("""
            SELECT id, memory_key, memory_value, memory_type, importance,
                   access_count, created_at, updated_at
            FROM agent_memories
            WHERE agent_id = %s AND is_deleted = false AND is_pinned = false
            ORDER BY updated_at DESC
            LIMIT 50
        """, (agent_id,))
        
        recent = []
        recent_tokens = 0
        for row in cur.fetchall():
            value_str = json.dumps(row["memory_value"])
            tokens = self.estimate_tokens(value_str)
            if recent_tokens + tokens <= recent_budget:
                recent.append({
                    "id": row["id"],
                    "key": row["memory_key"],
                    "value": row["memory_value"],
                    "type": row["memory_type"],
                    "importance": row["importance"],
                    "access_count": row["access_count"],
                    "created_at": row["created_at"].isoformat() if row["created_at"] else None,
                    "updated_at": row["updated_at"].isoformat() if row["updated_at"] else None,
                    "source": "recent",
                    "tokens": tokens
                })
                recent_tokens += tokens
        
        all_memories.extend(recent)
        
        importance_budget = int(budget * ratios.get("high_importance", 0.25))
        cur.execute("""
            SELECT id, memory_key, memory_value, memory_type, importance,
                   access_count, created_at, updated_at
            FROM agent_memories
            WHERE agent_id = %s AND is_deleted = false AND is_pinned = false
            AND importance >= 0.7
            ORDER BY importance DESC
            LIMIT 30
        """, (agent_id,))
        
        importance_memories = []
        importance_tokens = 0
        existing_ids = {m["id"] for m in all_memories}
        
        for row in cur.fetchall():
            if row["id"] in existing_ids:
                continue
            value_str = json.dumps(row["memory_value"])
            tokens = self.estimate_tokens(value_str)
            if importance_tokens + tokens <= importance_budget:
                importance_memories.append({
                    "id": row["id"],
                    "key": row["memory_key"],
                    "value": row["memory_value"],
                    "type": row["memory_type"],
                    "importance": row["importance"],
                    "access_count": row["access_count"],
                    "created_at": row["created_at"].isoformat() if row["created_at"] else None,
                    "updated_at": row["updated_at"].isoformat() if row["updated_at"] else None,
                    "source": "importance",
                    "tokens": tokens
                })
                importance_tokens += tokens
        
        all_memories.extend(importance_memories)
        
        frequent_budget = int(budget * ratios.get("frequent", 0.15))
        cur.execute("""
            SELECT id, memory_key, memory_value, memory_type, importance,
                   access_count, created_at, updated_at
            FROM agent_memories
            WHERE agent_id = %s AND is_deleted = false AND is_pinned = false
            ORDER BY access_count DESC
            LIMIT 20
        """, (agent_id,))
        
        frequent = []
        frequent_tokens = 0
        existing_ids = {m["id"] for m in all_memories}
        
        for row in cur.fetchall():
            if row["id"] in existing_ids:
                continue
            value_str = json.dumps(row["memory_value"])
            tokens = self.estimate_tokens(value_str)
            if frequent_tokens + tokens <= frequent_budget:
                frequent.append({
                    "id": row["id"],
                    "key": row["memory_key"],
                    "value": row["memory_value"],
                    "type": row["memory_type"],
                    "importance": row["importance"],
                    "access_count": row["access_count"],
                    "created_at": row["created_at"].isoformat() if row["created_at"] else None,
                    "updated_at": row["updated_at"].isoformat() if row["updated_at"] else None,
                    "source": "frequent",
                    "tokens": tokens
                })
                frequent_tokens += tokens
        
        all_memories.extend(frequent)
        
        conn.close()
        
        total_tokens = sum(m["tokens"] for m in all_memories)
        
        return {
            "memories": all_memories,
            "total_tokens": total_tokens,
            "budget": budget,
            "breakdown": {
                "pinned": {"count": len(pinned), "tokens": pinned_tokens},
                "recent": {"count": len(recent), "tokens": recent_tokens},
                "importance": {"count": len(importance_memories), "tokens": importance_tokens},
                "frequent": {"count": len(frequent), "tokens": frequent_tokens}
            }
        }
    
    def rank_by_importance(
        self,
        memories: List[Dict],
        weights: Optional[Dict[str, float]] = None
    ) -> List[Dict]:
        """
        按重要性排序
        
        Args:
            memories: 记忆列表
            weights: 权重配置
        
        Returns:
            排序后的记忆列表
        """
        if weights is None:
            weights = {
                "importance": 0.4,
                "recency": 0.3,
                "frequency": 0.2,
                "pinned": 0.1
            }
        
        now = datetime.now()
        
        def calc_score(m):
            importance = m.get("importance", 0.5)
            
            updated_at = m.get("updated_at")
            if updated_at:
                if isinstance(updated_at, str):
                    try:
                        updated_at = datetime.fromisoformat(updated_at.replace('Z', '+00:00'))
                    except:
                        updated_at = now
            else:
                updated_at = now
            
            days_ago = (now - updated_at).days
            recency = max(0, 1 - days_ago / 30)
            
            access_count = m.get("access_count", 0)
            frequency = min(1.0, access_count / 10)
            
            pinned = 1.0 if m.get("is_pinned", False) else 0.0
            
            score = (
                weights.get("importance", 0.4) * importance +
                weights.get("recency", 0.3) * recency +
                weights.get("frequency", 0.2) * frequency +
                weights.get("pinned", 0.1) * pinned
            )
            
            return score
        
        ranked = sorted(memories, key=calc_score, reverse=True)
        return ranked
    
    def summarize_memory(
        self,
        memory: Dict,
        max_tokens: int = 50
    ) -> Dict:
        """
        压缩记忆为摘要
        
        Args:
            memory: 原始记忆
            max_tokens: 最大 token 数
        
        Returns:
            压缩后的记忆
        """
        value = memory.get("memory_value", {})
        
        if isinstance(value, dict):
            keys = list(value.keys())
            
            importance_keys = ["name", "id", "key", "type", "status"]
            selected_keys = [k for k in importance_keys if k in keys]
            
            if not selected_keys:
                selected_keys = keys[:3]
            
            summarized_value = {k: value[k] for k in selected_keys}
            
            return {
                "id": memory.get("id"),
                "memory_key": memory.get("memory_key"),
                "memory_value": summarized_value,
                "memory_type": memory.get("memory_type"),
                "importance": memory.get("importance", 0.5),
                "is_summary": True,
                "original_keys": keys,
                "summarized_keys": selected_keys
            }
        
        return memory
    
    def get_hot_memories(
        self,
        agent_id: str,
        hours: int = 24,
        limit: int = 10
    ) -> List[Dict]:
        """获取热点记忆（最近访问/更新）"""
        conn = self._get_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        since = datetime.now() - timedelta(hours=hours)
        
        cur.execute("""
            SELECT id, memory_key, memory_value, memory_type, importance,
                   access_count, created_at, updated_at, last_accessed_at
            FROM agent_memories
            WHERE agent_id = %s 
            AND is_deleted = false
            AND (updated_at >= %s OR last_accessed_at >= %s)
            ORDER BY 
                GREATEST(COALESCE(updated_at, '1970-01-01'), 
                        COALESCE(last_accessed_at, '1970-01-01')) DESC
            LIMIT %s
        """, (agent_id, since, since, limit))
        
        memories = []
        for row in cur.fetchall():
            memories.append({
                "id": row["id"],
                "key": row["memory_key"],
                "value": row["memory_value"],
                "type": row["memory_type"],
                "importance": row["importance"],
                "access_count": row["access_count"],
                "updated_at": row["updated_at"].isoformat() if row["updated_at"] else None
            })
        
        conn.close()
        return memories
    
    def get_cold_memories(
        self,
        agent_id: str,
        days: int = 90,
        limit: int = 50
    ) -> List[Dict]:
        """获取冷门记忆（长期未访问）"""
        conn = self._get_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        cutoff = datetime.now() - timedelta(days=days)
        
        cur.execute("""
            SELECT id, memory_key, memory_value, memory_type, importance,
                   access_count, created_at, updated_at, last_accessed_at
            FROM agent_memories
            WHERE agent_id = %s 
            AND is_deleted = false
            AND is_pinned = false
            AND (
                last_accessed_at < %s 
                OR (last_accessed_at IS NULL AND updated_at < %s)
            )
            ORDER BY 
                COALESCE(last_accessed_at, updated_at, created_at) ASC
            LIMIT %s
        """, (agent_id, cutoff, cutoff, limit))
        
        memories = []
        for row in cur.fetchall():
            memories.append({
                "id": row["id"],
                "key": row["memory_key"],
                "value": row["memory_value"],
                "type": row["memory_type"],
                "importance": row["importance"],
                "access_count": row["access_count"],
                "last_accessed": row["last_accessed_at"].isoformat() if row["last_accessed_at"] else None
            })
        
        conn.close()
        return memories
    
    def suggest_optimizations(
        self,
        agent_id: str
    ) -> Dict:
        """获取优化建议"""
        conn = self._get_connection()
        cur = conn.cursor()
        
        cur.execute("""
            SELECT COUNT(*) FROM agent_memories
            WHERE agent_id = %s AND is_deleted = false
        """, (agent_id,))
        total_memories = cur.fetchone()[0]
        
        cur.execute("""
            SELECT COUNT(*) FROM agent_memories
            WHERE agent_id = %s AND is_deleted = false AND is_pinned = true
        """, (agent_id,))
        pinned_count = cur.fetchone()[0]
        
        cur.execute("""
            SELECT COUNT(*) FROM agent_memories
            WHERE agent_id = %s 
            AND is_deleted = false 
            AND importance < 0.3
            AND access_count < 3
        """, (agent_id,))
        low_importance = cur.fetchone()[0]
        
        cold_memories = self.get_cold_memories(agent_id, days=90, limit=100)
        
        conn.close()
        
        suggestions = []
        
        if pinned_count == 0:
            suggestions.append({
                "type": "pin_recommendation",
                "priority": "high",
                "message": "建议置顶重要记忆以便优先访问"
            })
        
        if low_importance > 10:
            suggestions.append({
                "type": "cleanup_candidates",
                "priority": "medium",
                "message": f"发现 {low_importance} 条低重要性记忆，建议清理"
            })
        
        if len(cold_memories) > 20:
            suggestions.append({
                "type": "cold_data_archive",
                "priority": "low",
                "message": f"发现 {len(cold_memories)} 条长期未访问记忆，可考虑归档"
            })
        
        return {
            "agent_id": agent_id,
            "total_memories": total_memories,
            "pinned_count": pinned_count,
            "low_importance_count": low_importance,
            "cold_memories_count": len(cold_memories),
            "suggestions": suggestions
        }


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Token Optimizer")
    parser.add_argument("action", choices=["context", "rank", "hot", "cold", "suggest"])
    parser.add_argument("--agent", required=True, help="Agent ID")
    parser.add_argument("--budget", type=int, default=4000, help="Token budget")
    parser.add_argument("--hours", type=int, default=24, help="Hours for hot memories")
    parser.add_argument("--days", type=int, default=90, help="Days for cold memories")
    parser.add_argument("--host", default="localhost")
    parser.add_argument("--db", default="wali-agents-memory")
    
    args = parser.parse_args()
    
    optimizer = TokenOptimizer(host=args.host, database=args.db, token_budget=args.budget)
    
    if args.action == "context":
        result = optimizer.get_contextual_memories(args.agent)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    
    elif args.action == "hot":
        memories = optimizer.get_hot_memories(args.agent, args.hours)
        print(json.dumps(memories, indent=2, ensure_ascii=False))
    
    elif args.action == "cold":
        memories = optimizer.get_cold_memories(args.agent, args.days)
        print(json.dumps(memories, indent=2, ensure_ascii=False))
    
    elif args.action == "suggest":
        suggestions = optimizer.suggest_optimizations(args.agent)
        print(json.dumps(suggestions, indent=2, ensure_ascii=False))
