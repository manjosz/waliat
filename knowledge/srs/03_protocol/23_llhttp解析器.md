---
tags: ['srs', 'streaming', 'server']
---

# 66 llhttp解析器

> 对应源码：`src/protocol/srs_protocol_http_stack_llhttp.hpp`

## 1. 模块概述

集成 llhttp 高性能 HTTP 解析器到 SRS，提供 HTTP 请求/响应解析能力。

## 2. llhttp 简介

**llhttp** 是 Node.js 官方使用的高性能 HTTP 解析库，具有以下特点：
- 纯 C 实现，性能优异
- 支持 HTTP/1.0、HTTP/1.1
- 支持请求和响应解析
- 事件驱动回调机制
- MIT 许可证

**版本**：9.3.0

## 3. 核心数据结构

### llhttp_t（解析器状态）

```cpp
typedef struct llhttp__internal_s {
    int32_t _index;           // 当前解析状态索引
    void *_span_pos0;         // span位置
    void *_span_cb0;          // span回调
    int32_t error;            // 错误码
    const char *reason;       // 错误原因
    const char *error_pos;    // 错误位置
    void *data;               // 用户数据
    void *_current;           // 当前解析位置
    uint64_t content_length;  // Content-Length
    uint8_t type;             // HTTP类型（REQUEST/RESPONSE/BOTH）
    uint8_t method;           // HTTP方法
    uint8_t http_major;       // HTTP主版本
    uint8_t http_minor;       // HTTP次版本
    uint8_t header_state;     // 头部解析状态
    uint16_t lenient_flags;   // 宽松模式标志
    uint8_t upgrade;          // 是否升级协议
    uint8_t finish;           // 完成状态
    uint16_t flags;           // 解析标志
    uint16_t status_code;     // HTTP状态码
    uint8_t initial_message_completed;  // 初始消息是否完成
    void *settings;           // 回调设置
} llhttp_t;
```

### llhttp_settings_t（回调设置）

```cpp
struct llhttp_settings_s {
    llhttp_cb on_message_begin;        // 消息开始
    llhttp_data_cb on_protocol;        // 协议解析
    llhttp_data_cb on_url;             // URL解析
    llhttp_data_cb on_status;          // 状态行解析
    llhttp_data_cb on_method;          // 方法解析
    llhttp_data_cb on_version;         // 版本解析
    llhttp_data_cb on_header_field;     // 头部字段
    llhttp_data_cb on_header_value;    // 头部值
    llhttp_data_cb on_chunk_extension_name;      // chunk扩展名
    llhttp_data_cb on_chunk_extension_value;    // chunk扩展值
    llhttp_cb on_headers_complete;     // 头部完成
    llhttp_data_cb on_body;            // 体数据
    llhttp_cb on_message_complete;     // 消息完成
    llhttp_cb on_protocol_complete;    // 协议完成
    llhttp_cb on_url_complete;         // URL完成
    llhttp_cb on_status_complete;      // 状态完成
    llhttp_cb on_method_complete;      // 方法完成
    llhttp_cb on_version_complete;     // 版本完成
    llhttp_cb on_header_field_complete;      // 头部字段完成
    llhttp_cb on_header_value_complete;      // 头部值完成
    llhttp_cb on_chunk_extension_name_complete;   // chunk扩展名完成
    llhttp_cb on_chunk_extension_value_complete; // chunk扩展值完成
    llhttp_cb on_chunk_header;         // chunk头部
    llhttp_cb on_chunk_complete;       // chunk完成
    llhttp_cb on_reset;                // 重置
};
```

## 4. HTTP 方法枚举

```cpp
enum llhttp_method {
    HTTP_DELETE = 0,
    HTTP_GET = 1,
    HTTP_HEAD = 2,
    HTTP_POST = 3,
    HTTP_PUT = 4,
    HTTP_CONNECT = 5,
    HTTP_OPTIONS = 6,
    HTTP_TRACE = 7,
    // ... 支持多种扩展方法
    HTTP_PLAY = 38,      // RTSP扩展
    HTTP_PAUSE = 39,     // RTSP扩展
    HTTP_TEARDOWN = 40,  // RTSP扩展
};
```

## 5. 核心 API

```cpp
// 初始化解析器
void llhttp_init(llhttp_t *parser, llhttp_type_t type, const llhttp_settings_t *settings);

// 执行解析
llhttp_errno_t llhttp_execute(llhttp_t *parser, const char *data, size_t len);

// 完成解析（EOF处理）
llhttp_errno_t llhttp_finish(llhttp_t *parser);

// 重置解析器
void llhttp_reset(llhttp_t *parser);

// 暂停/恢复解析
void llhttp_pause(llhttp_t *parser);
void llhttp_resume(llhttp_t *parser);

// 获取解析器信息
uint8_t llhttp_get_method(llhttp_t *parser);
int llhttp_get_status_code(llhttp_t *parser);
uint8_t llhttp_get_http_major(llhttp_t *parser);
uint8_t llhttp_get_http_minor(llhttp_t *parser);

// 错误处理
llhttp_errno_t llhttp_get_errno(const llhttp_t *parser);
const char *llhttp_get_error_reason(const llhttp_t *parser);
```

## 6. 解析流程

```
┌──────────────────────────────────────────────────────────┐
│                    HTTP 解析流程                        │
├──────────────────────────────────────────────────────────┤
│                                                        │
│  llhttp_init()                                          │
│       │                                                 │
│       ▼                                                 │
│  llhttp_execute(data, len)                              │
│       │                                                 │
│       ├──► on_message_begin()                           │
│       │         │                                       │
│       │         ├──► on_method() → on_method_complete() │
│       │         ├──► on_url()    → on_url_complete()    │
│       │         └──► on_version() → on_version_complete()│
│       │                                                 │
│       ├──► on_header_field() → on_header_field_complete()│
│       │         │                                       │
│       │         ▼                                       │
│       │    on_header_value() → on_header_value_complete()│
│       │         │                                       │
│       │         └──► (重复直到所有头部解析完成)          │
│       │                                                 │
│       ├──► on_headers_complete()                        │
│       │         │                                       │
│       │         ▼                                       │
│       │    on_body() (多次调用直到body结束)              │
│       │         │                                       │
│       │         ▼                                       │
│       └──► on_message_complete()                        │
│                                                         │
│  llhttp_finish() (处理EOF)                              │
│                                                         │
└──────────────────────────────────────────────────────────┘
```

## 7. 设计要点

- **零拷贝解析**：直接操作原始数据，不进行内存拷贝
- **事件驱动**：通过回调机制通知解析进度
- **增量解析**：支持分块数据解析
- **暂停/恢复**：支持暂停解析，处理完后继续

---

*关联文档：[10_HTTP栈.md](10_HTTP栈.md) | [23_llhttp解析器与HTTP栈.md](../00_concepts/23_llhttp解析器与HTTP栈.md)*
*对应源码文件：`src/protocol/srs_protocol_http_stack_llhttp.hpp`*