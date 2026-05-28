# 通用C++编程规范指南

## 1. 通用性与跨平台开发规范

### 1.0 通用性原则

本规范兼容 C++11 及以上所有版本（C++11 为最低支持版本），所有代码必须遵循：① 使用固定宽度类型；② 使用 C++ 标准库替代平台特定 API；③ 二进制传输/存储时必须显式处理字节序。

### 1.1 固定宽度类型

必须使用 `intN_t`/`uintN_t` 固定宽度类型，禁止使用 `int`、`long` 等平台相关类型。

```cpp
int32_t session_id = 0;                    // ✅ 固定32位
uint64_t timestamp = 0;                    // ✅ 固定64位
struct Packet { uint32_t ip; uint16_t port; };  // ✅ 布局跨平台一致
// long fsize;                             // ❌ 跨平台宽度不确定
```

### 1.2 标准库优先

优先使用 C++ 标准库（`<atomic>`、`<thread>`、`<chrono>` 等），禁止使用平台特定内置函数（`__builtin_*`、`Interlocked*`、`Sleep` 等）。

```cpp
std::atomic<int> counter{0};
counter.fetch_add(1);
std::this_thread::sleep_for(std::chrono::milliseconds(100));
```

### 1.3 显式字节序处理

网络传输或文件存储二进制数据时，必须显式转换字节序，禁止直接 memcpy 结构体进行 I/O。

```cpp
// ✅ 手动字节序转换（纯 C++ 实现，无平台依赖）
uint32_t to_be32(uint32_t v) {
    return (v >> 24) | ((v >> 8) & 0xFF00) | ((v << 8) & 0xFF0000) | (v << 24);
}
uint32_t n_val = to_be32(value);
memcpy(buf, &n_val, sizeof(n_val));
// send(sock, &hdr, sizeof(hdr), 0);       // ❌ 字节序未处理
```

## 2. 命名规范

所有标识符遵循以下统一命名风格。与第三方库/自动生成代码/外部接口交界处可保留外部命名；内部实现必须遵循本规范。

### 2.1 命名速查表

| 类别 | 元素 | 命名规则 | 示例 |
|------|------|---------|------|
| 文件 | 源文件/头文件 | `snake_case` | `media_gateway.h` |
| 命名空间 | 命名空间 | 全小写 | `media_gateway` |
| 类型 | 类 | `snake_case` | `tcp_session` |
| 类型 | 结构体 | `t_` 前缀 + `snake_case` | `t_session_config` |
| 类型 | 枚举类/成员 | `E`前缀 + `PascalCase` / `PascalCase` | `EState::Idle` |
| 函数 | 普通函数/方法 | `snake_case` | `send_data` |
| 函数 | 静态函数 | `PascalCase` | `Create` |
| 变量 | 局部变量 | `snake_case` | `retry_count` |
| 变量 | `private` 成员 | `_` 前缀 + `snake_case` | `_session_id` |
| 变量 | `protected` 成员 | `__` 前缀 + `snake_case` | `__session_id` |
| 变量 | `public` 成员 | `snake_case`（无后缀） | `host` |
| 常量 | 常量/宏 | `SCREAMING_SNAKE_CASE` | `MAX_BUFFER_SIZE` |
| 模板 | 模板参数 | `T` 前缀 + `PascalCase` | `TData` |

### 2.2 补充示例

```cpp
// 结构体：t_ 前缀 + 成员按访问级别控制前缀
struct t_session_config {
public:
    std::string host;          // public → 无前缀
    int timeout_ms;
private:
    std::string _config_path;  // private → _ 前缀
    int _cache_size;
};

// 类成员变量：private _前缀，protected __前缀
class Session {
private:
    std::string _session_id;   // private → _ 前缀
protected:
    std::string __config_path; // protected → __ 前缀
public:
    std::string host;          // public → 无前缀
    int port;
};
```

## 3. 资源管理 (Resource Management)

C++ 资源管理的核心原则是 RAII (Resource Acquisition Is Initialization)，即“资源获取即初始化”。本规范进一步引入“0/3/5 法则”以规范类的资源管理行为。

### 3.1 0/3/5 法则 (Rule of Zero/Three/Five)

资源管理遵循 RAII 原则，类的特殊成员函数遵循以下决策路径：

1. **Rule of Zero（零法则）** — 所有成员均为 RAII 类型时，不应定义任何特殊成员函数（析构、拷贝、移动），由编译器自动生成。

2. **Rule of Three（三法则）** — 管理资源且禁止移动语义时，必须同时实现：析构函数、拷贝构造、拷贝赋值。

3. **Rule of Five（五法则）** — 管理资源且需要移动语义时，必须同时处理（定义或 delete）：析构、拷贝构造、拷贝赋值、移动构造、移动赋值。移动操作必须标记 `noexcept`。

```cpp
// ✅ Rule of Zero: 依赖 RAII 成员自动管理
class User {
public:
    std::string name;
    int age;
    std::vector<std::string> roles;
};

// ✅ Rule of Five: 显式管理资源
class FileHandle {
private:
    FILE* _file;
public:
    FileHandle(const char* path) : _file(std::fopen(path, "r")) {}
    ~FileHandle() { if (_file) std::fclose(_file); }
    FileHandle(const FileHandle&) = delete;
    FileHandle& operator=(const FileHandle&) = delete;
    FileHandle(FileHandle&& other) noexcept : _file(other._file) { other._file = nullptr; }
    FileHandle& operator=(FileHandle&& other) noexcept {
        if (this != &other) {
            if (_file) std::fclose(_file);
            _file = other._file;
            other._file = nullptr;
        }
        return *this;
    }
};

// ❌ 以下为违规情形（不应出现在生产代码中）：
// class User { public: std::string name; ~User() {} };  // 零法则违规
// class BadHandle { FILE* f; public: ~BadHandle() { fclose(f); } };  // 五法则违规
```

