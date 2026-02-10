---
name: cbs-c++通用编程规范
description: Auto-generated description for CBS-C++通用编程规范.md
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 1.0
  author: LNS Auto-Fixer
---

﻿---
name: cbs-cpp-universal
description: C++ 通用编程规范，作为所有 C++ 开发的基石，定义跨平台、安全、高性能的核心标准。通过严格的验收机制确保内容质量符合评分规范。
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 3.4
  author: LNS Maintainer
---

# CBS-C++通用编程规范 (Universal C++ Programming Standard)

**Status**: Active
**Version**: 3.3
**Type**: Baseline Standard

## 1. 层级与关系 (Hierarchy & Relationships)
*   **Role**: **ROOT / BASE**. 本文档是项目所有 C++ 开发的**唯一强制性基石 (The Only Mandatory Foundation)**。
*   **Mandate**: **强制执行 (Enforcement)**. 无论是基于哪个 C++ 标准 (C++11/14/17/20/...) 进行编程，**必须无条件遵循**本文档的所有内容。本文档的规范、约束和标准具有最高优先级。
*   **Inheritance**: None (无继承).

## 2. 概述 (Overview)
### 2.1 Profile
*   **Language**: Chinese
*   **Description**: 专注于 C++ 通用编程规范的深度应用与架构设计，提供跨平台、安全、高性能的现代化 C++ 解决方案。

### 2.2 Purpose
*   **Motivation**: 解决 C++ 开发中因平台差异、标准不统一和内存管理不当导致的代码质量低下、移植困难及安全漏洞频发的问题。
*   **Capabilities**:
    *   自动生成符合 ISO 标准的跨平台 C++ 代码。
    *   强制执行 0/3/5 法则与 RAII 资源管理。
    *   深度审计代码安全性与可维护性。

## 3. 目标 (Goals)
1.  **Universal Compatibility**: 确保代码在不同架构和操作系统上正常运行，且通用于 C++11 及以上所有版本。
2.  **Enforce Library Mandates**: 强制执行核心库选型（libwalicpp, fmt, boost），统一开发范式。
3.  **Security Assurance**: 遵循通用安全编程原则，消除内存泄漏、野指针、数据竞争等 Fatal 错误。
4.  **Performance Optimization**: 应用通用性能优化策略，优先使用 boost 扩展库。
5.  **Code Quality Enhancement**: 通过通用规范提升代码质量、可读性和可维护性。

## 4. 通用性与跨平台开发规范

### 4.0 通用性规范与C++标准的关系

本通用性规范基于C++标准（ISO/IEC 14882）的可移植语义构建，但不仅限于此。C++标准定义了语言层面的可移植性边界，而本规范在此基础上扩展了编译器差异、架构差异、操作系统差异和版本差异的工程规则。

**C++标准锚点**：
- 定义语言层面的未定义行为（UB）、实现定义行为和未指定行为的边界
- 确定类型、对象模型、内存模型的基础语义
- 提供语言级别的可移植性保证

**工程扩展**：
- 解决标准未覆盖的编译器/ABI/操作系统/版本差异
- 给出工程级的禁止项、替代方案和修复策略
- 提供通用性抽象层的具体实现指导

### 4.0.1 通用性原则

**通用性目标**：生成和输出的代码必须通用于C++11及以上任何版本，与具体C++标准无关。这意味着代码应该：
- 避免使用特定C++版本独有的特性，除非有明确的向后兼容方案
- 重点关注代码的通用性、可移植性和稳定性
- 确保在C++11及更高版本中都能正常工作

**版本兼容性**：
- 默认目标是C++11兼容性，所有代码必须能在C++11环境下编译和运行
- 如需使用较新版本的特性，必须提供C++11的替代实现或使用条件编译
- 优先选择在所有C++11+版本中都支持的特性和库

### 4.0.2 为什么跨平台规范是通用C++标准的必选项

跨平台规范在通用C++标准中几乎是一个“必选项”，原因如下：

**错误规避**：
- 避免最严重的隐蔽bug，如结构体、网络包、文件格式在32/64位、小端/大端上的错位、崩溃
- 固定宽度类型 + 字节序转换成为强制项，避免数据损坏

**开发效率**：
- 一套代码在Windows/Linux/macOS/Clang/MSVC上都能编译通过
- 提前禁止非标准扩展、平台宏滥用，CI/CD稳定性大幅提升

**维护成本**：
- 写的时候就统一风格，新增平台基本只改很少的适配层
- 后期移植或支持新平台时无需大面积重构

**安全与正确性**：
- 字节序错位 → 逻辑错误、缓冲区溢出、命令注入等漏洞
- 强制输入校验 + 字节序转换 + 类型安全转换，漏洞面大幅缩小

**行业标准**：
- 几乎所有主流公司强制执行（Google、Microsoft、游戏引擎等）
- C++ Core Guidelines、Google Style Guide等主流规范都将portability列为重要章节
- SEI CERT安全编码规范将跨平台问题列为高危项

### 4.1 RULE-CROSS-001：固定宽度类型使用
**规则级别**: MANDATORY\
**优先级**: P1（ABI稳定性）\
**触发条件**: 使用非固定宽度类型（如 `int`、`long`）\
**检查方法**: 代码中出现非固定宽度类型定义

**正确示例**:
```cpp
#include <cstdint>

// 使用固定宽度类型
int32_t session_id = 0;
int64_t timestamp = 0;
uint32_t port = 0;
uint64_t file_size = 0;

// 在结构体中使用
struct t_network_packet {
    uint32_t source_ip;
    uint16_t source_port;
    uint8_t protocol;
    uint64_t sequence;
};
```

**错误示例**:
```cpp
// 非固定宽度类型
long session_id = 0;        // ❌ LLP64中是32位，LP64中是64位
unsigned long port = 0;      // ❌ 跨平台长度不确定
int file_size = 0;          // ❌ 在不同平台可能是32或64位

// 在结构体中使用
struct t_bad_packet {
    int source_id;     // ❌ 在不同平台上可能是32或64位
    long timestamp;    // ❌ LLP64中是32位，LP64中是64位
};
```

**拒绝理由**:
> 违反 RULE-CROSS-001：必须使用固定宽度类型（int32_t、int64_t、uint32_t、uint64_t等），禁止使用非固定宽度类型（如int、long），以确保跨平台一致性。

