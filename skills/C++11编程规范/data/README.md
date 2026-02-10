# 数据目录 (Data Directory)

## 1. 动机 (Motivation)
为确保C++11编程规范相关的静态数据具有统一的组织结构和清晰的管理方式，通过标准化的数据目录来管理各类配置数据、基准数据和参考数据，提升数据的可维护性和可重用性。

## 2. 核心能力 (Capabilities)
- **数据管理**: 集中存储和管理C++11编程相关的静态数据
- **格式标准化**: 提供统一的数据格式和结构标准
- **版本控制**: 为静态数据提供版本管理和变更追踪
- **引用便利**: 为SKILL主体提供清晰的数据引用路径

## 3. 解决痛点 (Problem Solved)
- **数据散乱**: 解决静态数据分散、难以查找的问题
- **格式不统一**: 提供统一的数据格式和结构标准
- **维护困难**: 提供统一的数据维护入口
- **引用复杂**: 简化SKILL内部对静态数据的引用方式

## 4. 能力边界 (Out of Scope)
- **不做**动态数据处理（仅负责静态数据的存储）
- **不做**数据计算（仅负责数据的管理）
- **不做**实时数据更新（仅负责静态数据的管理）

## 5. 推荐内容
根据C++11编程规范专家的职能范围，推荐在此目录下包含以下类型的数据：

### C++11特性数据
- `cpp11_features.json` - C++11新特性列表数据
- `compiler_support.json` - 各编译器对C++11特性的支持程度数据
- `migration_mapping.json` - 从C++98/03到C++11的迁移映射数据
- `performance_benchmarks.json` - C++11特性性能基准数据

### 代码规范数据
- `naming_conventions.json` - 命名规范数据
- `error_patterns.json` - 常见错误模式数据
- `best_practices.json` - 最佳实践数据
- `anti_patterns.json` - 反模式数据

### 参考标准数据
- `iso_standards.json` - 相关ISO标准引用数据
- `cpp_reference.json` - C++参考文档数据
- `book_recommendations.json` - 推荐书籍数据
- `online_resources.json` - 在线资源数据

### 配置数据
- `lint_config.json` - 代码检查工具配置数据
- `formatter_config.json` - 代码格式化工具配置数据
- `test_framework_config.json` - 测试框架配置数据
- `build_system_config.json` - 构建系统配置数据