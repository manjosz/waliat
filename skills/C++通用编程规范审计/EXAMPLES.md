# Examples

## 1. Smart Pointer Usage
### Bad
```cpp
void bad() {
    MyClass* ptr = new MyClass();
    ptr->doSomething();
    delete ptr;
}
```

### Good
```cpp
void good() {
    auto ptr = std::make_unique<MyClass>();
    ptr->doSomething();
} // Auto deleted
```

## 2. Range-based For Loop
### Bad
```cpp
for (std::vector<int>::iterator it = vec.begin(); it != vec.end(); ++it) {
    std::cout << *it;
}
```

### Good
```cpp
for (const auto& val : vec) {
    std::cout << val;
}
```
