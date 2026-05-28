---
tags: ['srs', 'streaming', 'server']
---

# 102 SRT连接

> 对应源码：`src/app/srs_app_srt_conn.hpp`（143行）

## 1. 模块概述

本模块实现SRS App层的SRT连接管理，包含SRT基础连接类、SRT接收线程、以及基于MPEG-TS的SRT连接处理类。SRT连接处理MPEG-TS over SRT协议，支持推流(publish)和播放(play)两种模式。

## 2. 类定义

### 2.1 SrsSrtConnection（继承: public ISrsProtocolReadWriter）

SRT基础连接类，所有SRT连接都需继承此类。封装底层SRT文件描述符和Socket，实现标准的读写接口。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | srs_srt_t | srt_fd_ | 底层SRT文件描述符 |
| private | SrsSrtSocket * | srt_skt_ | 底层SRT Socket |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsSrtConnection | (srs_srt_t srt_fd) |
| public | | ~SrsSrtConnection | () |
| public | virtual srs_error_t | initialize | () |
| public | virtual void | set_recv_timeout | (srs_utime_t tm) |
| public | virtual srs_utime_t | get_recv_timeout | () |
| public | virtual srs_error_t | read_fully | (void *buf, size_t size, ssize_t *nread) |
| public | virtual int64_t | get_recv_bytes | () |
| public | virtual int64_t | get_send_bytes | () |
| public | virtual srs_error_t | read | (void *buf, size_t size, ssize_t *nread) |
| public | virtual void | set_send_timeout | (srs_utime_t tm) |
| public | virtual srs_utime_t | get_send_timeout | () |
| public | virtual srs_error_t | write | (void *buf, size_t size, ssize_t *nwrite) |
| public | virtual srs_error_t | writev | (const iovec *iov, int iov_size, ssize_t *nwrite) |

---

### 2.2 SrsSrtRecvThread（继承: public ISrsCoroutineHandler）

SRT接收线程，用于在协程中循环接收SRT数据。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | SrsSrtConnection * | srt_conn_ | 关联的SRT连接 |
| private | ISrsCoroutine * | trd_ | 协程对象 |
| private | srs_error_t | recv_err_ | 接收错误信息 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsSrtRecvThread | (SrsSrtConnection *srt_conn) |
| public | | ~SrsSrtRecvThread | () |
| public | virtual srs_error_t | cycle | () |
| private | srs_error_t | do_cycle | () |
| public | srs_error_t | start | () |
| public | srs_error_t | get_recv_err | () |

---

### 2.3 SrsMpegtsSrtConn（继承: ISrsConnection, ISrsStartable, ISrsCoroutineHandler, ISrsExpire）

基于MPEG-TS的SRT连接，实现4个接口，支持推流和播放两种工作模式。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | ISrsResourceManager * | resource_manager_ | 资源管理器 |
| private | srs_srt_t | srt_fd_ | SRT文件描述符 |
| private | SrsSrtConnection * | srt_conn_ | SRT连接对象 |
| private | SrsNetworkDelta * | delta_ | 网络delta计算器 |
| private | SrsNetworkKbps * | kbps_ | 网络带宽计算器 |
| private | std::string | ip_ | 客户端IP |
| private | int | port_ | 端口号 |
| private | ISrsCoroutine * | trd_ | 协程对象 |
| private | ISrsRequest * | req_ | 请求对象 |
| private | SrsSharedPtr\<SrsSrtSource\> | srt_source_ | SRT源（共享指针） |
| private | SrsSecurity * | security_ | 安全校验对象 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 | 接口归属 |
|----------|--------|--------|------|----------|
| public | | SrsMpegtsSrtConn | (ISrsResourceManager *rm, srs_srt_t srt_fd, std::string ip, int port) | |
| public | | ~SrsMpegtsSrtConn | () | |
| public | virtual std::string | desc | () | ISrsResource |
| public | ISrsKbpsDelta * | delta | () | |
| public | virtual void | expire | () | ISrsExpire |
| public | virtual srs_error_t | start | () | ISrsStartable |
| public | virtual std::string | remote_ip | () | ISrsConnection |
| public | virtual const SrsContextId & | get_id | () | ISrsConnection |
| public | virtual srs_error_t | cycle | () | ISrsCoroutineHandler |
| protected | virtual srs_error_t | do_cycle | () | |
| private | srs_error_t | publishing | () | |
| private | srs_error_t | playing | () | |
| private | srs_error_t | acquire_publish | () | |
| private | void | release_publish | () | |
| private | srs_error_t | do_publishing | () | |
| private | srs_error_t | do_playing | () | |
| private | srs_error_t | on_srt_packet | (char *buf, int nb_buf) | |
| private | srs_error_t | http_hooks_on_connect | () | |
| private | void | http_hooks_on_close | () | |
| private | srs_error_t | http_hooks_on_publish | () | |
| private | void | http_hooks_on_unpublish | () | |
| private | srs_error_t | http_hooks_on_play | () | |
| private | void | http_hooks_on_stop | () | |

## 3. 连接处理流程

```
SrsSrtListener 接受SRT连接
    → 创建 SrsMpegtsSrtConn
    → start() 启动协程
    → cycle() → do_cycle()
        → 解析流URL
        ├── publishing() → acquire_publish() → do_publishing()
        │   └── SRT包 → on_srt_packet() → SrsSrtSource::on_packet()
        └── playing() → do_playing()
            └── SrsSrtSource::create_consumer() → 转发SRT包
```

---

*对应源码文件：srs_app_srt_conn.hpp/cpp*