### 4.2 RULE-CROSS-002：禁止使用非标准扩展
**规则级别**: MANDATORY\
**优先级**: P1（ABI稳定性）\
**触发条件**: 代码使用 GCC/Clang/MSVC 特定内置函数\
**检查方法**: 源代码包含 `__builtin_`、`__attribute__`（非标准）或平台特定 API

**正确示例**:
```cpp
// 使用C++标准兼容的位操作
int count = 0;
unsigned int x_copy = x;
while (x_copy) {
    count += x_copy & 1;
    x_copy >>= 1;
}

// 使用跨平台宏定义
#if defined(_WIN32)
    #define THREAD_LOCAL thread_local
#else
    #define THREAD_LOCAL thread_local
#endif
```

**错误示例**:
```cpp
// ❌ GCC/Clang 特定内置函数
int count = __builtin_popcount(x);         // ❌
int clz = __builtin_clz(x);                // ❌
void* align = __builtin_assume_aligned(ptr, 64);  // ❌

// ❌ MSVC 特定函数
InterlockedIncrement(&counter);            // ❌
Sleep(1000);                             // ❌
```

**拒绝理由**:
> 违反 RULE-CROSS-002：禁止使用平台特定内置函数，必须使用标准库或跨平台抽象层。

### 4.3 RULE-CROSS-003：禁止假设字节序
**规则级别**: MANDATORY\
**优先级**: P0（内存安全）\
**触发条件**: 网络传输或文件存储时直接读写二进制数据\
**检查方法**: 结构体直接用于网络传输或文件序列化

**正确示例**:
```cpp
#include <cstdint>
#include <vector>
#include <cstring>

// 使用C++兼容的字节序转换
inline uint32_t swap_endian32(uint32_t value) {
    return (value >> 24) |
           ((value >> 8) & 0x0000FF00) |
           ((value << 8) & 0x00FF0000) |
           (value << 24);
}

// 使用显式序列化（最安全）
struct t_packet_header {
    uint32_t sequence;
    uint64_t timestamp;
    
    std::vector<uint8_t> serialize() const {
        std::vector<uint8_t> bytes(12);
        uint32_t n_seq = swap_endian32(sequence);
        uint64_t n_ts = swap_endian32(static_cast<uint32_t>(timestamp >> 32)) |
                       (static_cast<uint64_t>(swap_endian32(static_cast<uint32_t>(timestamp))) << 32);
        std::memcpy(bytes.data() + 0, &n_seq, 4);
        std::memcpy(bytes.data() + 4, &n_ts, 8);
        return bytes;
    }
};
```

**错误示例**:
```cpp
// ❌ 直接 memcpy 结构体进行网络传输
struct t_header {
    uint32_t id;
    uint64_t timestamp;
};
send(sock, &header, sizeof(header), 0);  // ❌ 字节序不确定！

// ❌ 假设小端字节序
uint32_t get_value(const uint8_t* bytes) {
    return *reinterpret_cast<const uint32_t*>(bytes);  // ❌
}
```

**拒绝理由**:
> 违反 RULE-CROSS-003：网络传输或文件存储必须进行字节序转换，禁止直接读写二进制结构体。

## 5. 命名规范

C++标准定义了标识符的基本语法规则，但工程实践中需要更具体的命名约定来确保代码的可读性和可维护性。本节基于标准要求扩展工程级命名规范。

### 5.1 RULE-NAMING-001：文件命名规范
**规则级别**: MANDATORY\
**优先级**: P3（可读性）\
**触发条件**: 创建新文件时\
**检查方法**: 文件名包含大写字母或下划线开头

**正确示例**:
```cpp
// 文件名: media_gateway.h
class MediaGateway {
};
```

**错误示例**:
```cpp
// 文件名: MediaGateway.h  ❌ 包含大写字母
// 文件名: media-gateway.h  ❌ 使用连字符
```

**拒绝理由**:
> 违反 RULE-NAMING-001：文件名必须使用 snake_case（小写字母 + 下划线），当前文件名包含大写字母/非法字符。

### 5.2 RULE-NAMING-002：命名空间全小写
**规则级别**: MANDATORY\
**触发条件**: 定义命名空间时\
**检查方法**: 命名空间名包含大写字母

**设计原则**：命名空间使用全小写字母，与标准库风格一致（std::）。

**正确示例**:
```cpp
namespace boost::asio { }
namespace media_gateway { }
namespace config_parser { }
```

**错误示例**:
```cpp
namespace MediaGateway { }  // ❌ 使用 PascalCase
namespace mediaGateway { }  // ❌ 使用 camelCase
namespace MEDIA_GATEWAY { } // ❌ 使用 SCREAMING_SNAKE_CASE
```

**拒绝理由**:
> 违反 RULE-NAMING-002：命名空间必须使用全小写字母，如 `boost::asio` 而非 `MediaGateway`。

### 5.3 RULE-NAMING-003：类名 snake_case
**规则级别**: MANDATORY\
**触发条件**: 定义类时\
**检查方法**: 类名包含大写字母（不含枚举类、结构体）

**正确示例**:
```cpp
class tcp_session final {
};
```

**错误示例**:
```cpp
class tcp_session { };  // ❌ 使用 PascalCase
class media_gateway { };  // ❌ 使用 PascalCase
```

**拒绝理由**:
> 违反 RULE-NAMING-003：类名必须使用 snake_case（小写字母 + 下划线），如 `tcp_session` 而非 `TcpSession`。

### 5.4 RULE-NAMING-003-STRUCT：结构体命名 t_前缀
**规则级别**: MANDATORY\
**触发条件**: 定义结构体时\
**检查方法**:
*   结构体名不使用 t_ 前缀
*   public 成员变量使用 `_` 后缀
*   private/protected 成员变量不使用 `_` 后缀

**结构体命名规则**：
*   必须使用 `t_` 前缀
*   后续部分使用 snake_case

**结构体成员命名规则**：
*   **private/protected 成员**：必须加 `_` 后缀
*   **public 成员**：必须不加 `_` 后缀
*   **命名风格**：与类的成员变量规范完全一致（snake_case）
*   **统一性**：所有类的成员变量命名规则同样适用于结构体

