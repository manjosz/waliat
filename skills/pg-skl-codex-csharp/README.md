# C# Codex

PANGGOU 体系下的 C# 编码标准和代码质量工具集。

## 快速开始

### 安装依赖
```bash
# 确保已安装 .NET 8.0 SDK
dotnet --version
```

### 使用模板创建新项目
```bash
# 创建新的控制台项目
dotnet new console -n MyProject

# 创建 Web API 项目
dotnet new webapi -n MyApi
```

### 代码质量检查
```bash
# 格式化代码
dotnet format

# 检查代码格式
dotnet format --verify-no-changes

# 构建项目
dotnet build

# 运行测试
dotnet test
```

## 目录结构

```
pg-skl-codex-csharp/
├── SKILL.md              # 技能定义和使用说明
├── README.md             # 本文件
├── references/
│   └── coding-standards.md  # 完整编码规范
├── configs/              # 工具配置文件
├── templates/            # 代码模板
├── examples/             # 示例代码
├── scripts/              # 辅助脚本
└── tests/                # 技能测试
```

## 核心特性

- ✅ .NET 8.0+ 版本要求
- ✅ UTF-8 without BOM 编码
- ✅ PascalCase 命名规范
- ✅ 可空引用类型强制
- ✅ XML 文档注释
- ✅ dotnet format 格式化
- ✅ StyleCop 代码检查
- ✅ xUnit 测试框架

## 详细文档

- [SKILL.md](SKILL.md) - 技能使用说明
- [coding-standards.md](references/coding-standards.md) - 完整编码规范
- [PANGGOU.md](../../PANGGOU.md) - PANGGOU 项目标准
