#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pg-skl-memory-management Skill Trigger Test
测试 pg-skl-memory-management 各个功能是否可以被正确触发

跨平台支持: Windows、Linux、macOS
"""

import os
import sys
import json
import shutil
import tempfile
import subprocess
import platform
from pathlib import Path

# 平台检测
PLATFORM = platform.system()
IS_WINDOWS = PLATFORM == "Windows"
IS_LINUX = PLATFORM == "Linux"
IS_MACOS = PLATFORM == "Darwin"

# 设置控制台编码为 UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')


class TestResult:
    def __init__(self, name: str):
        self.name = name
        self.passed = False
        self.error = None

    def __str__(self):
        status = "[OK] PASS" if self.passed else f"[FAIL] FAIL: {self.error}"
        return f"{self.name}: {status}"


MEMORY_SKILL_DIR = Path("e:/solo-park/.walilns/skills/pg-skl-memory-management")
SCRIPTS_DIR = MEMORY_SKILL_DIR / "scripts"


def run_script(script_name: str, args: list) -> tuple:
    """运行脚本并返回 (returncode, stdout, stderr)"""
    cmd = [sys.executable, str(SCRIPTS_DIR / script_name)] + args
    result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return result.returncode, result.stdout, result.stderr


def test_create_memory_structure():
    """测试创建记忆体架构功能"""
    result = TestResult("创建记忆体架构 (create_memory_structure)")

    with tempfile.TemporaryDirectory() as temp_dir:
        returncode, stdout, stderr = run_script(
            "create_memory_structure.py",
            ["--agent-name", "TestAgent", "--path", temp_dir]
        )

        if returncode != 0:
            result.error = f"脚本执行失败: {stderr}"
            return result

        expected_dirs = [
            "memory/long-term/vision",
            "memory/long-term/key_decisions",
            "memory/long-term/lessons_learned",
            "memory/context/current_task",
            "memory/context/related_agents",
            "memory/short-term/session_notes",
            "memory/short-term/pending"
        ]

        for d in expected_dirs:
            full_path = Path(temp_dir) / d
            if not full_path.exists():
                result.error = f"目录缺失: {d}"
                return result

        expected_files = [
            "memory/long-term/persistent.json",
            "memory/context/current.json",
            "memory/short-term/session.json"
        ]

        for f in expected_files:
            full_path = Path(temp_dir) / f
            if not full_path.exists():
                result.error = f"文件缺失: {f}"
                return result

        result.passed = True

    return result


def test_migrate_memory():
    """测试迁移记忆功能"""
    result = TestResult("迁移记忆系统 (migrate_memory)")

    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)

        old_memory_content = """# MEMORY

## Vision
这是一个测试愿景

## Key Decisions
这是关键决策

