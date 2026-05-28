---
tags: ['srs', 'streaming', 'server']
---

# 311 HTTP栈

> 对应源码：`src/protocol/srs_protocol_http_stack.hpp`、`src/protocol/srs_protocol_http_stack_llhttp.hpp`（41.58KB）

## 1. 模块概述

HTTP路由/Handler/Mux/CORS/Auth框架。包含llhttp v9.3.0 HTTP解析器的完整嵌入、HTTP请求路由分发和中间件链。

## 2. llhttp嵌入（srs_protocol_http_stack_llhttp.hpp）

llhttp v9.3.0 是SRS内嵌的HTTP/1.1解析器，源自Node.js项目。采用C语言编写，通过`extern "C"`导出。

### 2.1 核心数据结构

**`llhttp_t`（typedef `llhttp__internal_s`）** — HTTP解析器状态机，包含错误码、方法、版本、状态码、content_length、标志位、settings回调等。

**`llhttp_settings_t`** — 22个回调函数指针（on_message_begin, on_url, on_header_field/value, on_body, on_message_complete等）。

### 2.2 X-宏映射定义

| 宏名 | 用途 |
|:---|:---|
| `HTTP_ERRNO_MAP(XX)` | 错误码映射（~38项） |
| `HTTP_METHOD_MAP(XX)` | HTTP标准方法（DELETE=0~QUERY=46） |
| `RTSP_METHOD_MAP(XX)` | RTSP方法（GET/POST/OPTIONS + 11个RTSP方法） |
| `HTTP_STATUS_MAP(XX)` | HTTP状态码（100~599） |

### 2.3 枚举（7个）

| 枚举 | 值范围 | 说明 |
|:---|:---|:---|
| `llhttp_errno` | HPE_OK(0)~38 | 解析错误码 |
| `llhttp_flags` | 0x1~0x200 | 解析标志 |
| `llhttp_type` | HTTP_BOTH(0)/REQUEST(1)/RESPONSE(2) | 解析器类型 |
| `llhttp_method` | HTTP_DELETE(0)~HTTP_QUERY(46) | HTTP方法枚举 |
| `llhttp_status` | 100~599 | HTTP状态码枚举 |

### 2.4 API函数（30+个）

| 分类 | 函数 |
|:---|:---|
| 生命周期 | `llhttp_init()` / `llhttp_alloc()` / `llhttp_free()` |
| 解析 | `llhttp_execute()` / `llhttp_finish()` |
| 控制 | `llhttp_pause()` / `llhttp_resume()` / `llhttp_reset()` |
| 查询 | `llhttp_get_type()` / `llhttp_get_method()` / `llhttp_get_status_code()` |
| 辅助 | `llhttp_errno_name()` / `llhttp_method_name()` / `llhttp_status_name()` |

> 三个llhttp adapter文件（llhttpadapter/llhttpapi/llhttphttp）均为空壳，仅含头文件守卫。

## 3. HTTP Stack（srs_protocol_http_stack.hpp）

### 3.1 自由函数

| 函数 | 说明 |
|:---|:---|
| `srs_go_http_error(w, code)` | 发送HTTP错误响应 |
| `srs_generate_http_status_text(status)` | 状态码→状态文本 |
| `srs_go_http_body_allowd(status)` | 判断该状态码是否允许body |
| `srs_go_http_detect(data, size)` | 检测数据协议（HTTP/RTMP） |
| `srs_av_base64_decode/encode()` | Base64编解码 |

### 3.2 SrsHttpHeader

```cpp
class SrsHttpHeader {
    std::map<std::string, std::string> headers_;
    std::vector<std::string> keys_;
public:
    virtual void set(std::string key, std::string value);
    virtual std::string get(std::string key);
    virtual void del(std::string);
    virtual int count();
    virtual int64_t content_length();
    virtual void set_content_length(int64_t size);
    virtual std::string content_type();
    virtual void set_content_type(std::string ct);
};
```

### 3.3 接口类体系

| 接口 | 纯虚方法 |
|:---|:---|
| `ISrsHttpResponseWriter` | `final_request()`, `header()`, `write()`, `writev()`, `write_header(int code)` |
| `ISrsHttpResponseReader` : `ISrsReader` | `eof()` |
| `ISrsHttpRequestWriter` | `final_request()`, `header()`, `write()`, `writev()`, `write_header(method, path)` |
| `ISrsHttpHandler` | `is_not_found()`, `serve_http(w, r)` |
| `ISrsHttpDynamicMatcher` | `dynamic_match(request, ph)` |
| `ISrsHttpServeMux` : `ISrsHttpHandler` | `handle(pattern, handler)` |

### 3.4 Handler实现类

| 类 | 功能 |
|:---|:---|
| `SrsHttpRedirectHandler` | 302重定向 |
| `SrsHttpNotFoundHandler` | 404响应 |
| `SrsHttpFileServer` | 静态文件服务（FLV/MP4/M3U8/TS流） |

### 3.5 Mux/中间件

| 类 | 功能 |
|:---|:---|
| `SrsHttpServeMux` | URL路由分发（静态匹配+vhost+动态匹配器） |
| `SrsHttpCorsMux` | CORS跨域中间件 |
| `SrsHttpAuthMux` | HTTP Basic Auth中间件 |

### 3.6 SrsHttpUri（URL解析）

```cpp
class SrsHttpUri {
    std::string url_, schema_, host_, path_, query_, fragment_, username_, password_;
    int port_;
    std::map<std::string, std::string> query_values_;
public:
    virtual srs_error_t initialize(std::string _url);
    virtual std::string get_url/schema/host/path/query();
    virtual int get_port();
    virtual std::string get_query_by_key(std::string key);
    static std::string query_escape/path_escape();
    static srs_error_t query_unescape/path_unescape();
};
```

## 4. 设计要点

- **llhttp完整嵌入**：SRS直接嵌入llhttp v9.3.0源码，避免外部依赖
- **X-宏代码生成**：`HTTP_ERRNO_MAP`等X-宏在编译时生成枚举值和字符串映射表，零运行时开销
- **装饰器模式**：`SrsHttpCorsMux`和`SrsHttpAuthMux`作为中间件装饰`ISrsHttpHandler`，支持链式组合
- **SrsHttpServeMux**内部维护三类匹配器：`static_matchers_`（精确匹配）、`vhosts_`（虚拟主机）、`dynamic_matchers_`（动态匹配器）

## 5. 工程参考

- **llhttp嵌入策略**：如果需要HTTP解析，嵌入llhttp比手写解析器更可靠高效
- **装饰器模式中间件链**是HTTP API服务的经典模式，值得直接复用

---

*关联文档：[310_HTTP连接](310_HTTP连接.md)、[312_HTTP客户端](312_HTTP客户端.md)*
*对应源码文件：`src/protocol/srs_protocol_http_stack_llhttp.hpp`, `src/protocol/srs_protocol_http_stack.hpp`*
