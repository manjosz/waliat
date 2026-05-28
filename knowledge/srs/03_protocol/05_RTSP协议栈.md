---
tags: ['srs', 'streaming', 'server', 'protocol']
---

# 306 RTSP协议栈

> 对应源码：`src/protocol/srs_protocol_rtsp_stack.hpp`（398行）

## 1. 模块概述

实现RFC 2326 RTSP协议的消息解析与响应编码，支持11种方法、Transport协商、请求/响应消息格式。

## 2. 宏定义

### 2.1 行终止符

| 宏 | 值 | 说明 |
|:---|:---|:---|
| `SRS_RTSP_CR` | `0x0D` | 回车 |
| `SRS_RTSP_LF` | `0x0A` | 换行 |
| `SRS_RTSP_SP` | `0x20` | 空格 |
| `SRS_RTSP_CRLF` | `"\r\n"` | 行结束 |
| `SRS_RTSP_CRLFCRLF` | `"\r\n\r\n"` | 头部结束 |

### 2.2 RTSP Token

| 宏 | 值 | 对应RFC 2326章节 |
|:---|:---|:---|
| `SRS_RTSP_TOKEN_CSEQ` | `"CSeq"` | 12.17 |
| `SRS_RTSP_TOKEN_PUBLIC` | `"Public"` | - |
| `SRS_RTSP_TOKEN_CONTENT_TYPE` | `"Content-Type"` | 12.16 |
| `SRS_RTSP_TOKEN_CONTENT_LENGTH` | `"Content-Length"` | 12.14 |
| `SRS_RTSP_TOKEN_TRANSPORT` | `"Transport"` | 12.39 |
| `SRS_RTSP_TOKEN_SESSION` | `"Session"` | 12.37 |
| `SRS_RTSP_TOKEN_ACCEPT` | `"Accept"` | - |
| `SRS_RTSP_TOKEN_USER_AGENT` | `"User-Agent"` | - |
| `SRS_RTSP_TOKEN_RANGE` | `"Range"` | - |

### 2.3 RTSP方法字符串

| 宏 | 值 | 说明 |
|:---|:---|:---|
| `SRS_RTSP_METHOD_OPTIONS` | `"OPTIONS"` | 能力查询 |
| `SRS_RTSP_METHOD_DESCRIBE` | `"DESCRIBE"` | 媒体描述请求 |
| `SRS_RTSP_METHOD_ANNOUNCE` | `"ANNOUNCE"` | 媒体描述推送 |
| `SRS_RTSP_METHOD_SETUP` | `"SETUP"` | 传输参数协商 |
| `SRS_RTSP_METHOD_PLAY` | `"PLAY"` | 开始播放 |
| `SRS_RTSP_METHOD_PAUSE` | `"PAUSE"` | 暂停播放 |
| `SRS_RTSP_METHOD_TEARDOWN` | `"TEARDOWN"` | 拆除会话 |
| `SRS_RTSP_METHOD_GET_PARAMETER` | `"GET_PARAMETER"` | 获取参数 |
| `SRS_RTSP_METHOD_SET_PARAMETER` | `"SET_PARAMETER"` | 设置参数 |
| `SRS_RTSP_METHOD_REDIRECT` | `"REDIRECT"` | 重定向 |
| `SRS_RTSP_METHOD_RECORD` | `"RECORD"` | 开始录制 |

> `SRS_RTSP_VERSION` = `"RTSP/1.0"`

## 3. 枚举

### 3.1 SrsRtspMethod（方法位掩码枚举）

```cpp
enum SrsRtspMethod {
    SrsRtspMethodDescribe     = 0x0001,
    SrsRtspMethodAnnounce     = 0x0002,
    SrsRtspMethodGetParameter = 0x0004,
    SrsRtspMethodOptions      = 0x0008,
    SrsRtspMethodPause        = 0x0010,
    SrsRtspMethodPlay         = 0x0020,
    SrsRtspMethodRecord       = 0x0040,
    SrsRtspMethodRedirect     = 0x0080,
    SrsRtspMethodSetup        = 0x0100,
    SrsRtspMethodSetParameter = 0x0200,
    SrsRtspMethodTeardown     = 0x0400,
};
```

> 位掩码设计允许`|`运算组合多个方法，用于OPTIONS响应的Public头。

### 3.2 SrsRtspTokenState（Token解析状态枚举）

```cpp
enum SrsRtspTokenState {
    SrsRtspTokenStateError  = 100,  // 解析失败（默认状态）
    SrsRtspTokenStateNormal = 101,  // Token后跟SP
    SrsRtspTokenStateEOF    = 102,  // Token后跟CRLF
};
```

