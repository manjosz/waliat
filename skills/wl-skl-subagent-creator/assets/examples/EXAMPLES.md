# 使用示例

## 示例 1：创建 Agent

```bash
cd scripts/
python create_agent.py wl-agt-data-analyst --title "数据分析师" --desc "分析数据并生成报告的 Agent"
```

输出：
```
✅ Agent 'wl-agt-data-analyst' created at agents/wl-agt-data-analyst
   Files: AGENTS.md, README.md, CHANGELOG.md
   Next: Edit AGENTS.md to complete agent definition
```

## 示例 2：审计 Agent

```bash
python audit_agent.py agents/wl-agt-data-analyst --json
```

输出结构化 JSON 数据，包含目录结构、文件存在性、章节列表、代码块数量、记忆管理引用状态等，供 LLM 进行审计判断。

## 示例 3：修复 Agent

```bash
# 干运行模式（仅检查）
python fix_agent.py --target agents/wl-agt-data-analyst --dry-run

# 实际修复
python fix_agent.py --target agents/wl-agt-data-analyst
```

## 示例 4：CI/CD 批量审计

```bash
python ci_check.py /path/to/project
```

扫描 `agents/` 目录下所有 Agent，输出汇总结果。
