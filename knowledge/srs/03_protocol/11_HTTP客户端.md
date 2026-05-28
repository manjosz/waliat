---
tags: ['srs', 'streaming', 'server']
---

# 312 HTTP客户端

> 对应源码：`src/protocol/srs_protocol_http_client.hpp`

## 1. 模块概述

带SSL支持的HTTP客户端，支持GET/POST请求，自动处理HTTPS连接。

## 2. SrsSslClient

```cpp
class SrsSslClient : public ISrsReader, public ISrsStreamWriter {
private:
    SrsTcpClient *transport_;
    SSL_CTX *ssl_ctx_;
    SSL *ssl_;
    BIO *bio_in_, *bio_out_;
public:
    SrsSslClient(SrsTcpClient *tcp);
    virtual srs_error_t handshake(const std::string &host);
    virtual srs_error_t read/write(void *buf, size_t size, ssize_t *nread/*nwrite*/);
};
```

## 3. SrsHttpClient

```cpp
class SrsHttpClient {
private:
    SrsTcpClient *transport_;
    SrsHttpParser *parser_;
    std::map<std::string, std::string> headers_;
    SrsNetworkKbps *kbps_;
    srs_utime_t timeout_, recv_timeout_;
    std::string schema_, host_;
    int port_;
    SrsSslClient *ssl_transport_;
public:
    virtual srs_error_t initialize(std::string schema, std::string h, int p, srs_utime_t tm = 30s);
    virtual SrsHttpClient *set_header(std::string k, std::string v);
    virtual srs_error_t post(std::string path, std::string req, ISrsHttpMessage **ppmsg);
    virtual srs_error_t get(std::string path, std::string req, ISrsHttpMessage **ppmsg);
};
```

> 宏：`SRS_HTTP_CLIENT_TIMEOUT` = `30 * SRS_UTIME_SECONDS`

## 4. 设计要点

- **自动HTTPS支持**：`SrsSslClient`组合`SrsTcpClient`，透明处理SSL握手
- **连接复用**：`initialize()`一次，可多次`get()`/`post()`
- **自定义Header**：`set_header()`支持添加任意HTTP头

---

*关联文档：[310_HTTP连接](310_HTTP连接.md)、[311_HTTP栈](311_HTTP栈.md)*
*对应源码文件：`src/protocol/srs_protocol_http_client.hpp`*