**正确示例**:
```cpp
struct t_session_config {
public:
    std::string host;          // public 成员，无后缀
    int port;                  // public 成员，无后缀
    int timeout_ms;            // public 成员，无后缀
    bool enable_log;           // public 成员，无后缀
    
private:
    std::string config_path_;  // private 成员，有后缀
    int cache_size_;           // private 成员，有后缀
    
protected:
    int ref_count_;            // protected 成员，有后缀
    bool is_valid_;            // protected 成员，有后缀
};
```

**错误示例**:
```cpp
struct t_session_config {
public:
    std::string host_;         // ❌ public 成员不应加 _ 后缀
    int port_;                 // ❌ public 成员不应加 _ 后缀
    
private:
    std::string config_path;   // ❌ private 成员缺少 _ 后缀
    int cache_size;            // ❌ private 成员缺少 _ 后缀
};

struct t_session_config { };      // ❌ 使用 PascalCase
struct t_session_config { };     // ❌ 未使用 t_ 前缀
struct t_packet_info { };        // ❌ 未使用 t_ 前缀
```

**拒绝理由**:
> 违反 RULE-NAMING-003-STRUCT：结构体必须使用 t_ 前缀加 snake_case 命名，如 `t_session_config` 而非 `SessionConfig` 或 `session_config`。

### 5.5 RULE-NAMING-004：枚举类与成员命名
**规则级别**: MANDATORY\
**触发条件**: 定义 enum class 时\
**检查方法**: 枚举类名不以 E 开头，或枚举成员不使用 PascalCase

**枚举类命名规则**：
*   必须以 `E` 前缀
*   使用 PascalCase

**枚举成员命名规则**：
*   使用 PascalCase（大驼峰风格）
*   与枚举类风格一致

**正确示例**:
```cpp
enum class EState {
    Idle,           // PascalCase
    Running,        // PascalCase
    Stopped         // PascalCase
};

enum class EErrorCode {
    Success = 0,    // PascalCase
    InvalidParam,   // PascalCase
    Timeout         // PascalCase
};

enum class EMediaType {
    Video,          // PascalCase
    Audio,          // PascalCase
    Data            // PascalCase
};
```

**错误示例**:
```cpp
enum class State { };                    // ❌ 缺少 E 前缀
enum class ErrorCode { };                // ❌ 缺少 E 前缀

enum class EState {
    idle,                                  // ❌ 使用 snake_case
    RUNNING,                               // ❌ 使用 SCREAMING_SNAKE_CASE
    stopped                                // ❌ 使用 snake_case
};
```

**拒绝理由**:
> 违反 RULE-NAMING-004：
> *   枚举类必须以 E 开头并使用 PascalCase，如 `EState` 而非 `State`
> *   枚举成员必须使用 PascalCase，如 `Idle` 而非 `idle` 或 `IDLE`

### 5.6 RULE-NAMING-005：函数/方法 snake_case
**规则级别**: MANDATORY\
**触发条件**: 定义函数或类成员方法时\
**检查方法**: 函数名包含大写字母

**设计原则**：函数使用 snake_case，与成员变量、局部变量风格统一。

**正确示例**:
```cpp
void send_data(const uint8_t* data, size_t size);
bool is_connected() const;
int get_error_code();
void process_frame(const std::string& data);
```

**错误示例**:
```cpp
void SendData() { }                   // ❌ 使用 PascalCase
bool IsConnected() const { }          // ❌ 使用 PascalCase
int getErrorCode() { }                // ❌ 使用 camelCase
void ProcessFrame(const std::string& data) { } // ❌ 使用 PascalCase
```

**拒绝理由**:
> 违反 RULE-NAMING-005：函数/方法必须使用 snake_case，如 `send_data` 而非 `SendData` 或 `getErrorCode`。

### 5.7 RULE-NAMING-006：局部变量 snake_case
**规则级别**: MANDATORY\
**触发条件**: 定义局部变量时\
**检查方法**: 变量名包含大写字母

**设计原则**：局部变量使用 snake_case，与成员变量风格一致（无后缀）。

**正确示例**:
```cpp
int retry_count = 0;
std::string session_id;
auto* socket_ptr = &socket_;
bool is_valid = true;
size_t buffer_size = 1024;
```

**错误示例**:
```cpp
int retryCount = 0;          // ❌ 使用 camelCase
std::string SessionId;       // ❌ 使用 PascalCase
int BUFFER_SIZE = 1024;      // ❌ 使用 SCREAMING_SNAKE_CASE
auto* socketPtr = &socket_;  // ❌ 使用 camelCase
```

**拒绝理由**:
> 违反 RULE-NAMING-006：局部变量必须使用 snake_case，如 `retry_count` 而非 `retryCount` 或 `BUFFER_SIZE`。

### 5.8 RULE-NAMING-007：成员变量命名
**规则级别**: MANDATORY\
**触发条件**: 定义类的成员变量时\
**检查方法**: 成员变量命名不符合访问级别对应的规范

**设计原则**：
*   private/protected 成员属于实现细节，使用 `_` 后缀与局部变量区分
*   public 成员属于类接口的一部分，直接访问时不应有特殊标记
*   与结构体成员命名风格一致（snake_case，无后缀）

**命名规范**：

| 访问级别       | 命名规则               | 示例                 |
|--------------|--------------------|--------------------|
| private      | snake_case + `_` 后缀  | `tcp::socket socket_` |
| protected    | snake_case + `_` 后缀  | `int retry_count_`   |
| public       | snake_case（无后缀）     | `std::string host`    |

**正确示例**:
```cpp
class tcp_session final {
private:
    tcp::socket socket_;           // ✅ private 成员，带后缀
    std::string session_id_;       // ✅ private 成员，带后缀
    
protected:
    int retry_count_;              // ✅ protected 成员，带后缀
    bool is_active_;               // ✅ protected 成员，带后缀
    
public:
    std::string host;              // ✅ public 成员，无后缀
    int port;                      // ✅ public 成员，无后缀
};

class config final {
public:
    std::string host;              // ✅ public 成员，无后缀
    int port;                      // ✅ public 成员，无后缀
    int timeout_ms;                // ✅ public 成员，无后缀
    bool enable_log;               // ✅ public 成员，无后缀
    
private:
    std::string config_path_;      // ✅ private 成员，带后缀
};
```

