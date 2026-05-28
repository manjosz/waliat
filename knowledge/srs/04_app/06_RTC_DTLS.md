---
tags: ['srs', 'streaming', 'server']
---

# 92 RTC DTLS

> 对应源码：`src/app/srs_app_rtc_dtls.hpp`（250行）

## 1. 模块概述

本模块实现SRS App层的DTLS/SRTP安全传输。包含DTLS证书管理、DTLS握手实现（Client/Server/Empty三种模式）、SRTP加解密。这是WebRTC安全通道的核心，DTLS协商后导出SRTP密钥用于媒体包加解密。

## 2. 枚举

### 2.1 SrsDtlsRole（2值）

```cpp
enum SrsDtlsRole {
    SrsDtlsRoleClient,  // DTLS客户端，先发送握手包
    SrsDtlsRoleServer   // DTLS服务端
};
```

### 2.2 SrsDtlsVersion（3值）

```cpp
enum SrsDtlsVersion {
    SrsDtlsVersionAuto = -1,  // 自动选择
    SrsDtlsVersion1_0,        // DTLS 1.0
    SrsDtlsVersion1_2         // DTLS 1.2
};
```

### 2.3 SrsDtlsState（2值）

```cpp
enum SrsDtlsState {
    SrsDtlsStateInit,       // 初始状态
    SrsDtlsStateClientDone  // 握手完成
};
```

## 3. 类定义

### 3.1 SrsDtlsCertificate（无继承）

DTLS证书管理，生成并缓存自签名证书和ECDSA密钥。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | std::string | fingerprint_ | 证书指纹 |
| private | bool | ecdsa_mode_ | 是否ECDSA模式 |
| private | X509 * | dtls_cert_ | DTLS证书 |
| private | EVP_PKEY * | dtls_pkey_ | 公钥 |
| private | EC_KEY * | eckey_ | ECDSA密钥 |

#### 全局实例

