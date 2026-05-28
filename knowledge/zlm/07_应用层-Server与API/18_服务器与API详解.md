---
tags: ['zlm', 'media', 'streaming', 'server', 'api']
---

# 18. 服务器与 API 详解

## 18.1 模块概述

Server 与 API 模块是 ZLMediaKit 的应用层组件，负责提供各种协议的服务端实现和 RESTful API 接口。该模块包含 21+ 个类，实现了完整的流媒体服务器功能。

### 核心职责
- 多协议服务端（RTMP、RTSP、HTTP、WebSocket）
- RESTful API 接口
- WebHook 事件通知
- 鉴权与安全管理
- 配置管理
- 统计与监控

---

## 18.2 核心类详解

### 18.2.1 ServerBase - 服务器基类

**文件**: `src/Server/ServerBase.h`

```cpp
class ServerBase : public std::enable_shared_from_this<ServerBase> {
public:
    using Ptr = std::shared_ptr<ServerBase>;
    
    virtual ~ServerBase() = default;
    
    // 启动/停止服务器
    virtual void start(uint16_t port, const std::string& host = "0.0.0.0") = 0;
    virtual void stop() = 0;
    
    // 获取状态
    virtual bool isRunning() const = 0;
    virtual uint16_t getPort() const = 0;
    
    // 设置 SSL
    void setSSL(const std::string& cert, const std::string& key);
    
    // 设置连接回调
    void setOnCreateSession(std::function<void(const Session::Ptr&)> cb);
    
protected:
    uint16_t _port = 0;
    std::string _host;
    bool _running = false;
    
    std::string _cert_file;
    std::string _key_file;
    
    std::function<void(const Session::Ptr&)> _on_create_session;
};
```

---

### 18.2.2 RtmpServer - RTMP 服务器

**文件**: `src/Server/RtmpServer.h`

```cpp
class RtmpServer : public ServerBase {
public:
    using Ptr = std::shared_ptr<RtmpServer>;
    
    RtmpServer(const toolkit::EventPoller::Ptr& poller = nullptr);
    ~RtmpServer() override;
    
    void start(uint16_t port, const std::string& host = "0.0.0.0") override;
    void stop() override;
    
    bool isRunning() const override;
    uint16_t getPort() const override;
    
private:
    toolkit::TcpServer::Ptr _server;
    toolkit::EventPoller::Ptr _poller;
};
```

**使用示例**:
```cpp
auto rtmp_server = std::make_shared<RtmpServer>();
rtmp_server->start(1935);  // 标准 RTMP 端口

// 现在可以通过 RTMP 协议推流/播放
// rtmp://localhost/live/stream
```

---

### 18.2.3 RtspServer - RTSP 服务器

**文件**: `src/Server/RtspServer.h`

```cpp
class RtspServer : public ServerBase {
public:
    using Ptr = std::shared_ptr<RtspServer>;
    
    RtspServer(const toolkit::EventPoller::Ptr& poller = nullptr);
    ~RtspServer() override;
    
    void start(uint16_t port, const std::string& host = "0.0.0.0") override;
    void stop() override;
    
    bool isRunning() const override;
    uint16_t getPort() const override;
    
    // 设置 RTP 传输模式
    void setRtpType(RtpType type);
};
```

---

### 18.2.4 HttpServer - HTTP 服务器

**文件**: `src/Server/HttpServer.h`

```cpp
class HttpServer : public ServerBase {
public:
    using Ptr = std::shared_ptr<HttpServer>;
    
    HttpServer(const toolkit::EventPoller::Ptr& poller = nullptr);
    ~HttpServer() override;
    
    void start(uint16_t port, const std::string& host = "0.0.0.0") override;
    void stop() override;
    
    bool isRunning() const override;
    uint16_t getPort() const override;
    
    // 注册 API 处理器
    void regHandler(const std::string& path, HttpRequestHandler handler);
    
    // 静态文件服务
    void setStaticPath(const std::string& path);
    
private:
    toolkit::TcpServer::Ptr _server;
    std::map<std::string, HttpRequestHandler> _handlers;
    std::string _static_path;
};
```

---

### 18.2.5 WebApi - Web API 接口

**文件**: `src/Server/WebApi.h`

```cpp
class WebApi {
public:
    // 初始化 API 路由
    static void initApi();
    
    // 注册自定义 API
    static void regApi(const std::string& path, 
                      HttpMethod method,
                      ApiHandler handler);
    
    // 常用 API 处理器
    static void handleGetApiList(const HttpRequest& req, HttpResponse& res);
    static void handleGetMediaList(const HttpRequest& req, HttpResponse& res);
    static void handleCloseStream(const HttpRequest& req, HttpResponse& res);
    static void handleAddStreamProxy(const HttpRequest& req, HttpResponse& res);
    static void handleStartRecord(const HttpRequest& req, HttpResponse& res);
    static void handleStopRecord(const HttpRequest& req, HttpResponse& res);
    static void handleGetSnap(const HttpRequest& req, HttpResponse& res);
};
```

