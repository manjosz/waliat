---
tags: ['srs', 'streaming', 'server']
---

# 304 RTMP握手

> 对应源码：`src/protocol/srs_protocol_rtmp_handshake.hpp`（462行）

## 1. 模块概述

RTMP握手模块实现DH密钥交换、C1/S1/C2/S2结构解析、Simple/Complex双路径握手，是RTMP连接建立的第一步。

## 2. 辅助类

### 2.1 SrsHandshakeBytes（握手字节缓存）

```cpp
class SrsHandshakeBytes {
public:
    uint32_t proxy_real_ip_;  // RTMP proxy场景的真实IP

    char *c0c1_;      // [1+1536] 客户端握手第一阶段
    char *s0s1s2_;    // [1+1536+1536] 服务端握手响应
    char *c2_;        // [1536] 客户端握手第二阶段

public:
    virtual srs_error_t read_c0c1(ISrsProtocolReader *io);
    virtual srs_error_t read_s0s1s2(ISrsProtocolReader *io);
    virtual srs_error_t read_c2(ISrsProtocolReader *io);
    virtual srs_error_t create_c0c1();
    virtual srs_error_t create_s0s1s2(const char *c1 = NULL);
    virtual srs_error_t create_c2();
};
```

## 3. 握手核心类

### 3.1 SrsDH（Diffie-Hellman密钥交换）

```cpp
class SrsDH {
private:
    DH *pdh;
public:
    virtual srs_error_t initialize(bool ensure_128bytes_public_key = false);
    virtual srs_error_t copy_public_key(char *pkey, int32_t &pkey_size);
    virtual srs_error_t copy_shared_key(const char *ppkey, int32_t ppkey_size, char *skey, int32_t &skey_size);
};
```

> OpenSSL DH封装。`ensure_128bytes_public_key`确保公钥为128字节（OpenSSL有时生成127字节）。

### 3.2 SrsKeyBlock（764字节Key结构）

```cpp
class SrsKeyBlock {
public:
    char *random0_;          // (offset) bytes
    int random0_size_;
    char key_[128];          // 128 bytes DH密钥
    char *random1_;          // (764-offset-128-4) bytes
    int random1_size_;
    int32_t offset_;         // 4 bytes

    srs_error_t parse(SrsBuffer *stream);
};
```

### 3.3 SrsDigestBlock（764字节Digest结构）

```cpp
class SrsDigestBlock {
public:
    int32_t offset_;          // 4 bytes
    char *random0_;           // (offset) bytes
    int random0_size_;
    char digest_[32];         // 32 bytes SHA256摘要
    char *random1_;           // (764-4-offset-32) bytes
    int random1_size_;

    srs_error_t parse(SrsBuffer *stream);
};
```

### 3.4 SrsC1S1Strategy（策略抽象基类）

```cpp
class SrsC1S1Strategy {
protected:
    SrsKeyBlock key_;
    SrsDigestBlock digest_;
public:
    virtual srs_schema_type schema() = 0;        // 返回schema0或schema1
    virtual char *get_digest();
    virtual char *get_key();
    virtual srs_error_t dump(SrsC1S1 *owner, char *_c1s1, int size);
    virtual srs_error_t parse(char *_c1s1, int size) = 0;

    // 客户端：创建并签名C1
    virtual srs_error_t c1_create(SrsC1S1 *owner);
    // 服务端：验证C1摘要
    virtual srs_error_t c1_validate_digest(SrsC1S1 *owner, bool &is_valid);
    // 服务端：创建并签名S1
    virtual srs_error_t s1_create(SrsC1S1 *owner, SrsC1S1 *c1);
    // 服务端：验证S1摘要
    virtual srs_error_t s1_validate_digest(SrsC1S1 *owner, bool &is_valid);
};
```

> 策略模式：`Schema0`（key-digest序列）和`Schema1`（digest-key序列）实现不同的C1/S1字节布局。FMS要求schema1否则连接失败。

### 3.5 Schema实现

| 类 | 继承 | 布局 |
|:---|:---|:---|
| `SrsC1S1StrategySchema0` | `SrsC1S1Strategy` | 4B time + 4B version + **764B key** + 764B digest |
| `SrsC1S1StrategySchema1` | `SrsC1S1Strategy` | 4B time + 4B version + 764B digest + **764B key** |

