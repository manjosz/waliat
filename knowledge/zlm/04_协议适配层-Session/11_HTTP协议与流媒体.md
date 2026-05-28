---
tags: ['zlm', 'media', 'streaming', 'server', 'protocol']
---

# ZLMediaKit HTTP 协议与流媒体详解

> 模块：src/Http/
> 类数量：42 个定义
> 重要性：⭐⭐⭐⭐⭐（Web 流媒体核心）

---

## 一、模块概述

HTTP 模块是 ZLMediaKit 中实现 Web 流媒体功能的核心模块，支持 HTTP-FLV、HLS、WebSocket 等协议。该模块提供了完整的 HTTP 服务器、客户端、WebSocket 支持以及文件管理功能。

### 1.1 核心功能

| 功能 | 说明 |
|------|------|
| **HTTP 服务器** | 监听 80/443 端口，支持 REST API |
| **HTTP-FLV** | 实时流媒体播放 |
| **HLS** | HTTP Live Streaming 支持 |
| **WebSocket** | WebSocket 服务器和客户端 |
| **文件服务** | 静态文件和录像文件服务 |
| **HTTP 客户端** | 用于拉流和 WebHook |

### 1.2 目录结构

```
src/Http/
├── HttpSession.h/cpp          # HTTP 会话
├── HttpRequestSplitter.h/cpp  # HTTP 请求解析
├── HttpBody.h/cpp             # HTTP 消息体
├── HttpClient.h/cpp           # HTTP 客户端
├── HttpCookie.h/cpp           # Cookie 管理
├── HttpFileManager.h/cpp      # 文件管理器
├── HttpRequester.h/cpp        # HTTP 请求器
├── HttpResponse.h/cpp         # HTTP 响应
├── HlsPlayer.h/cpp            # HLS 播放器
├── HttpTSPlayer.h/cpp         # HTTP TS 播放器
├── WebSocketClient.h/cpp      # WebSocket 客户端
├── WebSocketSession.h.cpp     # WebSocket 会话
├── WebSocketSplitter.h.cpp    # WebSocket 帧解析
├── HlsMediaSource.h.cpp       # HLS 媒体源
└── HlsPlayer.h.cpp            # HLS 播放器
```

---

## 二、HTTP 会话与请求处理

### 2.1 HttpSession - HTTP 会话

**文件**：`src/Http/HttpSession.h`

**职责**：处理单个 HTTP 连接，支持 HTTP/1.1 和 HTTP/1.0。

```cpp
class HttpSession : public Session, public HttpRequestSplitter {
public:
    using Ptr = std::shared_ptr<HttpSession>;
    
    HttpSession(const Socket::Ptr &sock);
    ~HttpSession();
    
    // Session 接口实现
    void onRecv(const Buffer::Ptr &buf) override;
    void onErr(const SockException &err) override;
    void onManager() override;
    
protected:
    // HTTP 请求处理
    void onRecvHeader(const char *data, size_t len) override;
    void onRecvContent(const char *data, size_t len) override;
    
    // 处理各种请求
    void handleReq_GET(const HttpRequest &req);
    void handleReq_POST(const HttpRequest &req);
    void handleReq_PUT(const HttpRequest &req);
    void handleReq_DELETE(const HttpRequest &req);
    void handleReq_OPTIONS(const HttpRequest &req);
    
    // 处理流媒体请求
    void handleReq_FLV(const HttpRequest &req);
    void handleReq_HLS(const HttpRequest &req);
    void handleReq_TS(const HttpRequest &req);
    void handleReq_FMP4(const HttpRequest &req);
    
    // 发送响应
    void sendResponse(const HttpResponse &res);
    void sendFile(const std::string &file_path);
    void sendNotFound();
    void sendError(int code, const std::string &msg);
    
private:
    HttpRequest _request;
    HttpResponse _response;
    
    // 流媒体相关
    RingBuffer<Frame::Ptr>::RingReaderDelegate _reader;
    HttpMultiFormBodyParser::Ptr _form_parser;
};
```

### 2.2 HttpRequestSplitter - HTTP 请求解析

**文件**：`src/Http/HttpRequestSplitter.h`

**职责**：解析 HTTP 请求行和头部。

