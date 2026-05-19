#!/usr/bin/env python3
"""
pg-skl-agents-memory 完整功能测试
测试所有 27 个功能
"""

import sys
import json
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

AGENT_ID = "agt-wai-lns-gaga"
TEST_PREFIX = f"test_cli_{int(time.time())}"


def run_cmd(cmd, description):
    print(f"\n{'='*60}")
    print(f"测试: {description}")
    print(f"命令: {cmd}")
    print(f"{'='*60}")
    import subprocess
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=Path(__file__).parent.parent)
    print(result.stdout)
    if result.stderr:
        print(f"错误: {result.stderr}")
    return result.returncode == 0


def main():
    results = {}
    
    results["1. save"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} save "{TEST_PREFIX}_save" "测试保存内容" --type semantic --tags "测试"',
        "保存记忆"
    )
    
    results["2. get"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} get "{TEST_PREFIX}_save"',
        "读取记忆"
    )
    
    results["3. list"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} list --limit 5',
        "列出记忆"
    )
    
    results["4. search"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} search "测试内容" --limit 3',
        "语义搜索"
    )
    
    results["5. delete"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} delete "{TEST_PREFIX}_save"',
        "删除记忆"
    )
    
    results["6. save2"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} save "{TEST_PREFIX}_关联A" "关联测试A" --type semantic',
        "保存测试关联A"
    )
    
    results["7. save3"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} save "{TEST_PREFIX}_关联B" "关联测试B" --type semantic',
        "保存测试关联B"
    )
    
    results["8. associate"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} associate "{TEST_PREFIX}_关联A" "{TEST_PREFIX}_关联B" --relation related',
        "关联记忆"
    )
    
    results["9. get-assoc"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} get-assoc "{TEST_PREFIX}_关联A"',
        "获取关联"
    )
    
    results["10. has"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} has "{TEST_PREFIX}_save"',
        "检查记忆存在"
    )
    
    results["11. update"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} update "{TEST_PREFIX}_关联A" "更新后的内容" --importance 0.9',
        "更新记忆"
    )
    
    results["12. stats"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} stats',
        "获取统计"
    )
    
    results["13. health"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} health',
        "健康检查"
    )
    
    results["14. maintain"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} maintain',
        "维护清理"
    )
    
    results["15. record-event"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} record-event "{TEST_PREFIX}_event" "测试事件" --details "事件详情"',
        "记录事件"
    )
    
    results["16. load"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} load',
        "加载记忆"
    )
    
    results["17. recall-many"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} recall-many "{TEST_PREFIX}_关联A,{TEST_PREFIX}_关联B"',
        "批量读取"
    )
    
    results["18. rag-search"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} rag-search "测试查询" --limit 3',
        "RAG搜索"
    )
    
    results["19. analyze-history"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} analyze-history --limit 50',
        "分析历史"
    )
    
    results["20. capabilities"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} capabilities',
        "获取能力"
    )
    
    results["21. growth-report"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} growth-report',
        "成长报告"
    )
    
    results["22. evaluate"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} evaluate "role_identity"',
        "评估记忆价值"
    )
    
    results["23. evaluate-full"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} evaluate-full "role_identity"',
        "完整评估"
    )
    
    results["24. estimate-tokens"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} estimate-tokens "这是一个测试文本内容"',
        "估算Token"
    )
    
    results["25. rank"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} rank "测试查询" --limit 5',
        "按重要性排序"
    )
    
    results["26. contextual"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} contextual "测试上下文" --limit 5',
        "获取上下文记忆"
    )
    
    results["27. cleanup"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} delete "{TEST_PREFIX}_关联A"',
        "清理测试数据A"
    )
    
    results["28. cleanup2"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} delete "{TEST_PREFIX}_关联B"',
        "清理测试数据B"
    )
    
    results["29. cleanup3"] = run_cmd(
        f'python scripts/__main__.py --agent-id {AGENT_ID} delete "{TEST_PREFIX}_event"',
        "清理测试数据C"
    )
    
    print("\n" + "="*60)
    print("测试结果汇总")
    print("="*60)
    
    passed = 0
    failed = 0
    for name, success in results.items():
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {name}")
        if success:
            passed += 1
        else:
            failed += 1
    
    print(f"\n总计: {passed} 通过, {failed} 失败")
    
    return failed == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
