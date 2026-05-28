---
tags: ['srs', 'streaming', 'server']
---

﻿# SRS llhttp解析器与HTTP栈

> **版本**: v2.0  
> **更新日期**: 2026-04-21  
> **适用版本**: SRS 最新版  
> **相关源码**: src/protocol/srs_protocol_http_stack_llhttp.hpp, src/protocol/srs_protocol_http_stack.hpp

---

## 1. llhttp概述

### 1.1 什么是llhttp

**llhttp** 是Node.js使用的HTTP解析器，SRS将其集成用于HTTP协议解析：
- **高性能**: 纯C实现，无内存分配
- **无依赖**: 仅依赖标准C库
- **MIT许可**: 开源友好
- **版本**: 9.3.0

### 1.2 SRS中的llhttp集成

SRS通过以下文件集成llhttp：
- `srs_protocol_http_stack_llhttp.hpp` - llhttp核心头文件
- `srs_protocol_http_stack_llhttpapi.hpp` - API封装（仅包含头文件）
- `srs_protocol_http_stack_llhttpadapter.hpp` - 适配器封装（仅包含头文件）
- `srs_protocol_http_stack_llhttphttp.hpp` - HTTP封装（仅包含头文件）

---

## 2. llhttp核心数据结构

### 2.1 llhttp__internal_t - 内部状态结构

**定义** (srs_protocol_http_stack_llhttp.hpp):

```cpp
typedef struct llhttp__internal_s llhttp__internal_t;
struct llhttp__internal_s {
    int32_t _index;                    // 解析器状态索引
    void *_span_pos0;                  // 跨度位置
    void *_span_cb0;                   // 跨度回调
    int32_t error;                     // 错误码
    const char *reason;                // 错误原因
    const char *error_pos;             // 错误位置
    void *data;                        // 用户数据指针
    void *_current;                    // 当前解析位置
    uint64_t content_length;           // Content-Length
    uint8_t type;                      // 消息类型
    uint8_t method;                    // HTTP方法
    uint8_t http_major;                // HTTP主版本
    uint8_t http_minor;                // HTTP次版本
    uint8_t header_state;              // 头部解析状态
    uint16_t lenient_flags;            // 宽松模式标志
    uint8_t upgrade;                   // 升级标志
    uint8_t finish;                    // 完成标志
    uint16_t flags;                    // 标志位
    uint16_t status_code;              // 状态码
    uint8_t initial_message_completed; // 初始消息完成
    void *settings;                    // 设置指针
};
```

### 2.2 llhttp_errno - 错误码枚举

```cpp
enum llhttp_errno {
    HPE_OK = 0,                              // 成功
    HPE_INTERNAL = 1,                        // 内部错误
    HPE_STRICT = 2,                          // 严格模式错误
    HPE_LF_EXPECTED = 3,                     // 期望LF
    HPE_UNEXPECTED_CONTENT_LENGTH = 4,       // 意外的Content-Length
    HPE_CLOSED_CONNECTION = 5,               // 连接已关闭
    HPE_INVALID_METHOD = 6,                  // 无效方法
    HPE_INVALID_URL = 7,                     // 无效URL
    HPE_INVALID_CONSTANT = 8,                // 无效常量
    HPE_INVALID_VERSION = 9,                 // 无效版本
    HPE_INVALID_HEADER_TOKEN = 10,           // 无效头部令牌
    HPE_INVALID_CONTENT_LENGTH = 11,         // 无效Content-Length
    HPE_INVALID_CHUNK_SIZE = 12,             // 无效Chunk大小
    HPE_INVALID_STATUS = 13,                 // 无效状态码
    HPE_INVALID_EOF_STATE = 14,              // 无效EOF状态
    HPE_INVALID_TRANSFER_ENCODING = 15,      // 无效Transfer-Encoding
    HPE_CB_MESSAGE_BEGIN = 16,               // 消息开始回调
    HPE_CB_HEADERS_COMPLETE = 17,            // 头部完成回调
    HPE_CB_MESSAGE_COMPLETE = 18,            // 消息完成回调
    HPE_CB_CHUNK_HEADER = 19,                // Chunk头部回调
    HPE_CB_CHUNK_COMPLETE = 20,              // Chunk完成回调
    HPE_PAUSED = 21,                         // 暂停
    HPE_PAUSED_UPGRADE = 22,                 // 暂停升级
    HPE_PAUSED_H2_UPGRADE = 23,              // 暂停HTTP/2升级
    HPE_USER = 24,                           // 用户错误
    HPE_CR_EXPECTED = 25,                    // 期望CR
    HPE_CB_URL_COMPLETE = 26,                // URL完成回调
    HPE_CB_STATUS_COMPLETE = 27,             // 状态完成回调
    HPE_CB_HEADER_FIELD_COMPLETE = 28,       // 头部字段完成回调
    HPE_CB_HEADER_VALUE_COMPLETE = 29,       // 头部值完成回调
    HPE_UNEXPECTED_SPACE = 30,               // 意外空格
    HPE_CB_RESET = 31,                       // 重置回调
    HPE_CB_METHOD_COMPLETE = 32,             // 方法完成回调
    HPE_CB_VERSION_COMPLETE = 33,            // 版本完成回调
    HPE_CB_CHUNK_EXTENSION_NAME_COMPLETE = 34,  // Chunk扩展名完成
    HPE_CB_CHUNK_EXTENSION_VALUE_COMPLETE = 35, // Chunk扩展值完成
    HPE_CB_PROTOCOL_COMPLETE = 38            // 协议完成回调
};
```

