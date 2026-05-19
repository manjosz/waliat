# Skill Creator

> 基于 [技能规范](references/specs.md) 构建

## 功能简介

Skill Creator 是一个用于创建、审计、优化 Agent Skills 的核心工具，确保每个 Skill 100% 符合组织协议标准。

## 主要特性

- ✅ 创建符合标准的 Skill 目录结构
- ✅ 审计现有 Skill 并生成详细报告
- ✅ 优化 Skill（整合修复+升级功能）
- ✅ 批量审计多个 Skill
- ✅ 专业领域专家分析
- ✅ 强制闭环验证，确保满分质量（100/100）

## 目录结构

```
pg-skl-skill-creator/
├── README.md                    # 项目说明文档
├── CHANGELOG.md                 # 版本变更记录
├── SKILL.md                     # 元数据 + 执行指令
├── requirements.txt             # Python 依赖声明
├── scripts/                     # 可执行脚本
│   ├── audit_engine.py          # 审计引擎
│   ├── create_skill.py          # 技能创建
│   ├── optimize_skill.py        # 技能优化（整合修复+升级）
│   ├── batch_auditor.py         # 批量审计
│   ├── domain_expert_analyzer.py # 专业领域分析
│   ├── fix_lns_encoding.py      # GBK编码转换
│   └── ...
├── references/                  # 参考文档
│   ├── specs.md                 # 技能协议规范（必须）
│   ├── specs-audit.md           # 审计规范（必须）
│   ├── specs-closure-checklist.md # 闭环验证清单（必须）
│   ├── script-reference.md      # 脚本参考
│   └── skl-example.md           # SKILL.md 示例
├── tests/                       # 测试用例（必须）
│   └── test_skill_creator.py    # 测试脚本
└── assets/                      # 静态资源（必须）
    ├── data/                    # 数据文件（必须）
    │   └── audit_reports/       # 审计报告（必须）
    ├── examples/                # 示例文档（必须）
    ├── templates/               # 模板文件（按需）
    ├── media/                   # 音视频资源（按需）
    ├── libs/                    # 动态库和第三方依赖（按需）
    └── bin/                     # 可执行二进制程序（按需）
```

## 快速开始

### 依赖环境

- Python 3.12+
- 安装依赖：`pip install -r requirements.txt`

### 基本使用

```bash
# 创建新技能
python scripts/create_skill.py my-skill

# 创建带标题的技能
python scripts/create_skill.py my-skill --title "我的技能" --dest ../skills/

# 审计单个技能
python scripts/audit_engine.py --target ../target-skill

# 优化技能
python scripts/optimize_skill.py --target ../target-skill

# 批量审计
python scripts/batch_auditor.py --dir ../../skills/
```

## 触发条件

- 用户说"创建技能"、"审计技能"、"优化技能"时自动触发
- 需要确保 Skill 符合 specs.md 标准时

## 目录规范说明

### 必须目录（MUST）

以下目录必须存在于每个 Skill 中：

| 目录 | 职责 |
|------|------|
| `scripts/` | 存放所有可执行脚本 |
| `references/` | 存放详细技术文档 |
| `tests/` | 存放测试用例（至少一个 test_*.py） |
| `assets/` | 存放静态资源 |
| `assets/data/` | 存放数据文件 |
| `assets/data/audit_reports/` | 存放审计报告 |
| `assets/examples/` | 存放示例文档 |

### 必需文件

| 文件 | 位置 | 说明 |
|------|------|------|
| `README.md` | 根目录 | 项目说明文档 |
| `CHANGELOG.md` | 根目录 | 版本变更记录 |
| `SKILL.md` | 根目录 | 元数据 + 执行指令 |
| `references/specs.md` | references/ | 标准规范（必须） |
| `references/specs-audit.md` | references/ | 审计规范（必须） |
| `references/specs-closure-checklist.md` | references/ | 闭环验证清单（必须） |
| `references/script-reference.md` | references/ | 脚本参考文档（必须） |
| `tests/test_*.py` | tests/ | 测试脚本（至少一个） |

## 许可证

Apache-2.0 License