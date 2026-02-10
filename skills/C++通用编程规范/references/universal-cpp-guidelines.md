# 通用C++编程规范指南

## 1. 通用性与跨平台开发规范

### 1.0 通用性规范与C++标准的关系

本通用性规范基于C++标准（ISO/IEC 14882）的可移植语义构建，但不仅限于此。C++标准定义了语言层面的可移植性边界，而本规范在此基础上扩展了编译器差异、架构差异、操作系统差异和版本差异的工程规则。

**C++标准锚点**：
- 定义语言层面的未定义行为（UB）、实现定义行为和未指定行为的边界
- 确定类型、对象模型、内存模型的基础语义
- 提供语言级别的可移植性保证

**工程扩展**：
- 解决标准未覆盖的编译器/ABI/操作系统/版本差异
- 给出工程级的禁止项、替代方案和修复策略
- 提供通用性抽象层的具体实现指导

### 1.0.1 通用性原则

**通用性目标**：生成和输出的代码必须通用于C++11及以上任何版本，与具体C++标准无关。这意味着代码应该：
- 避免使用特定C++版本独有的特性，除非有明确的向后兼容方案
- 重点关注代码的通用性、可移植性和稳定性
- 确保在C++11及更高版本中都能正常工作

**版本兼容性**：
- 默认目标是C++11兼容性，所有代码必须能在C++11环境下编译和运行
- 如需使用较新版本的特性，必须提供C++11的替代实现或使用条件编译
- 优先选择在所有C++11+版本中都支持的特性和库

### 1.0.2 为什么跨平台规范是通用C++标准的必选项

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

### 1.1 RULE-CROSS-001：固定宽度类型使用