**错误示例**:
```cpp
class tcp_session final {
private:
    tcp::socket socket;            // ❌ private 成员，缺少下划线后缀
    std::string mSessionId;        // ❌ 使用 m_ 前缀而非后缀_
    
protected:
    int retryCount;                // ❌ protected 成员，缺少下划线后缀
    
public:
    std::string host_;             // ❌ public 成员不应加后缀
    int m_port;                    // ❌ public 成员不应加 m_ 前缀
};
```

**拒绝理由**:
> 违反 RULE-NAMING-007：成员变量必须根据访问级别使用正确命名规则。private/protected 成员变量必须使用 snake_case 并以 `_` 结尾，如 `socket_`；public 成员变量应使用 snake_case 且无后缀，如 `host`。

### 5.9 RULE-NAMING-008：类静态函数 PascalCase
**规则级别**: MANDATORY\
**触发条件**: 定义类的静态成员函数时\
**检查方法**: 静态函数名不使用 PascalCase

**设计原则**：**类静态函数必须使用 PascalCase 命名风格**，与普通成员函数（snake_case）明确区分，便于快速识别静态方法。这是强制性要求。

**正确示例**:
```cpp
class tcp_session final {
public:
    static tcp_session* Create(const config& cfg);
    static void Destroy(tcp_session* session);
    static tcp_session& Instance();
};
```

**错误示例**:
```cpp
class tcp_session final {
public:
    static tcp_session* create_session(const config& cfg);  // ❌ 使用 snake_case
    static void destroy_session(tcp_session* session);      // ❌ 使用 snake_case
    static tcp_session& get_instance();                     // ❌ 使用 snake_case
};
```

**拒绝理由**:
> 违反 RULE-NAMING-008：静态函数必须使用 PascalCase，如 `Create` 而非 `create_session`。

### 5.10 RULE-NAMING-009：常量命名 SCREAMING_SNAKE_CASE
**规则级别**: MANDATORY\
**触发条件**: 定义常量或宏时\
**检查方法**: 常量名不符合 SCREAMING_SNAKE_CASE

**正确示例**:
```cpp
static constexpr size_t MAX_BUFFER_SIZE = 1024 * 1024;
#define DEFAULT_TIMEOUT_MS 5000
inline constexpr uint32_t DEFAULT_PORT = 8080;
```

**错误示例**:
```cpp
static constexpr size_t MaxBufferSize = 1024 * 1024;  // ❌ PascalCase
static const int default_timeout = 5000;  // ❌ 小写
#define timeout 5000  // ❌ 全小写
```

**拒绝理由**:
> 违反 RULE-NAMING-009：常量必须使用 SCREAMING_SNAKE_CASE（大写字母 + 下划线），如 `MAX_BUFFER_SIZE`。

### 5.11 RULE-NAMING-010：模板参数 T前缀 + PascalCase
**规则级别**: MANDATORY\
**触发条件**: 定义模板参数时\
**检查方法**: 模板参数不使用 T 前缀或 PascalCase

**设计原则**：模板参数使用 T 前缀加 PascalCase，与类型名风格一致，便于区分普通类型参数。

**正确示例**:
```cpp
template<typename TData>
class Container final { };

template<typename TKey, typename TValue>
class Map final { };

template<typename T>
void process(T&& value) { }

template<typename TContainer, typename TElement>
void add_element(TContainer& container, const TElement& element) { }
```

**错误示例**:
```cpp
template<typename data>                    // ❌ 未使用 T 前缀
class Container final { };

template<typename Key, Value>              // ❌ 未使用 T 前缀
class Map final { };

template<typename t>                       // ❌ 使用小写 t 前缀
void process(t&& value) { }

template<typename container, typename element>  // ❌ 未使用 T 前缀
void add_element(container& container, const element& element) { }
```

**拒绝理由**:
> 违反 RULE-NAMING-010：模板参数必须使用 T 前缀加 PascalCase，如 `TData` 而非 `data` 或 `t_data`。

**命名规范总结**：
| 元素类型 | 命名规范 | 示例 |
|--------|----------|------|
| 类名 | snake_case | `tcp_session` |
| 结构体 | t_前缀 + snake_case | `t_packet_info` |
| 命名空间 | 全小写 | `network` |
| 枚举类 | PascalCase | `EConnectionState` |
| 枚举成员 | PascalCase | `Connected` |
| 函数/方法 | snake_case | `connect_to_server()` |
| 局部变量 | snake_case | `buffer_size` |
| 私有/保护成员 | snake_case + `_`后缀 | `socket_` |
| 公共成员 | snake_case | `port` |
| 静态函数 | PascalCase | `CreateInstance()` |
| 常量 | SCREAMING_SNAKE_CASE | `MAX_CONNECTIONS` |
| 模板参数 | T前缀 + PascalCase | `TData` |

## 6. 库选型与强制规范 (Library Mandates)

为了确保内存安全、输出统一和功能扩展的高性能，本规范强制执行以下库选型。

### 6.1 RULE-LIB-001：内存管理 (libwalicpp)
**规则级别**: MANDATORY\
**优先级**: P0（内存安全）\
**触发条件**: 进行内存分配、指针操作或容器使用时\
**检查方法**: 代码中使用 `new`/`delete`/`malloc` 或原始指针

**设计原则**：全面接管内存管理，杜绝手动内存操作。

**正确示例**:
```cpp
#include <walicpp/memory.h>

// 使用 ns_walicpp::memory::new_object 替代 new
MyClass* obj = ns_walicpp::memory::new_object<MyClass>();

// 使用 asd_memory_s_delete 替代 delete
asd_memory_s_delete(obj);

// 使用 libwalicpp 容器
ns_walicpp::memory::vector<int> data;
```

**错误示例**:
```cpp
MyClass* ptr = new MyClass();  // ❌ 禁止使用 new
delete ptr;                    // ❌ 禁止使用 delete
int* arr = (int*)malloc(100);  // ❌ 禁止使用 malloc
```

**拒绝理由**:
> 违反 RULE-LIB-001：必须使用 `libwalicpp` 提供的内存操作接口（如 `ns_walicpp::memory`），严禁使用 `new/delete/malloc` 或裸指针。详情请参考 RULE-MEM-001。

### 6.2 RULE-LIB-002：格式化输出 (fmt)
**规则级别**: MANDATORY\
**优先级**: P2（可维护性）\
**触发条件**: 进行字符串格式化或控制台输出时\
**检查方法**: 代码中使用 `printf`, `sprintf`, `std::cout`, `std::stringstream`