### 2.3 llhttp_flags - 标志位

```cpp
enum llhttp_flags {
    F_CONNECTION_KEEP_ALIVE = 0x1,           // Keep-Alive连接
    F_CONNECTION_CLOSE = 0x2,                // 关闭连接
    F_CONNECTION_UPGRADE = 0x4,              // 升级连接
    F_CHUNKED = 0x8,                         // Chunked编码
    F_UPGRADE = 0x10,                        // 升级
    F_CONTENT_LENGTH = 0x20,                 // Content-Length
    F_SKIPBODY = 0x40,                       // 跳过Body
    F_TRAILING = 0x80,                       // Trailing头部
    F_TRANSFER_ENCODING = 0x200,             // Transfer-Encoding
    F_CONTENT_CONNECTION = 0x400,            // Content-Connection
};
```

### 2.4 llhttp_type - 消息类型

```cpp
enum llhttp_type {
    HTTP_REQUEST = 0,                        // HTTP请求
    HTTP_RESPONSE = 1,                       // HTTP响应
    HTTP_BOTH = 2                            // 两者皆可
};
```

### 2.5 llhttp_method - HTTP方法

```cpp
enum llhttp_method {
    HTTP_DELETE = 0,                         // DELETE
    HTTP_GET = 1,                            // GET
    HTTP_HEAD = 2,                           // HEAD
    HTTP_POST = 3,                           // POST
    HTTP_PUT = 4,                            // PUT
    HTTP_CONNECT = 5,                        // CONNECT
    HTTP_OPTIONS = 6,                        // OPTIONS
    HTTP_TRACE = 7,                          // TRACE
    HTTP_COPY = 8,                           // COPY
    HTTP_LOCK = 9,                           // LOCK
    HTTP_MKCOL = 10,                         // MKCOL
    HTTP_MOVE = 11,                          // MOVE
    HTTP_PROPFIND = 12,                      // PROPFIND
    HTTP_PROPPATCH = 13,                     // PROPPATCH
    HTTP_SEARCH = 14,                        // SEARCH
    HTTP_UNLOCK = 15,                        // UNLOCK
    HTTP_BIND = 16,                          // BIND
    HTTP_REBIND = 17,                        // REBIND
    HTTP_UNBIND = 18,                        // UNBIND
    HTTP_ACL = 19,                           // ACL
    HTTP_REPORT = 20,                        // REPORT
    HTTP_MKACTIVITY = 21,                    // MKACTIVITY
    HTTP_CHECKOUT = 22,                      // CHECKOUT
    HTTP_MERGE = 23,                         // MERGE
    HTTP_MSEARCH = 24,                       // M-SEARCH
    HTTP_NOTIFY = 25,                        // NOTIFY
    HTTP_SUBSCRIBE = 26,                     // SUBSCRIBE
    HTTP_UNSUBSCRIBE = 27,                   // UNSUBSCRIBE
    HTTP_PATCH = 28,                         // PATCH
    HTTP_PURGE = 29,                         // PURGE
    HTTP_MKCALENDAR = 30,                    // MKCALENDAR
    HTTP_LINK = 31,                          // LINK
    HTTP_UNLINK = 32,                        // UNLINK
    HTTP_SOURCE = 33,                        // SOURCE
    HTTP_PRI = 34,                           // PRI
    HTTP_DESCRIBE = 35,                      // DESCRIBE (RTSP)
    HTTP_ANNOUNCE = 36,                      // ANNOUNCE (RTSP)
    HTTP_SETUP = 37,                         // SETUP (RTSP)
    HTTP_PLAY = 38,                          // PLAY (RTSP)
    HTTP_PAUSE = 39,                         // PAUSE (RTSP)
    HTTP_TEARDOWN = 40,                      // TEARDOWN (RTSP)
    HTTP_GET_PARAMETER = 41,                 // GET_PARAMETER (RTSP)
    HTTP_SET_PARAMETER = 42,                 // SET_PARAMETER (RTSP)
    HTTP_REDIRECT = 43,                      // REDIRECT (RTSP)
    HTTP_RECORD = 44                         // RECORD (RTSP)
};
```