```cpp
class HttpRequestSplitter {
public:
    using Ptr = std::shared_ptr<HttpRequestSplitter>;
    
    // 输入数据
    void input(const Buffer::Ptr &buf);
    
protected:
    // 解析完成回调
    virtual void onRecvHeader(const char *data, size_t len) = 0;
    virtual void onRecvContent(const char *data, size_t len) = 0;
    
private:
    // 解析请求行
    bool parseRequestLine(const std::string &line);
    
    // 解析头部
    bool parseHeader(const std::string &line);
    
    std::string _remain_data;
    size_t _content_len = 0;
    bool _header_completed = false;
};
```

### 2.3 HttpRequest - HTTP 请求

**文件**：`src/Http/HttpRequestSplitter.h`

```cpp
struct HttpRequest {
    // 请求行
    HttpMethod method;           // GET/POST/PUT/DELETE 等
    std::string url;             // 请求 URL
    std::string version;         // HTTP 版本
    
    // 头部
    StrCaseMap headers;
    
    // 常用头部快捷访问
    std::string getHost() const;
    std::string getContentType() const;
    size_t getContentLength() const;
    std::string getUserAgent() const;
    std::string getCookie() const;
    std::string getRange() const;
    
    // 正文
    std::string body;
    
    // 解析 URL 参数
    std::map<std::string, std::string> getArgs() const;
    std::string getArg(const std::string &key) const;
    
    // 生成请求字符串
    std::string toString() const;
};

// HTTP 方法
enum class HttpMethod {
    GET,
    POST,
    PUT,
    DELETE,
    HEAD,
    OPTIONS,
    PATCH,
    CONNECT,
    TRACE
};
```

### 2.4 HttpResponse - HTTP 响应

**文件**：`src/Http/HttpResponse.h`

```cpp
class HttpResponse {
public:
    // 状态行
    std::string version = "HTTP/1.1";
    HttpStatus status_code = HttpStatus::OK;
    std::string status;
    
    // 头部
    StrCaseMap headers;
    
    // 常用头部设置
    void setContentType(const std::string &type);
    void setContentLength(size_t len);
    void setCookie(const HttpCookie &cookie);
    void setRange(uint64_t start, uint64_t end, uint64_t total);
    void setConnection(bool keep_alive);
    void setCORS(const std::string &origin = "*");
    
    // 正文
    std::string body;
    HttpBody::Ptr body_handler;
    
    // 生成响应字符串
    std::string toString() const;
    
    // 快捷创建响应
    static HttpResponse ok(const std::string &body = "");
    static HttpResponse notFound();
    static HttpResponse badRequest(const std::string &msg = "");
    static HttpResponse serverError(const std::string &msg = "");
};

// HTTP 状态码
enum class HttpStatus {
    OK = 200,
    Created = 201,
    Accepted = 202,
    NoContent = 204,
    PartialContent = 206,
    MovedPermanently = 301,
    Found = 302,
    NotModified = 304,
    BadRequest = 400,
    Unauthorized = 401,
    Forbidden = 403,
    NotFound = 404,
    MethodNotAllowed = 405,
    RequestTimeout = 408,
    Conflict = 409,
    RangeNotSatisfiable = 416,
    InternalServerError = 500,
    NotImplemented = 501,
    BadGateway = 502,
    ServiceUnavailable = 503
};
```

### 2.5 HttpUrl - URL 解析

**文件**：`src/Http/HttpRequestSplitter.h`

```cpp
struct HttpUrl {
    std::string protocol;        // "http" 或 "https"
    std::string host;
    uint16_t port = 80;
    std::string path;
    std::map<std::string, std::string> args;
    std::string fragment;
    
    // 从 URL 解析
    bool parse(const std::string &url);
    
    // 生成 URL
    std::string toString() const;
    
    // 获取参数
    std::string getArg(const std::string &key) const;
};
```

### 2.6 HttpHeader - 常用头部

**文件**：`src/Http/HttpRequestSplitter.h`

```cpp
struct HttpHeader {
    static constexpr const char *Host = "Host";
    static constexpr const char *ContentType = "Content-Type";
    static constexpr const char *ContentLength = "Content-Length";
    static constexpr const char *Connection = "Connection";
    static constexpr const char *Cookie = "Cookie";
    static constexpr const char *SetCookie = "Set-Cookie";
    static constexpr const char *UserAgent = "User-Agent";
    static constexpr const char *Accept = "Accept";
    static constexpr const char *AcceptEncoding = "Accept-Encoding";
    static constexpr const char *Range = "Range";
    static constexpr const char *ContentRange = "Content-Range";
    static constexpr const char *Origin = "Origin";
    static constexpr const char *AccessControlAllowOrigin = "Access-Control-Allow-Origin";
};
```

---

## 三、HTTP 消息体