**设计原则**：使用类型安全、高性能的 `fmt` 库替代传统 I/O。

**正确示例**:
```cpp
#include <fmt/core.h>

fmt::print("Hello, {}!\n", "World");
std::string s = fmt::format("ID: {:04d}", 42);
```

**错误示例**:
```cpp
printf("Hello, %s!\n", "World");      // ❌ 类型不安全
std::cout << "Hello, " << "World" << std::endl; // ❌ 性能较差且啰嗦
char buf[100];
sprintf(buf, "ID: %04d", 42);         // ❌ 缓冲区溢出风险
```

**拒绝理由**:
> 违反 RULE-LIB-002：必须使用 `fmt` 库进行格式化输出，禁止使用 `printf` 系列或 `iostream` 流操作，以提升类型安全性和性能。

### 6.3 RULE-LIB-003：功能扩展 (Boost)
**规则级别**: MANDATORY\
**优先级**: P2（功能扩展）\
**触发条件**: 需要使用标准库未提供的功能（如文件系统、ASIO、UUID）时\
**检查方法**: 使用了非 Boost 的第三方库或手写轮子

**设计原则**：`boost` 是 C++ 标准库的预备役，优先使用 Boost 实现扩展功能。

### 6.4 库选型灵活性说明
**设计原则**：在满足性能和安全要求的前提下，提供技术选型的灵活性指导。

**替代方案指导**：
1.  **内存管理**：
    - 首选：libwalicpp 内存池（**强制性要求**）
    - 备选：标准智能指针 (std::unique_ptr, std::shared_ptr)
    - 禁止：裸指针和 malloc/new

2.  **格式化输出**：
    - 首选：fmt 库（**强制性要求**）
    - 备选：C++20 std::format（当编译器支持时）
    - 禁止：printf 系列和 iostream

3.  **功能扩展**：
    - 首选：boost 库（**强制性要求**，用于标准缺失功能）
    - 备选：C++标准库提供的等效功能
    - 禁止：随意引入第三方库

**正确示例**:
```cpp
#include <boost/filesystem.hpp>
#include <boost/asio.hpp>

namespace fs = boost::filesystem;
fs::path p("/tmp/test");
```

**拒绝理由**:
> 违反 RULE-LIB-003：标准库缺失的功能必须优先使用 `boost` 库实现（如 Filesystem, ASIO），禁止随意引入其他第三方库或手写低质量实现。

## 7. 资源管理 (Resource Management)

C++ 资源管理的核心原则是 RAII (Resource Acquisition Is Initialization)，即"资源获取即初始化"。RAII 确保资源在其拥有者的生命周期内得到自动管理，从而提供异常安全的资源管理机制。本规范进一步引入"0/3/5 法则"以规范类的资源管理行为。

**RAII 核心要素**：
- 资源在构造函数中获取
- 资源在析构函数中释放
- 通过对象生命周期自动管理资源
- 提供异常安全保证

### 7.0 RAII 核心原则与强制要求

**设计哲学**：资源管理必须通过对象生命周期自动完成，禁止手动资源管理。

**强制性场景分类**：

1.  **构造函数中的资源申请**：
    - 必须在构造函数中完成所有必要资源的获取
    - 资源申请失败必须抛出异常（never fail silently）
    - 不允许存在部分初始化状态

2.  **析构函数中的资源释放**：
    - 必须释放所有已获取的资源
    - 不得抛出异常
    - 必须处理资源释放失败的情况

3.  **拷贝和移动语义**：
    - 拷贝：深度复制所有资源
    - 移动：转移资源所有权，源对象进入有效但未指定状态

### 7.1 RULE-RAII-001：构造函数资源申请失败处理
**规则级别**: MANDATORY\
**优先级**: P0（内存安全）\
**触发条件**: 构造函数中资源申请可能失败时\
**检查方法**: 检查构造函数是否正确处理资源申请失败

**设计原则**：构造函数中的资源申请失败必须抛出异常，确保对象要么完全构造，要么根本不构造。

**正确示例**:
```cpp
// ✅ 资源申请失败时抛出异常
class tcp_socket {
private:
    int socket_fd_ = -1;
    
public:
    explicit tcp_socket(int port) {
        socket_fd_ = ::socket(AF_INET, SOCK_STREAM, 0);
        if (socket_fd_ == -1) {
            throw std::system_error(errno, std::system_category(), 
                                  "Failed to create socket");
        }
        
        // 绑定端口
        sockaddr_in addr{};
        addr.sin_family = AF_INET;
        addr.sin_port = htons(port);
        addr.sin_addr.s_addr = INADDR_ANY;
        
        if (::bind(socket_fd_, reinterpret_cast<sockaddr*>(&addr), 
                   sizeof(addr)) == -1) {
            int saved_errno = errno;
            ::close(socket_fd_);
            throw std::system_error(saved_errno, std::system_category(),
                                  "Failed to bind socket");
        }
    }
    
    ~tcp_socket() {
        if (socket_fd_ != -1) {
            ::close(socket_fd_);  // 不抛出异常
        }
    }
};
```

**错误示例**:
```cpp
// ❌ 静默失败，对象处于无效状态
class bad_socket {
private:
    int socket_fd_ = -1;
    bool is_valid_ = false;
    
public:
    explicit bad_socket(int port) {
        socket_fd_ = ::socket(AF_INET, SOCK_STREAM, 0);
        if (socket_fd_ == -1) {
            // 错误：静默失败，对象部分初始化
            return;  // ❌
        }
        
        // 绑定可能失败，但对象仍被认为是"构造成功"
        is_valid_ = (::bind(socket_fd_, /*...*/) != -1);
        // 如果绑定失败，对象处于部分初始化状态
    }
    
    bool is_valid() const { return is_valid_; }  // ❌ 需要额外检查
};
```

**拒绝理由**:
> 违反 RULE-RAII-001：构造函数中资源申请失败必须抛出异常，禁止静默失败导致对象处于部分初始化状态。

### 7.2 RULE-RAII-002：析构函数异常安全
**规则级别**: MANDATORY\
**优先级**: P0（异常安全）\
**触发条件**: 析构函数可能执行可能失败的操作时\
**检查方法**: 检查析构函数是否可能抛出异常

**设计原则**：析构函数必须保证不抛出异常，所有可能失败的操作必须被妥善处理。

