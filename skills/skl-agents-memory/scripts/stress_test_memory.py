#!/usr/bin/env python3
"""
Agent-Memory Concurrency Stress Test
Simulates 100k agent access pattern in batches.
"""
import time
import random
import threading
from concurrent.futures import ThreadPoolExecutor
from scripts.memory_manager import MemoryManager

def agent_task(agent_id):
    try:
        with MemoryManager(agent_id=agent_id) as mm:
            # Simulate Create
            mm.remember(f"test_key_{random.randint(1, 100)}", {"msg": "hello"}, trigger_type="AUTO_INFER")
            # Simulate Read
            mm.recall(f"test_key_{random.randint(1, 100)}")
            # Simulate Update
            mm.update(f"test_key_{random.randint(1, 100)}", {"msg": "update"})
    except Exception as e:
        print(f"Agent {agent_id} failed: {e}")

def run_stress_test(agent_count=100, threads=10):
    print(f"🚀 Starting Stress Test: {agent_count} agents, {threads} threads...")
    start_time = time.time()
    
    with ThreadPoolExecutor(max_workers=threads) as executor:
        for i in range(agent_count):
            executor.submit(agent_task, f"stress-test-agent-{i}")
            
    end_time = time.time()
    print(f"🏁 Finished in {end_time - start_time:.2f} seconds.")

if __name__ == "__main__":
    run_stress_test(100, 20)
