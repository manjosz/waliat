---
tags: ['srs', 'streaming', 'server']
---

# 94 RTC服务器

> 对应源码：`src/app/srs_app_rtc_server.hpp`（125行）

## 1. 模块概述

本模块实现SRS App层的RTC服务器基础设施，包含UDP黑洞（调试用）、RTC用户配置、RTC会话管理器。会话管理器是RTC API和底层连接之间的桥梁，负责创建和管理WebRTC Peer Connection。

## 2. 类定义

### 2.1 SrsRtcBlackhole（无继承）

UDP黑洞，用于开发调试。将明文UDP包转发到黑洞地址，方便用Wireshark抓包分析。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| public | bool | blackhole_ | 是否启用 |
| private | sockaddr_in * | blackhole_addr_ | 黑洞地址 |
| private | srs_netfd_t | blackhole_stfd_ | 黑洞Socket |

#### 全局实例

```cpp
extern SrsRtcBlackhole *_srs_blackhole;
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtcBlackhole | () |
| public | | ~SrsRtcBlackhole | () |
| public | srs_error_t | initialize | () |
| public | void | sendto | (void *data, int len) |

---

### 2.2 SrsRtcUserConfig（无继承）

RTC用户配置，封装发布/播放请求的所有参数，包括SDP、编解码器、会话ID等。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| public | std::string | remote_sdp_str_ | 远端SDP字符串 |
| public | SrsSdp | remote_sdp_ | 解析后的远端SDP |
| public | std::string | eip_ | 边缘IP |
| public | std::string | codec_ | 编解码器配置 |
| public | std::string | api_ | API路径 |
| public | std::string | local_sdp_str_ | 本地SDP字符串 |
| public | std::string | session_id_ | 会话ID |
| public | std::string | token_ | 随机令牌（用于WHIP DELETE验证） |
| public | ISrsRequest * | req_ | 请求对象 |
| public | bool | publish_ | 是否为发布 |
| public | bool | dtls_ | 是否启用DTLS |
| public | bool | srtp_ | 是否启用SRTP |
| public | bool | audio_before_video_ | 音频是否在视频之前（SDP m=行顺序） |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtcUserConfig | () |
| public | | ~SrsRtcUserConfig | () |

#### 全局函数

```cpp
extern std::set<std::string> discover_candidates(SrsRtcUserConfig *ruc);
extern std::string srs_dns_resolve(std::string host, int &family);
```

---

### 2.3 SrsRtcSessionManager（继承: public ISrsExecRtcAsyncTask）

RTC会话管理器，管理所有WebRTC会话的生命周期。支持通过ufrag查找会话、创建播放/发布会话、处理UDP包分发。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | SrsAsyncCallWorker * | rtc_async_ | RTC异步调用Worker |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtcSessionManager | () |
| public | | ~SrsRtcSessionManager | () |
| public | virtual srs_error_t | initialize | () |
| public | virtual SrsRtcConnection * | find_rtc_session_by_username | (const std::string &ufrag) |
| public | virtual srs_error_t | create_rtc_session | (SrsRtcUserConfig *ruc, SrsSdp &local_sdp, SrsRtcConnection **psession) |
| private | virtual srs_error_t | do_create_rtc_session | (SrsRtcUserConfig *ruc, SrsSdp &local_sdp, SrsRtcConnection *session) |
| public | virtual void | srs_update_rtc_sessions | () |
| public | virtual srs_error_t | exec_rtc_async_work | (ISrsAsyncCallTask *t) |
| public | virtual srs_error_t | on_udp_packet | (SrsUdpMuxSocket *skt) |

## 3. 会话管理流程

```
客户端HTTP请求
    → SrsGoApiRtcPlay/Publish::serve_http()
    → SrsRtcSessionManager::create_rtc_session()
        → 解析远端SDP
        → 协商媒体能力
        → 生成本地SDP
        → 创建 SrsRtcConnection
        → 初始化DTLS/SRTP

UDP包到达
    → SrsRtcSessionManager::on_udp_packet()
    → find_rtc_session_by_username(ufrag)
    → SrsRtcConnection::on_rtp_plaintext()
```

---

*对应源码文件：srs_app_rtc_server.hpp/cpp*
