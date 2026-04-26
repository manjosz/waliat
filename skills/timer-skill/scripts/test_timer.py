#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""定时器技能测试脚本"""

import sys
import os
import time

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from timer_manager import timer_manager

def test_timer_create():
    """测试创建定时任务"""
    print("测试1: 创建定时任务")
    counter = [0]
    
    def callback():
        counter[0] += 1
        print(f"  任务执行: 第 {counter[0]} 次")
    
    try:
        task_id = timer_manager.create_task("test-create", 500, callback)
        print(f"  ✅ 创建成功, 任务ID: {task_id}")
        time.sleep(1.2)  # 等待约2次执行
        assert counter[0] >= 2, "任务执行次数不足"
        print(f"  ✅ 任务执行 {counter[0]} 次")
        timer_manager.cancel_task(task_id=task_id)
        return True
    except Exception as e:
        print(f"  ❌ 失败: {e}")
        return False

def test_timer_cancel():
    """测试取消定时任务"""
    print("测试2: 取消定时任务")
    try:
        def callback():
            print("  这个回调不应该执行")
        
        task_id = timer_manager.create_task("test-cancel", 100, callback)
        timer_manager.cancel_task(task_id=task_id)
        
        # 验证任务已取消
        tasks = timer_manager.get_task_list()
        task_ids = [t['task_id'] for t in tasks]
        assert task_id not in task_ids, "任务未被正确取消"
        print("  ✅ 任务取消成功")
        return True
    except Exception as e:
        print(f"  ❌ 失败: {e}")
        return False

def test_timer_query():
    """测试查询任务列表"""
    print("测试3: 查询任务列表")
    try:
        def callback():
            pass
        
        task_id1 = timer_manager.create_task("test-query-1", 1000, callback)
        task_id2 = timer_manager.create_task("test-query-2", 2000, callback)
        
        tasks = timer_manager.get_task_list()
        assert len(tasks) == 2, f"期望2个任务, 实际 {len(tasks)} 个"
        
        task_names = [t['name'] for t in tasks]
        assert "test-query-1" in task_names
        assert "test-query-2" in task_names
        
        print(f"  ✅ 查询到 {len(tasks)} 个任务")
        
        # 清理
        timer_manager.cancel_task(task_id=task_id1)
        timer_manager.cancel_task(task_id=task_id2)
        return True
    except Exception as e:
        print(f"  ❌ 失败: {e}")
        return False

def test_timer_clear():
    """测试清空所有任务"""
    print("测试4: 清空所有任务")
    try:
        def callback():
            pass
        
        timer_manager.create_task("test-clear-1", 1000, callback)
        timer_manager.create_task("test-clear-2", 2000, callback)
        timer_manager.create_task("test-clear-3", 3000, callback)
        
        count = timer_manager.clear_all_tasks()
        assert count == 3, f"期望清除3个任务, 实际清除 {count} 个"
        
        tasks = timer_manager.get_task_list()
        assert len(tasks) == 0, "任务未被全部清除"
        
        print("  ✅ 成功清除所有任务")
        return True
    except Exception as e:
        print(f"  ❌ 失败: {e}")
        return False

def test_duplicate_name():
    """测试重复任务名称"""
    print("测试5: 重复任务名称检测")
    try:
        def callback():
            pass
        
        timer_manager.create_task("test-duplicate", 1000, callback)
        
        # 再次创建同名任务应该失败
        try:
            timer_manager.create_task("test-duplicate", 1000, callback)
            print("  ❌ 应该拒绝重复名称")
            return False
        except ValueError as e:
            print(f"  ✅ 正确拒绝重复名称: {e}")
            return True
        finally:
            timer_manager.cancel_task(name="test-duplicate")
    except Exception as e:
        print(f"  ❌ 失败: {e}")
        return False

def main():
    print("=" * 50)
    print("定时器技能测试套件")
    print("=" * 50)
    
    tests = [
        test_timer_create,
        test_timer_cancel,
        test_timer_query,
        test_timer_clear,
        test_duplicate_name
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        if test():
            passed += 1
        else:
            failed += 1
        print()
    
    print("=" * 50)
    print(f"测试结果: {passed}/{len(tests)} 通过")
    print("=" * 50)
    
    if failed > 0:
        sys.exit(1)
    else:
        sys.exit(0)

if __name__ == '__main__':
    main()