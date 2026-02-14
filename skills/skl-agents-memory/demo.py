import sys
from pathlib import Path
sys.path.insert(0, str(Path('.').absolute()))

from scripts.memory_manager import MemoryManager

print('=' * 60)
print('MemoryManager 记忆体演示')
print('=' * 60)

agent_id = 'agt-wai-lns-gaga'

print('\n[1] 初始化记忆管理器')
memory = MemoryManager(agent_id=agent_id, backend_type='postgresql')
print(f'    后端: {memory.backend_type}')

print('\n[2] 写入测试记忆')
memory.remember(key='user_preference', value={'theme': 'dark', 'language': 'zh-CN'}, entry_type='semantic', tags=['preference'], importance=0.8)
print('    ✅ user_preference')

memory.remember(key='identity', value={'name': 'Gaga', 'role': '总管家'}, entry_type='semantic', tags=['identity'], importance=1.0)
print('    ✅ identity')

print('\n[3] 读取记忆')
pref = memory.recall('user_preference')
print(f'    user_preference: {pref}')

print('\n[4] 统计')
stats = memory.get_stats()
print(f'    总记忆数: {stats["total_memories"]}')

print('\n✅ 演示完成!')