### 3.1 HttpBody - 消息体基类

**文件**：`src/Http/HttpBody.h`

```cpp
class HttpBody : public Buffer {
public:
    using Ptr = std::shared_ptr<HttpBody>;
    
    // 获取剩余数据大小
    virtual size_t remainSize() = 0;
    
    // 读取数据
    virtual size_t read(char *buf, size_t size) = 0;
    
    // 是否已读完
    virtual bool eof() = 0;
};
```

### 3.2 HttpBodyString - 字符串消息体

**文件**：`src/Http/HttpBody.h`

```cpp
class HttpBodyString : public HttpBody {
public:
    using Ptr = std::shared_ptr<HttpBodyString>;
    
    static Ptr create(const std::string &str);
    static Ptr create(const char *data, size_t len);
    
    char *data() override;
    const char *data() const override;
    size_t size() const override;
    size_t remainSize() override;
    size_t read(char *buf, size_t size) override;
    bool eof() override;
    
private:
    std::string _str;
    size_t _pos = 0;
};
```

### 3.3 HttpBodyFile - 文件消息体

**文件**：`src/Http/HttpBody.h`

```cpp
class HttpBodyFile : public HttpBody {
public:
    using Ptr = std::shared_ptr<HttpBodyFile>;
    
    static Ptr create(const std::string &file_path);
    
    char *data() override;
    const char *data() const override;
    size_t size() const override;
    size_t remainSize() override;
    size_t read(char *buf, size_t size) override;
    bool eof() override;
    
private:
    std::string _file_path;
    FILE *_fp = nullptr;
    size_t _file_size = 0;
    size_t _pos = 0;
};
```

### 3.4 HttpBodyBuffer - 缓冲区消息体

**文件**：`src/Http/HttpBody.h`

```cpp
class HttpBodyBuffer : public HttpBody {
public:
    using Ptr = std::shared_ptr<HttpBodyBuffer>;
    
    static Ptr create(const Buffer::Ptr &buf);
    
    char *data() override;
    const char *data() const override;
    size_t size() const override;
    size_t remainSize() override;
    size_t read(char *buf, size_t size) override;
    bool eof() override;
    
private:
    Buffer::Ptr _buf;
    size_t _pos = 0;
};
```

### 3.5 HttpChunkedBuffer - 分块传输消息体

**文件**：`src/Http/HttpBody.h`

```cpp
class HttpChunkedBuffer : public HttpBody {
public:
    using Ptr = std::shared_ptr<HttpChunkedBuffer>;
    
    // 添加数据块
    void append(const Buffer::Ptr &buf);
    void append(const char *data, size_t len);
    
    // 标记结束
    void setEnd();
    
    char *data() override;
    const char *data() const override;
    size_t size() const override;
    size_t remainSize() override;
    size_t read(char *buf, size_t size) override;
    bool eof() override;
    
private:
    std::deque<Buffer::Ptr> _bufs;
    bool _end = false;
    size_t _total_size = 0;
    size_t _read_pos = 0;
};
```

### 3.6 HttpMultiFormBodyParser - 多表单解析器

**文件**：`src/Http/HttpBody.h`

```cpp
class HttpMultiFormBodyParser {
public:
    using Ptr = std::shared_ptr<HttpMultiFormBodyParser>;
    
    // 创建解析器
    static Ptr create(const std::string &boundary);
    
    // 输入数据
    void input(const char *data, size_t len);
    
    // 设置回调
    void setOnPartBegin(const std::function<void(const std::string &name, const std::string &filename)> &cb);
    void setOnPartData(const std::function<void(const char *data, size_t len)> &cb);
    void setOnPartEnd(const std::function<void()> &cb);
    void setOnAllEnd(const std::function<void()> &cb);
    
private:
    std::string _boundary;
    enum class State {
        boundary,
        header,
        data,
        end
    } _state = State::boundary;
};
```

### 3.7 HttpChunkedDecoder - 分块解码器

**文件**：`src/Http/HttpBody.h`

```cpp
class HttpChunkedDecoder {
public:
    // 输入分块数据
    size_t input(const char *data, size_t len, char *out, size_t out_len);
    
    // 是否完成
    bool completed() const;
    
    // 获取尾部头部
    StrCaseMap getTrailers() const;
    
private:
    enum class State {
        chunk_size,
        chunk_data,
        chunk_crlf,
        trailer,
        completed
    } _state = State::chunk_size;
    
    size_t _chunk_size = 0;
    size_t _chunk_remain = 0;
    StrCaseMap _trailers;
};
```

