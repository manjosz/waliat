#!/usr/bin/env python3
"""
pg-skl-agents-memory CLI

用法:
    python scripts/__main__.py --agent-id <agent_id> <command> [options]

命令:
    save <key> <value>         保存记忆
    get <key>                  读取记忆
    list                       列出记忆
    delete <key>               删除记忆
    search <query>             语义搜索
    
    load [--session <id>]      加载记忆
    recall-many <key1> <key2>  批量读取
    associate <key1> <key2>   关联记忆
    get-assoc <key>            获取关联
    
    stats                      获取统计
    health                     健康检查
    maintain                   维护清理

示例:
    python scripts/__main__.py --agent-id agt-wai-lns-gaga list --limit 10
    python scripts/__main__.py --agent-id agt-wai-lns-gaga save "项目架构" "分层架构" --type semantic
"""

import sys
import json
import argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.memory_manager import MemoryManager


def get_memory(args):
    return MemoryManager(agent_id=args.agent_id, backend_type="postgresql")


def cmd_save(args):
    memory = get_memory(args)
    tags = args.tags.split(",") if args.tags else []
    memory.remember(
        key=args.key,
        value=json.loads(args.value) if args.value.startswith("{") else args.value,
        entry_type=args.type or "semantic",
        tags=tags,
        trigger_type="USER_EXPLICIT",
        generate_embedding=True
    )
    print(f"[OK] 已保存: {args.key}")


def cmd_get(args):
    memory = get_memory(args)
    result = memory.recall(args.key)
    if result:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("未找到")


def cmd_list(args):
    memory = get_memory(args)
    results = memory.query(
        limit=args.limit or 10,
        memory_type=args.type,
        tags=args.tags.split(",") if args.tags else None
    )
    if not results:
        print("暂无记忆")
        return
    for r in results:
        key = r.get('memory_key', r.get('key'))
        value = r.get('memory_value', r.get('value'))
        mtype = r.get('memory_type', r.get('entry_type'))
        print(f"- [{mtype}] {key}: {str(value)[:60]}...")


def cmd_delete(args):
    memory = get_memory(args)
    memory.forget(args.key, trigger_type="USER_EXPLICIT")
    print(f"[OK] 已删除: {args.key}")


def cmd_search(args):
    memory = get_memory(args)
    results = memory.search(args.query, top_k=args.limit or 5)
    if not results:
        print("未找到相关记忆")
        return
    for r in results:
        key = r.get('memory_key', r.get('key'))
        value = r.get('memory_value', r.get('value'))
        print(f"- {key}: {str(value)[:60]}...")


def cmd_load(args):
    memory = get_memory(args)
    results = memory.load(session_id=args.session)
    print(f"[OK] 已加载 {len(results)} 条记忆")
    for r in results:
        print(f"  - {r.get('memory_key')}: {str(r.get('memory_value'))[:50]}...")


def cmd_recall_many(args):
    memory = get_memory(args)
    keys = args.keys.split(",")
    results = memory.recall_many(keys)
    print(f"已读取 {len(results)} 条记忆:")
    for k, v in results.items():
        print(f"- {k}: {str(v)[:60]}...")


def cmd_associate(args):
    memory = get_memory(args)
    memory.associate(args.key1, args.key2, relation_type=args.relation or "related")
    print(f"[OK] 已关联: {args.key1} <-> {args.key2}")


def cmd_get_assoc(args):
    memory = get_memory(args)
    results = memory.get_associations(args.key)
    if not results:
        print("暂无关联")
        return
    print(f"与 '{args.key}' 关联的记忆:")
    for r in results:
        print(f"  - {r.get('memory_key')}: {r.get('relation_type')}")


def cmd_stats(args):
    memory = get_memory(args)
    stats = memory.get_stats()
    print(json.dumps(stats, ensure_ascii=False, indent=2))


def cmd_health(args):
    memory = get_memory(args)
    result = memory.health_check()
    print(f"健康检查: {'[OK] 通过' if result else '[FAIL] 失败'}")


def cmd_maintain(args):
    memory = get_memory(args)
    result = memory.maintain()
    print(json.dumps(result, ensure_ascii=False, indent=2))


def cmd_has_key(args):
    memory = get_memory(args)
    exists = memory.has_key(args.key)
    print(f"记忆存在: {'是' if exists else '否'}")


def cmd_update(args):
    memory = get_memory(args)
    memory.update(
        args.key,
        value=json.loads(args.value) if args.value.startswith("{") else args.value,
        importance=args.importance
    )
    print(f"[OK] 已更新: {args.key}")


