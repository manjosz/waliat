---
tags: ['srs', 'streaming', 'server']
---

# 103 SRT监听器

> 对应源码：`src/app/srs_app_srt_listener.hpp`（58行）

## 1. 模块概述

本模块实现SRS App层的SRT监听器和事件循环。`ISrsSrtHandler`定义SRT连接处理接口，`SrsSrtListener`绑定SRT/UDP端口并循环接受客户端连接。

## 2. 类定义

### 2.1 ISrsSrtHandler（抽象接口）

SRT连接处理接口，当收到SRT客户端连接时回调。

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | virtual srs_error_t | on_srt_client | (srs_srt_t srt_fd) = 0 |

---

### 2.2 SrsSrtListener（继承: public ISrsCoroutineHandler）

SRT监听器，绑定SRT(UDP)端口，使用handler处理客户端连接。运行在独立协程中。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | srs_srt_t | lfd_ | 监听文件描述符 |
| private | SrsSrtSocket * | srt_skt_ | SRT Socket |
| private | ISrsCoroutine * | trd_ | 协程对象 |
| private | ISrsSrtHandler * | handler_ | 连接处理器 |
| private | std::string | ip_ | 监听IP |
| private | int | port_ | 监听端口 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsSrtListener | (ISrsSrtHandler *h, std::string i, int p) |
| public | | ~SrsSrtListener | () |
| public | virtual srs_srt_t | fd | () |
| public | virtual srs_error_t | create_socket | () |
| public | virtual srs_error_t | listen | () |
| public | virtual srs_error_t | cycle | () |

> `create_socket()` 和 `listen()` 分离，因为SRT某些选项必须在listen之前设置。

---

*对应源码文件：srs_app_srt_listener.hpp/cpp*