---

## 2.5 llhttp适配器、API与HTTP封装

### 2.5.1 概述

llhttp 在 SRS 中以三个额外文件组织，分别处理不同的封装需求：

| 文件 | 大小 | 作用 |
|------|------|------|
| `srs_protocol_http_stack_llhttpadapter.cpp/h` | ~8KB | 内部回调 ↔ 公开API 的桥接函数 |
| `srs_protocol_http_stack_llhttpapi.cpp/h` | ~20KB | llhttp 公开 API 封装 |
| `srs_protocol_http_stack_llhttphttp.cpp/h` | ~10KB | HTTP 语义封装 |

> 备注：这三个 .hpp 文件仅包含头文件声明，.cpp 中包含实际实现。

### 2.5.2 srs_protocol_http_stack_llhttpadapter - 适配器桥接

**问题**：llhttp 内部使用 `llhttp__internal_t*` 结构，但公开 API 使用 `llhttp_t*`。

**解决方案**：通过适配器函数进行类型转换桥接：

```cpp
// src/protocol/srs_protocol_http_stack_llhttpadapter.cpp

// 内部回调签名
int llhttp__on_message_begin(llhttp__internal_t* s, const unsigned char* p, const unsigned char* endp);

// 公开 API 签名
extern int llhttp__on_message_begin(llhttp_t* s, const char* p, const char* endp);

// 桥接函数：将 internal 指针转换为 public 指针
int llhttp__on_message_begin(llhttp__internal_t* s, const unsigned char* p, const unsigned char* endp)
{
    return llhttp__on_message_begin((llhttp_t*)s, (const char*)p, (const char*)endp);
}
```

**桥接的回调函数列表**：

| 内部回调 | 公开API | 事件 |
|----------|---------|------|
| `llhttp__on_message_begin` | `llhttp__on_message_begin` | 消息开始 |
| `llhttp__on_protocol` | `llhttp__on_protocol` | 协议版本 |
| `llhttp__on_url` | `llhttp__on_url` | URL |
| `llhttp__on_status` | `llhttp__on_status` | 状态行 |
| `llhttp__on_method` | `llhttp__on_method` | 请求方法 |
| `llhttp__on_version` | `llhttp__on_version` | HTTP版本 |
| `llhttp__on_header_field` | `llhttp__on_header_field` | Header 字段 |
| `llhttp__on_header_value` | `llhttp__on_header_value` | Header 值 |
| `llhttp__on_chunk_extension_name` | `llhttp__on_chunk_extension_name` | Chunk 扩展名 |
| `llhttp__on_chunk_extension_value` | `llhttp__on_chunk_extension_value` | Chunk 扩展值 |

> 源码依据: src/protocol/srs_protocol_http_stack_llhttpadapter.cpp