### 3.8 HttpChunkedEncoder - 分块编码器

**文件**：`src/Http/HttpBody.h`

```cpp
class HttpChunkedEncoder {
public:
    // 编码数据块
    static std::string encode(const char *data, size_t len);
    
    // 编码结束标记
    static std::string encodeEnd();
    
    // 编码尾部头部
    static std::string encodeTrailers(const StrCaseMap &trailers);
};
```

---

## 四、HTTP 客户端

### 4.1 HttpClient - HTTP 客户端基类

**文件**：`src/Http/HttpClient.h`

```cpp
class HttpClient : public TcpClient {
public:
    using Ptr = std::shared_ptr<HttpClient>;
    
    // 发送 GET 请求
    void get(const std::string &url);
    
    // 发送 POST 请求
    void post(const std::string &url, const HttpBody::Ptr &body);
    
    // 发送 PUT 请求
    void put(const std::string &url, const HttpBody::Ptr &body);
    
    // 发送 DELETE 请求
    void del(const std::string &url);
    
    // 设置请求头
    void setHeader(const std::string &key, const std::string &val);
    
    // 设置 Cookie
    void setCookie(const HttpCookie &cookie);
    
    // 设置响应回调
    void setOnResponse(const std::function<void(const HttpResponse &)> &cb);
    void setOnBody(const std::function<void(const char *data, size_t len)> &cb);
    
protected:
    // TcpClient 回调
    void onConnect(const SockException &err) override;
    void onRecv(const Buffer::Ptr &buf) override;
    void onErr(const SockException &err) override;
    
    // 收到响应
    void onResponse(const HttpResponse &res);
    
private:
    HttpRequest _request;
    HttpResponse _response;
    std::function<void(const HttpResponse &)> _on_response;
    std::function<void(const char *, size_t)> _on_body;
};
```

### 4.2 HttpClientImp - HTTP 客户端实现

**文件**：`src/Http/HttpClient.h`

```cpp
class HttpClientImp : public HttpClient {
public:
    using Ptr = std::shared_ptr<HttpClientImp>;
    
    static Ptr create(const EventPoller::Ptr &poller);
    
    // 异步发送请求
    void sendRequest(const HttpRequest &req);
    
    // 等待响应（同步）
    HttpResponse sendRequestSync(const HttpRequest &req);
};
```

### 4.3 HttpClientBase - 客户端基类

**文件**：`src/Http/HttpClient.h`

```cpp
class HttpClientBase {
public:
    virtual void sendRequest(const HttpRequest &req) = 0;
    virtual void setOnResponse(const std::function<void(const HttpResponse &)> &cb) = 0;
};
```

### 4.4 HttpClientRequest - 客户端请求

**文件**：`src/Http/HttpClient.h`

```cpp
struct HttpClientRequest {
    HttpMethod method;
    std::string url;
    StrCaseMap headers;
    HttpBody::Ptr body;
    uint64_t timeout_ms = 10000;
    
    // 快捷创建
    static HttpClientRequest createGet(const std::string &url);
    static HttpClientRequest createPost(const std::string &url, const HttpBody::Ptr &body);
};
```

### 4.5 HttpClientResponse - 客户端响应

**文件**：`src/Http/HttpClient.h`

```cpp
struct HttpClientResponse {
    HttpStatus status_code;
    StrCaseMap headers;
    HttpBody::Ptr body;
    std::string error;
    
    bool success() const {
        return status_code == HttpStatus::OK || status_code == HttpStatus::PartialContent;
    }
};
```

### 4.6 HttpClientCookie - 客户端 Cookie

**文件**：`src/Http/HttpClient.h`

```cpp
class HttpClientCookie {
public:
    // 从响应中提取 Cookie
    void parse(const HttpResponse &res);
    
    // 应用到请求
    void apply(HttpRequest &req);
    
    // 获取 Cookie 值
    std::string get(const std::string &name) const;
    
    // 设置 Cookie
    void set(const std::string &name, const std::string &value);
    
private:
    std::map<std::string, HttpCookie> _cookies;
};
```

### 4.7 HttpConst - HTTP 常量

**文件**：`src/Http/HttpClient.h`