## Lessons Learned
这是经验教训
"""

        old_memory_file = temp_path / "old_MEMORY.md"
        old_memory_file.write_text(old_memory_content, encoding='utf-8')

        target_dir = temp_path / "memory"
        target_dir.mkdir(parents=True, exist_ok=True)

        returncode, stdout, stderr = run_script(
            "migrate_memory.py",
            ["--source", str(old_memory_file), "--target", str(target_dir)]
        )

        if returncode != 0:
            result.error = f"脚本执行失败: {stderr}"
            return result

        if not (target_dir / "long-term" / "vision" / "README.md").exists():
            result.error = "迁移后 vision 目录文件不存在"
            return result

        if not (target_dir / "long-term" / "key_decisions" / "README.md").exists():
            result.error = "迁移后 key_decisions 目录文件不存在"
            return result

        result.passed = True

    return result


def test_validate_memory():
    """测试验证记忆系统功能"""
    result = TestResult("验证记忆系统 (validate_memory)")

    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)

        valid_memory = {
            "version": "2.0.0",
            "agent_name": "TestAgent",
            "last_updated": "2026-04-25",
            "content": {
                "vision": "测试愿景",
                "key_decisions": [],
                "lessons_learned": []
            }
        }

        # 创建完整的三层目录结构
        for layer in ["long-term", "context", "short-term"]:
            layer_dir = temp_path / "memory" / layer
            layer_dir.mkdir(parents=True, exist_ok=True)
            (layer_dir / "README.md").write_text(f"# {layer} memory", encoding='utf-8')

        memory_file = temp_path / "memory" / "long-term" / "persistent.json"
        memory_file.write_text(json.dumps(valid_memory, ensure_ascii=False, indent=2), encoding='utf-8')

        returncode, stdout, stderr = run_script(
            "validate_memory.py",
            ["--path", str(temp_path / "memory")]
        )

        if returncode != 0:
            result.error = f"脚本执行失败: {stderr}"
            return result

        result.passed = True

    return result


def test_optimize_memory():
    """测试优化记忆系统功能"""
    result = TestResult("优化记忆系统 (optimize_memory)")

    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)

        empty_file = temp_path / "memory" / "long-term" / "empty.json"
        empty_file.parent.mkdir(parents=True, exist_ok=True)
        empty_file.write_text("", encoding='utf-8')

        returncode, stdout, stderr = run_script(
            "optimize_memory.py",
            ["--path", str(temp_path / "memory")]
        )

        if returncode != 0:
            result.error = f"脚本执行失败: {stderr}"
            return result

        result.passed = True

    return result


def test_trigger_conditions():
    """测试触发条件是否精准"""
    result = TestResult("触发条件精准性检查")

    try:
        skill_md = MEMORY_SKILL_DIR / "SKILL.md"
        content = skill_md.read_text(encoding='utf-8')

        required_triggers = [
            "创建记忆体",
            "初始化记忆",
            "建立记忆架构",
            "迁移记忆",
            "导入旧记忆",
            "验证记忆",
            "检查记忆完整性",
            "优化记忆",
            "清理记忆"
        ]

        missing_triggers = []
        for trigger in required_triggers:
            if trigger not in content:
                missing_triggers.append(trigger)

        if missing_triggers:
            result.error = f"缺失触发条件: {missing_triggers}"
            return result

        if "WHEN" not in content or "THEN" not in content:
            result.error = "缺少 WHEN...THEN 格式"
            return result

        if "description:" not in content:
            result.error = "缺少 description 字段"
            return result

        result.passed = True

    except Exception as e:
        result.error = str(e)

    return result


def main():
    print("=" * 60)
    print("pg-skl-memory-management Skill 触发测试")
    print("=" * 60)
    print()

    results = []

    print("🔍 测试 1: 触发条件精准性检查...")
    results.append(test_trigger_conditions())
    print(f"   {results[-1]}")
    print()

    print("🔍 测试 2: 创建记忆体架构...")
    results.append(test_create_memory_structure())
    print(f"   {results[-1]}")
    print()

    print("🔍 测试 3: 迁移记忆系统...")
    results.append(test_migrate_memory())
    print(f"   {results[-1]}")
    print()

    print("🔍 测试 4: 验证记忆系统...")
    results.append(test_validate_memory())
    print(f"   {results[-1]}")
    print()

    print("🔍 测试 5: 优化记忆系统...")
    results.append(test_optimize_memory())
    print(f"   {results[-1]}")
    print()

    print("=" * 60)
    print("测试结果汇总")
    print("=" * 60)

    passed = sum(1 for r in results if r.passed)
    total = len(results)

    for r in results:
        print(f"  {r}")

    print()
    print(f"通过: {passed}/{total}")

    if passed == total:
        print()
        print("[OK] 所有测试通过！pg-skl-memory-management 功能可被正确触发。")
        return 0
    else:
        print()
        print("[FAIL] 部分测试失败，请检查上述错误。")
        return 1


if __name__ == "__main__":
    sys.exit(main())