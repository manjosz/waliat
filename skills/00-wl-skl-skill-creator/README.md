# Skill Creator

> 基于 [技能规范](references/specs.md) 构建

## 功能简介

Skill Creator 是 Skill 全生命周期管理工具，支持创建、审计、优化和批量审计 Agent Skills。

## 主要特性

- ✅ 审计现有 Skill 并生成详细报告（LLM 审计）
- ✅ 批量扫描多个 Skill 目录
- ✅ 强制闭环验证，确保满分质量（100/100）
- ✅ LLM 原生驱动：所有审计判断由 LLM 完成，脚本执行确定性操作

## 目录结构

```
wl-skl-skill-creator/
├── README.md                    # 项目说明
├── CHANGELOG.md                 # 版本变更记录
├── SKILL.md                     # 元数据 + 执行指令
├── requirements.txt             # Python 依赖声明
├── scripts/                     # 可执行脚本
│   └── batch_auditor.py         # 批量扫描（确定性操作）
├── references/                  # 参考文档
│   ├── specs.md                 # 技能规范（唯一真理源）
│   └── specs-audit.md           # 审计评分细则与报告格式
├── tests/                       # 测试用例
│   └── test_skill_creator.py
└── assets/                      # 静态资源
    ├── data/audit_reports/      # 审计报告
    └── examples/                # 示例文档
```

## 快速开始

### 依赖环境

- Python 3.14+
- 安装依赖：`pip install -r requirements.txt`

### 基本使用

```bash
# 扫描目录下所有 Skill
python scripts/batch_auditor.py --target ../../skills/
```

## 触发条件

- 用户说"创建技能"、"审计技能"、"优化技能"时自动触发
- 需要确保 Skill 符合 specs.md 标准时

## 许可证

Apache-2.0 License
