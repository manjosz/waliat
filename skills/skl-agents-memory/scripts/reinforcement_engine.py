#!/usr/bin/env python3
"""
reinforcement_engine.py - 记忆强化引擎

遵循 wali-lns STANDARDS 规范
遵循 Agent-Memory v3.0+ 设计标准
让 Agent 越用越聪明

特性:
    - 记忆价值评估（多维度加权计算）
    - 强化规则引擎（访问反馈决策三要素）
    - 衰减机制（时间维度价值衰减）
    - 智能强化（根据使用模式自动调整）
    - 统计分析（记忆价值分布报告）
"""

import sys
import os
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
from threading import Thread, Event
import json


sys.path.insert(0, str(__file__).rsplit('/', 3)[0])
from version_check import require_python_version


class MemoryStrengthLevel(Enum):
    CRITICAL = "CRITICAL"
    IMPORTANT = "IMPORTANT"
    USEFUL = "USEFUL"
    NORMAL = "NORMAL"
    WEAK = "WEAK"


@dataclass
class MemoryValue:
    base_importance: float
    access_bonus: float
    feedback_bonus: float
    success_bonus: float
    decay_penalty: float
    final_score: float
    strength_level: MemoryStrengthLevel
    reinforcement_reasons: List[str] = field(default_factory=list)
    decay_reasons: List[str] = field(default_factory=list)


@dataclass
class ReinforcementStats:
    total_memories: int
    critical_count: int
    important_count: int
    useful_count: int
    normal_count: int
    weak_count: int
    average_importance: float
    high_value_ratio: float
    reinforcement_events: int
    decay_events: int
    last_reinforcement_at: Optional[str]


class TriggerValidator:
    """触发条件验证器"""
    
    VALID_TRIGGER_TYPES = {
        'USER_EXPLICIT', 'USER_IMPLICIT', 
        'AUTO_INFER', 'POLICY_TRIGGER'
    }
    MAX_REASON_LENGTH = 500
    
    @classmethod
    def validate(cls, trigger_type: str, trigger_reason: str) -> bool:
        if trigger_type not in cls.VALID_TRIGGER_TYPES:
            raise ValueError(f"无效的触发类型: {trigger_type}")
        if len(trigger_reason) > cls.MAX_REASON_LENGTH:
            raise ValueError(f"触发原因超过最大长度: {cls.MAX_REASON_LENGTH}")
        return True
    
    @classmethod
    def get_default(cls, trigger_type: str, key: str) -> tuple:
        """获取默认值"""
        type_mapping = {
            'USER_EXPLICIT': '用户明确操作',
            'USER_IMPLICIT': '系统隐式推断',
            'AUTO_INFER': '自动创建',
            'POLICY_TRIGGER': '策略引擎触发',
        }
        reason = type_mapping.get(trigger_type, '自动推断')
        return trigger_type or 'AUTO_INFER', f"{reason}: {key}"