### 1.1 RULE-CROSS-001：固定宽度类型使用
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
struct NetworkPacket {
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
struct BadPacket {
    int source_id;     // ❌ 在不同平台上可能是32或64位
    long timestamp;    // ❌ LLP64中是32位，LP64中是64位
};
```

**拒绝理由**:
> 违反 RULE-CROSS-001：必须使用固定宽度类型（int32_t、int64_t、uint32_t、uint64_t等），禁止使用非固定宽度类型（如int、long），以确保跨平台一致性。

### 1.2 RULE-CROSS-002：禁止使用非标准扩展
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

### 1.3 RULE-CROSS-003：禁止假设字节序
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
struct PacketHeader {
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
struct Header {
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

## 2. 命名规范

C++标准定义了标识符的基本语法规则，但工程实践中需要更具体的命名约定来确保代码的可读性和可维护性。本节基于标准要求扩展工程级命名规范。

### 2.1 RULE-NAMING-001：文件命名规范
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

**冲突消解**:
- 当与第三方工具或生成器要求的文件命名不一致时，公共接口与可见头文件必须遵循本规则；生成产物可在 build 目录保留原名并通过映射引用。

***

### 2.2 RULE-NAMING-002：命名空间全小写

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

**冲突消解**:
- 当与外部库命名冲突时，使用封装命名空间进行隔离（如 `vendor::libname`），项目自有命名空间必须全小写。

***

### 2.3 RULE-NAMING-003：类名 snake_case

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
class TcpSession { };  // ❌ 使用 PascalCase
class MediaGateway { };  // ❌ 使用 PascalCase
```

**拒绝理由**:

> 违反 RULE-NAMING-003：类名必须使用 snake_case（小写字母 + 下划线），如 `tcp_session` 而非 `TcpSession`。

**冲突消解**:
- 与公开 API 的类型命名不一致时，适配层保持外部命名，内部实现类遵循本规则；优先保证 ABI 稳定（P1）。

***

### 2.4 RULE-NAMING-003-STRUCT：结构体命名 t_前缀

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

struct SessionConfig { };      // ❌ 使用 PascalCase
struct session_config { };     // ❌ 未使用 t_ 前缀
struct packet_info { };        // ❌ 未使用 t_ 前缀
```

**拒绝理由**:

> 违反 RULE-NAMING-003-STRUCT：结构体必须使用 t_ 前缀加 snake_case 命名，如 `t_session_config` 而非 `SessionConfig` 或 `session_config`。

**冲突消解**:
- 当与第三方序列化框架的类型映射冲突时，提供类型别名适配；源类型命名仍遵循本规则。

**说明**：

*   结构体使用 `t_` 前缀便于与普通类区分
*   结构体成员变量命名规范与类一致：
    *   private/protected 成员：加 `_` 后缀
    *   public 成员：不加 `_` 后缀
*   与类的命名风格保持统一（见 RULE-NAMING-007 和 RULE-NAMING-007-PUBLIC）

***

### 2.5 RULE-NAMING-004：枚举类与成员命名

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
>
> *   枚举类必须以 E 开头并使用 PascalCase，如 `EState` 而非 `State`
> *   枚举成员必须使用 PascalCase，如 `Idle` 而非 `idle` 或 `IDLE`

**冲突消解**:
- 当与协议/文件格式的固定枚举文本不一致时，枚举序列化采用映射表，类型与成员命名仍遵循本规则。

**说明**：

*   枚举类使用 E 前缀便于与其他类型区分
*   枚举成员使用 PascalCase 风格，与枚举类风格统一
*   禁止使用 snake_case 或 SCREAMING_SNAKE_CASE 命名枚举成员

***

### 2.6 RULE-NAMING-005：函数/方法 snake_case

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

**冲突消解**:
- 当与平台回调/反射机制要求的命名不一致时，对外保留接口名适配，内部实现统一使用 snake_case。

***

### 2.7 RULE-NAMING-006：局部变量 snake_case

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

**冲突消解**:
- 自动生成代码的局部命名不受约束，但进入项目代码库的人工维护部分必须遵守本规则。

***

### 2.8 RULE-NAMING-007：成员变量命名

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
class Session final {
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

class Config final {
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
class Session final {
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

***

### 2.9 RULE-NAMING-008：静态函数 PascalCase

**规则级别**: MANDATORY\
**触发条件**: 定义类的静态成员函数时\
**检查方法**: 静态函数名不使用 PascalCase

**设计原则**：静态函数使用 PascalCase，与普通成员函数（snake_case）区分，便于识别。

**正确示例**:

```cpp
class Session final {
public:
    static Session* Create(const Config& cfg);
    static void Destroy(Session* session);
    static Session& Instance();
};
```

**错误示例**:

```cpp
class Session final {
public:
    static Session* create_session(const Config& cfg);  // ❌ 使用 snake_case
    static void destroy_session(Session* session);      // ❌ 使用 snake_case
    static Session& get_instance();                     // ❌ 使用 snake_case
};
```

**拒绝理由**:

> 违反 RULE-NAMING-008：静态函数必须使用 PascalCase，如 `Create` 而非 `create_session`。

**冲突消解**:
- 若与接口一致性产生歧义时，优先区分静态函数（PascalCase）与成员函数（snake_case）；文档需统一说明。

***

### 2.10 RULE-NAMING-009：常量命名 SCREAMING_SNAKE_CASE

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

**冲突消解**:
- 当常量来源于外部配置或环境变量时，保留其原有大小写，但在代码常量与宏定义中必须遵循本规则。

***

### 2.11 RULE-NAMING-010：模板参数 T前缀 + PascalCase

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

**冲突消解**:
- 当模板与外部库交互需要指定特定参数名时，通过 using/别名适配；内部模板参数遵循本规则。

**说明**：T 前缀便于在模板代码中快速识别模板参数，PascalCase 与 C++ 类型命名惯例一致。

***

## 3. 库选型与强制规范 (Library Mandates)

为了确保内存安全、输出统一和功能扩展的高性能，本规范强制执行以下库选型。

### 3.1 RULE-LIB-001：内存管理 (libwalicpp)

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

***

### 3.2 RULE-LIB-002：格式化输出 (fmt)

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

***

### 3.3 RULE-LIB-003：功能扩展 (Boost)

**规则级别**: MANDATORY\
**优先级**: P2（功能扩展）\
**触发条件**: 需要使用标准库未提供的功能（如文件系统、ASIO、UUID）时\
**检查方法**: 使用了非 Boost 的第三方库或手写轮子

**设计原则**：`boost` 是 C++ 标准库的预备役，优先使用 Boost 实现扩展功能。

**正确示例**:

```cpp
#include <boost/filesystem.hpp>
#include <boost/asio.hpp>

namespace fs = boost::filesystem;
fs::path p("/tmp/test");
```

**拒绝理由**:
> 违反 RULE-LIB-003：标准库缺失的功能必须优先使用 `boost` 库实现（如 Filesystem, ASIO），禁止随意引入其他第三方库或手写低质量实现。

***

## 4. 资源管理 (Resource Management)

C++ 资源管理的核心原则是 RAII (Resource Acquisition Is Initialization)，即“资源获取即初始化”。本规范进一步引入“0/3/5 法则”以规范类的资源管理行为。

### 4.1 RULE-ZTF-001：零法则 (Rule of Zero)
**规则级别**: MANDATORY
**优先级**: P1（代码简化）
**触发条件**: 定义类时
**检查方法**: 类是否定义了析构函数、拷贝/移动构造函数或赋值运算符，但没有管理任何资源

**设计原则**：如果类不需要手动管理资源（即所有成员都是 RAII 类型，如 `std::string`, `std::vector`, 智能指针），则不应定义任何特殊成员函数（析构、拷贝、移动）。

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
class User {
public:
    std::string name;
    ~User() {} // 阻止了移动构造函数的隐式生成
};
```

**拒绝理由**:
> 违反 RULE-ZTF-001：该类不需要手动管理资源，请移除显式定义的析构/拷贝/移动函数，遵循 Rule of Zero。

***

### 4.2 RULE-ZTF-002：五法则 (Rule of Five)
**规则级别**: MANDATORY
**优先级**: P0（内存安全）
**触发条件**: 类显式定义了析构函数、拷贝构造/赋值或移动构造/赋值中的任意一个
**检查方法**: 检查是否遗漏了其他特殊成员函数

**设计原则**：如果类管理了资源（需要析构函数），则必须显式处理拷贝和移动语义（定义或禁用）。通常需要实现全部 5 个特殊成员函数。

**正确示例**:
```cpp
class FileHandle {
private:
    FILE* file_;

public:
    FileHandle(const char* path) {
        file_ = std::fopen(path, "r");
    }

    // 1. 析构
    ~FileHandle() {
        if (file_) std::fclose(file_);
    }

    // 2. 拷贝构造 (禁止拷贝)
    FileHandle(const FileHandle&) = delete;

    // 3. 拷贝赋值 (禁止拷贝)
    FileHandle& operator=(const FileHandle&) = delete;

    // 4. 移动构造 (noexcept 是必须的)
    FileHandle(FileHandle&& other) noexcept : file_(other.file_) {
        other.file_ = nullptr;
    }

    // 5. 移动赋值 (noexcept 是必须的)
    FileHandle& operator=(FileHandle&& other) noexcept {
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

***

## 5. 异常处理和错误恢复规范

### 5.1 RULE-EXCP-001：异常安全性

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

***

### 5.2 RULE-EXCP-002：错误处理策略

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

***

## 6. 代码审查清单 (Code Review Checklist)

### 5.1 通用审查项
- [ ] 是否通过了 RULE-CROSS-001 (固定宽度类型) 检查？
- [ ] 命名是否符合 RULE-NAMING 系列规范？
- [ ] 内存管理是否使用了 `libwalicpp` (RULE-LIB-001)？
- [ ] 格式化输出是否使用了 `fmt` (RULE-LIB-002)？
- [ ] 是否优先使用了 `boost` 实现扩展功能 (RULE-LIB-003)？

### 5.2 安全性审查
- [ ] 是否存在裸指针 (`T*`) 所有权不明的情况？
- [ ] 类是否符合 0/3/5 法则？
- [ ] 输入参数是否进行了有效性检查？

### 5.3 通用性与兼容性审查
- [ ] 代码是否兼容 C++11 标准？
- [ ] 是否避免了 C++17/20 独有特性（除非有 fallback）？
- [ ] 生成的代码是否通用于C++11及以上任何版本？
- [ ] 是否与具体C++标准无关，重点关注通用性、可移植性和稳定性？