### 2.5.3 srs_protocol_http_stack_llhttpapi - API 封装

**作用**：提供 llhttp 的公开 API 实现，包含：
- `llhttp__internal_execute()` — 核心解析执行函数
- `llhttp_settings` 初始化
- 各种类型转换 (如 `parser->type` → `llhttp_type_t`)

**编译兼容性处理**：

```cpp
// src/protocol/srs_protocol_http_stack_llhttpapi.cpp

// 问题：g++ 编译器严格检查类型转换
// llhttp 源码中直接使用 parser->type，但 g++ 需要强制转换

// 原始代码 (无法编译):
// llhttp_type_t type = parser->type;

// 修正后 (g++ 可编译):
llhttp_type_t type = (llhttp_type_t)parser->type;

// 原始代码:
// const llhttp_settings_t* settings = parser->settings;

// 修正后:
const llhttp_settings_t* settings = (const llhttp_settings_t*)parser->settings;

// 原始代码:
// return llhttp__internal_execute(parser, data, data + len);

// 修正后:
return (llhttp_errno_t)llhttp__internal_execute(parser, data, data + len);
```

**文件来源**：`src/native/api.c` (llhttp 官方代码)

> 源码依据: src/protocol/srs_protocol_http_stack_llhttpapi.cpp

### 2.5.4 srs_protocol_http_stack_llhttphttp - HTTP 语义封装

**作用**：提供 HTTP 语义相关的辅助函数：

```cpp
// src/protocol/srs_protocol_http_stack_llhttphttp.cpp

// 判断消息是否需要 EOF
int llhttp_message_needs_eof(const llhttp_t* parser);

// 判断连接是否应保持活跃
int llhttp_should_keep_alive(const llhttp_t* parser);

// headers 处理前回调
int llhttp__before_headers_complete(llhttp_t* parser, const char* p, const char* endp);

// headers 处理后回调 (返回值决定 body 类型)
// 0 - 无 body
// 2 - chunk_size_start
// 3 - body_identity
// 4 - body_identity_eof (content-length)
// 5 - 无效的 transfer-encoding
int llhttp__after_headers_complete(llhttp_t* parser, const char* p, const char* endp);
```

**文件来源**：`src/native/http.c` (llhttp 官方代码)

> 源码依据: src/protocol/srs_protocol_http_stack_llhttphttp.cpp

### 2.5.5 整体调用关系

```
应用程序 (SrsHttpConn)
  │
  ├─ llhttp_parse() 调用
  │    │
  │    ├─ llhttp__internal_execute()  ← srs_protocol_http_stack_llhttpapi.cpp
  │    │
  │    ├─ 内部回调 (llhttp__internal_t*)
  │    │    └─ 适配器桥接
  │    │         └─ 公开API回调 (llhttp_t*)  ← srs_protocol_http_stack_llhttpadapter.cpp
  │    │
  │    └─ HTTP辅助函数
  │         ├─ llhttp_message_needs_eof()    ← srs_protocol_http_stack_llhttphttp.cpp
  │         └─ llhttp__after_headers_complete()
  │
  └─ SrsHttpParser 封装
       └─ srs_protocol_http_stack.cpp
```

---

## 3. llhttp回调设置

### 3.1 llhttp_settings_t - 回调设置结构

```cpp
typedef struct llhttp_settings_s llhttp_settings_t;
struct llhttp_settings_s {
    // 消息开始回调
    llhttp_cb on_message_begin;
    // URL回调
    llhttp_data_cb on_url;
    // 状态回调
    llhttp_data_cb on_status;
    // 头部字段回调
    llhttp_data_cb on_header_field;
    // 头部值回调
    llhttp_data_cb on_header_value;
    // 头部完成回调
    llhttp_cb on_headers_complete;
    // Body回调
    llhttp_data_cb on_body;
    // 消息完成回调
    llhttp_cb on_message_complete;
    // Chunk头部回调
    llhttp_cb on_chunk_header;
    // Chunk完成回调
    llhttp_cb on_chunk_complete;
    // URL完成回调
    llhttp_cb on_url_complete;
    // 状态完成回调
    llhttp_cb on_status_complete;
    // 头部字段完成回调
    llhttp_cb on_header_field_complete;
    // 头部值完成回调
    llhttp_cb on_header_value_complete;
    // Chunk扩展名完成回调
    llhttp_cb on_chunk_extension_name_complete;
    // Chunk扩展值完成回调
    llhttp_cb on_chunk_extension_value_complete;
    // 重置回调
    llhttp_cb on_reset;
    // 方法完成回调
    llhttp_cb on_method_complete;
    // 版本完成回调
    llhttp_cb on_version_complete;
    // 协议完成回调
    llhttp_cb on_protocol_complete;
};
```

