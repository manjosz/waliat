# C++20 Implementation Examples

## 1. Concepts vs SFINAE
**Bad (SFINAE)**:
```cpp
template <typename T>
typename std::enable_if<std::is_integral<T>::value, T>::type
add(T a, T b) { return a + b; }
```

**Good (Concepts)**:
```cpp
template <std::integral T>
T add(T a, T b) { return a + b; }
```

## 2. Coroutines
**Good**:
```cpp
task<int> async_compute() {
    int result = co_await database.query("SELECT *");
    co_return result + 1;
}
```

## 3. Ranges
**Good**:
```cpp
auto even_squares = nums 
    | std::views::filter([](int n){ return n % 2 == 0; })
    | std::views::transform([](int n){ return n * n; });
```

## 4. Memory Management (Libwalicpp Mandate)
**Bad (Prohibited)**:
```cpp
void bad_usage() {
    auto ptr = std::make_shared<MyData>(); // ❌ Standard allocator
    std::vector<int> vec;                  // ❌ Standard allocator
    MyData* raw = new MyData();            // ❌ Raw new
}
```

**Good (Mandatory)**:
```cpp
#include <walicpp/memory.h>

void good_usage() {
    // Smart Pointer
    auto ptr = ns_walicpp::memory::make_shared<MyData>(); 
    
    // Container
    ns_walicpp::memory::vector<int> vec;
    
    // Object Creation
    MyData* raw = ns_walicpp::memory::new_object<MyData>();
    asd_memory_s_delete(raw); // ✅ Use macro for safety
}
```
