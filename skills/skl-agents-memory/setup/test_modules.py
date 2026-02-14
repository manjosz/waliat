import sys
sys.path.insert(0, r"e:\solo-park\third-party-lns\wali-lns\skills\skl-agents-memory")

from scripts.rag_manager import RAGManager
from scripts.evolution_engine import EvolutionEngine
from scripts.token_optimizer import TokenOptimizer

print("=" * 60)
print("测试 RAGManager")
print("=" * 60)
try:
    rag = RAGManager(host="localhost", database="wali-agents-memory")
    docs = rag.list_documents()
    print(f"✅ RAGManager 初始化成功，当前文档数: {len(docs)}")
except Exception as e:
    print(f"❌ RAGManager 失败: {e}")

print("\n" + "=" * 60)
print("测试 EvolutionEngine")
print("=" * 60)
try:
    evolution = EvolutionEngine(host="localhost", database="wali-agents-memory")
    history = evolution.analyze_history("test_agent", days=7)
    print(f"✅ EvolutionEngine 初始化成功")
except Exception as e:
    print(f"❌ EvolutionEngine 失败: {e}")

print("\n" + "=" * 60)
print("测试 TokenOptimizer")
print("=" * 60)
try:
    optimizer = TokenOptimizer(host="localhost", database="wali-agents-memory", token_budget=4000)
    result = optimizer.get_contextual_memories("test_agent", budget=1000)
    print(f"✅ TokenOptimizer 初始化成功，获取 {len(result['memories'])} 条记忆")
except Exception as e:
    print(f"❌ TokenOptimizer 失败: {e}")

print("\n" + "=" * 60)
print("所有模块测试完成!")
print("=" * 60)
