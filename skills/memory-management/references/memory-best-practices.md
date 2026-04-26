# 记忆管理最佳实践

## 1. 记忆体使用规范

### 1.1 写入时机

| 记忆层次 | 子目录 | 写入时机 | 写入内容 |
|---------|--------|---------|---------|
| **long-term** | vision/ | 战略制定/更新时 | 使命、目标、价值观 |
| **long-term** | key_decisions/ | 重要决策时 | 决策背景、理由、结果 |
| **long-term** | lessons_learned/ | 任务结束后 | 经验、教训、预防措施 |
| **context** | current_task/ | 任务开始/状态变化 | 任务详情、进度、阻塞 |
| **context** | related_agents/ | 任务开始/协作变化 | Agent 关联信息 |
| **short-term** | session_notes/ | 每轮对话结束 | 对话摘要、洞察 |
| **short-term** | pending/ | 新增待办时 | 待处理事项 |

### 1.2 读取时机

| 记忆层次 | 读取时机 | 用途 |
|---------|---------|------|
| **long-term** | Agent 初始化时 | 加载使命、偏好、历史决策 |
| **long-term** | 做决策时 | 参考历史决策经验 |
| **context** | 接受新任务时 | 理解当前任务详情 |
| **short-term** | 每轮对话开始 | 恢复会话状态 |

### 1.3 数据更新规则

#### 长期记忆更新触发条件:

- **vision 更新时**:
  - 项目战略调整
  - 核心目标重新定义
  - 价值观念升级

- **key_decisions 更新时**:
  - 做出影响重大的技术决策
  - 架构方案重大变更
  - 资源分配重大调整

- **lessons_learned 更新时**:
  - 任务成功完成 → 记录成功经验
  - 任务失败 → 记录失败教训
  - 发现可复用模式 → 更新模式库

#### 上下文更新触发条件:

- **current_task 更新时**:
  - 任务状态变化 (pending → in_progress → completed)
  - 进度变化 (completion_percentage 更新)
  - 遇到新的检查点
  - 遇到阻塞

- **related_agents 更新时**:
  - 新增协作 Agent
  - 协作关系变化
  - 协作效率变化

#### 短期会话更新触发条件:

- **session_notes 更新时**:
  - 每轮对话结束
  - 产生关键洞察
  - 需要记录临时数据

- **pending 更新时**:
  - 新增待办事项
  - 待办状态变化
  - 待办完成

### 1.4 数据保留策略

| 记忆类型 | 保留周期 | 清理规则 |
|---------|---------|---------|
| **long-term** | 永久 | 只增量追加，重要记录标记为"已归档" |
| **context** | 任务周期 | 任务完成后移动到 `../archive/` 目录 |
| **short-term** | 会话周期 | 会话结束自动清除，或移动到 context 归档 |

## 2. 记忆管理建议

### 2.1 一般建议

1. **定期备份**：定期备份整个 memory 目录，防止数据丢失
2. **及时更新**：及时更新记忆内容，确保信息的时效性
3. **规范命名**：使用统一的命名规范，便于管理和检索
4. **定期清理**：定期清理过期的短期记忆，保持系统简洁

### 2.2 性能优化

1. **文件大小控制**：单个 Markdown 文件不宜过大，建议控制在 100KB 以内
2. **JSON 结构优化**：保持 JSON 文件结构简洁，避免嵌套过深
3. **目录结构扁平化**：避免创建过深的目录结构

### 2.3 安全建议

1. **敏感信息**：不要在记忆文件中存储敏感信息
2. **访问控制**：适当设置文件权限，保护记忆数据
3. **版本控制**：使用 Git 等版本控制系统管理记忆文件的变更

## 3. 故障排除

### 3.1 常见问题

| 问题 | 原因 | 解决方案 |
|------|------|----------|
| 目录结构不完整 | 脚本执行失败 | 重新运行 create_memory_structure.py |
| JSON 文件格式错误 | 手动编辑错误 | 运行 validate_memory.py 检查并修复 |
| 记忆文件为空 | 未及时更新 | 运行 optimize_memory.py 清理空文件 |
| 性能下降 | 文件过多或过大 | 定期清理和优化记忆系统 |

### 3.2 诊断步骤

1. 运行 `validate_memory.py` 检查系统完整性
2. 检查目录结构和文件存在性
3. 验证 JSON 文件格式
4. 检查文件权限和访问控制
5. 分析系统性能瓶颈

## 4. 操作指南

### 4.1 创建记忆体架构

使用 `create_memory_structure.py` 脚本创建标准的三层记忆体架构：

```bash
# 为特定 Agent 创建记忆体架构
python .walilns/skills/memory-management/scripts/create_memory_structure.py --agent-name "SoloPark-高级架构师"

# 指定自定义路径
python .walilns/skills/memory-management/scripts/create_memory_structure.py --agent-name "SoloPark-高级架构师" --path "custom/path/"
```

### 4.2 迁移记忆系统

使用 `migrate_memory.py` 脚本将旧的 MEMORY.md 文件迁移到新架构：

```bash
# 迁移旧记忆系统
python .walilns/skills/memory-management/scripts/migrate_memory.py --source "MEMORY.md" --target "memory/"
```

### 4.3 验证记忆系统

使用 `validate_memory.py` 脚本验证记忆系统的完整性：

```bash
# 验证记忆系统
python .walilns/skills/memory-management/scripts/validate_memory.py --path "memory/"
```

### 4.4 优化记忆系统

使用 `optimize_memory.py` 脚本优化记忆系统性能：

```bash
# 优化记忆系统
python .walilns/skills/memory-management/scripts/optimize_memory.py --path "memory/"
```

## 5. 参考资料

- [JSON Schema 规范](https://json-schema.org/)
- [Markdown 语法指南](https://www.markdownguide.org/)

## 6. 维护信息

- **维护者**：SoloPark-高级架构师
- **更新频率**：根据需要定期更新
- **支持方式**：通过项目 issue 系统反馈问题
- **版本历史**：
  - 2.0.0 (2026-04-25)：初始版本，实现三层记忆体架构管理