```cpp
extern SrsDtlsCertificate *_srs_rtc_dtls_certificate;
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | srs_error_t | initialize | () |
| public | X509 * | get_cert | () |
| public | EVP_PKEY * | get_public_key | () |
| public | EC_KEY * | get_ecdsa_key | () |
| public | std::string | get_fingerprint | () |
| public | bool | is_ecdsa | () |

---

### 3.2 ISrsDtlsCallback（抽象接口）

DTLS回调接口，处理握手完成、应用数据、写数据和告警事件。

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | virtual srs_error_t | on_dtls_handshake_done | () = 0 |
| public | virtual srs_error_t | on_dtls_application_data | (const char *data, const int len) = 0 |
| public | virtual srs_error_t | write_dtls_data | (void *data, int size) = 0 |
| public | virtual srs_error_t | on_dtls_alert | (std::string type, std::string desc) = 0 |

---

### 3.3 SrsDtlsImpl（无继承，抽象类）

DTLS实现基类，封装OpenSSL DTLS操作。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| protected | SSL_CTX * | dtls_ctx_ | SSL上下文 |
| protected | SSL * | dtls_ | SSL连接 |
| protected | BIO * | bio_in_ | 输入BIO |
| protected | BIO * | bio_out_ | 输出BIO |
| protected | ISrsDtlsCallback * | callback_ | 回调接口 |
| protected | SrsDtlsVersion | version_ | DTLS版本 |
| protected | bool | handshake_done_for_us_ | 握手是否完成（本地视角） |
| protected | int | nn_arq_packets_ | ARQ包计数 |
| protected | uint8_t | last_handshake_type_ | 上次握手类型 |
| protected | uint8_t | last_content_type_ | 上次内容类型 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsDtlsImpl | (ISrsDtlsCallback *callback) |
| public | virtual | ~SrsDtlsImpl | () |
| public | srs_error_t | write_dtls_data | (void *data, int size) |
| public | virtual srs_error_t | initialize | (std::string version, std::string role) |
| public | virtual srs_error_t | start_active_handshake | () |
| public | virtual srs_error_t | on_dtls | (char *data, int nb_data) |
| public | srs_error_t | get_srtp_key | (std::string &recv_key, std::string &send_key) |
| public | void | callback_by_ssl | (std::string type, std::string desc) |
| protected | virtual srs_error_t | on_handshake_done | () = 0 |
| protected | virtual bool | is_dtls_client | () = 0 |
| protected | virtual srs_error_t | start_arq | () = 0 |

---

### 3.4 SrsDtlsClientImpl（继承: public SrsDtlsImpl, public ISrsCoroutineHandler）

DTLS客户端实现，支持主动握手和ARQ（自动重传请求）协程。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | ISrsCoroutine * | trd_ | ARQ协程 |
| private | SrsDtlsState | state_ | DTLS客户端状态 |
| private | int | arq_max_retry_ | ARQ最大重试次数 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsDtlsClientImpl | (ISrsDtlsCallback *callback) |
| public | | ~SrsDtlsClientImpl | () |
| public | virtual srs_error_t | initialize | (std::string version, std::string role) |
| public | virtual srs_error_t | cycle | () |

---

### 3.5 SrsDtlsServerImpl（继承: public SrsDtlsImpl）

DTLS服务端实现，被动握手（等待客户端发起）。

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsDtlsServerImpl | (ISrsDtlsCallback *callback) |
| public | | ~SrsDtlsServerImpl | () |
| public | virtual srs_error_t | initialize | (std::string version, std::string role) |

---

### 3.6 SrsDtlsEmptyImpl（继承: public SrsDtlsImpl）

空DTLS实现，不执行实际DTLS握手，用于调试或无加密场景。

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsDtlsEmptyImpl | () |
| public | | ~SrsDtlsEmptyImpl | () |
| public | virtual srs_error_t | initialize | (std::string version, std::string role) |
| public | virtual srs_error_t | on_dtls | (char *data, int nb_data) |

---

### 3.7 SrsDtls（无继承）

DTLS门面类，统一管理DTLS实现。根据配置选择Client/Server/Empty实现。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | SrsDtlsImpl * | impl_ | 具体实现 |
| private | ISrsDtlsCallback * | callback_ | 回调接口 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsDtls | (ISrsDtlsCallback *callback) |
| public | | ~SrsDtls | () |
| public | srs_error_t | initialize | (std::string role, std::string version) |
| public | srs_error_t | start_active_handshake | () |
| public | srs_error_t | on_dtls | (char *data, int nb_data) |
| public | srs_error_t | get_srtp_key | (std::string &recv_key, std::string &send_key) |

---

### 3.8 SrsSRTP（无继承）

SRTP加解密，使用libsrtp2实现RTP/RTCP包的加密保护。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | srtp_t | recv_ctx_ | 接收SRTP上下文 |
| private | srtp_t | send_ctx_ | 发送SRTP上下文 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsSRTP | () |
| public | | ~SrsSRTP | () |
| public | srs_error_t | initialize | (std::string recv_key, std::string send_key) |
| public | srs_error_t | protect_rtp | (void *packet, int *nb_cipher) |
| public | srs_error_t | protect_rtcp | (void *packet, int *nb_cipher) |
| public | srs_error_t | unprotect_rtp | (void *packet, int *nb_plaintext) |
| public | srs_error_t | unprotect_rtcp | (void *packet, int *nb_plaintext) |

## 4. DTLS/SRTP密钥导出流程

```
DTLS握手完成
    → SrsDtlsImpl::on_handshake_done()
    → BIO_read() 获取SRTP密钥材料
    → get_srtp_key(recv_key, send_key)
    → SrsSRTP::initialize(recv_key, send_key)
    → protect_rtp() / unprotect_rtp() 加解密媒体包
```

---

*对应源码文件：srs_app_rtc_dtls.hpp/cpp*
