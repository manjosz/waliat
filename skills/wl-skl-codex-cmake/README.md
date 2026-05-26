# CMake Codex

> 基于 [技能规范](references/specs.md) 构建

## 功能简介

CMake Codex 是一个基于 Agent Skills 规范开发的技能模块，用于实现特定的功能任务。

## 主要特性

- 符合组织协议标准
- 支持强制闭环验证和全量测试
- 提供清晰的触发条件和执行流程
- **高度跨平台支持**：Windows、Linux、macOS

## 目录结构

```
wl-skl-codex-cmake/
├── README.md                    # 项目说明文档
├── CHANGELOG.md                 # 版本变更记录
├── SKILL.md                     # 元数据 + 执行指令
├── requirements.txt             # Python 依赖声明
├── scripts/                     # 可执行脚本
│   ├── main.py                  # 主入口脚本
│   └── script-reference.md      # 脚本参考文档
├── references/                  # 参考文档
│   ├── specs.md                 # 标准规范（必须）
│   ├── specs-audit.md           # 审计评分细则
│   ├── specs-closure-checklist.md # 闭环验证清单
│   └── script-reference.md      # 脚本参考
├── tests/                       # 测试用例
│   └── test_wl-skl-codex-cmake.py           # 测试脚本
└── assets/                      # 静态资源
    ├── data/                    # 数据文件
    │   └── audit_reports/       # 审计报告
    ├── examples/                # 示例文档
    ├── templates/               # 模板文件
    ├── media/                   # 音视频资源
    ├── libs/                    # 动态库和第三方依赖
    └── bin/                     # 可执行二进制程序
```

## 快速开始

### 依赖环境

- Python 3.12+
- 必要的工具集依赖

### 使用方式

```bash
# 安装依赖
pip install -r requirements.txt

# 运行主脚本
python scripts/main.py --help
```

## 触发条件

- 用户说"使用CMake Codex"、"运行CMake Codex"、"wl-skl-codex-cmake"时自动触发

## 许可证

Apache-2.0 License