### 3.6 SrsC1S1（C1/S1复合结构）

```cpp
class SrsC1S1 {
public:
    int32_t time_;                   // 4 bytes 时间戳
    int32_t version_;                // 4 bytes 版本
    SrsC1S1Strategy *payload_;       // 策略对象（764+764 bytes）

    srs_schema_type schema();
    char *get_digest();
    char *get_key();
    srs_error_t dump(char *_c1s1, int size);
    srs_error_t parse(char *c1s1, int size, srs_schema_type schema);

    srs_error_t c1_create(srs_schema_type schema);
    srs_error_t c1_validate_digest(bool &is_valid);
    srs_error_t s1_create(SrsC1S1 *c1);
    srs_error_t s1_validate_digest(bool &is_valid);
};
```

### 3.7 SrsC2S2（C2/S2验证结构）

```cpp
class SrsC2S2 {
public:
    char random_[1504];    // 随机数据
    char digest_[32];      // HMAC-SHA256摘要

    srs_error_t dump(char *_c2s2, int size);
    srs_error_t parse(char *_c2s2, int size);

    // 客户端
    srs_error_t c2_create(SrsC1S1 *s1);
    srs_error_t s2_validate(SrsC1S1 *c1, bool &is_valid);
    // 服务端
    srs_error_t s2_create(SrsC1S1 *c1);
    srs_error_t c2_validate(SrsC1S1 *s1, bool &is_valid);
};
```

## 4. 握手策略类

### 4.1 SrsSimpleHandshake

```cpp
class SrsSimpleHandshake {
public:
    virtual srs_error_t handshake_with_client(SrsHandshakeBytes *hs_bytes, ISrsProtocolReadWriter *io);
    virtual srs_error_t handshake_with_server(SrsHandshakeBytes *hs_bytes, ISrsProtocolReadWriter *io);
};
```

### 4.2 SrsComplexHandshake

```cpp
class SrsComplexHandshake {
public:
    // 失败返回 ERROR_RTMP_TRY_SIMPLE_HS 时需降级为simple handshake
    virtual srs_error_t handshake_with_client(SrsHandshakeBytes *hs_bytes, ISrsProtocolReadWriter *io);
    virtual srs_error_t handshake_with_server(SrsHandshakeBytes *hs_bytes, ISrsProtocolReadWriter *io);
};
```

> 握手策略：服务端和客户端均先尝试Complex Handshake，失败后降级为Simple Handshake。Simple Handshake仅交换时间戳和随机数，不做DH密钥交换。

## 5. 自由函数与常量

| 函数/常量 | 说明 |
|:---|:---|
| `openssl_HMACsha256()` | HMAC-SHA256计算 |
| `openssl_generate_key()` | DH公钥生成 |
| `SrsGenuineFMSKey[]` | Flash Media Server密钥 |
| `SrsGenuineFPKey[]` | Flash Player密钥 |
| `SRS_OpensslHashSize` | HMAC-SHA256摘要生成用哈希大小（512） |

## 6. 类关系总览

```
握手模块 (srs_internal):
  SrsComplexHandshake / SrsSimpleHandshake
    └── SrsHandshakeBytes
    └── SrsDH (OpenSSL DH封装)
    └── SrsC1S1
          └── SrsC1S1Strategy *payload_
                ├── SrsC1S1StrategySchema0
                └── SrsC1S1StrategySchema1
    └── SrsC2S2
```

## 7. 设计要点

- **握手降级策略**：先尝试Complex Handshake（DH+HMAC），失败返回`ERROR_RTMP_TRY_SIMPLE_HS`后降级为Simple Handshake
- **策略模式**：C1/S1的key/digest布局通过`SrsC1S1Strategy`抽象，Schema0和Schema1分别实现
- **SrsC1S1策略对象**负责完整的C1/S1创建、签名、验证流程

## 8. 工程参考

- **握手降级策略**（Complex→Simple）的容错设计值得参考
- **SrsDH的128字节公钥保证**是OpenSSL兼容性的实用细节

---

*关联文档：[303_RTMP协议栈](303_RTMP协议栈.md)*
*对应源码文件：`src/protocol/srs_protocol_rtmp_handshake.hpp`*
