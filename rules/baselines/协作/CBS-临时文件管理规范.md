# CBS-临时文件管理规范

> **版本**: 1.0.0  
> **适用**: LNS 项目所有 Agent 和工具  
> **原则**: 零污染、可追溯、自动清理

---

## 1. 核心原则

| 原则 | 说明 |
|------|------|
| **零污染** | 临时文件不得污染项目源码目录 |
| **可追溯** | 临时文件必须有明确的生命周期 |
| **自动清理** | 使用后必须删除，不可遗留 |

## 2. 临时文件目录规范

### 2.1 允许的临时文件位置

```
wali-lns/
├── .temp/                      # ⭐ 推荐：全局临时目录
│   ├── logs/                   # 安装/运行日志
│   ├── cache/                  # 缓存文件
│   ├── downloads/              # 下载的安装包
│   └── work/                   # 临时工作文件
│
├── skills/<skill>/setup/
│   └── logs/                   # Skill 安装日志（仅保留最近3个）
│
└── skills/<skill>/data/       # Skill 运行时数据（如需要持久化）
```

### 2.2 禁止的临时文件位置

```
❌ 禁止在以下目录创建临时文件：
├── skills/*/                   # 源码目录
├── agents/*/                   # Agent 定义目录
├── knowledge/                  # 知识库目录
├── rules/                      # 规范文档目录
└── templates/                  # 模板目录
```

## 3. 临时文件类型与处理

| 类型 | 示例 | 生命周期 | 存放位置 |
|------|------|---------|---------|
| **安装日志** | `setup_*.log` | 安装完成后删除 | `.temp/logs/` |
| **调试日志** | `debug.log` | 调试完成后删除 | `.temp/logs/` |
| **缓存文件** | `*.cache` | 可保留 | `.temp/cache/` |
| **下载文件** | `postgresql-*.zip` | 安装后删除 | `.temp/downloads/` |
| **测试文件** | `test_*.py` | 测试完成后删除 | 临时目录或删除 |
| **备份文件** | `*.bak` | 操作成功后删除 | `.temp/` |

## 4. 日志文件管理

### 4.1 安装日志

- **位置**: `.temp/logs/`
- **命名**: `setup_YYYYMMDD_HHMMSS.log`
- **保留**: 仅保留最近 3 个，超出自动清理
- **清理命令**:
```powershell
# PowerShell - 清理旧日志（保留最近3个）
Get-ChildItem .temp/logs/setup_*.log | Sort-Object LastWriteTime -Descending | Select-Object -Skip 3 | Remove-Item
```

### 4.2 运行时日志

- **位置**: 用户目录 `~/AppData/Local/WaliLNS/logs/`
- **级别**: INFO / WARNING / ERROR
- **轮转**: 按天轮转，保留 7 天

## 5. Agent 操作规范

### 5.1 创建临时文件前

1. **检查目录是否存在**
2. **优先使用全局临时目录** `.temp/`
3. **避免硬编码路径**

```python
# ✅ 正确示例
TEMP_DIR = Path(__file__).parent.parent / ".temp"
LOG_DIR = TEMP_DIR / "logs"

# ❌ 错误示例
LOG_DIR = Path("C:/Users/Manjos_z/Desktop/temp")  # 硬编码路径
```

### 5.2 使用临时文件后

| 场景 | 操作 |
|------|------|
| 安装/调试成功 | 删除所有临时日志 |
| 操作失败 | 保留日志供排查，标注失败原因 |
| 会话结束 | 清理所有临时文件 |

### 5.3 自动化清理示例

```python
import shutil
from pathlib import Path
from datetime import datetime, timedelta

def cleanup_old_logs(log_dir: Path, keep_days: int = 3):
    """清理超过指定天数的日志文件"""
    if not log_dir.exists():
        return
    
    cutoff = datetime.now() - timedelta(days=keep_days)
    for log_file in log_dir.glob("setup_*.log"):
        if datetime.fromtimestamp(log_file.stat().st_mtime) < cutoff:
            log_file.unlink()
            print(f"🗑️ 已清理: {log_file.name}")
```

## 6. Git 忽略配置

确保 `.gitignore` 包含以下规则：

```gitignore
# 临时文件
.temp/
*.log
*.tmp
*.bak
*.cache

# IDE
.vscode/
.idea/

# Python
__pycache__/
*.py[cod]
*$py.class
```

## 7. 违规处理

| 违规类型 | 处理方式 |
|---------|---------|
| 临时文件污染源码目录 | 立即删除，警告 |
| 未清理安装日志 | 下次清理时一并处理 |
| 硬编码临时路径 | 要求修复为相对路径 |

---

> 📌 **记忆口诀**: 临时文件不回家（.temp/），用完立刻说再见（删除）
