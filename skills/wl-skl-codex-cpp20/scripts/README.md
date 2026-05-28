# 脚本目录说明 (Scripts Directory README)

## 动机 (Motivation)
本目录用于存储《C++20编程规范》SKILL所需的辅助脚本，用于自动化执行代码检查、格式化、验证等任务。通过脚本自动化，提高C++20代码的规范性和一致性，减少人工审查工作量。

## 核心能力 (Capabilities)
- 自动化C++20代码规范检查
- 执行C++20特性验证
- 进行Concepts和Coroutines使用分析
- 执行Modules和Ranges验证
- 生成C++20合规性报告

## 解决痛点 (Problem Solved)
- 自动化执行繁琐的C++20规范检查任务
- 确保所有代码符合C++20标准
- 提高代码审查效率和一致性
- 减少人为疏忽导致的C++20规范违反

## 能力边界 (Out of Scope)
- 不直接修改源代码（仅生成修改建议）
- 不执行编译或链接操作
- 不处理业务逻辑验证

## 推荐内容 (Recommendations)
根据《C++20编程规范》SKILL的职能范围，本目录应包含以下类型的脚本：

### 代码验证类
- `cpp20_validator.py` - C++20代码标准合规性验证脚本
    1. **动机（Motivation）**  
       为确保代码符合C++20标准，自动化验证C++代码是否使用了C++20特性或违反了C++20规范，减少人工审查工作量
    2. **核心能力（Capabilities）**  
       - 检查C++20特性的正确使用（如Concepts、Coroutines、Modules、Ranges）
       - 验证consteval和constexpr的使用
       - 检查std::format和std::span的使用
    3. **解决痛点（Problem Solved）**  
       确保所有C++代码都符合C++20标准，避免使用更高版本的特性或不当使用C++20特性
    4. **能力边界（Out of Scope）**  
       - 修复代码问题
       - 执行编译操作
    5. **触发时机（When It Should Be Invoked）**  
       在代码提交前或定期检查时运行，用于验证C++代码是否符合C++20编程规范

- `concept_checker.py` - Concepts使用检查脚本
    1. **动机（Motivation）**  
       C++20强调Concepts的使用，检查代码中Concepts的使用是否符合最佳实践，确保替代SFINAE
    2. **核心能力（Capabilities）**  
       - 检查Concepts的正确定义
       - 验证requires子句的使用
       - 检测SFINAE模式的使用
    3. **解决痛点（Problem Solved）**  
       确保代码使用Concepts替代SFINAE，提高代码可读性和可维护性
    4. **能力边界（Out of Scope）**  
       - 修复Concepts定义
       - 验证业务逻辑的正确性
    5. **触发时机（When It Should Be Invoked）**  
       在代码审查过程中运行，验证Concepts是否符合C++20标准

- `coroutine_analyzer.py` - Coroutines使用分析脚本
    1. **动机（Motivation）**  
       分析协程的使用是否正确，特别是frame生命周期和潜在的悬挂引用问题
    2. **核心能力（Capabilities）**  
       - 检测co_await和co_return的使用
       - 分析协程frame的生命周期
       - 检测潜在的悬挂引用问题
    3. **解决痛点（Problem Solved）**  
       防止协程相关的内存安全问题和悬挂引用
    4. **能力边界（Out of Scope）**  
       - 修复协程实现
       - 验证协程逻辑的正确性
    5. **触发时机（When It Should Be Invoked）**  
       在审查包含协程的代码时运行

### 格式处理类
- `ranges_transformer.py` - Ranges变换工具
    1. **动机（Motivation）**  
       确保代码使用Ranges管道而非传统循环
    2. **核心能力（Capabilities）**  
       - 检查std::views的使用
       - 验证Ranges管道的正确性
       - 检测传统for循环的使用
    3. **解决痛点（Problem Solved）**  
       保持Ranges使用的规范性
    4. **能力边界（Out of Scope）**  
       - 重构循环为Ranges
       - 性能基准测试
    5. **触发时机（When It Should Be Invoked）**  
       在代码审查期间，验证Ranges使用是否符合规范

### 安全分析类
- `memory_pool_checker.py` - 内存池使用检查脚本
    1. **动机（Motivation）**  
       确保代码使用ns_walicpp::memory接口而非裸new/delete
    2. **核心能力（Capabilities）**  
       - 检测new/delete的使用
       - 验证内存池接口的使用
       - 检查安全销毁宏的使用
    3. **解决痛点（Problem Solved）**  
       防止内存管理错误，确保使用安全的内存管理方式
    4. **能力边界（Out of Scope）**  
       - 自动修复内存管理
       - 性能分析
    5. **触发时机（When It Should Be Invoked）**  
       在代码审查期间，验证内存管理是否符合安全规范

### 性能测试类
- `compile_time_evaluator.py` - 编译期计算评估工具
    1. **动机（Motivation）**  
       验证代码是否最大化使用编译期计算
    2. **核心能力（Capabilities）**  
       - 检查consteval和constexpr的使用
       - 评估编译期计算的利用率
       - 生成性能报告
    3. **解决痛点（Problem Solved）**  
       确保代码充分利用C++20的编译期计算能力
    4. **能力边界（Out of Scope）**  
       - 优化性能问题
       - 运行时性能分析
    5. **触发时机（When It Should Be Invoked）**  
       在性能关键代码的开发过程中运行

### 兼容性检查类
- `module_validator.py` - Modules验证脚本
    1. **动机（Motivation）**  
       验证C++20 Modules的使用是否符合规范
    2. **核心能力（Capabilities）**  
       - 检查模块接口文件的使用
       - 验证import/export语句
       - 检测头文件包含的使用
    3. **解决痛点（Problem Solved）**  
       确保代码使用Modules而非传统头文件
    4. **能力边界（Out of Scope）**  
       - 重构头文件为Modules
       - 构建系统集成
    5. **触发时机（When It Should Be Invoked）**  
       在使用C++20 Modules的代码审查期间运行

## 脚本索引
完整的脚本索引信息请参见 [index.json](./index.json)，其中详细列出了每个脚本的触发时机、功能描述、依赖关系和参数说明，便于大模型准确识别和调用相应脚本。