def cmd_search_rag(args):
    memory = get_memory(args)
    results = memory.search(args.query, top_k=args.limit or 5)
    if not results:
        print("未找到相关记忆")
        return
    print(f"找到 {len(results)} 条相关记忆:")
    for r in results:
        key = r.get('memory_key', r.get('key'))
        value = r.get('memory_value', r.get('value'))
        print(f"- {key}: {str(value)[:80]}...")


def cmd_record_event(args):
    memory = get_memory(args)
    memory.remember(
        key=args.key,
        value={"event": args.event, "details": args.details or ""},
        entry_type="episodic",
        trigger_type="USER_EXPLICIT",
        generate_embedding=True
    )
    print(f"[OK] 已记录事件: {args.key}")


def cmd_analyze_history(args):
    from scripts.evolution_engine import EvolutionEngine
    engine = EvolutionEngine()
    result = engine.analyze_history(args.agent_id, days=args.limit or 30)
    print(json.dumps(result, ensure_ascii=False, indent=2))


def cmd_get_capabilities(args):
    from scripts.evolution_engine import EvolutionEngine
    engine = EvolutionEngine()
    caps = engine.get_capabilities(args.agent_id)
    print(json.dumps(caps, ensure_ascii=False, indent=2))


def cmd_get_growth(args):
    from scripts.evolution_engine import EvolutionEngine
    engine = EvolutionEngine()
    report = engine.get_growth_report(args.agent_id)
    print(json.dumps(report, ensure_ascii=False, indent=2))


def cmd_evaluate_value(args):
    from scripts.reinforcement_engine import get_reinforcement_engine
    engine = get_reinforcement_engine(args.agent_id)
    memory = get_memory(args)
    memory_data = memory.recall(args.key)
    if not memory_data:
        print(f"[FAIL] 未找到记忆: {args.key}")
        return
    if isinstance(memory_data, str):
        try:
            memory_data = json.loads(memory_data)
        except:
            pass
    result = engine.evaluate_value(memory_data)
    print(f"记忆价值评分: {result}")


def cmd_evaluate_full(args):
    from scripts.reinforcement_engine import get_reinforcement_engine
    engine = get_reinforcement_engine(args.agent_id)
    memory = get_memory(args)
    memory_data = memory.recall(args.key)
    if not memory_data:
        print(f"[FAIL] 未找到记忆: {args.key}")
        return
    if isinstance(memory_data, str):
        try:
            memory_data = json.loads(memory_data)
        except:
            pass
    result = engine.evaluate_full(memory_data)
    print(json.dumps({
        "final_score": result.final_score,
        "base_importance": result.base_importance,
        "access_bonus": result.access_bonus,
        "feedback_bonus": result.feedback_bonus,
        "success_bonus": result.success_bonus,
        "decay_penalty": result.decay_penalty,
        "strength_level": result.strength_level.value if hasattr(result.strength_level, 'value') else str(result.strength_level),
        "reinforcement_reasons": result.reinforcement_reasons,
        "decay_reasons": result.decay_reasons
    }, ensure_ascii=False, indent=2))


def cmd_estimate_tokens(args):
    memory = get_memory(args)
    from scripts.token_optimizer import TokenOptimizer
    opt = TokenOptimizer()
    count = opt.estimate_tokens(args.text)
    print(f"估算 Token 数: {count}")


def cmd_rank_memories(args):
    memory = get_memory(args)
    from scripts.token_optimizer import TokenOptimizer
    opt = TokenOptimizer()
    results = memory.query(limit=args.limit or 20)
    normalized = []
    for r in results:
        if isinstance(r.get("memory_value"), str):
            try:
                r["memory_value"] = json.loads(r["memory_value"])
            except:
                pass
        normalized.append(r)
    ranked = opt.rank_by_importance(normalized)
    print(f"按重要性排序 (Top {len(ranked)}):")
    for i, r in enumerate(ranked, 1):
        print(f"  {i}. {r.get('memory_key')}: importance={r.get('importance')}")


def cmd_get_contextual(args):
    from scripts.token_optimizer import TokenOptimizer
    opt = TokenOptimizer()
    try:
        budget = int(args.query)
    except:
        budget = 1000
    results = opt.get_contextual_memories(args.agent_id, budget=budget)
    print(f"上下文相关记忆 ({len(results)}):")
    for r in results:
        if isinstance(r, str):
            print(f"  - {r[:50]}...")
            continue
        key = r.get('key', r.get('memory_key', 'unknown'))
        val = r.get('value', r.get('memory_value', ''))
        if isinstance(val, str):
            try:
                val = json.loads(val)
            except:
                pass
        print(f"  - {key}: {str(val)[:50]}...")


