# Prompt Auditor

PANGGOU 体系下的 Prompt 审计和评估工具集。

## 快速开始

### 安装依赖
```bash
# 确保已安装 Python 3.8+
python --version

# 安装依赖
pip install -r requirements.txt
```

### 审计单个 Prompt
```bash
# 审计单个 Prompt 文件
python scripts/audit_prompt.py your_prompt.md

# 生成详细报告
python scripts/audit_prompt.py your_prompt.md --report

# 输出 JSON 格式结果
python scripts/audit_prompt.py your_prompt.md --json
```

### 批量审计
```bash
# 审计目录下的所有 Prompt
python scripts/batch_audit.py prompts/

# 审计并生成汇总报告
python scripts/batch_audit.py prompts/ --report
```

## 目录结构

```
pg-skl-prompt-auditor/
├── SKILL.md                    # 技能定义和使用说明
├── README.md                   # 本文件
├── requirements.txt             # Python 依赖
├── references/
│   └── specs.md                # Prompt 审计规范
├── assets/
│   ├── data/
│   │   └── audit_reports/      # 审计报告目录
│   └── examples/               # 示例 Prompt
├── scripts/
│   ├── audit_prompt.py         # 审计脚本
│   ├── batch_audit.py          # 批量审计脚本
│   └── evaluate_prompt.py      # 质量评估脚本
└── tests/                      # 测试文件
```

## 核心特性

- ✅ 四维审计体系：完整性、一致性、清晰度、可执行性
- ✅ 质量评分系统：自动化评估 Prompt 质量
- ✅ 规范检查：强制规范和推荐规范
- ✅ 优化建议：问题诊断和改进方向
- ✅ 批量审计：支持批量检查多个 Prompt
- ✅ 报告生成：生成详细的审计报告

## 审计维度

### 1. 完整性（Completeness）
检查 Prompt 是否包含所有必要信息：任务描述、上下文、约束条件、输出格式。

### 2. 一致性（Consistency）
检查 Prompt 内部逻辑是否自洽：指令与示例匹配、多要求无冲突、术语统一。

### 3. 清晰度（Clarity）
检查 Prompt 表达是否明确易懂：语言简洁、结构清晰、无歧义。

### 4. 可执行性（Executability）
检查 LLM 是否能正确理解和执行：指令可执行、步骤合理、可验证。

## 质量评分

| 评分范围 | 等级 | 说明 |
|----------|------|------|
| 90-100 | 优秀 | 满足所有必须条件，大部分建议条件 |
| 70-89 | 良好 | 满足所有必须条件，部分建议条件 |
| 60-69 | 及格 | 满足所有必须条件 |
| <60 | 不及格 | 未满足必须条件 |

## 详细文档

- [SKILL.md](SKILL.md) - 技能使用说明
- [specs.md](references/specs.md) - 完整审计规范
- [PANGGOU.md](../../PANGGOU.md) - PANGGOU 项目标准