**API 列表**:

| API 路径 | 方法 | 功能 |
|---------|------|------|
| /index/api/getApiList | GET | 获取 API 列表 |
| /index/api/getMediaList | GET | 获取媒体流列表 |
| /index/api/getMediaInfo | GET | 获取媒体流信息 |
| /index/api/closeStream | POST | 关闭流 |
| /index/api/closeStreams | POST | 批量关闭流 |
| /index/api/addStreamProxy | POST | 添加流代理 |
| /index/api/delStreamProxy | POST | 删除流代理 |
| /index/api/addFFmpegSource | POST | 添加 FFmpeg 源 |
| /index/api/delFFmpegSource | POST | 删除 FFmpeg 源 |
| /index/api/startRecord | POST | 开始录制 |
| /index/api/stopRecord | POST | 停止录制 |
| /index/api/isRecording | GET | 查询录制状态 |
| /index/api/getSnap | GET | 获取截图 |
| /index/api/addStreamPusherProxy | POST | 添加推流代理 |
| /index/api/delStreamPusherProxy | POST | 删除推流代理 |
| /index/api/getStatistic | GET | 获取统计信息 |
| /index/api/getThreadsLoad | GET | 获取线程负载 |
| /index/api/getServerConfig | GET | 获取服务器配置 |
| /index/api/setServerConfig | POST | 设置服务器配置 |
| /index/api/restartServer | POST | 重启服务器 |

---

### 18.2.6 WebHook - WebHook 事件通知

**文件**: `src/Server/WebHook.h`

```cpp
class WebHook {
public:
    // 启动 WebHook 服务
    static void init();
    
    // 事件通知
    static void onPublish(const MediaInfo& info);      // 推流事件
    static void onPlay(const MediaInfo& info);         // 播放事件
    static void onStreamNoneReader(const MediaInfo& info);  // 无人观看
    static void onStreamNotFound(const MediaInfo& info);    // 流不存在
    static void onServerStarted();                     // 服务器启动
    static void onServerKeepalive();                   // 保活
    static void onSendRtpStopped(const MediaInfo& info);    // RTP 发送停止
    static void onRtpServerTimeout(const MediaInfo& info);  // RTP 服务器超时
    static void onRecordMp4(const RecordInfo& info);   // MP4 录制完成
    static void onRecordTs(const RecordInfo& info);    // TS 录制完成
    static void onShellLogin(const ShellLoginInfo& info);   // Shell 登录
    static void onFlowReport(const FlowReport& info);  // 流量报告
};
```

**WebHook 配置**:
```ini
[hook]
# 是否启用 hook
enable=1

# WebHook 服务器地址
url=http://127.0.0.1:8080/index/hook

# 超时时间（秒）
timeoutSec=10

# 事件开关
on_publish=1
on_play=1
on_stream_none_reader=1
on_stream_not_found=1
on_server_started=1
on_server_keepalive=1
on_send_rtp_stopped=1
on_rtp_server_timeout=1
on_record_mp4=1
on_record_ts=1
on_shell_login=1
on_flow_report=1

# 保活间隔（秒）
alive_interval=30

# 重试次数
retry=3

# 重试间隔（秒）
retry_interval=3
```

**WebHook 请求格式**:
```json
// on_publish 请求
{
    "action": "on_publish",
    "schema": "rtmp",
    "vhost": "__defaultVhost__",
    "app": "live",
    "stream": "test",
    "params": "",
    "ip": "192.168.1.100",
    "port": 54321
}

// on_publish 响应（允许推流）
{
    "code": 0,
    "msg": "success"
}

// on_publish 响应（拒绝推流）
{
    "code": -1,
    "msg": "authentication failed"
}
```

---

### 18.2.7 AuthManager - 鉴权管理器

**文件**: `src/Server/AuthManager.h`

```cpp
class AuthManager {
public:
    static AuthManager& Instance();
    
    // 添加鉴权规则
    void addRule(const std::string& vhost,
                const std::string& app,
                const std::string& stream,
                const std::string& secret);
    
    // 验证鉴权
    bool verify(const std::string& vhost,
               const std::string& app,
               const std::string& stream,
               const std::string& token);
    
    // 生成 token
    std::string generateToken(const std::string& vhost,
                             const std::string& app,
                             const std::string& stream,
                             const std::string& secret,
                             uint64_t expire_time);
    
    // 检查是否启用鉴权
    bool isEnabled() const;
    void setEnabled(bool enabled);
    
private:
    bool _enabled = false;
    std::map<std::string, std::string> _secrets;
    std::mutex _mutex;
};
```