def main():
    parser = argparse.ArgumentParser(description="pg-skl-agents-memory CLI")
    parser.add_argument("--agent-id", required=True, help="Agent ID")
    
    sub = parser.add_subparsers()

    p_save = sub.add_parser("save", help="保存记忆")
    p_save.add_argument("key")
    p_save.add_argument("value")
    p_save.add_argument("--type", default="semantic")
    p_save.add_argument("--tags", default="")
    p_save.set_defaults(func=cmd_save)

    p_get = sub.add_parser("get", help="读取记忆")
    p_get.add_argument("key")
    p_get.set_defaults(func=cmd_get)

    p_list = sub.add_parser("list", help="列出记忆")
    p_list.add_argument("--type")
    p_list.add_argument("--tags")
    p_list.add_argument("--limit", type=int, default=10)
    p_list.set_defaults(func=cmd_list)

    p_del = sub.add_parser("delete", help="删除记忆")
    p_del.add_argument("key")
    p_del.set_defaults(func=cmd_delete)

    p_search = sub.add_parser("search", help="语义搜索")
    p_search.add_argument("query")
    p_search.add_argument("--limit", type=int, default=5)
    p_search.set_defaults(func=cmd_search)

    p_load = sub.add_parser("load", help="加载会话记忆")
    p_load.add_argument("--session")
    p_load.set_defaults(func=cmd_load)

    p_recall = sub.add_parser("recall-many", help="批量读取记忆")
    p_recall.add_argument("keys", help="逗号分隔的key列表")
    p_recall.set_defaults(func=cmd_recall_many)

    p_assoc = sub.add_parser("associate", help="关联记忆")
    p_assoc.add_argument("key1")
    p_assoc.add_argument("key2")
    p_assoc.add_argument("--relation", default="related")
    p_assoc.set_defaults(func=cmd_associate)

    p_get_assoc = sub.add_parser("get-assoc", help="获取关联记忆")
    p_get_assoc.add_argument("key")
    p_get_assoc.set_defaults(func=cmd_get_assoc)

    p_stats = sub.add_parser("stats", help="获取统计信息")
    p_stats.set_defaults(func=cmd_stats)

    p_health = sub.add_parser("health", help="健康检查")
    p_health.set_defaults(func=cmd_health)

    p_maintain = sub.add_parser("maintain", help="维护清理")
    p_maintain.set_defaults(func=cmd_maintain)

    p_has = sub.add_parser("has", help="检查记忆是否存在")
    p_has.add_argument("key")
    p_has.set_defaults(func=cmd_has_key)

    p_update = sub.add_parser("update", help="更新记忆")
    p_update.add_argument("key")
    p_update.add_argument("value")
    p_update.add_argument("--importance", type=float)
    p_update.set_defaults(func=cmd_update)

    p_rag = sub.add_parser("rag-search", help="RAG搜索")
    p_rag.add_argument("query")
    p_rag.add_argument("--limit", type=int, default=5)
    p_rag.set_defaults(func=cmd_search_rag)

    p_event = sub.add_parser("record-event", help="记录事件")
    p_event.add_argument("key")
    p_event.add_argument("event")
    p_event.add_argument("--details", default="")
    p_event.set_defaults(func=cmd_record_event)

    p_analyze = sub.add_parser("analyze-history", help="分析历史")
    p_analyze.add_argument("--limit", type=int, default=100)
    p_analyze.set_defaults(func=cmd_analyze_history)

    p_caps = sub.add_parser("capabilities", help="获取能力")
    p_caps.set_defaults(func=cmd_get_capabilities)

    p_growth = sub.add_parser("growth-report", help="成长报告")
    p_growth.set_defaults(func=cmd_get_growth)

    p_eval = sub.add_parser("evaluate", help="评估记忆价值")
    p_eval.add_argument("key")
    p_eval.set_defaults(func=cmd_evaluate_value)

    p_eval_full = sub.add_parser("evaluate-full", help="完整评估")
    p_eval_full.add_argument("key")
    p_eval_full.set_defaults(func=cmd_evaluate_full)

    p_tokens = sub.add_parser("estimate-tokens", help="估算Token数")
    p_tokens.add_argument("text")
    p_tokens.set_defaults(func=cmd_estimate_tokens)

    p_rank = sub.add_parser("rank", help="按重要性排序")
    p_rank.add_argument("query")
    p_rank.add_argument("--limit", type=int, default=20)
    p_rank.set_defaults(func=cmd_rank_memories)

    p_ctx = sub.add_parser("contextual", help="获取上下文记忆")
    p_ctx.add_argument("query")
    p_ctx.add_argument("--limit", type=int, default=10)
    p_ctx.set_defaults(func=cmd_get_contextual)

    args = parser.parse_args()
    if hasattr(args, "func"):
        args.func(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
