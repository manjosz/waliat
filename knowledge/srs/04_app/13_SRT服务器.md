---
tags: ['srs', 'streaming', 'server']
---

# 104 SRT服务器

> 对应源码：`src/app/srs_app_srt_server.hpp`（81行）

## 1. 模块概述

本模块实现SRS App层的SRT服务器基础设施，包含SRT客户端接受器接口、通用SRT接受器、以及SRT事件循环（全局单例，驱动SRT poller的协程）。

## 2. 类定义

### 2.1 ISrsSrtClientHandler（抽象接口）

SRT客户端接受接口。

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | virtual srs_error_t | accept_srt_client | (srs_srt_t srt_fd) = 0 |

---

### 2.2 SrsSrtAcceptor（继承: public ISrsSrtHandler）

通用SRT接受器，封装SRT Listener，并设置SRT选项。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | std::string | ip_ | 监听IP |
| private | int | port_ | 监听端口 |
| private | ISrsSrtClientHandler * | srt_handler_ | SRT客户端处理器 |
| private | SrsSrtListener * | listener_ | SRT监听器 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsSrtAcceptor | (ISrsSrtClientHandler *srt_handler) |
| public | | ~SrsSrtAcceptor | () |
| public | virtual srs_error_t | listen | (std::string ip, int port) |
| private | virtual srs_error_t | set_srt_opt | () |
| public | virtual srs_error_t | on_srt_client | (srs_srt_t srt_fd) |

---

### 2.3 SrsSrtEventLoop（继承: public ISrsCoroutineHandler）

SRT事件循环，启动一个协程驱动SRT poller（`ISrsSrtPoller`），为所有SRT连接提供事件驱动。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | ISrsSrtPoller * | srt_poller_ | SRT poller |
| private | ISrsCoroutine * | trd_ | 协程对象 |

#### 全局实例

```cpp
extern SrsSrtEventLoop *_srt_eventloop;
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsSrtEventLoop | () |
| public | | ~SrsSrtEventLoop | () |
| public | ISrsSrtPoller * | poller | () |
| public | srs_error_t | initialize | () |
| public | srs_error_t | start | () |
| public | virtual srs_error_t | cycle | () |

## 3. 架构关系

```
SrsSrtEventLoop (全局单例 _srt_eventloop)
    └── srt_poller_: ISrsSrtPoller* (事件驱动)

SrsSrtAcceptor : ISrsSrtHandler
    ├── listener_: SrsSrtListener* (绑定端口)
    └── srt_handler_: ISrsSrtClientHandler* (处理连接)
        → accept_srt_client() → 创建SrsMpegtsSrtConn
```

---

*对应源码文件：srs_app_srt_server.hpp/cpp*
