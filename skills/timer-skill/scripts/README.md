# 定时器脚本目录

## 脚本列表

| 脚本 | 功能 | 参数 |
|:---|:---|:---|
| `timer_manager.py` | 定时器核心管理器（单例模式） | 内部模块，无需直接调用 |
| `timer_create.py` | 创建定时任务 | `--interval`, `--command/--script`, `--name` |
| `timer_cancel.py` | 取消定时任务 | `--task-id` 或 `--name` |
| `timer_query.py` | 查询任务列表 | 无 |
| `timer_clear.py` | 清空所有任务 | 无 |

## 使用示例

### 创建定时任务

```bash
# 每5秒执行一次命令
python timer_create.py --interval 5000 --command "echo 'hello'" --name "hello-task"

# 每1秒执行一个Python脚本
python timer_create.py --interval 1000 --script "my_script.py" --name "script-task"
```

### 取消定时任务

```bash
# 按名称取消
python timer_cancel.py --name "hello-task"

# 按ID取消
python timer_cancel.py --task-id abc12345
```

### 查询任务

```bash
python timer_query.py
```

### 清空所有任务

```bash
python timer_clear.py
```

## 注意事项

1. 任务名称必须唯一
2. 最小间隔为10毫秒
3. 最大并发任务数为100个
4. 任务存储在内存中，重启后会丢失