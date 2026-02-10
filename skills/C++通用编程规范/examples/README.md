# 示例代码 (Examples)

## 动机 (Motivation)
通过具体的正反例代码，直观展示 C++ 通用编程规范的最佳实践，降低开发者的理解门槛。

## 核心能力 (Capabilities)
- 提供跨平台类型的正确使用示例
- 提供安全字符串处理的示例
- 展示 RAII 资源管理的标准写法

## 解决痛点 (Problem Solved)
- 理论规范难以直接转化为代码实践
- 开发者容易忽视潜在的跨平台兼容性问题

## 能力边界 (Out of Scope)
- 不包含完整的项目级代码
- 不包含特定业务逻辑的实现

## 推荐内容 (Recommendations)

### Example 1: Cross-Platform Integer Types

#### ❌ Bad Example (Platform Dependent)
```cpp
long value = 1000; // Size varies between Windows/Linux (32/64 bit)
```

#### ✅ Good Example (Fixed Width)
```cpp
#include <cstdint>

int64_t value = 1000; // Consistent 64-bit integer
```

### Example 2: Safe String Handling

#### ❌ Bad Example (Unsafe)
```cpp
char buffer[10];
strcpy(buffer, "too long string"); // Buffer overflow risk
```

#### ✅ Good Example (Safe)
```cpp
#include <string>

std::string buffer = "safe string"; // Automatic memory management
```
