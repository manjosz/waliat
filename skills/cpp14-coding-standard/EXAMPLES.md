# Examples: C++14 Best Practices

## 1.1 文档设计目标
#### 🎯 核心使命
**提供可直接复用的高质量 C++14 代码范例。**

## Scenario 1: Memory Management

### ❌ Bad Pattern (C++11 Style)
```cpp
// Risk of leak if constructor throws
process(std::unique_ptr<Widget>(new Widget()), priority());
```

### ✅ Good Pattern (C++14 Style)
```cpp
// Exception safe
process(std::make_unique<Widget>(), priority());
```

## Scenario 2: Generic Lambda

### ❌ Bad Pattern
```cpp
auto sort_rule = [](const std::unique_ptr<Widget>& a, const std::unique_ptr<Widget>& b) {
    return *a < *b;
};
```

### ✅ Good Pattern
```cpp
auto sort_rule = [](const auto& a, const auto& b) {
    return *a < *b;
};
```