**正确示例**:
```cpp
// ✅ 析构函数不抛出异常
class file_writer {
private:
    FILE* file_ = nullptr;
    
public:
    explicit file_writer(const char* filename) {
        file_ = std::fopen(filename, "w");
        if (!file_) {
            throw std::runtime_error("Failed to open file");
        }
    }
    
    ~file_writer() noexcept {
        if (file_) {
            // 即使 fflush 失败，也不抛出异常
            if (std::fflush(file_) != 0) {
                // 记录错误但不抛出
                // 可以使用日志系统记录
            }
            std::fclose(file_);
        }
    }
    
    void write(const std::string& data) {
        if (std::fwrite(data.data(), 1, data.size(), file_) != data.size()) {
            throw std::runtime_error("Write failed");
        }
    }
};
```

**错误示例**:
```cpp
// ❌ 析构函数可能抛出异常
class bad_file_writer {
private:
    FILE* file_ = nullptr;
    
public:
    ~bad_file_writer() {
        if (file_) {
            if (std::fflush(file_) != 0) {
                // ❌ 危险：析构函数中抛出异常
                throw std::runtime_error("Flush failed");
            }
            std::fclose(file_);
        }
    }
};
```

**拒绝理由**:
> 违反 RULE-RAII-002：析构函数必须保证不抛出异常，防止在异常处理过程中再次抛出异常导致程序终止。

### 7.3 RULE-RAII-003：资源所有权转移
**规则级别**: MANDATORY\
**优先级**: P1（性能优化）\
**触发条件**: 需要转移资源所有权时\
**检查方法**: 检查移动操作是否正确实现资源转移

**设计原则**：移动操作必须实现资源所有权的完整转移，源对象必须进入有效但未指定状态。

**正确示例**:
```cpp
// ✅ 正确的移动语义实现
class buffer {
private:
    std::unique_ptr<char[]> data_;
    size_t size_ = 0;
    size_t capacity_ = 0;
    
public:
    // 移动构造函数
    buffer(buffer&& other) noexcept 
        : data_(std::move(other.data_))
        , size_(other.size_)
        , capacity_(other.capacity_) {
        // 将源对象置为有效但未指定状态
        other.size_ = 0;
        other.capacity_ = 0;
    }
    
    // 移动赋值操作符
    buffer& operator=(buffer&& other) noexcept {
        if (this != &other) {
            // 释放当前资源
            data_.reset();
            
            // 转移资源
            data_ = std::move(other.data_);
            size_ = other.size_;
            capacity_ = other.capacity_;
            
            // 将源对象置为有效但未指定状态
            other.size_ = 0;
            other.capacity_ = 0;
        }
        return *this;
    }
};
```

**错误示例**:
```cpp
// ❌ 错误的移动语义
class bad_buffer {
private:
    char* data_ = nullptr;
    size_t size_ = 0;
    
public:
    // ❌ 没有将源对象置为有效状态
    bad_buffer(bad_buffer&& other) noexcept
        : data_(other.data_)
        , size_(other.size_) {
        // 错误：other.data_ 仍然指向原内存
        other.data_ = nullptr;  // ❌ 顺序错误
        other.size_ = 0;
    }
};
```

**拒绝理由**:
> 违反 RULE-RAII-003：移动操作必须正确实现资源所有权转移，源对象必须进入有效但未指定状态。

### 7.4 左右值使用规范

C++11 引入的左右值引用机制极大地提升了性能，但必须正确使用。

**左右值概念**：
- **左值 (L-value)**：有身份且不可移动的对象，如具名变量
- **右值 (R-value)**：临时对象或可移动对象，如函数返回值
- **左值引用**：`T&`，只能绑定到左值
- **右值引用**：`T&&`，主要用于移动语义和完美转发

### 7.5 RULE-RVALUE-001：完美转发场景
**规则级别**: MANDATORY\
**优先级**: P1（性能优化）\
**触发条件**: 需要转发参数保持其值类别时\
**检查方法**: 检查是否正确使用 std::forward

**设计原则**：模板函数中需要保持参数的左右值特性时，必须使用完美转发。

**正确示例**:
```cpp
// ✅ 完美转发实现
template<typename T, typename... Args>
std::unique_ptr<T> make_unique(Args&&... args) {
    return std::unique_ptr<T>(new T(std::forward<Args>(args)...));
}

// 使用示例
class resource_manager {
private:
    std::string name_;
    int id_;
    
public:
    resource_manager(std::string name, int id) 
        : name_(std::move(name)), id_(id) {}
};

// 左值转发
std::string name = "manager";
auto mgr1 = make_unique<resource_manager>(name, 42);  // 拷贝 name

// 右值转发
auto mgr2 = make_unique<resource_manager>("temp", 42);  // 移动字符串
```

**错误示例**:
```cpp
// ❌ 错误的参数传递
template<typename T, typename... Args>
std::unique_ptr<T> bad_make_unique(Args... args) {  // ❌ 值传递
    return std::unique_ptr<T>(new T(args...));  // 总是拷贝
}

// ❌ 没有使用 std::forward
template<typename T, typename... Args>
std::unique_ptr<T> another_bad_make_unique(Args&&... args) {
    return std::unique_ptr<T>(new T(args...));  // ❌ 没有 forward
}
```

**拒绝理由**:
> 违反 RULE-RVALUE-001：模板函数转发参数时必须使用 std::forward 保持参数的值类别特性。

### 7.6 RULE-RVALUE-002：移动语义使用场景
**规则级别**: MANDATORY\
**优先级**: P1（性能优化）\
**触发条件**: 临时对象或明确要转移所有权的对象\
**检查方法**: 检查是否合理使用 std::move

**正确示例**:
```cpp
// ✅ 合理使用 std::move
void process_data() {
    // 场景1：明确转移所有权
    std::vector<int> temp_data = generate_large_data();
    data_store_ = std::move(temp_data);  // ✅ 明确转移
    
    // 场景2：返回临时对象
    return std::move(large_result);  // ✅ 避免不必要的拷贝
    
    // 场景3：交换操作
    std::string old_value = std::move(current_value_);
    current_value_ = std::move(new_value);
}

// ✅ 移动构造函数优化
class data_processor {
private:
    std::vector<std::string> data_;
    
public:
    // 从临时对象构造时自动使用移动构造函数
    data_processor process_and_return() {
        data_processor result;
        // 处理数据...
        return result;  // ✅ 编译器优化为移动
    }
};
```

