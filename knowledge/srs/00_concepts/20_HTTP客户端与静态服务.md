---
tags: ['srs', 'streaming', 'server']
---

# SRS HTTP客户端与静态服务

> **版本**: v1.0  
> **更新日期**: 2026-04-20  
> **适用版本**: SRS 最新版  
> **相关源码**: src/app/srs_app_http_client.hpp, src/app/srs_app_http_static.hpp, src/protocol/srs_protocol_http_client.hpp

---

## 1. HTTP客户端

### 1.1 SrsHttpClient - HTTP客户端

**类定义** (srs_app_http_client.hpp):

```cpp
// HTTP客户端
class SrsHttpClient
{
private:
    // 连接状态
    bool connected_;
    // 超时时间
    srs_utime_t timeout_;
    // 目标主机
    std::string host_;
    int port_;
    // 是否使用HTTPS
    bool https_;
    // 连接
    ISrsProtocolReaderWriter* io_;
    // 解析器
    SrsHttpParser* parser_;
    // 接收的字节数
    int64_t recv_bytes_;
    // 发送的字节数
    int64_t send_bytes_;
    
public:
    SrsHttpClient();
    virtual ~SrsHttpClient();
    
public:
    // 初始化
    virtual srs_error_t initialize(const std::string& host, int port, 
                                    srs_utime_t timeout = SRS_CONSTS_HTTP_TMMS);
    // 发送GET请求
    virtual srs_error_t get(const std::string& path, 
                             const std::map<std::string, std::string>& headers,
                             ISrsHttpMessage** msg);
    // 发送POST请求
    virtual srs_error_t post(const std::string& path, 
                              const std::map<std::string, std::string>& headers,
                              const char* body, int body_size,
                              ISrsHttpMessage** msg);
    // 发送请求
    virtual srs_error_t request(const std::string& method, 
                                 const std::string& path,
                                 const std::map<std::string, std::string>& headers,
                                 const char* body, int body_size,
                                 ISrsHttpMessage** msg);
    // 关闭连接
    virtual void close();
};
```

### 1.2 使用示例

```cpp
// 创建HTTP客户端
SrsHttpClient client;
client.initialize("api.example.com", 80, 30 * SRS_UTIME_SECONDS);

// 发送GET请求
ISrsHttpMessage* msg = NULL;
std::map<std::string, std::string> headers;
headers["Authorization"] = "Bearer token123";

srs_error_t err = client.get("/api/v1/status", headers, &msg);
if (err == srs_success) {
    // 读取响应
    int status_code = msg->status_code();
    std::string body = msg->body();
    srs_trace("Status: %d, Body: %s", status_code, body.c_str());
}
srs_freep(msg);

// 发送POST请求
std::string json_body = "{\"key\":\"value\"}";
err = client.post("/api/v1/data", headers, 
                   json_body.c_str(), json_body.length(), &msg);
```

---

## 2. HTTP静态服务

### 2.1 SrsHttpStaticServer - 静态文件服务

**类定义** (srs_app_http_static.hpp):

```cpp
// HTTP静态文件服务器
class SrsHttpStaticServer : public ISrsReloadHandler
{
private:
    // HTTP服务器
    SrsHttpServeMux* mux_;
    // 监听端口
    std::vector<SrsTcpListener*> listeners_;
    // 静态文件根目录
    std::string root_;
    
public:
    SrsHttpStaticServer(SrsServer* s);
    virtual ~SrsHttpStaticServer();
    
public:
    // 初始化
    virtual srs_error_t initialize();
    // 启动服务
    virtual srs_error_t listen();
    // 停止服务
    virtual void stop();
    // 热重载
    virtual srs_error_t on_reload_vhost_http_static(std::string vhost);
    
private:
    // 注册静态文件处理器
    virtual srs_error_t mount_static_files();
};
```

### 2.2 配置说明

```conf
vhost __defaultVhost__ {
    # HTTP静态服务配置
    http_static {
        enabled     on;
        # 静态文件根目录
        dir         ./objs/nginx/html;
        # 挂载路径
        mount       /;
    }
}
```

### 2.3 文件服务流程

```
客户端请求: GET /index.html
    ↓
SrsHttpStaticServer::mount_static_files()
    ↓
查找文件: ./objs/nginx/html/index.html
    ↓
文件存在 → 读取文件内容
    ↓
设置Content-Type
    ↓
返回HTTP响应
```

---

## 3. 协议层HTTP客户端

### 3.1 srs_protocol_http_client

**类定义** (srs_protocol_http_client.hpp):

```cpp
// 协议层HTTP客户端
class SrsHttpCurl
{
public:
    SrsHttpCurl();
    virtual ~SrsHttpCurl();
    
public:
    // 初始化
    virtual srs_error_t initialize();
    // GET请求
    virtual srs_error_t get(const std::string& url, 
                             std::string& response);
    // POST请求
    virtual srs_error_t post(const std::string& url, 
                              const std::string& data,
                              std::string& response);
};
```

---

## 4. 总结

### 4.1 HTTP客户端特点

| 特性 | SrsHttpClient | SrsHttpCurl |
|------|---------------|-------------|
| **层级** | App层 | Protocol层 |
| **依赖** | SRS协程 | 外部库(curl) |
| **功能** | 完整HTTP客户端 | 简单HTTP请求 |
| **适用场景** | 内部服务调用 | 外部API调用 |

### 4.2 源码对应

| 功能 | 源码文件 |
|------|---------|
| App层HTTP客户端 | src/app/srs_app_http_client.hpp |
| HTTP静态服务 | src/app/srs_app_http_static.hpp |
| 协议层HTTP客户端 | src/protocol/srs_protocol_http_client.hpp |

---

**文档版本**: v1.0  
**更新日期**: 2026-04-20  
**维护者**: SRS 学习文档项目组
