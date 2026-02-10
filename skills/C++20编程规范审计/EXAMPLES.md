# C++20 Audit Examples

## Example 1: String Formatting
**Bad (C++98/11)**:
```cpp
std::cout << "Value: " << val << std::endl; // Slow, not type-safe
printf("Value: %d\n", val); // Unsafe
```

**Bad (C++23 Premature)**:
```cpp
std::print("Value: {}\n", val); // C++23, not C++20 compliant
```

**Good (C++20/LNS)**:
```cpp
#include <fmt/core.h>
fmt::print("Value: {}\n", val); // Fast, Safe, Compile-time check
```

## Example 2: Resource Management
**Bad**:
```cpp
void process(int* data, size_t size) { // Unsafe raw pointer
    if (!data) return;
    // ...
}
```

**Good**:
```cpp
void process(std::span<int> data) { // Safe, Modern
    if (data.empty()) return;
    for (auto& item : data) { ... }
}
```

## Example 3: Template Constraints
**Bad (SFINAE)**:
```cpp
template <typename T>
typename std::enable_if<std::is_integral<T>::value, void>::type
foo(T t) {}
```

**Good (Concepts)**:
```cpp
void foo(std::integral auto t) {}
```

## Example 4: Memory Management (Libwalicpp Mandate)
**Bad (Prohibited)**:
```cpp
void bad_memory() {
    MyData* raw = new MyData();          // Fatal: Raw new
    auto ptr = std::make_shared<MyData>(); // Fatal: Std allocator
    std::vector<int> vec;                // Fatal: Default allocator
    delete raw;                          // Fatal: Raw delete
}
```

**Good (Mandatory)**:
```cpp
#include <walicpp/memory.h>

void good_memory() {
    // Object Creation
    MyData* raw = ns_walicpp::memory::new_object<MyData>();
    
    // Smart Pointer
    auto ptr = ns_walicpp::memory::make_shared<MyData>();
    
    // Container
    ns_walicpp::memory::vector<int> vec;
    
    // Destruction
    ns_walicpp::memory::delete_object(raw);
}
```
