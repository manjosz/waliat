# 脚本目录说明 (Scripts Directory README)

## 动机 (Motivation)
本目录用于存储《C++11编程规范》SKILL所需的辅助脚本，用于自动化执行代码检查、格式化、验证等任务。通过脚本自动化，提高C++11代码的规范性和一致性，减少人工审查工作量。

## 核心能力 (Capabilities)
- 自动化C++11代码规范检查
- 执行C++11特性验证
- 进行智能指针使用分析
- 执行移动语义验证
- 生成C++11合规性报告

## 解决痛点 (Problem Solved)
- 自动化执行繁琐的C++11规范检查任务
- 确保所有代码符合C++11标准
- 提高代码审查效率和一致性
- 减少人为疏忽导致的C++11规范违反

## 能力边界 (Out of Scope)
- 不直接修改源代码（仅生成修改建议）
- 不执行编译或链接操作
- 不处理业务逻辑验证

## 推荐内容 (Recommendations)
根据《C++11编程规范》SKILL的职能范围，本目录应包含以下类型的脚本：

### 代码验证类
- `cpp11_validator.py` - C++11代码标准合规性验证脚本
    1. **动机（Motivation）**  
       为确保代码符合C++11标准，自动化验证C++代码是否使用了C++11特性或违反了C++11规范，减少人工审查工作量
    2. **核心能力（Capabilities）**  
       - 检查C++11特性的正确使用（如auto、lambda、智能指针）
       - 验证移动语义的正确实现
       - 检查constexpr和noexcept的使用
    3. **解决痛点（Problem Solved）**  
       确保所有C++代码都符合C++11标准，避免使用更高版本的特性或不当使用C++11特性
    4. **能力边界（Out of Scope）**  
       - 修复代码问题
       - 执行编译操作
    5. **触发时机（When It Should Be Invoked）**  
       在代码提交前或定期检查时运行，用于验证C++代码是否符合C++11编程规范

- `smart_pointer_checker.py` - 智能指针使用检查脚本
    1. **动机（Motivation）**  
       C++11强调RAII原则和智能指针的使用，检查代码中智能指针的使用是否符合最佳实践
    2. **核心能力（Capabilities）**  
       - 检查std::unique_ptr的使用
       - 验证std::shared_ptr的正确使用
       - 检测裸指针的不安全使用
    3. **解决痛点（Problem Solved）**  
       防止内存泄漏和资源管理问题，确保代码符合C++11的资源管理最佳实践
    4. **能力边界（Out of Scope）**  
       - 修复代码中的资源管理问题
       - 验证业务逻辑的正确性
    5. **触发时机（When It Should Be Invoked）**  
       在代码审查过程中运行，验证资源管理是否符合C++11标准

- `auto_ptr_detector.py` - auto_ptr使用检测脚本
    1. **动机（Motivation）**  
       C++11中std::auto_ptr已被弃用，需要检测代码中是否仍在使用这一危险特性
    2. **核心能力（Capabilities）**  
       - 检测std::auto_ptr的使用
       - 标记需要替换为std::unique_ptr的位置
       - 提供迁移建议
    3. **解决痛点（Problem Solved）**  
       防止使用已弃用的危险特性，确保代码的现代性和安全性
    4. **能力边界（Out of Scope）**  
       - 自动替换代码中的auto_ptr
       - 验证替换后的代码正确性
    5. **触发时机（When It Should Be Invoked）**  
       在代码迁移或现代化过程中运行，检测需要更新的代码

### 格式处理类
- `lambda_formatter.py` - Lambda表达式格式检查脚本
    1. **动机（Motivation）**  
       确保Lambda表达式的使用符合C++11规范和项目编码风格
    2. **核心能力（Capabilities）**  
       - 检查Lambda捕获列表的使用
       - 验证Lambda参数和返回类型
       - 检查Lambda表达式的复杂度
    3. **解决痛点（Problem Solved）**  
       保持Lambda表达式的一致性和可读性
    4. **能力边界（Out of Scope）**  
       - 重构复杂的Lambda表达式
       - 评估Lambda性能
    5. **触发时机（When It Should Be Invoked）**  
       在代码审查期间，验证Lambda表达式是否符合规范

### 安全分析类
- `rvalue_ref_analyzer.py` - 右值引用分析脚本
    1. **动机（Motivation）**  
       分析右值引用和移动语义的正确使用，防止移动后使用等错误
    2. **核心能力（Capabilities）**  
       - 检测移动构造函数的实现
       - 验证移动赋值操作符
       - 分析std::move的使用
    3. **解决痛点（Problem Solved）**  
       确保移动语义的正确实现，避免性能问题和运行时错误
    4. **能力边界（Out of Scope）**  
       - 修复移动语义错误
       - 性能基准测试
    5. **触发时机（When It Should Be Invoked）**  
       在审查包含移动语义的代码时运行

### 性能测试类
- `move_semantic_benchmark.py` - 移动语义性能测试脚本
    1. **动机（Motivation）**  
       验证移动语义是否带来预期的性能提升
    2. **核心能力（Capabilities）**  
       - 比较拷贝和移动操作的性能
       - 生成性能报告
       - 检测移动操作是否被正确触发
    3. **解决痛点（Problem Solved）**  
       确保移动语义的实现有效提升了性能
    4. **能力边界（Out of Scope）**  
       - 优化性能问题
       - 深度性能剖析
    5. **触发时机（When It Should Be Invoked）**  
       在性能关键代码的开发过程中运行

### 兼容性检查类
- `nullptr_checker.py` - 空指针常量检查脚本
    1. **动机（Motivation）**  
       确保代码使用C++11的nullptr而不是NULL或0
    2. **核心能力（Capabilities）**  
       - 检测NULL和0的使用
       - 验证nullptr的正确使用
       - 提供替换建议
    3. **解决痛点（Problem Solved）**  
       防止类型安全问题，确保代码使用C++11推荐的空指针表示方法
    4. **能力边界（Out of Scope）**  
       - 自动修复代码
       - 类型推导验证
    5. **触发时机（When It Should Be Invoked）**  
       在代码审查期间，验证空指针使用是否符合C++11规范

## 脚本索引
完整的脚本索引信息请参见 [index.json](./index.json)，其中详细列出了每个脚本的触发时机、功能描述、依赖关系和参数说明，便于大模型准确识别和调用相应脚本。