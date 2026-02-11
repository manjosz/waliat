# C++11编码规范约束

## 1.1 文档设计目标

#### 🎯 核心使命

**让大模型学会本规范，从而可生成符合标准得高质量代码。**

本文档是一份**完全符合 Qoder SKILL 生成与审计规范、约束、标准**的工业级工程规范，专为大模型学习与 RAG（检索增强生成）规则引擎场景设计。与传统技术文档不同，本文档的每一个设计决策都围绕"大模型能否准确学习"和"能否输出高质量代码"展开。

#### 📚 大模型学习保证

本文档采用**原子规则结构**，确保大模型能够：

1. **精确理解每条规则的边界**
   - 每条规则都是独立的、完整的、自包含的
   - 无隐含上下文依赖，单独阅读即可理解完整语义
   - 明确的触发条件和适用范围，无模糊词汇

2. **稳定执行规则检查**
   - 规则具有明确的输入条件和输出结果
   - 检查方法可转化为AST规则或正则表达式
   - 避免"推荐"、"建议"、"尽量"等模糊表述

3. **生成一致的审查结果**
   - 相同的代码模式总是触发相同的规则判定
   - 规则优先级明确，冲突消解策略清晰
   - 拒绝理由格式统一，便于大模型学习输出模板

4. **输出高质量代码**
   - 所有规则都配有正确示例和错误示例
   - 示例代码可独立编译，包含必要的头文件和类型定义
   - 规则覆盖内存安全、线程安全、跨平台兼容、性能优化等关键领域

#### 🤖 RAG规则引擎优化

为支持精确检索和自动化检查，本文档确保：

- **规则编号唯一**: 每条规则有唯一的编号（RULE-{模块}-{序号}）
- **结构统一**: 所有规则遵循相同的YAML友好结构
- **可机器解析**: 规则可直接转换为JSON/YAML格式供工具使用
- **完整索引**: 提供规则索引表，支持按模块、优先级、规则级别快速检索

---

## 第一部分：C++11特有规范

### RULE-CPP11-001：禁止使用auto_ptr

**规则级别**: MANDATORY
**触发条件**: 代码中使用std::auto_ptr
**检查方法**: 静态分析检测std::auto_ptr类型使用

**正确示例**:

```cpp
#include <memory>

void func() {
    std::unique_ptr<int> ptr(new int(42));  // ✅ 正确：使用unique_ptr
    // 处理资源...
}
```

**错误示例**:

```cpp
#include <memory>

void func() {
    std::auto_ptr<int> ptr(new int(42));  // ❌ 错误：auto_ptr已被弃用
    // auto_ptr存在所有权转移陷阱
}
```

**拒绝理由**:

> 违反 RULE-CPP11-001：C++11中std::auto_ptr已被弃用，应使用std::unique_ptr替代，以避免所有权转移陷阱。

***

### RULE-CPP11-002：必须使用nullptr

**规则级别**: MANDATORY
**触发条件**: 代码中使用NULL或0表示空指针
**检查方法**: 静态分析检测NULL或0用于指针赋值/比较

**正确示例**:

```cpp
void process_data(const char* str);
void process_data(int num);

void func() {
    process_data(nullptr);  // ✅ 正确：明确表示空指针
    const char* ptr = nullptr;  // ✅ 正确：初始化空指针
}
```

**错误示例**:

```cpp
void process_data(const char* str);
void process_data(int num);

void func() {
    process_data(NULL);  // ❌ 错误：可能导致错误的函数重载调用
    process_data(0);     // ❌ 错误：同样可能导致错误的重载调用
}
```

**拒绝理由**:

> 违反 RULE-CPP11-002：C++11中应使用nullptr代替NULL或0，以确保类型安全和避免重载歧义。

***

### RULE-CPP11-003：使用auto简化复杂类型声明

**规则级别**: RECOMMENDED
**触发条件**: 出现类型名称过长的变量声明
**检查方法**: 检测超过一定长度的类型声明

**正确示例**:

```cpp
#include <map>
#include <vector>
#include <string>

std::map<std::string, std::vector<int>> my_map;

void func() {
    auto it = my_map.find("key");  // ✅ 正确：使用auto简化复杂类型
    auto lambda = [](int x) { return x * 2; };  // ✅ 正确：lambda类型推导
}
```

**错误示例**:

```cpp
#include <map>
#include <vector>
#include <string>

std::map<std::string, std::vector<int>> my_map;

void func() {
    std::map<std::string, std::vector<int>>::iterator it = my_map.find("key");  // ❌ 过于冗长
    // 更容易出错且降低可读性
}
```

**拒绝理由**:

> 违反 RULE-CPP11-003：对于复杂类型应使用auto简化声明，提高代码可读性。

***

### RULE-CPP11-004：使用基于范围的for循环

**规则级别**: RECOMMENDED
**触发条件**: 使用传统迭代器循环遍历容器
**检查方法**: 检测传统for循环模式

**正确示例**:

```cpp
#include <vector>
#include <iostream>

void print_elements() {
    std::vector<int> vec = {1, 2, 3, 4, 5};
    
    // ✅ 正确：使用基于范围的for循环
    for (const auto& element : vec) {
        std::cout << element << " ";
    }
    
    // ✅ 正确：需要修改元素时
    for (auto& element : vec) {
        element *= 2;
    }
}
```

**错误示例**:

```cpp
#include <vector>
#include <iostream>

void print_elements() {
    std::vector<int> vec = {1, 2, 3, 4, 5};
    
    // ❌ 错误：过于冗长且容易出错
    for (std::vector<int>::iterator it = vec.begin(); it != vec.end(); ++it) {
        std::cout << *it << " ";
    }
}
```

**拒绝理由**:

> 违反 RULE-CPP11-004：应使用基于范围的for循环简化容器遍历操作。

***

### RULE-CPP11-005：使用override和final控制继承

**规则级别**: MANDATORY
**触发条件**: 重写虚函数或限制继承
**检查方法**: 检测虚函数重写和继承控制

**正确示例**:

```cpp
class Base {
public:
    virtual void process(int value) = 0;
    virtual ~Base() = default;
};

class Derived : public Base {
public:
    void process(int value) override {  // ✅ 正确：明确标识重写
        // 实现
    }
    
    void process(double value) final;  // ✅ 正确：防止进一步重写
};

class FinalDerived : public Derived {
public:
    // process(double) 不能被再次重写，因为它是final
    void process(int value) override {
        // 实现
    }
};
```

**错误示例**:

```cpp
class Base {
public:
    virtual void process(int value) = 0;
};

class Derived : public Base {
public:
    void process(int value) {  // ❌ 错误：缺少override关键字
        // 即使签名错误也不会被编译器检测到
    }
};
```

**拒绝理由**:

> 违反 RULE-CPP11-005：重写虚函数时必须使用override关键字以确保编译器检查。

***

### RULE-CPP11-006：合理使用移动语义

**规则级别**: RECOMMENDED
**触发条件**: 对象传递和返回
**检查方法**: 检测不必要的拷贝操作

**正确示例**:

```cpp
#include <vector>
#include <utility>

class DataContainer {
private:
    std::vector<int> data_;
public:
    // ✅ 正确：移动构造函数
    DataContainer(DataContainer&& other) noexcept 
        : data_(std::move(other.data_)) {}
    
    // ✅ 正确：移动赋值运算符
    DataContainer& operator=(DataContainer&& other) noexcept {
        if (this != &other) {
            data_ = std::move(other.data_);
        }
        return *this;
    }
    
    // ✅ 正确：移动友元函数
    friend DataContainer create_large_container() {
        DataContainer temp;
        // 填充大量数据...
        return temp;  // RVO或移动，而不是拷贝
    }
};
```

**错误示例**:

```cpp
#include <vector>

class DataContainer {
private:
    std::vector<int> data_;
public:
    // ❌ 错误：缺少移动构造函数，只有拷贝构造
    DataContainer(const DataContainer& other) : data_(other.data_) {}
    
    // 这样大的对象传递会进行昂贵的拷贝
};
```

**拒绝理由**:

> 违反 RULE-CPP11-006：应合理使用移动语义以提高性能，减少不必要的拷贝操作。

***

## 第二部分：与通用规范的集成

以下规范已在《C++通用编程规范》中定义，C++11代码应遵循这些通用规范：

- 命名规范（参见通用规范第1部分）
- 代码布局规范（参见通用规范第2部分）
- RAII与资源管理规范（参见通用规范第3部分）
- SOLID原则规范（参见通用规范第4部分）
- 错误处理规范（参见通用规范第5部分）

本规范专注于C++11特有的语言特性和最佳实践，通用编程规范的要求同样适用于C++11代码。