```cpp
struct HttpConst {
    // Content-Type
    static constexpr const char *TextPlain = "text/plain";
    static constexpr const char *TextHtml = "text/html";
    static constexpr const char *ApplicationJson = "application/json";
    static constexpr const char *ApplicationXml = "application/xml";
    static constexpr const char *ApplicationForm = "application/x-www-form-urlencoded";
    static constexpr const char *MultipartForm = "multipart/form-data";
    static constexpr const char *VideoMP2T = "video/MP2T";
    static constexpr const char *VideoMP4 = "video/mp4";
    static constexpr const char *ApplicationVndAppleMpegurl = "application/vnd.apple.mpegurl";
    static constexpr const char *ApplicationXMpegURL = "application/x-mpegURL";
    static constexpr const char *VideoFLV = "video/x-flv";
};
```

---

## 五、Cookie 管理

### 5.1 HttpCookie - Cookie

**文件**：`src/Http/HttpCookie.h`

```cpp
class HttpCookie {
public:
    // Cookie 名称和值
    std::string name;
    std::string value;
    
    // 可选属性
    std::string domain;
    std::string path;
    uint64_t expires = 0;        // 过期时间戳
    bool secure = false;         // 仅 HTTPS
    bool httpOnly = false;       // 禁止 JS 访问
    std::string sameSite;        // "Strict", "Lax", "None"
    
    // 从 Set-Cookie 头部解析
    static HttpCookie parse(const std::string &set_cookie);
    
    // 生成 Set-Cookie 头部值
    std::string toString() const;
    
    // 是否过期
    bool isExpired() const;
    
    // 是否匹配 URL
    bool match(const std::string &url) const;
};
```

### 5.2 HttpCookieStorage - Cookie 存储

**文件**：`src/Http/HttpCookie.h`

```cpp
class HttpCookieStorage {
public:
    using Ptr = std::shared_ptr<HttpCookieStorage>;
    
    // 获取单例
    static HttpCookieStorage::Ptr instance();
    
    // 添加 Cookie
    void addCookie(const HttpCookie &cookie);
    
    // 获取匹配的 Cookie
    std::vector<HttpCookie> getCookies(const std::string &url) const;
    
    // 获取 Cookie 字符串（用于 Cookie 头部）
    std::string getCookieString(const std::string &url) const;
    
    // 清理过期 Cookie
    void clearExpired();
    
    // 清理所有 Cookie
    void clearAll();
    
private:
    std::vector<HttpCookie> _cookies;
};
```

---

## 六、文件管理

### 6.1 HttpFileManager - 文件管理器

**文件**：`src/Http/HttpFileManager.h`

```cpp
class HttpFileManager {
public:
    using Ptr = std::shared_ptr<HttpFileManager>;
    
    // 获取单例
    static HttpFileManager::Ptr instance();
    
    // 添加文件映射
    void addPath(const std::string &virtual_path, const std::string &real_path);
    
    // 获取文件路径
    std::string getFilePath(const std::string &url) const;
    
    // 检查文件是否存在
    bool fileExists(const std::string &path) const;
    
    // 获取文件信息
    struct FileInfo {
        std::string path;
        size_t size;
        uint64_t modify_time;
        bool is_dir;
    };
    FileInfo getFileInfo(const std::string &path) const;
    
    // 列出目录
    std::vector<FileInfo> listDir(const std::string &path) const;
};
```

---

## 七、HLS 播放器

### 7.1 HlsPlayer - HLS 播放器

**文件**：`src/Http/HlsPlayer.h`

```cpp
class HlsPlayer : public PlayerBase {
public:
    using Ptr = std::shared_ptr<HlsPlayer>;
    
    static Ptr create(const EventPoller::Ptr &poller);
    
    // 开始播放
    void play(const std::string &url) override;
    
    // 停止播放
    void teardown() override;
    
    // 暂停/继续
    void pause(bool pause) override;
    
protected:
    // 下载 M3U8
    void downloadM3U8();
    
    // 下载 TS 片段
    void downloadTs(const std::string &ts_url);
    
    // 解析 M3U8
    void parseM3U8(const std::string &content);
    
    // 收到 TS 数据
    void onTsData(const Buffer::Ptr &data);
    
private:
    std::string _url;
    std::string _base_url;
    
    // M3U8 信息
    struct M3U8Info {
        std::vector<std::string> ts_urls;
        float target_duration;
        bool live = false;
        int sequence = 0;
    } _m3u8_info;
    
    HttpClient::Ptr _http_client;
    TSDecoder::Ptr _ts_decoder;
    
    enum class PlayState {
        uninitialized,
        downloading_m3u8,
        downloading_ts,
        playing
    } _state = PlayState::uninitialized;
};
```

### 7.2 HlsPlayerImp - HLS 播放器实现

