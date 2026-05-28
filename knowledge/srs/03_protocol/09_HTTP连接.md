---
tags: ['srs', 'streaming', 'server']
---

# 310 HTTP连接

> 对应源码：`src/protocol/srs_protocol_http_conn.hpp`

## 1. 模块概述

HTTP消息解析与读写，基于llhttp解析器实现HTTP请求/响应的构建和消费。包含HTTP解析器包装、消息实现和写入器体系。

## 2. SrsHttpParser（llhttp包装器）

```cpp
class SrsHttpParser {
private:
    llhttp_settings_t settings_;
    llhttp_t parser_;
    SrsFastStream *buffer_;
    bool jsonp_;
    std::string field_name_, field_value_;
    SrsHttpParseState state_;
    llhttp_t hp_header_;
    std::string url_;
    SrsHttpHeader *header_;
    enum llhttp_type type_, parsed_type_;
public:
    virtual srs_error_t initialize(enum llhttp_type type);
    virtual void set_jsonp(bool allow_jsonp);
    virtual srs_error_t parse_message(ISrsReader *reader, ISrsHttpMessage **ppmsg);
private:
    // 7个llhttp回调（静态方法）
    static int on_message_begin/on_headers_complete/on_message_complete(llhttp_t*);
    static int on_url/on_header_field/on_header_value/on_body(llhttp_t*, const char*, size_t);
};
```

## 3. SrsHttpParseState（解析状态枚举）

```cpp
enum SrsHttpParseState {
    SrsHttpParseStateInit = 0,
    SrsHttpParseStateStart,
    SrsHttpParseStateHeaderComplete,
    SrsHttpParseStateBody,
    SrsHttpParseStateMessageComplete
};
```

## 4. SrsHttpMessage（HTTP消息实现）

```cpp
class SrsHttpMessage : public ISrsHttpMessage {
private:
    SrsHttpResponseReader *_body;
    ISrsConnection *owner_conn_;
    uint8_t type_;
    llhttp_method_t _method;
    llhttp_status_t _status;
    int64_t _content_length;
    SrsHttpHeader _header;
    bool _keep_alive, chunked_, jsonp_;
    std::string schema_, _url, _ext;
    SrsHttpUri *_uri;
    std::map<std::string, std::string> _query;
    std::string jsonp_method_;
public:
    virtual void set_basic(uint8_t type, llhttp_method_t method, ...);
    virtual void set_header(SrsHttpHeader *header, bool keep_alive);
    virtual srs_error_t set_url(std::string url, bool allow_jsonp);
    virtual ISrsRequest *to_request(std::string vhost);  // 转RTMP请求
};
```

## 5. 写入器体系

```
ISrsHttpFirstLineWriter (首行构建策略接口)
    ├── SrsHttpResponseWriter ──→ ISrsHttpResponseWriter
    └── SrsHttpRequestWriter  ──→ ISrsHttpRequestWriter
        └── 内部组合 SrsHttpMessageWriter

ISrsHttpHeaderFilter (头部过滤策略接口)
```

| 类 | 组合/继承 | 功能 |
|:---|:---|:---|
| `SrsHttpMessageWriter` | 组合`ISrsHttpFirstLineWriter*` | 消息写入（header缓存+iovec+延迟发送） |
| `SrsHttpResponseWriter` | 继承`ISrsHttpResponseWriter` + `ISrsHttpFirstLineWriter`，组合`SrsHttpMessageWriter` | HTTP响应写入 |
| `SrsHttpRequestWriter` | 继承`ISrsHttpRequestWriter` + `ISrsHttpFirstLineWriter`，组合`SrsHttpMessageWriter` | HTTP请求写入 |
| `SrsHttpResponseReader` | 继承`ISrsHttpResponseReader` | HTTP响应读取（支持chunked和指定长度） |

## 6. 设计要点

- **策略模式**：`ISrsHttpFirstLineWriter`和`ISrsHttpHeaderFilter`作为可替换策略，分离请求/响应的首行构建和头部过滤逻辑
- **组合优于继承**：`SrsHttpResponseWriter`/`SrsHttpRequestWriter`组合`SrsHttpMessageWriter`而非继承
- **JSONP支持**：`set_jsonp()`允许通过JSONP方式访问HTTP API

---

*关联文档：[311_HTTP栈](311_HTTP栈.md)、[312_HTTP客户端](312_HTTP客户端.md)*
*对应源码文件：`src/protocol/srs_protocol_http_conn.hpp`*