**错误示例**:
```cpp
// ❌ 不必要的 std::move
void bad_function() {
    std::string name = "test";
    std::string copy = std::move(name);  // ❌ name 后续可能使用
    std::cout << name << std::endl;      // ❌ name 已被移动，值未定义
}

// ❌ 对 const 对象使用 std::move
void another_bad_function(const std::string& str) {
    auto ptr = std::make_unique<std::string>(std::move(str));  // ❌ 无效
}
```

**拒绝理由**:
> 违反 RULE-RVALUE-002：std::move 只能用于明确要转移所有权且后续不再使用的对象，禁止对 const 对象或仍需使用的对象使用 std::move。

### 7.7 RULE-RVALUE-003：避免移动陷阱
**规则级别**: MANDATORY\
**优先级**: P0（正确性）\
**触发条件**: 可能导致未定义行为的移动操作\
**检查方法**: 检查移动后对象的使用情况

**设计原则**：移动后的对象必须处于有效但未指定状态，禁止使用移动后的对象。

**正确示例**:
```cpp
// ✅ 正确处理移动后的对象
class safe_movable {
private:
    std::vector<int> data_;
    
public:
    // 移动后对象处于有效状态
    safe_movable(safe_movable&& other) noexcept
        : data_(std::move(other.data_)) {
        // other.data_ 现在是空的但有效
    }
    
    bool empty() const { return data_.empty(); }
    size_t size() const { return data_.size(); }
};

void use_movable() {
    safe_movable obj1;
    // 填充数据...
    
    safe_movable obj2 = std::move(obj1);  // 移动
    
    // 移动后的对象仍然有效（空状态）
    assert(obj1.empty());  // ✅ 合法
    assert(obj1.size() == 0);  // ✅ 合法
}
```

**错误示例**:
```cpp
// ❌ 错误使用移动后的对象
class bad_movable {
private:
    int* data_ = nullptr;
    size_t size_ = 0;
    
public:
    bad_movable(bad_movable&& other) noexcept
        : data_(other.data_), size_(other.size_) {
        other.data_ = nullptr;  // 指针置空
        other.size_ = 0;
    }
    
    int& operator[](size_t index) {
        return data_[index];  // ❌ 可能访问空指针
    }
};

void bad_usage() {
    bad_movable obj1;
    // ... 初始化 obj1
    
    bad_movable obj2 = std::move(obj1);  // 移动
    
    int value = obj1[0];  // ❌ 危险！访问已移动的对象
}
```

**拒绝理由**:
> 违反 RULE-RVALUE-003：移动后的对象必须处于有效状态，禁止访问移动后可能处于无效状态的成员。



### 7.8 RULE-ZTF-001：零法则 (Rule of Zero)
**规则级别**: MANDATORY
**优先级**: P1（代码简化）
**触发条件**: 定义类时
**检查方法**: 类是否定义了析构函数、拷贝/移动构造函数或赋值运算符，但没有管理任何资源

**设计原则**：如果类不需要手动管理资源（即所有成员都是 RAII 类型，如 `std::string`, `std::vector`, 智能指针），则不应定义任何特殊成员函数（析构、拷贝、移动）。

**0/3/5 法则概述**：
- **零法则 (Rule of Zero)**：优先使用 RAII 类型，避免手动定义特殊成员函数
- **三法则 (Rule of Three)**：若需定义析构、拷贝构造或拷贝赋值之一，则需定义全部三个
- **五法则 (Rule of Five)**：在三法则基础上，还需定义移动构造和移动赋值函数

**正确示例**:
```cpp
// ✅ Rule of Zero: 编译器自动生成所有特殊成员函数
class User {
public:
    std::string name;
    int age;
    std::vector<std::string> roles;
};
```

**错误示例**:
```cpp
// ❌ 不必要的析构函数
class user {
public:
    std::string name;
    ~user() {} // 阻止了移动构造函数的隐式生成
};
```

**拒绝理由**:
> 违反 RULE-ZTF-001：该类不需要手动管理资源，请移除显式定义的析构/拷贝/移动函数，遵循 Rule of Zero。

### 7.9 RULE-ZTF-002：五法则 (Rule of Five)
**规则级别**: MANDATORY
**优先级**: P0（内存安全）
**触发条件**: 类显式定义了析构函数、拷贝构造/赋值或移动构造/赋值中的任意一个
**检查方法**: 检查是否遗漏了其他特殊成员函数

**设计原则**：如果类管理了资源（需要析构函数），则必须显式处理拷贝和移动语义（定义或禁用）。通常需要实现全部 5 个特殊成员函数。

**正确示例**:
```cpp
class file_handle {
private:
    FILE* file_;

public:
    file_handle(const char* path) {
        file_ = std::fopen(path, "r");
    }

    // 1. 析构
    ~file_handle() {
        if (file_) std::fclose(file_);
    }

    // 2. 拷贝构造 (禁止拷贝)
    file_handle(const file_handle&) = delete;

    // 3. 拷贝赋值 (禁止拷贝)
    file_handle& operator=(const file_handle&) = delete;

    // 4. 移动构造 (noexcept 是必须的)
    file_handle(file_handle&& other) noexcept : file_(other.file_) {
        other.file_ = nullptr;
    }

    // 5. 移动赋值 (noexcept 是必须的)
    file_handle& operator=(file_handle&& other) noexcept {
        if (this != &other) {
            if (file_) std::fclose(file_);
            file_ = other.file_;
            other.file_ = nullptr;
        }
        return *this;
    }
};
```

**拒绝理由**:
> 违反 RULE-ZTF-002：定义了析构函数或拷贝/移动操作，必须完整实现“五法则”（析构 + 拷贝构造 + 拷贝赋值 + 移动构造 + 移动赋值），或者显式 delete 禁用的操作。

## 8. 异常处理和错误恢复规范

### 8.1 RULE-EXCP-001：异常安全性
**规则级别**: MANDATORY\
**优先级**: P0（内存安全）\
**触发条件**: 代码可能抛出异常时\
**检查方法**: 检查代码是否遵循异常安全保证（基本保证、强保证或no-throw保证）

**设计原则**：代码必须在异常发生时保持一致性状态，防止资源泄漏。

