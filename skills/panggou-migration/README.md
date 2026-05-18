# panggou-migration Skill

## 概述
PANGGOU 项目迁移器，用于将现有项目迁移到 PANGGOU 规范。

## 目录结构
```
panggou-migration/
├── SKILL.md          # Skill 定义
├── README.md         # 本文件
├── scripts/          # 脚本目录
│   ├── audit_project.py
│   └── plan_migration.py
└── assets/           # 资源目录
    └── plans/        # 迁移计划存储
```

## 快速开始
1. 确保 Python >= 3.12
2. 运行 `python scripts/audit_project.py` 生成审计报告
3. 根据报告执行迁移

## 详细文档
详见 [SKILL.md](./SKILL.md)