@require_python_version
class MemoryValueEvaluator:
    WEIGHTS = {
        'base_importance': 0.3,
        'access_count': 0.2,
        'feedback_score': 0.25,
        'decision_outcome': 0.25,
    }

    ACCESS_THRESHOLDS = {100: 0.15, 50: 0.10, 20: 0.05, 10: 0.02}
    FEEDBACK_THRESHOLDS = {5: 0.15, 4: 0.10, 3: 0.05}
    SUCCESS_BONUSES = {
        'critical_success': 0.20,
        'success': 0.10,
        'partial': 0.03,
        'failure': -0.10,
        'critical_failure': -0.20,
    }
    DECAY_RATES = {'daily': 0.001, 'weekly': 0.005, 'monthly': 0.02}

    def evaluate(self, memory: Dict) -> MemoryValue:
        base = memory.get('importance', 0.5)
        access_bonus = self._calculate_access_bonus(memory.get('access_count', 0))
        feedback_bonus = self._calculate_feedback_bonus(memory.get('feedback_score'))
        success_bonus = self._calculate_success_bonus(memory)
        decay_penalty = self._calculate_decay(memory.get('last_accessed'))

        final_score = (
            base * self.WEIGHTS['base_importance'] +
            access_bonus * self.WEIGHTS['access_count'] +
            feedback_bonus * self.WEIGHTS['feedback_score'] +
            success_bonus * self.WEIGHTS['decision_outcome'] -
            decay_penalty
        )
        final_score = max(0.0, min(1.0, final_score))

        return MemoryValue(
            base_importance=base,
            access_bonus=access_bonus,
            feedback_bonus=feedback_bonus,
            success_bonus=success_bonus,
            decay_penalty=decay_penalty,
            final_score=final_score,
            strength_level=self._get_strength_level(final_score),
            reinforcement_reasons=self._get_reinforcement_reasons(memory),
            decay_reasons=self._get_decay_reasons(memory),
        )

    def _calculate_access_bonus(self, count: int) -> float:
        for threshold, bonus in sorted(self.ACCESS_THRESHOLDS.items(), reverse=True):
            if count >= threshold:
                return bonus
        return 0.0

    def _calculate_feedback_bonus(self, score: Optional[int]) -> float:
        if score is None:
            return 0.0
        for threshold, bonus in sorted(self.FEEDBACK_THRESHOLDS.items(), reverse=True):
            if score >= threshold:
                return bonus
        return 0.0

    def _calculate_success_bonus(self, memory: Dict) -> float:
        outcome = memory.get('decision_outcome')
        is_critical = memory.get('is_critical', False)
        key = 'critical_success' if is_critical and outcome == 'success' else outcome
        return self.SUCCESS_BONUSES.get(key, 0.0)

    def _calculate_decay(self, last_accessed: Optional[str]) -> float:
        if not last_accessed:
            return 0.0
        try:
            last = datetime.fromisoformat(last_accessed)
            idle_days = (datetime.utcnow() - last).days
            if idle_days > 90:
                return self.DECAY_RATES['monthly'] * (idle_days // 30)
            elif idle_days > 30:
                return self.DECAY_RATES['weekly'] * (idle_days // 7)
            return 0.0
        except (ValueError, TypeError):
            return 0.0

    def _get_strength_level(self, score: float) -> MemoryStrengthLevel:
        if score >= 0.9:
            return MemoryStrengthLevel.CRITICAL
        elif score >= 0.8:
            return MemoryStrengthLevel.IMPORTANT
        elif score >= 0.6:
            return MemoryStrengthLevel.USEFUL
        elif score >= 0.4:
            return MemoryStrengthLevel.NORMAL
        return MemoryStrengthLevel.WEAK

    def _get_reinforcement_reasons(self, memory: Dict) -> List[str]:
        reasons = []
        if memory.get('access_count', 0) >= 100:
            reasons.append('频繁访问强化')
        if memory.get('feedback_score', 0) >= 4:
            reasons.append('正向反馈强化')
        if memory.get('decision_outcome') == 'success':
            reasons.append('决策成功强化')
        return reasons

    def _get_decay_reasons(self, memory: Dict) -> List[str]:
        reasons = []
        last_accessed = memory.get('last_accessed')
        if last_accessed:
            try:
                last = datetime.fromisoformat(last_accessed)
                if (datetime.utcnow() - last).days > 90:
                    reasons.append('长期未访问衰减')
            except (ValueError, TypeError):
                pass
        return reasons


@require_python_version
class MemoryReinforcementEngine:
    """
    记忆强化引擎
    
    核心职责：
        1. 记忆价值评估 - 多维度加权计算
        2. 强化规则执行 - 访问、反馈、决策三要素
        3. 衰减机制 - 时间维度价值衰减
        4. 统计分析 - 记忆价值分布报告
    
    增强特性:
        - 数据库集成（直接更新PostgreSQL）
        - 定时调度（自动强化/衰减任务）
        - 批量处理（支持大规模记忆优化）
        - 触发条件验证
    """
    
    def __init__(
        self,
        db_connection: Optional[Any] = None,
        auto_scheduling: bool = False,
        schedule_interval_hours: int = 24
    ) -> None:
        """
        初始化强化引擎
        
        Args:
            db_connection: 数据库连接（可选）
            auto_scheduling: 是否启用自动调度
            schedule_interval_hours: 调度间隔（小时）
        """
        self.evaluator = MemoryValueEvaluator()
        self.db_connection = db_connection
        self.auto_scheduling = auto_scheduling
        self.schedule_interval = timedelta(hours=schedule_interval_hours)
        self._scheduler_thread: Optional[Thread] = None
        self._stop_event = Event()
        self._stats = {
            'reinforcement_count': 0,
            'decay_count': 0,
            'evaluations': 0,
        }
        
        if self.auto_scheduling:
            self._start_scheduler()
    
    def _start_scheduler(self) -> None:
        """启动调度线程"""
        if self._scheduler_thread is None or not self._scheduler_thread.is_alive():
            self._stop_event.clear()
            self._scheduler_thread = Thread(
                target=self._scheduler_loop,
                daemon=True
            )
            self._scheduler_thread.start()
    
    def _stop_scheduler(self) -> None:
        """停止调度线程"""
        self._stop_event.set()
        if self._scheduler_thread and self._scheduler_thread.is_alive():
            self._scheduler_thread.join(timeout=5)
    
    def _scheduler_loop(self) -> None:
        """调度主循环"""
        while not self._stop_event.is_set():
            try:
                self._run_scheduled_tasks()
            except Exception as e:
                print(f"⚠️ 调度任务执行失败: {e}")
            self._stop_event.wait(timeout=self.schedule_interval.total_seconds())
    
    def _run_scheduled_tasks(self) -> None:
        """执行定时任务"""
        if not self.db_connection:
            return
        
        try:
            from .connection_pool import ConnectionPoolManager
            pool = ConnectionPoolManager()
            conn = pool.get_connection()
            if conn:
                try:
                    with conn.cursor() as cur:
                        cur.execute("""
                            UPDATE agent_memories 
                            SET importance = GREATEST(importance - 0.001, 0.0)
                            WHERE last_accessed < CURRENT_TIMESTAMP - INTERVAL '30 days'
                              AND importance > 0.3
                        """)
                        decayed = cur.rowcount
                        self._stats['decay_count'] += decayed
                        conn.commit()
                finally:
                    pool.return_connection(conn)
        except Exception as e:
            print(f"⚠️ 定时衰减任务失败: {e}")
    
    def evaluate_value(self, memory: Dict) -> float:
        """评估记忆价值"""
        self._stats['evaluations'] += 1
        return self.evaluator.evaluate(memory).final_score
    
    def evaluate_full(self, memory: Dict) -> MemoryValue:
        """完整评估记忆价值"""
        self._stats['evaluations'] += 1
        return self.evaluator.evaluate(memory)
    
    def check_and_strengthen(
        self,
        agent_id: str,
        key: str,
        memory: Dict,
        persist: bool = False
    ) -> Dict:
        """
        检查并强化记忆
        
        Args:
            agent_id: Agent标识
            key: 记忆键名
            memory: 记忆数据字典
            persist: 是否持久化到数据库
            
        Returns:
            Dict: 更新后的记忆数据
        """
        evaluated = self.evaluator.evaluate(memory)
        updated = False
        
        if evaluated.final_score > memory.get('importance', 0):
            memory['importance'] = round(evaluated.final_score, 4)
            memory['memory_strength'] = evaluated.strength_level.value
            memory['reinforcement_count'] = memory.get('reinforcement_count', 0) + 1
            memory['last_reinforced'] = datetime.utcnow().isoformat()
            self._stats['reinforcement_count'] += 1
            updated = True
        
        if persist and self.db_connection:
            self._persist_update(agent_id, key, memory)
        
        return memory
    
    def apply_rules(self, memory: Dict) -> Dict:
        """应用强化规则"""
        rules_applied = []
        
        if memory.get('access_count', 0) >= 100:
            memory['importance'] = min(1.0, memory.get('importance', 0) + 0.15)
            rules_applied.append('频繁访问强化')
        if memory.get('feedback_score', 0) >= 4:
            memory['importance'] = min(1.0, memory.get('importance', 0) + 0.10)
            rules_applied.append('正向反馈强化')
        if memory.get('decision_outcome') == 'success':
            memory['importance'] = min(1.0, memory.get('importance', 0) + 0.20)
            rules_applied.append('决策成功强化')
        
        if rules_applied:
            memory['reinforcement_reasons'] = rules_applied
            self._stats['reinforcement_count'] += len(rules_applied)
        
        return memory
    
    def batch_reinforce(
        self,
        agent_id: str,
        memories: List[Dict]
    ) -> ReinforcementStats:
        """
        批量强化处理
        
        Args:
            agent_id: Agent标识
            memories: 记忆列表
            
        Returns:
            ReinforcementStats: 统计报告
        """
        stats = ReinforcementStats(
            total_memories=len(memories),
            critical_count=0,
            important_count=0,
            useful_count=0,
            normal_count=0,
            weak_count=0,
            average_importance=0.0,
            high_value_ratio=0.0,
            reinforcement_events=0,
            decay_events=0,
            last_reinforcement_at=None
        )
        
        if not memories:
            return stats
        
        total_importance = 0.0
        high_value_count = 0
        last_reinforcement = None
        
        for memory in memories:
            evaluated = self.evaluate_full(memory)
            total_importance += evaluated.final_score
            
            if evaluated.final_score >= 0.9:
                stats.critical_count += 1
            elif evaluated.final_score >= 0.8:
                stats.important_count += 1
            elif evaluated.final_score >= 0.6:
                stats.useful_count += 1
            elif evaluated.final_score >= 0.4:
                stats.normal_count += 1
            else:
                stats.weak_count += 1
            
            if evaluated.final_score >= 0.8:
                high_value_count += 1
            
            if memory.get('last_reinforced'):
                if not last_reinforcement or \
                   memory['last_reinforced'] > last_reinforcement:
                    last_reinforcement = memory['last_reinforced']
        
        stats.average_importance = round(total_importance / len(memories), 4)
        stats.high_value_ratio = round(high_value_count / len(memories), 4)
        stats.last_reinforcement_at = last_reinforcement
        
        return stats
    
    def get_intelligence_report(self, agent_id: str, memories: List[Dict]) -> Dict:
        """获取智能报告"""
        stats = self.batch_reinforce(agent_id, memories)
        return {
            'agent_id': agent_id,
            'total_memories': stats.total_memories,
            'strength_distribution': {
                'CRITICAL': stats.critical_count,
                'IMPORTANT': stats.important_count,
                'USEFUL': stats.useful_count,
                'NORMAL': stats.normal_count,
                'WEAK': stats.weak_count,
            },
            'average_importance': stats.average_importance,
            'high_value_ratio': stats.high_value_ratio,
            'engine_stats': self._stats,
            'generated_at': datetime.utcnow().isoformat(),
        }
    
    def _persist_update(self, agent_id: str, key: str, memory: Dict) -> None:
        """持久化更新到数据库"""
        if not self.db_connection:
            return
        
        try:
            from .connection_pool import ConnectionPoolManager
            pool = ConnectionPoolManager()
            conn = pool.get_connection()
            if conn:
                try:
                    with conn.cursor() as cur:
                        cur.execute("""
                            UPDATE agent_memories 
                            SET importance = %s,
                                memory_strength = %s,
                                reinforcement_count = %s,
                                last_reinforced = %s
                            WHERE agent_id = %s AND memory_key = %s
                        """, (
                            memory.get('importance'),
                            memory.get('memory_strength'),
                            memory.get('reinforcement_count'),
                            memory.get('last_reinforced'),
                            agent_id,
                            key
                        ))
                        conn.commit()
                finally:
                    pool.return_connection(conn)
        except Exception as e:
            print(f"⚠️ 持久化更新失败: {e}")
    
    def validate_trigger(self, trigger_type: str, trigger_reason: str) -> bool:
        """验证触发条件"""
        return TriggerValidator.validate(trigger_type, trigger_reason)
    
    def get_stats(self) -> Dict:
        """获取引擎统计"""
        return {
            **self._stats,
            'scheduler_active': self._scheduler_thread is not None and self._scheduler_thread.is_alive(),
        }


@require_python_version
def get_reinforcement_engine(
    db_connection: Optional[Any] = None,
    auto_scheduling: bool = False
) -> MemoryReinforcementEngine:
    """
    获取强化引擎实例
    
    Args:
        db_connection: 数据库连接（可选）
        auto_scheduling: 是否启用自动调度
        
    Returns:
        MemoryReinforcementEngine: 强化引擎实例
    """
    return MemoryReinforcementEngine(
        db_connection=db_connection,
        auto_scheduling=auto_scheduling
    )


if __name__ == '__main__':
    check_python_version()
    engine = get_reinforcement_engine()
    test_memory = {
        'importance': 0.7,
        'access_count': 150,
        'feedback_score': 5,
        'decision_outcome': 'success',
        'is_critical': True,
        'last_accessed': datetime.now().isoformat(),
    }
    result = engine.evaluate_value(test_memory)
    print(f"Memory evaluation result: {result}")