**文件**：`src/Http/HlsPlayer.h`

```cpp
class HlsPlayerImp : public HlsPlayer {
public:
    using Ptr = std::shared_ptr<HlsPlayerImp>;
    
    static Ptr create(const EventPoller::Ptr &poller);
    
    // 设置播放速度
    void setSpeed(float speed) override;
    
    // 跳转
    void seek(float progress) override;
};
```

---

## 八、WebSocket

### 8.1 WebSocketSession - WebSocket 会话

**文件**：`src/Http/WebSocketSession.h`

```cpp
class WebSocketSession : public HttpSession {
public:
    using Ptr = std::shared_ptr<WebSocketSession>;
    
    // 处理 WebSocket 握手
    void handleReq_WebSocket(const HttpRequest &req);
    
    // 发送 WebSocket 帧
    void sendWebSocketFrame(const WebSocketFrame &frame);
    void sendText(const std::string &text);
    void sendBinary(const Buffer::Ptr &data);
    void sendPing();
    void sendPong();
    void sendClose(uint16_t code = 1000, const std::string &reason = "");
    
protected:
    // 收到 WebSocket 帧
    void onWebSocketFrame(const WebSocketFrame &frame);
    
    // 收到文本消息
    virtual void onWebSocketText(const std::string &text);
    
    // 收到二进制消息
    virtual void onWebSocketBinary(const Buffer::Ptr &data);
    
    // 收到关闭帧
    virtual void onWebSocketClose(uint16_t code, const std::string &reason);
    
private:
    bool _websocket_mode = false;
    WebSocketSplitter _ws_splitter;
};
```

### 8.2 WebSocketClient - WebSocket 客户端

**文件**：`src/Http/WebSocketClient.h`

```cpp
class WebSocketClient : public HttpClient {
public:
    using Ptr = std::shared_ptr<WebSocketClient>;
    
    static Ptr create(const EventPoller::Ptr &poller);
    
    // 连接 WebSocket
    void connect(const std::string &url);
    
    // 发送消息
    void sendText(const std::string &text);
    void sendBinary(const Buffer::Ptr &data);
    void sendPing();
    void sendClose(uint16_t code = 1000);
    
    // 设置回调
    void setOnMessage(const std::function<void(const WebSocketFrame &)> &cb);
    void setOnText(const std::function<void(const std::string &)> &cb);
    void setOnBinary(const std::function<void(const Buffer::Ptr &)> &cb);
    void setOnClose(const std::function<void(uint16_t, const std::string &)> &cb);
    
protected:
    // 收到 WebSocket 帧
    void onWebSocketFrame(const WebSocketFrame &frame);
    
private:
    WebSocketSplitter _ws_splitter;
    std::function<void(const WebSocketFrame &)> _on_message;
    std::function<void(const std::string &)> _on_text;
    std::function<void(const Buffer::Ptr &)> _on_binary;
    std::function<void(uint16_t, const std::string &)> _on_close;
};
```

### 8.3 WebSocketClientImp - WebSocket 客户端实现

**文件**：`src/Http/WebSocketClient.h`

```cpp
class WebSocketClientImp : public WebSocketClient {
public:
    using Ptr = std::shared_ptr<WebSocketClientImp>;
    
    static Ptr create(const EventPoller::Ptr &poller);
};
```

### 8.4 WebSocketSplitter - WebSocket 帧解析

**文件**：`src/Http/WebSocketSplitter.h`

```cpp
class WebSocketSplitter {
public:
    using Ptr = std::shared_ptr<WebSocketSplitter>;
    
    // 输入数据
    void input(const Buffer::Ptr &buf);
    
    // 设置回调
    void setOnFrame(const std::function<void(const WebSocketFrame &)> &cb);
    
private:
    // 解析帧头
    bool parseHeader(const char *data, size_t len);
    
    // 解析掩码
    bool parseMask(const char *data, size_t len);
    
    // 解析负载
    bool parsePayload(const char *data, size_t len);
    
    WebSocketFrame _frame;
    enum class State {
        header,
        mask,
        payload
    } _state = State::header;
};
```

### 8.5 WebSocketFrame - WebSocket 帧

**文件**：`src/Http/WebSocketSplitter.h`

