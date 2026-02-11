# Examples: Audit Scenarios

## 1.1 文档设计目标
#### 🎯 核心使命
**展示审计过程的实际案例，引导模型进行 CoT 推理。**

## Scenario 1: Detecting Raw New

### Audit Input
```cpp
void init() {
    std::unique_ptr<Config> conf(new Config());
}
```

### Audit Output
> **Thinking**: 
> 1. Found `std::unique_ptr` usage.
> 2. Inside constructor, `new Config()` is used.
> 3. Current standard is C++14.
> 4. C++14 provides `std::make_unique`.
> 5. **Violation**: RULE-AUDIT-P1-001.
>
> **Report**:
> - [FAIL] Line 2: Use `std::make_unique<Config>()` instead of `new`.

## Scenario 2: Verbose Lambda

### Audit Input
```cpp
auto f = [](const std::map<int, string>& m) { return m.size(); };
```

### Audit Output
> **Thinking**:
> 1. Found lambda expression.
> 2. Argument type is verbose `const std::map<int, string>&`.
> 3. Can be simplified with `const auto&`? Yes.
> 4. **Violation**: RULE-AUDIT-P1-002.
>
> **Report**:
> - [FAIL] Line 1: Use `[](const auto& m)` for better readability and flexibility.
