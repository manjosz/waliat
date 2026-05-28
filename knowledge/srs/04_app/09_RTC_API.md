---
tags: ['srs', 'streaming', 'server', 'api']
---

# 89 RTC API

> 对应源码：`src/app/srs_app_rtc_api.hpp`（107行）

## 1. 模块概述

本模块实现SRS App层的WebRTC HTTP API接口，包含4个HTTP Handler：播放API、发布API、WHIP协议API、NACK API。所有API均继承`ISrsHttpHandler`，处理HTTP请求并协调RTC会话的创建。

## 2. 类定义

### 2.1 SrsGoApiRtcPlay（继承: public ISrsHttpHandler）

WebRTC播放API，处理客户端请求播放WebRTC流。支持标准HTTP请求和`SrsRtcUserConfig`两种调用方式。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | SrsServer * | server_ | 服务器指针 |
| private | SrsSecurity * | security_ | 安全模块指针 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsGoApiRtcPlay | (SrsServer *server) |
| public | | ~SrsGoApiRtcPlay | () |
| public | virtual srs_error_t | serve_http | (ISrsHttpResponseWriter *w, ISrsHttpMessage *r) |
| private | virtual srs_error_t | do_serve_http | (ISrsHttpResponseWriter *w, ISrsHttpMessage *r, SrsJsonObject *res) |
| public | virtual srs_error_t | serve_http | (ISrsHttpResponseWriter *w, ISrsHttpMessage *r, SrsRtcUserConfig *ruc) |
| private | srs_error_t | check_remote_sdp | (const SrsSdp &remote_sdp) |
| private | virtual srs_error_t | http_hooks_on_play | (ISrsRequest *req) |

---

### 2.2 SrsGoApiRtcPublish（继承: public ISrsHttpHandler）

WebRTC发布API，处理客户端请求发布WebRTC流。结构与Play API对称。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | SrsServer * | server_ | 服务器指针 |
| private | SrsSecurity * | security_ | 安全模块指针 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsGoApiRtcPublish | (SrsServer *server) |
| public | | ~SrsGoApiRtcPublish | () |
| public | virtual srs_error_t | serve_http | (ISrsHttpResponseWriter *w, ISrsHttpMessage *r) |
| private | virtual srs_error_t | do_serve_http | (ISrsHttpResponseWriter *w, ISrsHttpMessage *r, SrsJsonObject *res) |
| public | virtual srs_error_t | serve_http | (ISrsHttpResponseWriter *w, ISrsHttpMessage *r, SrsRtcUserConfig *ruc) |
| private | srs_error_t | check_remote_sdp | (const SrsSdp &remote_sdp) |
| private | virtual srs_error_t | http_hooks_on_publish | (ISrsRequest *req) |

---

### 2.3 SrsGoApiRtcWhip（继承: public ISrsHttpHandler）

WHIP (WebRTC-HTTP Ingestion Protocol) API，遵循 [draft-ietf-wish-whip](https://datatracker.ietf.org/doc/draft-ietf-wish-whip/)。内部委托给Publish和Play API处理。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | SrsServer * | server_ | 服务器指针 |
| private | SrsGoApiRtcPublish * | publish_ | Publish API指针 |
| private | SrsGoApiRtcPlay * | play_ | Play API指针 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsGoApiRtcWhip | (SrsServer *server) |
| public | | ~SrsGoApiRtcWhip | () |
| public | virtual srs_error_t | serve_http | (ISrsHttpResponseWriter *w, ISrsHttpMessage *r) |
| private | virtual srs_error_t | do_serve_http | (ISrsHttpResponseWriter *w, ISrsHttpMessage *r, SrsRtcUserConfig *ruc) |

---

### 2.4 SrsGoApiRtcNACK（继承: public ISrsHttpHandler）

WebRTC NACK API，处理NACK重传请求。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | SrsServer * | server_ | 服务器指针 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsGoApiRtcNACK | (SrsServer *server) |
| public | | ~SrsGoApiRtcNACK | () |
| public | virtual srs_error_t | serve_http | (ISrsHttpResponseWriter *w, ISrsHttpMessage *r) |
| private | virtual srs_error_t | do_serve_http | (ISrsHttpResponseWriter *w, ISrsHttpMessage *r, SrsJsonObject *res) |

## 3. API对应关系

```
HTTP POST /rtc/v1/play/     → SrsGoApiRtcPlay
HTTP POST /rtc/v1/publish/  → SrsGoApiRtcPublish
HTTP POST /rtc/v1/whip/     → SrsGoApiRtcWhip (内部转发到Play/Publish)
HTTP POST /rtc/v1/nack/     → SrsGoApiRtcNACK
```

---

*对应源码文件：srs_app_rtc_api.hpp/cpp*
