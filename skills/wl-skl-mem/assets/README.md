# 静态资源目录

## 目录功能

`assets/` 目录用于存放记忆管理技能所需的静态资源，包括模板文件、数据文件和审计报告等。

## 文件说明

### data/

存放审计报告和测试数据。

- `audit_reports/` - 审计报告目录
  - `audit_report_*.md` - 技能审计报告

### templates/

存放记忆体架构的 JSON Schema 模板文件。

- `context.schema.json` - 当前上下文 (context) 数据结构模式
- `long-term.schema.json` - 长期记忆 (long-term) 数据结构模式
- `short-term.schema.json` - 短期会话记忆 (short-term) 数据结构模式

## 目录结构

```
assets/
├── README.md                    # 静态资源目录说明
├── data/                        # 数据文件目录
│   ├── README.md               # 数据目录说明
│   └── audit_reports/          # 审计报告目录
│       └── audit_report_*.md   # 审计报告
└── templates/                   # 模板文件目录
    ├── README.md               # 模板目录说明
    ├── context.schema.json     # 当前上下文数据结构模式
    ├── long-term.schema.json   # 长期记忆数据结构模式
    └── short-term.schema.json  # 短期会话记忆数据结构模式
```