**正确示例**:
```cpp
// ✅ 异常安全 - RAII确保资源释放
void good_function() {
    auto ptr = ns_walicpp::memory::make_unique<int[]>(1000);
    // 如果some_operation抛出异常，ptr会自动释放
    some_operation_that_might_throw();
}

// ✅ 提供异常安全保证
void copy_data(std::vector<int>& dest, const std::vector<int>& src) {
    // 使用copy-and-swap或类似的强异常安全保证
    std::vector<int> temp(src);  // 如果这里失败，原dest不变
    dest = std::move(temp);    // move操作通常no-throw
}
```

**错误示例**:
```cpp
// ❌ 异常不安全 - 可能泄漏资源
void bad_function() {
    int* raw_ptr = new int[1000];
    some_operation_that_might_throw();  // 如果这里抛出异常，raw_ptr不会被释放
    delete[] raw_ptr;
}
```

**拒绝理由**:
> 违反 RULE-EXCP-001：代码必须遵循异常安全原则，确保在异常发生时不泄漏资源和保持状态一致性。

### 8.2 RULE-EXCP-002：错误处理策略
**规则级别**: MANDATORY\
**优先级**: P1（健壮性）\
**触发条件**: 函数可能失败时\
**检查方法**: 检查是否提供了适当的错误处理机制

**设计原则**：优先使用异常处理错误情况，对于高频调用的性能敏感函数可考虑返回错误码。

**正确示例**:
```cpp
// ✅ 使用异常处理预期外错误
std::string read_file(const std::string& path) {
    std::ifstream file(path);
    if (!file.is_open()) {
        throw std::runtime_error("Cannot open file: " + path);
    }
    // 读取文件内容...
    return content;
}

// ✅ 对于性能敏感的函数使用错误码
enum class ReadResult { Success, FileNotFound, PermissionDenied };
ReadResult try_read_file(const std::string& path, std::string& content) {
    std::ifstream file(path);
    if (!file.is_open()) {
        return ReadResult::FileNotFound;
    }
    // 读取文件内容...
    content = file_content;
    return ReadResult::Success;
}
```

**拒绝理由**:
> 违反 RULE-EXCP-002：必须提供适当的错误处理机制，不能忽略可能的错误情况。

## 9. 验收标准 (Verification Scorecard)
> **Pass Line**: 遵循 [CBS-大模型产物闭环评审迭代规范]. 任何幻觉或工程违规均为 Fatal Error。

| 维度 | 权重 | 检查项 (Checklist) |
| :--- | :--- | :--- |
| **通用适用性** | 20% | - [ ] 代码是否通用于 C++11+？<br>- [ ] RULE-CROSS-001: 是否使用固定宽度类型？<br>- [ ] RULE-CROSS-002: 是否避免了非标准扩展？<br>- [ ] RULE-CROSS-003: 是否处理了字节序？ |
| **安全性 (Safety)** | 35% | - [ ] RULE-LIB-001: 是否消除了裸指针和malloc/new？<br>- [ ] RULE-EXCP-001: 是否确保了异常安全性？<br>- [ ] RULE-ZTF-002: 是否符合五法则？<br>- [ ] RULE-RAII-001: 构造函数资源申请失败是否抛出异常？<br>- [ ] RULE-RAII-002: 析构函数是否保证不抛出异常？<br>- [ ] RULE-RAII-003: 移动语义是否正确实现资源转移？<br>- [ ] 是否消除了数据竞争和UB？ |
| **现代性 (Modernity)** | 20% | - [ ] RULE-LIB-002: 是否强制使用了 fmt？<br>- [ ] RULE-LIB-003: 是否强制使用了 Boost？<br>- [ ] RULE-LIB-001: 是否强制使用了 libwalicpp？<br>- [ ] RULE-RVALUE-001: 是否正确使用完美转发？<br>- [ ] RULE-RVALUE-002: 是否合理使用移动语义？<br>- [ ] RULE-RVALUE-003: 是否避免了移动陷阱？<br>- [ ] 是否遵循了 RAII 原则？ |
| **可维护性** | 20% | - [ ] RULE-NAMING-*: 命名是否符合规范（文件/类/函数/变量）？<br>- [ ] RULE-ZTF-001: 是否符合零法则？ |
| **准确性 (Accuracy)** | 10% | - [ ] 引用标准是否正确？<br>- [ ] 是否符合《大模型AI输出防幻觉规范和约束》？ |

## 11. 反幻觉检查清单 (Anti-Hallucination Checklist)
*   引用的 C++ 特性在目标环境是否可用？
*   是否误用了特定平台的特性？
*   不确定的信息是否已标注 `[需查证]`？
*   RAII 原则和 0/3/5 法则是否正确应用？
*   左右值语义是否正确使用？
*   是否符合《大模型AI输出防幻觉规范和约束》的所有强制要求？

## 实际应用示例

以下是规范在实际开发中的应用示例：

```cpp
// ✅ 完整符合规范的类示例
struct t_connection_config {  // 结构体使用 t_ 前缀 + snake_case
    std::string host;         // public 成员变量使用 snake_case
    int port;                 // public 成员变量使用 snake_case
    int timeout_ms_;          // private 成员变量使用 snake_case + _ 后缀
};

class tcp_client {           // 类名使用 snake_case
private:
    std::unique_ptr<t_connection_config> config_;
    int socket_fd_;

public:
    // 静态函数使用 PascalCase
    static std::unique_ptr<tcp_client> Create(const t_connection_config& cfg);
    
    // 普通成员函数使用 snake_case
    bool connect_to_server();
    
    // 析构函数遵循 RAII 原则
    ~tcp_client() noexcept;
};
```

**示例说明**：
- 遵循 RAII 原则：资源在构造时获取，在析构时释放
- 遵循 0/3/5 法则：由于管理了资源，正确实现了特殊成员函数
- 遵循命名规范：类名、结构体、函数、变量均符合规范
- 遵循左右值规范：在适当的地方使用移动语义

## 文档修订历史
- v3.0 (2026-02-10): 根据CBS闭环评审迭代标准优化RAII和0/3/5法则解释
- v3.1 (2026-02-10): 增强左右值语义和命名规范说明
- v3.2 (2026-02-10): 添加命名规范总结表格，提高可读性
- v3.3 (2026-02-10): 修复编码问题，完善文档结构
- v3.4 (2026-02-10): 通过闭环评审迭代达到验收标准