### 3.2 回调函数类型

```cpp
// 简单回调（无数据）
typedef int (*llhttp_cb)(llhttp_t*);

// 数据回调（有数据）
typedef int (*llhttp_data_cb)(llhttp_t*, const char *at, size_t length);
```

---

## 4. llhttp API函数

### 4.1 初始化函数

```cpp
// 初始化解析器
void llhttp_init(llhttp_t* parser, llhttp_type_t type, 
                 const llhttp_settings_t* settings);

// 重置解析器
void llhttp_reset(llhttp_t* parser);

// 初始化设置
void llhttp_settings_init(llhttp_settings_t* settings);
```

### 4.2 解析函数

```cpp
// 执行解析
llhttp_errno_t llhttp_execute(llhttp_t* parser, const char* data, size_t len);

// 完成解析（通知解析器数据结束）
llhttp_errno_t llhttp_finish(llhttp_t* parser);

// 暂停解析
void llhttp_pause(llhttp_t* parser);

// 恢复解析
void llhttp_resume(llhttp_t* parser);

// 恢复升级后的解析
void llhttp_resume_after_upgrade(llhttp_t* parser);
```

### 4.3 状态查询函数

```cpp
// 获取错误码
llhttp_errno_t llhttp_get_errno(const llhttp_t* parser);

// 获取错误原因
const char* llhttp_get_error_reason(const llhttp_t* parser);

// 设置错误原因
void llhttp_set_error_reason(llhttp_t* parser, const char* reason);

// 获取错误位置
const char* llhttp_get_error_pos(const llhttp_t* parser);

// 获取方法名
const char* llhttp_method_name(llhttp_method_t method);

// 获取状态码
uint8_t llhttp_status_code(const llhttp_t* parser);

// 获取方法
uint8_t llhttp_method(const llhttp_t* parser);

// 检查是否应保持连接
uint8_t llhttp_should_keep_alive(const llhttp_t* parser);

// 检查消息是否完成
uint8_t llhttp_message_needs_eof(const llhttp_t* parser);
```

### 4.4 配置函数

```cpp
// 设置宽松头部
void llhttp_set_lenient_headers(llhttp_t* parser, int enabled);

// 设置宽松块大小
void llhttp_set_lenient_chunked_length(llhttp_t* parser, int enabled);

// 设置保持alive
void llhttp_set_lenient_keep_alive(llhttp_t* parser, int enabled);

// 设置升级数据
void llhttp_set_lenient_transfer_encoding(llhttp_t* parser, int enabled);

// 设置可选CRLF
void llhttp_set_lenient_optional_cr_before_lf(llhttp_t* parser, int enabled);

// 设置可选空格
void llhttp_set_lenient_optional_crlf_after_chunk(llhttp_t* parser, int enabled);
```

---

## 5. SRS中的HTTP栈使用

### 5.1 SrsHttpParser - SRS HTTP解析器

SRS在`srs_protocol_http_stack.hpp`中封装了llhttp：

```cpp
class SrsHttpParser
{
private:
    llhttp_t parser_;                      // llhttp解析器
    llhttp_settings_t settings_;           // 回调设置
    
public:
    SrsHttpParser();
    virtual ~SrsHttpParser();
    
public:
    // 初始化解析器
    virtual srs_error_t initialize(enum llhttp_type type);
    // 解析数据
    virtual srs_error_t parse(const char* data, int size);
    // 获取解析状态
    virtual bool is_done();
};
```

### 5.2 使用示例

