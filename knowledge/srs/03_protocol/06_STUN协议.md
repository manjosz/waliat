---
tags: ['srs', 'streaming', 'server', 'protocol']
---

# 307 STUN协议

> 对应源码：`src/protocol/srs_protocol_rtc_stun.hpp`（111行）

## 1. 模块概述

实现RFC 5389 STUN协议，用于WebRTC ICE连接建立。包含消息编解码、HMAC-SHA256和CRC32校验。

## 2. 常量

| 名称 | 值 | 说明 |
|:---|:---|:---|
| `kStunMagicCookie` | `0x2112A442` | STUN Magic Cookie（RFC 5389） |

## 3. 枚举

### 3.1 SrsStunMessageType（消息类型枚举）

```cpp
enum SrsStunMessageType {
    BindingRequest         = 0x0001,  // 绑定请求
    BindingResponse        = 0x0101,  // 绑定响应
    BindingErrorResponse   = 0x0111,  // 绑定错误响应
    SharedSecretRequest    = 0x0002,  // 共享密钥请求
    SharedSecretResponse   = 0x0102,  // 共享密钥响应
    SharedSecretErrorResponse = 0x0112, // 共享密钥错误响应
};
```

### 3.2 SrsStunMessageAttribute（属性类型枚举）

```cpp
enum SrsStunMessageAttribute {
    // RFC 3489 Section 11.2
    MappedAddress    = 0x0001,
    ResponseAddress  = 0x0002,
    ChangeRequest    = 0x0003,
    SourceAddress    = 0x0004,
    ChangedAddress   = 0x0005,
    Username         = 0x0006,
    Password         = 0x0007,
    MessageIntegrity = 0x0008,
    ErrorCode        = 0x0009,
    UnknownAttributes = 0x000A,
    ReflectedFrom    = 0x000B,
    // RFC 5389 Section 18.2
    Realm            = 0x0014,
    Nonce            = 0x0015,
    XorMappedAddress = 0x0020,
    Software         = 0x8022,
    AlternateServer  = 0x8023,
    Fingerprint      = 0x8028,
    // ICE扩展
    Priority         = 0x0024,
    UseCandidate     = 0x0025,
    IceControlled    = 0x8029,
    IceControlling   = 0x802A,
};
```

## 4. SrsStunPacket（STUN消息编解码）

```cpp
class SrsStunPacket {
private:
    uint16_t message_type_;
    std::string username_;
    std::string local_ufrag_;
    std::string remote_ufrag_;
    std::string transcation_id_;
    uint32_t mapped_address_;
    uint16_t mapped_port_;
    bool use_candidate_;
    bool ice_controlled_;
    bool ice_controlling_;

public:
    // 类型判断
    bool is_binding_request() const;
    bool is_binding_response() const;
    uint16_t get_message_type() const;

    // 获取字段
    std::string get_username/local_ufrag/remote_ufrag/transcation_id() const;
    uint32_t get_mapped_address() const;
    uint16_t get_mapped_port() const;
    bool get_ice_controlled/controlling/use_candidate() const;

    // 设置字段
    void set_message_type/local_ufrag/remote_ufrag/transcation_id/mapped_address/mapped_port();

    // 编解码
    srs_error_t decode(const char *buf, const int nb_buf);
    srs_error_t encode(const std::string &pwd, SrsBuffer *stream);

private:
    srs_error_t encode_binding_response(const std::string &pwd, SrsBuffer *stream);
    std::string encode_username();
    std::string encode_mapped_address();
    std::string encode_hmac(char *hmac_buf, const int hmac_buf_len);
    std::string encode_fingerprint(uint32_t crc32);
};
```

> `encode()`流程：构建Header → USERNAME → XOR-MAPPED-ADDRESS → HMAC-SHA256(Message Integrity) → Fingerprint(CRC32)。`decode()`反向解析验证。

## 5. 自由函数

| 函数 | 签名 | 说明 |
|:---|:---|:---|
| `srs_crc32_ieee` | `uint32_t(const void *buf, int size, uint32_t previous = 0)` | IEEE CRC32计算（用于STUN Fingerprint） |

## 6. 设计要点

- **HMAC+CRC32双重校验**：`encode()`先计算HMAC-SHA256作为MessageIntegrity，再计算CRC32作为Fingerprint，确保消息完整性
- **ICE扩展属性**：`Priority`、`UseCandidate`、`IceControlled`、`IceControlling`直接支持ICE协议

## 7. 工程参考

- **STUN的HMAC+CRC32双重校验**流程是标准实现，可直接参考

---

*关联文档：[308_SRT协议](308_SRT协议.md)、[309_ST协程封装](309_ST协程封装.md)*
*对应源码文件：`src/protocol/srs_protocol_rtc_stun.hpp`*