```cpp
struct WebSocketFrame {
    // 帧头
    bool fin = true;             // 是否是最后一帧
    bool rsv1 = false;
    bool rsv2 = false;
    bool rsv3 = false;
    WebSocketOpcode opcode;      // 操作码
    bool mask = false;           // 是否掩码
    uint64_t payload_len = 0;    // 负载长度
    uint8_t masking_key[4];      // 掩码密钥
    
    // 负载数据
    Buffer::Ptr payload;
    
    // 编码为字节流
    Buffer::Ptr encode() const;
    
    // 解码字节流
    static WebSocketFrame decode(const Buffer::Ptr &buf);
};

// WebSocket 操作码
enum class WebSocketOpcode {
    Continuation = 0x0,          // 继续帧
    Text = 0x1,                  // 文本帧
    Binary = 0x2,                // 二进制帧
    Close = 0x8,                 // 关闭帧
    Ping = 0x9,                  // Ping 帧
    Pong = 0xA                   // Pong 帧
};
```

### 8.6 WebSocketHeader - WebSocket 帧头

**文件**：`src/Http/WebSocketSplitter.h`

```cpp
struct WebSocketHeader {
    uint8_t fin:1;
    uint8_t rsv1:1;
    uint8_t rsv2:1;
    uint8_t rsv3:1;
    uint8_t opcode:4;
    uint8_t mask:1;
    uint8_t payload_len:7;
};
```

### 8.7 WebSocketMask - 掩码处理

**文件**：`src/Http/WebSocketSplitter.h`

```cpp
struct WebSocketMask {
    // 应用掩码
    static void apply(char *data, size_t len, const uint8_t key[4]);
    
    // 生成随机掩码密钥
    static void generateKey(uint8_t key[4]);
};
```

---

## 九、HTTP TS 播放器

### 9.1 HttpTSPlayer - HTTP TS 播放器

**文件**：`src/Http/HttpTSPlayer.h`

```cpp
class HttpTSPlayer : public PlayerBase {
public:
    using Ptr = std::shared_ptr<HttpTSPlayer>;
    
    static Ptr create(const EventPoller::Ptr &poller);
    
    // 开始播放
    void play(const std::string &url) override;
    
    // 停止播放
    void teardown() override;
    
protected:
    // 收到 TS 数据
    void onTsData(const Buffer::Ptr &data);
    
private:
    std::string _url;
    HttpClient::Ptr _http_client;
    TSDecoder::Ptr _ts_decoder;
};
```

### 9.2 HttpTSPlayerImp - HTTP TS 播放器实现

**文件**：`src/Http/HttpTSPlayer.h`

```cpp
class HttpTSPlayerImp : public HttpTSPlayer {
public:
    using Ptr = std::shared_ptr<HttpTSPlayerImp>;
    
    static Ptr create(const EventPoller::Ptr &poller);
};
```

---

## 十、类清单

### 10.1 HTTP 会话与请求类

| 类名 | 文件 | 职责 |
|------|------|------|
| `HttpSession` | HttpSession.h | HTTP 会话 |
| `HttpRequestSplitter` | HttpRequestSplitter.h | 请求解析 |
| `HttpRequest` | HttpRequestSplitter.h | HTTP 请求 |
| `HttpResponse` | HttpResponse.h | HTTP 响应 |
| `HttpUrl` | HttpRequestSplitter.h | URL 解析 |
| `HttpHeader` | HttpRequestSplitter.h | 常用头部 |
| `HttpMethod` | HttpRequestSplitter.h | HTTP 方法 |
| `HttpStatus` | HttpResponse.h | 状态码 |

### 10.2 HTTP 消息体类

| 类名 | 文件 | 职责 |
|------|------|------|
| `HttpBody` | HttpBody.h | 消息体基类 |
| `HttpBodyString` | HttpBody.h | 字符串消息体 |
| `HttpBodyFile` | HttpBody.h | 文件消息体 |
| `HttpBodyBuffer` | HttpBody.h | 缓冲区消息体 |
| `HttpChunkedBuffer` | HttpBody.h | 分块传输消息体 |
| `HttpMultiFormBodyParser` | HttpBody.h | 多表单解析器 |
| `HttpChunkedDecoder` | HttpBody.h | 分块解码器 |
| `HttpChunkedEncoder` | HttpBody.h | 分块编码器 |

### 10.3 HTTP 客户端类

| 类名 | 文件 | 职责 |
|------|------|------|
| `HttpClient` | HttpClient.h | HTTP 客户端 |
| `HttpClientImp` | HttpClient.h | 客户端实现 |
| `HttpClientBase` | HttpClient.h | 客户端基类 |
| `HttpClientRequest` | HttpClient.h | 客户端请求 |
| `HttpClientResponse` | HttpClient.h | 客户端响应 |
| `HttpClientCookie` | HttpClient.h | 客户端 Cookie |
| `HttpConst` | HttpClient.h | HTTP 常量 |

