#!/usr/bin/env python3
"""
Evolution Engine - Agent 自我进化引擎
通过分析交互历史、记忆质量评估、自动优化让 Agent 越用越聪明
"""

import json
import hashlib
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
from collections import Counter

try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
    POSTGRES_AVAILABLE = True
except ImportError:
    POSTGRES_AVAILABLE = False


class EvolutionEngine:
    """
    Agent 自我进化引擎
    
    功能：
    - 交互历史分析（成功/失败模式提取）
    - 记忆质量评分
    - 自动记忆优化（合并相似、删除过期）
    - 记忆摘要生成
    - Agent 能力成长追踪
    
    使用示例：
        evolution = EvolutionEngine(host="localhost", database="wali-agents-memory")
        analysis = evolution.analyze_history("agent_001")
        optimized = evolution.optimize_memories("agent_001")
    """
    
    def __init__(
        self,
        host: str = "localhost",
        port: int = 5432,
        database: str = "wali-agents-memory",
        user: str = "postgres",
        password: str = ""
    ):
        self.host = host
        self.port = port
        self.database = database
        self.user = user
        self.password = password
        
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
    
    def _init_evolution_tables(self):
        """初始化进化相关表"""
        conn = self._get_connection()
        conn.autocommit = True
        cur = conn.cursor()
        
        cur.execute("""
            CREATE TABLE IF NOT EXISTS evolution_history (
                id SERIAL PRIMARY KEY,
                agent_id VARCHAR(64) NOT NULL,
                event_type VARCHAR(32) NOT NULL,
                event_data JSONB DEFAULT '{}',
                success BOOLEAN,
                created_at TIMESTAMPTZ DEFAULT NOW()
            )
        """)
        
        cur.execute("""
            CREATE TABLE IF NOT EXISTS evolution_insights (
                id SERIAL PRIMARY KEY,
                agent_id VARCHAR(64) NOT NULL,
                insight_type VARCHAR(32) NOT NULL,
                insight_content TEXT NOT NULL,
                confidence FLOAT DEFAULT 0.5,
                source_events INTEGER DEFAULT 1,
                created_at TIMESTAMPTZ DEFAULT NOW(),
                expires_at TIMESTAMPTZ
            )
        """)
        
        cur.execute("""
            CREATE TABLE IF NOT EXISTS agent_capabilities (
                agent_id VARCHAR(64) PRIMARY KEY,
                capability_name VARCHAR(64) NOT NULL,
                proficiency_level FLOAT DEFAULT 0.0,
                usage_count INTEGER DEFAULT 0,
                success_rate FLOAT DEFAULT 0.0,
                last_used TIMESTAMPTZ,
                created_at TIMESTAMPTZ DEFAULT NOW(),
                updated_at TIMESTAMPTZ DEFAULT NOW()
            )
        """)
        
        cur.execute("""
            CREATE INDEX IF NOT EXISTS idx_evolution_history_agent 
            ON evolution_history(agent_id, created_at)
        """)
        
        cur.execute("""
            CREATE INDEX IF NOT EXISTS idx_evolution_insights_agent 
            ON evolution_insights(agent_id, insight_type)
        """)
        
        conn.close()
    
    def record_event(
        self,
        agent_id: str,
        event_type: str,
        event_data: Dict,
        success: Optional[bool] = None
    ) -> int:
        """
        记录交互事件
        
        Args:
            agent_id: Agent ID
            event_type: 事件类型 (task_complete, task_fail, user_feedback, etc.)
            event_data: 事件数据
            success: 是否成功
        
        Returns:
            event_id
        """
        conn = self._get_connection()
        cur = conn.cursor()
        
        cur.execute("""
            INSERT INTO evolution_history (agent_id, event_type, event_data, success)
            VALUES (%s, %s, %s, %s)
            RETURNING id
        """, (agent_id, event_type, json.dumps(event_data), success))
        
        event_id = cur.fetchone()[0]
        conn.commit()
        conn.close()
        
        return event_id
    
    def analyze_history(
        self,
        agent_id: str,
        days: int = 30
    ) -> Dict:
        """
        分析 Agent 交互历史
        
        Args:
            agent_id: Agent ID
            days: 分析最近天数
        
        Returns:
            分析结果
        """
        conn = self._get_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        since = datetime.now() - timedelta(days=days)
        
        cur.execute("""
            SELECT event_type, success, COUNT(*) as count
            FROM evolution_history
            WHERE agent_id = %s AND created_at >= %s
            GROUP BY event_type, success
            ORDER BY count DESC
        """, (agent_id, since))
        
        events = cur.fetchall()
        
        cur.execute("""
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN success = true THEN 1 ELSE 0 END) as success_count,
                SUM(CASE WHEN success = false THEN 1 ELSE 0 END) as fail_count
            FROM evolution_history
            WHERE agent_id = %s AND created_at >= %s AND success IS NOT NULL
        """, (agent_id, since))
        
        stats = cur.fetchone()
        
        cur.execute("""
            SELECT DATE(created_at) as date, 
                   COUNT(*) as count,
                   SUM(CASE WHEN success = true THEN 1 ELSE 0 END) as successes
            FROM evolution_history
            WHERE agent_id = %s AND created_at >= %s
            GROUP BY DATE(created_at)
            ORDER BY date
        """, (agent_id, since))
        
        timeline = cur.fetchall()
        
        conn.close()
        
        total = stats['total'] or 0
        success_rate = (stats['success_count'] or 0) / total if total > 0 else 0
        
        return {
            "agent_id": agent_id,
            "period_days": days,
            "total_events": total,
            "success_count": stats['success_count'] or 0,
            "fail_count": stats['fail_count'] or 0,
            "success_rate": round(success_rate, 3),
            "event_distribution": [
                {"type": e["event_type"], "success": e["success"], "count": e["count"]}
                for e in events
            ],
            "timeline": [
                {"date": str(t["date"]), "count": t["count"], "successes": t["successes"]}
                for t in timeline
            ]
        }
    
    def extract_insights(
        self,
        agent_id: str,
        min_confidence: float = 0.6
    ) -> List[Dict]:
        """
        从历史中提取洞察
        
        Args:
            agent_id: Agent ID
            min_confidence: 最低置信度
        
        Returns:
            洞察列表
        """
        conn = self._get_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        cur.execute("""
            SELECT event_type, success, event_data, COUNT(*) as count
            FROM evolution_history
            WHERE agent_id = %s AND success = false
            GROUP BY event_type, success, event_data
            ORDER BY count DESC
            LIMIT 10
        """, (agent_id,))
        
        failures = cur.fetchall()
        
        insights = []
        
        if failures:
            failure_patterns = [f["event_type"] for f in failures[:3]]
            insights.append({
                "insight_type": "failure_pattern",
                "insight_content": f"频繁失败类型: {', '.join(failure_patterns)}",
                "confidence": 0.8,
                "source_events": sum(f["count"] for f in failures[:3])
            })
        
        cur.execute("""
            SELECT event_type, COUNT(*) as count
            FROM evolution_history
            WHERE agent_id = %s
            GROUP BY event_type
            ORDER BY count DESC
        """, (agent_id,))
        
        common_types = cur.fetchall()
        
        if common_types:
            top_type = common_types[0]["event_type"]
            insights.append({
                "insight_type": "strength",
                "insight_content": f"主要专长: {top_type}",
                "confidence": 0.7,
                "source_events": common_types[0]["count"]
            })
        
        for insight in insights:
            cur.execute("""
                INSERT INTO evolution_insights 
                (agent_id, insight_type, insight_content, confidence, source_events)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                agent_id,
                insight["insight_type"],
                insight["insight_content"],
                insight["confidence"],
                insight["source_events"]
            ))
        
        conn.commit()
        conn.close()
        
        return insights
    
    def optimize_memories(
        self,
        agent_id: str,
        dry_run: bool = False
    ) -> Dict:
        """
        自动优化记忆
        
        Args:
            agent_id: Agent ID
            dry_run: 试运行，不实际修改
        
        Returns:
            优化结果
        """
        conn = self._get_connection()
        cur = conn.cursor()
        
        optimizations = {
            "duplicates_merged": 0,
            "expired_deleted": 0,
            "low_quality_flagged": 0
        }
        
        cur.execute("""
            SELECT memory_key, COUNT(*) as count
            FROM agent_memories
            WHERE agent_id = %s AND is_deleted = false
            GROUP BY memory_key
            HAVING COUNT(*) > 1
        """, (agent_id,))
        
        duplicates = cur.fetchall()
        
        if not dry_run:
            for dup in duplicates:
                cur.execute("""
                    DELETE FROM agent_memories
                    WHERE id IN (
                        SELECT id FROM agent_memories
                        WHERE agent_id = %s AND memory_key = %s
                        ORDER BY updated_at DESC
                        LIMIT 1
                    )
                """, (agent_id, dup[0]))
                optimizations["duplicates_merged"] += 1
        
        cur.execute("""
            SELECT COUNT(*) FROM agent_memories
            WHERE agent_id = %s 
            AND is_deleted = false 
            AND expires_at < NOW()
        """, (agent_id,))
        
        expired_count = cur.fetchone()[0]
        
        if not dry_run and expired_count > 0:
            cur.execute("""
                UPDATE agent_memories 
                SET is_deleted = true, updated_at = NOW()
                WHERE agent_id = %s 
                AND is_deleted = false 
                AND expires_at < NOW()
            """, (agent_id,))
            optimizations["expired_deleted"] = expired_count
        
        cur.execute("""
            SELECT COUNT(*) FROM agent_memories
            WHERE agent_id = %s 
            AND is_deleted = false 
            AND importance < 0.3
            AND access_count < 3
            AND created_at < NOW() - INTERVAL '30 days'
        """, (agent_id,))
        
        low_quality = cur.fetchone()[0]
        
        if not dry_run and low_quality > 0:
            cur.execute("""
                UPDATE agent_memories
                SET metadata = jsonb_set(metadata, '{auto_flagged}', 'true')
                WHERE agent_id = %s 
                AND is_deleted = false 
                AND importance < 0.3
                AND access_count < 3
                AND created_at < NOW() - INTERVAL '30 days'
            """, (agent_id,))
            optimizations["low_quality_flagged"] = low_quality
        
        conn.commit()
        conn.close()
        
        return {
            "agent_id": agent_id,
            "dry_run": dry_run,
            "optimizations": optimizations,
            "timestamp": datetime.now().isoformat()
        }
    
    def summarize_memory(
        self,
        memory: Dict,
        max_length: int = 100
    ) -> str:
        """
        生成记忆摘要
        
        Args:
            memory: 完整记忆
            max_length: 最大长度
        
        Returns:
            摘要文本
        """
        value = memory.get("memory_value", {})
        
        if isinstance(value, dict):
            keys = list(value.keys())[:3]
            summary = ", ".join(f"{k}={value[k]}" for k in keys)
            if len(summary) > max_length:
                summary = summary[:max_length-3] + "..."
            return summary
        
        return str(value)[:max_length]
    
    def get_capabilities(self, agent_id: str) -> List[Dict]:
        """获取 Agent 能力列表"""
        conn = self._get_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        cur.execute("""
            SELECT capability_name, proficiency_level, usage_count, 
                   success_rate, last_used
            FROM agent_capabilities
            WHERE agent_id = %s
            ORDER BY proficiency_level DESC
        """, (agent_id,))
        
        capabilities = cur.fetchall()
        conn.close()
        
        return [
            {
                "name": c["capability_name"],
                "proficiency": c["proficiency_level"],
                "usage_count": c["usage_count"],
                "success_rate": c["success_rate"],
                "last_used": c["last_used"].isoformat() if c["last_used"] else None
            }
            for c in capabilities
        ]
    
    def update_capability(
        self,
        agent_id: str,
        capability_name: str,
        success: bool
    ):
        """更新 Agent 能力"""
        conn = self._get_connection()
        cur = conn.cursor()
        
        cur.execute("""
            INSERT INTO agent_capabilities 
            (agent_id, capability_name, proficiency_level, usage_count, success_rate, last_used)
            VALUES (%s, %s, 0.5, 1, %s, NOW())
            ON CONFLICT (agent_id, capability_name) DO UPDATE SET
                usage_count = agent_capabilities.usage_count + 1,
                success_rate = CASE 
                    WHEN agent_capabilities.usage_count > 0 
                    THEN (agent_capabilities.success_rate * agent_capabilities.usage_count + %s) 
                         / (agent_capabilities.usage_count + 1)
                    ELSE %s
                END,
                proficiency_level = LEAST(1.0, proficiency_level + %s),
                last_used = NOW()
        """, (
            agent_id, capability_name, 
            1.0 if success else 0.0,
            1.0 if success else 0.0,
            1.0 if success else 0.0,
            0.05 if success else -0.02
        ))
        
        conn.commit()
        conn.close()
    
    def get_growth_report(self, agent_id: str) -> Dict:
        """获取 Agent 成长报告"""
        history = self.analyze_history(agent_id, days=30)
        capabilities = self.get_capabilities(agent_id)
        
        return {
            "agent_id": agent_id,
            "history": history,
            "capabilities": capabilities,
            "generated_at": datetime.now().isoformat()
        }


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Evolution Engine")
    parser.add_argument("action", choices=["analyze", "insights", "optimize", "capabilities", "growth"])
    parser.add_argument("--agent", required=True, help="Agent ID")
    parser.add_argument("--days", type=int, default=30, help="Analysis period in days")
    parser.add_argument("--dry-run", action="store_true", help="Dry run mode")
    parser.add_argument("--host", default="localhost")
    parser.add_argument("--db", default="wali-agents-memory")
    
    args = parser.parse_args()
    
    engine = EvolutionEngine(host=args.host, database=args.db)
    
    if args.action == "analyze":
        result = engine.analyze_history(args.agent, args.days)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    
    elif args.action == "insights":
        insights = engine.extract_insights(args.agent)
        print(json.dumps(insights, indent=2, ensure_ascii=False))
    
    elif args.action == "optimize":
        result = engine.optimize_memories(args.agent, args.dry_run)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    
    elif args.action == "capabilities":
        caps = engine.get_capabilities(args.agent)
        print(json.dumps(caps, indent=2, ensure_ascii=False))
    
    elif args.action == "growth":
        report = engine.get_growth_report(args.agent)
        print(json.dumps(report, indent=2, ensure_ascii=False))