### 3.2 所有权语义规范

智能指针按以下优先级选择，裸指针仅作非拥有观察者，禁止承担所有权。

| 所有权 | 类型 | 语义 | 适用场景 |
|-------|------|------|---------|
| 独占 | `std::unique_ptr<T>` | 唯一拥有，可移动不可复制 | 成员变量、工厂返回值 |
| 共享 | `std::shared_ptr<T>` | 引用计数，多所有者 | 异步回调、缓存池 |
| 观察者 | `std::weak_ptr<T>` | 不增加引用计数 | 打破循环引用 |
| 非拥有 | 裸指针 `T*` / 引用 `T&` | 不参与生命周期 | 函数参数传参 |

```cpp
// ✅ 独占所有权
std::unique_ptr<Session> create_session() {
    return std::unique_ptr<Session>(new Session());
}

// ✅ 共享所有权
auto shared = std::shared_ptr<Task>(new Task());

// ✅ 裸指针仅作观察者
void process(Session* session) {
    if (session) session->run();
}

// ❌ 裸指针承担所有权
// Session* s = new Session();
// delete s;  // 应使用 unique_ptr
```

### 3.3 Const 正确性

接口中 const 是 C++ 的基础契约：入参不做修改用 `const T&`；方法不修改对象末尾加 `const`；返回值不暴露内部可变引用。

```cpp
// ✅ 入参 const 保护
void print_msg(const std::string& msg) { /* 不修改 msg */ }

// ✅ const 成员函数
std::string name() const { return _name; }

// ✅ 返回值保护内部状态
const std::string& path() const { return _path; }

// ❌ 非 const 引用传参意图不明
// void parse(std::string& out);
// ✅ 改为指针明确语义
// void parse(std::string* out);
```

### 3.4 枚举规范

C++11 引入 `enum class`（限定作用域枚举），默认优先使用；仅在需要隐式整数转换或兼容 C 接口时使用传统 `enum`。

| 场景 | 推荐类型 | 原因 |
|------|---------|------|
| 类型安全的状态码、选项集 | `enum class` | 强类型，作用域限定，无隐式转换 |
| 位掩码/位标志 | `enum class` + 重载运算符 | 作用域限定，可显式控制底层类型 |
| 兼容 C 结构体/API | 传统 `enum` | C 代码不认识 `enum class` |
| 需要隐式 int 转换 | 传统 `enum` | 隐式转换到 int |

```cpp
// ✅ enum class：类型安全，作用域限定
enum class EState { Idle, Active, Error };
EState state = EState::Active;
// int v = state;               // ❌ 编译错误，无隐式转换

// ✅ enum class + 指定底层类型
enum class EFlag : uint8_t { Read = 1, Write = 2, Exec = 4 };

// ✅ 传统 enum：兼容 C 接口
enum EReturn { RET_OK, RET_FAIL };
int check = RET_OK;              // ✅ 隐式 int 转换

// ❌ 新代码中使用传统 enum 但不需隐式转换
// enum Color { Red, Green };
// Color c = Red;                // 命名污染
```


## 4. 异常处理和错误恢复规范

### 4.1 异常安全与错误处理策略

异常发生时必须保持状态一致性、防止资源泄漏。优先使用 RAII 确保自动释放；对高频性能敏感函数可改用错误码。

```cpp
// ✅ RAII + 异常安全
void safe_func() {
    std::unique_ptr<int[]> ptr(new int[1000]);
    some_operation_that_might_throw();  // 异常时 ptr 自动释放
}

// ✅ copy-and-swap 强异常安全保证
void copy_data(std::vector<int>& dest, const std::vector<int>& src) {
    std::vector<int> temp(src);  // 失败则原 dest 不变
    dest = std::move(temp);
}

// ✅ 性能敏感路径使用错误码
enum class EReadResult { Success, FileNotFound };
EReadResult try_read(const std::string& path, std::string& out) {
    std::ifstream file(path);
    if (!file.is_open()) return EReadResult::FileNotFound;
    return EReadResult::Success;
}

// ❌ 裸指针 + 异常 = 泄漏风险
// int* raw = new int[1000];
// some_operation_that_might_throw();
```

## 5. 代码审查清单 (Code Review Checklist)

### 5.1 通用审查项
- [ ] 是否使用了固定宽度类型（int32_t/uint64_t 等）？
- [ ] 命名是否遵循了命名规范速查表？
- [ ] 内存管理是否使用了智能指针或标准库容器？
- [ ] 是否优先使用了标准库实现功能？

### 5.2 安全性审查
- [ ] 是否存在裸指针 (`T*`) 所有权不明的情况？
- [ ] 类是否符合 0/3/5 法则？
- [ ] 输入参数是否进行了有效性检查？

### 5.3 通用性与兼容性审查
- [ ] 代码是否仅使用了最低支持版本及之前已引入的语言/库特性，未使用更高版本的独有特性？
- [ ] 代码是否与具体 C++ 标准版本无关，通用于最低兼容版本及以上所有版本？
- [ ] 代码是否重点关注通用性、可移植性和稳定性，不依赖特定平台/编译器扩展？