**鉴权流程**:
```
1. 客户端请求推流/播放
        ↓
2. 服务器检查是否启用鉴权
        ↓
3. 从 URL 参数提取 token
   例: rtmp://localhost/live/stream?token=xxx
        ↓
4. 验证 token 有效性
   - 解析 token
   - 检查签名
   - 检查过期时间
        ↓
5. 鉴权通过 → 允许访问
   鉴权失败 → 拒绝访问
```

---

### 18.2.8 ConfigManager - 配置管理器

**文件**: `src/Server/ConfigManager.h`

```cpp
class ConfigManager {
public:
    static ConfigManager& Instance();
    
    // 加载配置
    bool load(const std::string& file);
    
    // 保存配置
    bool save(const std::string& file);
    
    // 获取配置项
    std::string get(const std::string& key, const std::string& default_val = "");
    int getInt(const std::string& key, int default_val = 0);
    bool getBool(const std::string& key, bool default_val = false);
    float getFloat(const std::string& key, float default_val = 0.0f);
    
    // 设置配置项
    void set(const std::string& key, const std::string& val);
    void setInt(const std::string& key, int val);
    void setBool(const std::string& key, bool val);
    void setFloat(const std::string& key, float val);
    
    // 获取配置节
    std::vector<std::string> getSections();
    std::map<std::string, std::string> getSection(const std::string& section);
    
private:
    std::map<std::string, std::map<std::string, std::string>> _config;
    std::mutex _mutex;
};
```

---

## 18.3 类关系图

```
ServerBase (服务器基类)
    ├── RtmpServer (RTMP 服务)
    ├── RtspServer (RTSP 服务)
    ├── HttpServer (HTTP 服务)
    └── SrtServer (SRT 服务)

WebApi (API 接口)
WebHook (事件通知)
AuthManager (鉴权管理)
ConfigManager (配置管理)
```

---

## 18.4 关键流程

### 18.4.1 服务器启动流程

```
1. 加载配置文件
        ↓
2. 初始化日志系统
        ↓
3. 创建 EventPollerPool
        ↓
4. 启动各协议服务器
   - RTMP Server
   - RTSP Server
   - HTTP Server
   - SRT Server
        ↓
5. 初始化 WebApi
        ↓
6. 初始化 WebHook
        ↓
7. 发送 on_server_started 事件
        ↓
8. 进入主循环
```

### 18.4.2 API 请求处理流程

```
1. HTTP 服务器接收请求
        ↓
2. 解析 URL 和方法
        ↓
3. 查找对应的 API Handler
        ↓
4. 解析请求参数
        ↓
5. 执行业务逻辑
        ↓
6. 构造响应数据
        ↓
7. 返回 JSON 响应
```

---

## 18.5 配置参数

```ini
; 服务器配置
[general]
# 是否启用 API
enable_api=1

# 是否启用 WebHook
enable_hook=1

# 是否启用鉴权
enable_auth=0

# 工作线程数
thread_num=4

; RTMP 服务器
[rtmp]
port=1935

; RTSP 服务器
[rtsp]
port=554

; HTTP 服务器
[http]
port=80
# 是否启用 HTTPS
ssl=0
# SSL 证书
cert=
key=

; SRT 服务器
[srt]
port=9000

; API 配置
[api]
# API 访问密钥
secret=
# 是否开启调试模式
debug=0
```

---

## 18.6 调试技巧

```cpp
// 1. 打印服务器状态
void dumpServerStatus() {
    InfoL << "Server status:"
          << "\n  RTMP: " << (rtmp_server->isRunning() ? "running" : "stopped")
          << " port=" << rtmp_server->getPort()
          << "\n  RTSP: " << (rtsp_server->isRunning() ? "running" : "stopped")
          << " port=" << rtsp_server->getPort()
          << "\n  HTTP: " << (http_server->isRunning() ? "running" : "stopped")
          << " port=" << http_server->getPort();
}

// 2. 测试 API
curl -X GET "http://localhost/index/api/getMediaList"

// 3. 测试 WebHook
curl -X POST "http://localhost:8080/index/hook" \
  -H "Content-Type: application/json" \
  -d '{"action":"on_publish","schema":"rtmp","vhost":"__defaultVhost__","app":"live","stream":"test"}'
```

---

## 18.7 相关文档

- [09. RTMP 协议实现](../04_协议适配层-Session/09_RTMP协议实现.md)
- [10. RTSP 协议实现](../04_协议适配层-Session/10_RTSP协议实现.md)
- [11. HTTP 协议与流媒体](../04_协议适配层-Session/11_HTTP协议与流媒体.md)
- [16. 播放器详解](../06_播放器与推流器/16_播放器详解.md)
- [17. 推流器详解](../06_播放器与推流器/17_推流器详解.md)

---

*最后更新: 2026-04-22*