---
name: wl-skl-timer
description: WHEN 需要创建定时任务、设置定时器、取消定时任务 THEN 使用此 Skill 管理定时任务，支持指定毫秒级间隔执行任务，支持多个定时任务管理
disabled: false
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 1.0.0
  author: LNS Architect
  type: utility
---

# 定时器技能


## When to Use
- 需要审计或优化 wl-skl-timer 时
- 需要创建标准格式的 wl-skl-timer 时
- **不适用**：非 wl-skl-timer 类型的文档或任务

## Overview

提供定时任务管理能力，支持创建、管理和取消多个定时任务，支持毫秒级精度的任务调度。

## Capabilities

| Scenario | Action | Resource/Script |
| :--- | :--- | :--- |
| **创建定时任务** | 设置指定毫秒间隔执行的定时任务 | `scripts/timer_create.py` |
| **取消定时任务** | 根据任务ID取消指定的定时任务 | `scripts/timer_cancel.py` |
| **查询任务列表** | 获取当前所有定时任务状态 | `scripts/timer_query.py` |
| **清空所有任务** | 取消所有定时任务 | `scripts/timer_clear.py` |

## Workflow

### 创建定时任务

```bash
# 创建定时任务：每 5000 毫秒执行一次命令
python scripts/timer_create.py --interval 5000 --command "echo 'hello'" --name "my-task"

# 创建定时任务：每 1000 毫秒执行 Python 脚本
python scripts/timer_create.py --interval 1000 --script "scripts/my_script.py" --name "python-task"
```

### 取消定时任务

```bash
# 根据任务ID取消任务
python scripts/timer_cancel.py --task-id 12345

# 根据任务名称取消任务
python scripts/timer_cancel.py --name "my-task"
```

### 查询任务列表

```bash
python scripts/timer_query.py
```

### 清空所有任务

```bash
python scripts/timer_clear.py
```

## Constraints

1. **SSOT**: 定时器配置存储在内存中，重启后任务会丢失
2. **精度**: 毫秒级定时精度依赖系统定时器实现
3. **最大任务数**: 默认限制最多 100 个并发定时任务
4. **任务命名**: 任务名称必须唯一，不允许重复

## Resources

- **Scripts**: [项目脚本规范](../../rules/project_rules.md#263-scripts-项目脚本)
- **Standards**: [项目规范](../../rules/project_rules.md#26-目录核心管理规范)



## Step-by-Step Instructions
1. **明确目标**：确定需要执行的 wl-skl-timer 操作类型
2. **参考规范**：阅读 SKILL.md 和相关参考文档
3. **执行操作**：按规范逐项执行
4. **验证结果**：对照 Verification 标准确认结果
5. **输出交付**：生成最终交付物


## Verification

```bash
# 测试创建定时任务
python scripts/timer_create.py --interval 1000 --command "echo test" --name "test-task"

# 测试查询任务
python scripts/timer_query.py

# 测试取消任务
python scripts/timer_cancel.py --name "test-task"

# 测试清空任务
python scripts/timer_clear.py
```

预期输出：
- ✅ 定时任务创建成功，返回任务ID
- ✅ 任务列表包含创建的任务
- ✅ 任务成功取消
- ✅ 所有任务清空