```cpp
// 定义回调函数
int on_message_begin(llhttp_t* parser) {
    srs_trace("HTTP message begin");
    return 0;
}

int on_url(llhttp_t* parser, const char* at, size_t length) {
    std::string url(at, length);
    srs_trace("URL: %s", url.c_str());
    return 0;
}

int on_header_field(llhttp_t* parser, const char* at, size_t length) {
    std::string field(at, length);
    srs_trace("Header field: %s", field.c_str());
    return 0;
}

int on_header_value(llhttp_t* parser, const char* at, size_t length) {
    std::string value(at, length);
    srs_trace("Header value: %s", value.c_str());
    return 0;
}

int on_headers_complete(llhttp_t* parser) {
    srs_trace("Headers complete");
    return 0;
}

int on_body(llhttp_t* parser, const char* at, size_t length) {
    srs_trace("Body: %zu bytes", length);
    return 0;
}

int on_message_complete(llhttp_t* parser) {
    srs_trace("Message complete");
    return 0;
}

// 使用llhttp解析HTTP请求
void parse_http_request(const char* data, size_t len) {
    llhttp_t parser;
    llhttp_settings_t settings;
    
    // 初始化设置
    llhttp_settings_init(&settings);
    settings.on_message_begin = on_message_begin;
    settings.on_url = on_url;
    settings.on_header_field = on_header_field;
    settings.on_header_value = on_header_value;
    settings.on_headers_complete = on_headers_complete;
    settings.on_body = on_body;
    settings.on_message_complete = on_message_complete;
    
    // 初始化解析器
    llhttp_init(&parser, HTTP_REQUEST, &settings);
    
    // 执行解析
    enum llhttp_errno err = llhttp_execute(&parser, data, len);
    if (err != HPE_OK) {
        srs_error("Parse error: %s %s", 
                  llhttp_errno_name(err),
                  parser.reason);
    }
    
    // 完成解析
    err = llhttp_finish(&parser);
    if (err != HPE_OK) {
        srs_error("Finish error: %s", llhttp_errno_name(err));
    }
}
```

---

## 6. llhttp性能特点

### 6.1 性能优势

| 特性 | 说明 |
|------|------|
| **零内存分配** | 解析过程中不进行内存分配 |
| **纯C实现** | 无C++开销，编译器优化友好 |
| **状态机驱动** | 高效的状态机解析 |
| **回调机制** | 事件驱动，按需处理 |

### 6.2 与http-parser对比

| 特性 | llhttp | http-parser |
|------|--------|-------------|
| 语言 | C | C |
| 内存分配 | 无 | 无 |
| 性能 | 更高 | 高 |
| 维护 | 活跃 | 停止维护 |
| 协议支持 | HTTP/1.1 + RTSP | HTTP/1.1 |

---

## 7. 总结

### 7.1 llhttp特点

| 特性 | 说明 |
|------|------|
| **高性能** | 零内存分配，纯C实现 |
| **易集成** | 单头文件，无依赖 |
| **协议支持** | HTTP/1.1 + WebSocket + RTSP |
| **回调驱动** | 事件驱动解析 |

### 7.2 关键数据结构

| 名称 | 类型 | 职责 |
|------|------|------|
| llhttp_t | 结构体 | 解析器状态 |
| llhttp_settings_t | 结构体 | 回调设置 |
| llhttp_errno | 枚举 | 错误码 |
| llhttp_method | 枚举 | HTTP方法 |
| llhttp_type | 枚举 | 消息类型 |

### 7.3 源码对应

| 功能 | 源码文件 |
|------|---------|
| llhttp核心 | src/protocol/srs_protocol_http_stack_llhttp.hpp |
| llhttp API | src/protocol/srs_protocol_http_stack_llhttpapi.hpp |
| llhttp适配器 | src/protocol/srs_protocol_http_stack_llhttpadapter.hpp |
| llhttp HTTP | src/protocol/srs_protocol_http_stack_llhttphttp.hpp |
| SRS HTTP栈 | src/protocol/srs_protocol_http_stack.hpp |

---

**文档版本**: v1.0  
**更新日期**: 2026-04-20  
**维护者**: SRS 学习文档项目组
