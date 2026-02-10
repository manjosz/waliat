# C++11编程规范示例

## 示例1: 智能指针使用
```cpp
#include <memory>
#include <iostream>

class MyClass {
public:
    void doSomething() {
        std::cout << "Doing something...\n";
    }
};

// ✅ 正确：使用智能指针管理资源
void example_smart_pointer() {
    auto obj = std::make_unique<MyClass>();
    obj->doSomething();
    // 自动释放资源，无需手动delete
}
```

## 示例2: Lambda表达式
```cpp
#include <vector>
#include <algorithm>
#include <iostream>

// ✅ 正确：使用lambda表达式进行回调
void example_lambda() {
    std::vector<int> vec = {5, 2, 8, 1, 9};
    
    // 使用lambda进行排序
    std::sort(vec.begin(), vec.end(), [](int a, int b) {
        return a > b;  // 降序排列
    });
    
    // 使用lambda进行打印
    std::for_each(vec.begin(), vec.end(), [](int val) {
        std::cout << val << " ";
    });
    std::cout << std::endl;
}
```

## 示例3: auto关键字
```cpp
#include <map>
#include <vector>
#include <string>

// ✅ 正确：使用auto简化复杂类型声明
void example_auto() {
    std::map<std::string, std::vector<int>> my_map;
    
    // 使用auto简化迭代器声明
    auto it = my_map.find("key");
    
    // 使用auto简化lambda类型推导
    auto multiply = [](int x, int y) { return x * y; };
    
    int result = multiply(5, 3);
}
```

## 示例4: 基于范围的for循环
```cpp
#include <vector>
#include <iostream>

// ✅ 正确：使用基于范围的for循环
void example_range_based_loop() {
    std::vector<int> vec = {1, 2, 3, 4, 5};
    
    // 只读遍历
    for (const auto& element : vec) {
        std::cout << element << " ";
    }
    std::cout << std::endl;
    
    // 修改遍历
    for (auto& element : vec) {
        element *= 2;  // 每个元素乘以2
    }
}
```

## 示例5: 移动语义
```cpp
#include <vector>
#include <utility>

class DataContainer {
private:
    std::vector<int> data_;
public:
    // 移动构造函数
    DataContainer(DataContainer&& other) noexcept 
        : data_(std::move(other.data_)) {}
    
    // 移动赋值运算符
    DataContainer& operator=(DataContainer&& other) noexcept {
        if (this != &other) {
            data_ = std::move(other.data_);
        }
        return *this;
    }
    
    // 工厂函数，返回大对象
    friend DataContainer create_large_container() {
        DataContainer temp;
        // 填充大量数据...
        temp.data_.resize(10000);
        return temp;  // 使用移动语义，而不是拷贝
    }
};
```

## 示例6: override和final关键字
```cpp
class Base {
public:
    virtual void process(int value) = 0;
    virtual ~Base() = default;
};

class Derived : public Base {
public:
    // ✅ 正确：使用override明确标识重写
    void process(int value) override {
        // 实现
    }
    
    // ✅ 正确：使用final防止进一步重写
    virtual void process(double value) final {
        // 实现
    }
};

class FinalDerived : public Derived {
public:
    // process(double) 不能被再次重写，因为它是final
    void process(int value) override {
        // 实现
    }
};
```

## 示例7: nullptr使用
```cpp
void process_data(const char* str);
void process_data(int num);

void example_nullptr() {
    // ✅ 正确：使用nullptr明确表示空指针
    process_data(nullptr);
    
    const char* ptr = nullptr;
}
```