### 10.4 Cookie 类

| 类名 | 文件 | 职责 |
|------|------|------|
| `HttpCookie` | HttpCookie.h | Cookie |
| `HttpCookieStorage` | HttpCookie.h | Cookie 存储 |

### 10.5 文件管理类

| 类名 | 文件 | 职责 |
|------|------|------|
| `HttpFileManager` | HttpFileManager.h | 文件管理器 |

### 10.6 HLS 播放器类

| 类名 | 文件 | 职责 |
|------|------|------|
| `HlsPlayer` | HlsPlayer.h | HLS 播放器 |
| `HlsPlayerImp` | HlsPlayer.h | 播放器实现 |

### 10.7 WebSocket 类

| 类名 | 文件 | 职责 |
|------|------|------|
| `WebSocketSession` | WebSocketSession.h | WebSocket 会话 |
| `WebSocketClient` | WebSocketClient.h | WebSocket 客户端 |
| `WebSocketClientImp` | WebSocketClient.h | 客户端实现 |
| `WebSocketSplitter` | WebSocketSplitter.h | 帧解析 |
| `WebSocketFrame` | WebSocketSplitter.h | WebSocket 帧 |
| `WebSocketHeader` | WebSocketSplitter.h | 帧头 |
| `WebSocketMask` | WebSocketSplitter.h | 掩码处理 |
| `WebSocketOpcode` | WebSocketSplitter.h | 操作码 |

### 10.8 HTTP TS 播放器类

| 类名 | 文件 | 职责 |
|------|------|------|
| `HttpTSPlayer` | HttpTSPlayer.h | HTTP TS 播放器 |
| `HttpTSPlayerImp` | HttpTSPlayer.h | 播放器实现 |

---

## 十一、架构设计

### 11.1 HTTP 流媒体架构

```
┌─────────────────────────────────────────────────────────────┐
│                      客户端浏览器                            │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐          │
│  │  HTTP-FLV   │  │    HLS      │  │  WebSocket  │          │
│  │   Player    │  │   Player    │  │   Player    │          │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘          │
└─────────┼────────────────┼────────────────┼──────────────────┘
          │                │                │
          │ HTTP GET       │ HTTP GET       │ WebSocket
          │ /live.flv      │ /live.m3u8     │ /live.ws
          │                │                │
┌─────────┼────────────────┼────────────────┼──────────────────┐
│         ▼                ▼                ▼                  │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                   HttpSession                         │   │
│  │              (HTTP 服务器/路由)                        │   │
│  └────────────────────────┬─────────────────────────────┘   │
│                           │                                  │
│                           ▼                                  │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              MultiMediaSourceMuxer                    │   │
│  │              (媒体源分发)                              │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

### 11.2 WebSocket 握手流程

```
客户端                                    服务器
   │                                        │
   │────── GET /ws HTTP/1.1 ───────────────▶│
   │       Upgrade: websocket               │
   │       Connection: Upgrade              │
   │       Sec-WebSocket-Key: dGhlIH...     │
   │                                        │
   │◀───── HTTP/1.1 101 Switching ─────────│
   │       Upgrade: websocket               │
   │       Connection: Upgrade              │
   │       Sec-WebSocket-Accept: s3pP...    │
   │                                        │
   │◀───── WebSocket 帧 ───────────────────▶│
   │       (双向数据传输)                    │
```

---

## 十二、参考信息

### 12.1 关键源码路径

| 文件 | 说明 |
|------|------|
| `src/Http/HttpSession.cpp` | HTTP 会话 |
| `src/Http/HttpClient.cpp` | HTTP 客户端 |
| `src/Http/WebSocketSession.cpp` | WebSocket 会话 |
| `src/Http/HlsPlayer.cpp` | HLS 播放器 |

### 12.2 与其他模块关系

```
Http (协议层)
    │
    ├──▶ Common (MediaSource)
    │       HlsMediaSource, HttpMediaSource
    │
    ├──▶ Extension (Frame/Track)
    │       HttpDemuxer 输出 Frame
    │
    ├──▶ Record (录制)
    │       HTTP 文件服务
    │
    └──▶ ZLToolKit (网络层)
            HttpSession 继承 Session
            HttpClient 继承 TcpClient
```

---

**文档版本**: v1.0
**更新日期**: 2026-04-22
**覆盖类数**: 42 个
