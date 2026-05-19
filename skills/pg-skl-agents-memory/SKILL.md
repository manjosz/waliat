---
name: pg-skl-agents-memory
description: WHEN Agent 需要持久化记忆 THEN 使用本 Skill 管理记忆存储、检索和语义搜索
license: Apache-2.0
compatibility: LNS v3.0+
type: infrastructure
---

# 智能体记忆管理

## 触发条件 (WHEN-THEN)

| 场景 | 触发条件 | 操作 |
|:---|:---|:---|
| **保存记忆** | 用户说"记住这个"、"记录下来" | 自动保存 |
| **读取记忆** | 用户问"之前说过什么"、"我的偏好" | 自动检索 |
| **搜索记忆** | 用户需要找相关信息 | 语义搜索 |
| **删除记忆** | 用户说"忘记这个" | 删除记忆 |

## 直接操作

### 保存记忆
- 语义记忆：知识、概念、事实
- 情景记忆：事件、对话、经历
- 程序记忆：技能、流程、方法
- 工作记忆：当前任务、上下文

### 读取记忆
- 按关键词精确查找
- 按标签筛选
- 语义相似度搜索

### 删除记忆
- 按 key 删除
- 按标签批量删除

## 执行命令（直接运行，无需写代码）

> **重要**: 以下命令可直接在终端执行，无需编写任何 Python 代码

> **路径**: 在 `e:\solo-park\third-party-lns\wali-lns\skills\pg-skl-agents-memory` 目录下执行

### 保存记忆
```bash
# 语义记忆 - 知识/概念/事实
python scripts/__main__.py --agent-id agt-wai-lns-gaga save "项目架构" "wali-lns 采用分层架构，包含 LNS Core、Plugin System、Memory System 三大核心模块" --type semantic --tags "架构,项目"

# 情景记忆 - 事件/对话
python scripts/__main__.py --agent-id agt-wai-lns-gaga save "2024会议记录" "与团队讨论了 PostgreSQL 升级计划" --type episodic --tags "会议,2024"

# 程序记忆 - 技能/流程
python scripts/__main__.py --agent-id agt-wai-lns-gaga save "部署流程" "1. 停止服务 2. 备份数据 3. 更新代码 4. 重启服务" --type procedural --tags "部署,流程"

# 工作记忆 - 当前任务
python scripts/__main__.py --agent-id agt-wai-lns-gaga save "当前任务" "优化 pg-skl-agents-memory CLI 接口" --type working --tags "任务"
```

### 读取记忆
```bash
# 按 key 精确查找
python scripts/__main__.py --agent-id agt-wai-lns-gaga get "项目架构"

# 列出所有记忆（最近10条）
python scripts/__main__.py --agent-id agt-wai-lns-gaga list --limit 10

# 列出特定类型记忆
python scripts/__main__.py --agent-id agt-wai-lns-gaga list --type semantic --limit 10
```

### 搜索记忆（语义搜索）
```bash
# 语义搜索相关记忆
python scripts/__main__.py --agent-id agt-wai-lns-gaga search "架构设计" --limit 5

# 按标签搜索
python scripts/__main__.py --agent-id agt-wai-lns-gaga search "标签:架构" --limit 5
```

### 删除记忆
```bash
# 按 key 删除
python scripts/__main__.py --agent-id agt-wai-lns-gaga delete "项目架构"

# 按标签批量删除
python scripts/__main__.py --agent-id agt-wai-lns-gaga delete --tags "临时测试"
```

## 触发类型

| 类型 | 说明 |
|:---|:---|
| `USER_EXPLICIT` | 用户明确指令 |
| `USER_IMPLICIT` | 用户行为推断 |
| `AUTO_INFER` | Agent 自主判断 |
| `POLICY_TRIGGER` | 系统策略触发 |