## 4. 核心类

### 4.1 SrsRtspTransport（传输参数）

```cpp
class SrsRtspTransport {
public:
    std::string transport_;        // 传输协议
    std::string profile_;          // 传输profile
    std::string lower_transport_;  // 底层传输
    std::string cast_type_;        // unicast | multicast（默认multicast）
    std::string interleaved_;      // 交织通道参数
    int interleaved_min_, interleaved_max_;
    std::string mode_;             // PLAY | RECORD（默认PLAY）
    int client_port_min_, client_port_max_;  // RTP/RTCP端口对

    virtual srs_error_t parse(std::string attr);
    virtual void copy(SrsRtspTransport *src);
};
```

### 4.2 SrsRtspRequest（RTSP请求消息）

```cpp
class SrsRtspRequest {
public:
    std::string method_;           // 请求方法
    std::string uri_;              // 请求URI
    std::string version_;          // RTSP版本
    long seq_;                     // CSeq序列号
    std::string content_type_, session_;
    long content_length_;
    SrsRtspTransport *transport_;  // Transport头解析结果（SETUP时使用）
    int stream_id_;                // 从URI解析的流ID
    std::string accept_, user_agent_, range_;

    virtual bool is_options();
    virtual bool is_describe();
    virtual bool is_setup();
    virtual bool is_play();
    virtual bool is_teardown();
};
```

### 4.3 SrsRtspResponse（RTSP响应基类）

```cpp
class SrsRtspResponse {
public:
    int status_;          // 状态码
    long seq_;            // CSeq（与请求配对）
    std::string session_; // Session ID

    virtual srs_error_t encode(std::stringstream &ss);
protected:
    virtual srs_error_t encode_header(std::stringstream &ss); // 子类覆写
};
```

### 4.4 响应子类（模板方法模式）

| 类 | 继承 | 新增成员 | encode_header行为 |
|:---|:---|:---|:---|
| `SrsRtspOptionsResponse` | `SrsRtspResponse` | `SrsRtspMethod methods_` | 添加`Public`头列出支持的方法 |
| `SrsRtspDescribeResponse` | `SrsRtspResponse` | `std::string sdp_` | 添加`Content-Type: application/sdp` + SDP body |
| `SrsRtspSetupResponse` | `SrsRtspResponse` | 端口、Transport、SSRC | 添加`Transport`头和`Session`头 |
| `SrsRtspPlayResponse` | `SrsRtspResponse` | 无 | 添加`Session`头 |

### 4.5 SrsRtspStack（RTSP协议栈引擎）

```cpp
class SrsRtspStack {
private:
    SrsSimpleStream *buf_;            // 字节缓存
    ISrsProtocolReadWriter *skt_;     // 底层传输（组合而非继承）

public:
    virtual srs_error_t recv_message(SrsRtspRequest **preq);
    virtual srs_error_t try_consume_rtcp_frame();  // 尝试消费交织RTCP帧
    virtual srs_error_t send_message(SrsRtspResponse *res);

private:
    virtual srs_error_t recv_token(std::string &token, SrsRtspTokenState &state, ...);
    virtual srs_error_t recv_token_normal(std::string &token);
    virtual srs_error_t recv_token_eof(std::string &token);
    virtual srs_error_t recv_token_util_eof(std::string &token, int *pconsumed = NULL);
};
```

## 5. 类关系总览

```
RTSP层:
  SrsRtspStack (协议引擎)
    ├── recv_message() → SrsRtspRequest
    │     └── SrsRtspTransport *transport_
    └── send_message() ← SrsRtspResponse (基类)
          ├── SrsRtspOptionsResponse
          ├── SrsRtspDescribeResponse
          ├── SrsRtspSetupResponse
          └── SrsRtspPlayResponse
```

## 6. 设计要点

- **RTSP位掩码方法枚举**：`SrsRtspMethod`每个方法占一个bit位，支持`|`组合
- **模板方法模式**：`SrsRtspResponse::encode()`调用虚函数`encode_header()`，子类只需覆写头部编码逻辑
- **RTCP交织帧消费**：`try_consume_rtcp_frame()`支持在RTSP交织传输中检测和消费RTCP帧

## 7. 工程参考

- **RTSP位掩码方法枚举**是协议实现的经典模式，若支持RTSP可采用类似设计
- **模板方法模式**在响应编码中的应用非常优雅，避免大量if-else分支
- **RTCP交织帧的检测与消费**是RTSP over TCP传输的关键细节

---

*关联文档：[305_SDP协议](305_SDP协议.md)*
*对应源码文件：`src/protocol/srs_protocol_rtsp_stack.hpp`*
