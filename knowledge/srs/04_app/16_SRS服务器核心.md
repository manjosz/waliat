---
tags: ['srs', 'streaming', 'server']
---

# 416 SRS 服务器核心

> 对应源码：`src/app/srs_app_server.hpp`

## 1. 模块概述

SRS 服务器核心（`SrsServer`）是整个 SRS 的总控入口和中央调度器，负责初始化所有子系统、监听多种协议端口、处理信号、管理连接生命周期。它是 SRS 中最复杂的单一类，聚合了 RTMP/RTMPS/HTTP/HTTPS/RTSP/SRT/WebRTC/GB28181 等所有协议的监听器。

## 2. 核心类

### SrsServer

服务器主类，继承 6 个接口：

```cpp
class SrsServer : public ISrsReloadHandler,     // 配置热重载
                  public ISrsLiveSourceHandler,  // 直播源事件(publish/unpublish)
                  public ISrsTcpHandler,         // TCP连接处理
                  public ISrsHourGlass,          // 定时器事件
                  public ISrsSrtClientHandler,   // SRT客户端处理
                  public ISrsUdpMuxHandler       // UDP复用包处理
```

**成员变量（按功能分组）**：

HTTP 服务：
- `http_api_mux_` — HTTP API 路由器
- `http_server_` — HTTP 服务器
- `http_heartbeat_` — HTTP 心跳

监听器（TCP）：
- `rtmp_listener_` — RTMP 监听器组
- `rtmps_listener_` — RTMPS 监听器组
- `api_listener_` — HTTP API 监听器组
- `apis_listener_` — HTTPS API 监听器组
- `http_listener_` — HTTP 流媒体监听器组
- `https_listener_` — HTTPS 流媒体监听器组
- `webrtc_listener_` — WebRTC TCP 监听器组
- `rtsp_listener_` — RTSP 监听器组（条件编译 SRS_RTSP）

监听器（UDP）：
- `rtc_listeners_` — WebRTC UDP 监听器组
- `stream_caster_mpegts_` — MPEGTS-UDP 推流
- `stream_caster_gb28181_` — GB28181 推流（条件编译 SRS_GB28181）

SRT：
- `srt_acceptors_` — SRT 接收器组

其他：
- `ingester_` — 拉流器
- `timer_` — 定时器（HourGlass）
- `pid_file_locker_` — PID 文件锁
- `signal_manager_` — 信号管理器
- `latest_version_` — 版本检测
- `rtc_session_manager_` — WebRTC 会话管理器

**端口复用机制**：
- `reuse_api_over_server_` — HTTP API 与 HTTP 流媒体共用端口
- `reuse_rtc_over_server_` — WebRTC TCP 与 HTTP 流媒体共用端口

**关键方法**：

| 方法 | 说明 |
|------|------|
| `initialize()` | 初始化所有子系统（ST/信号/HTTP/监听/拉流） |
| `run()` | 启动服务器主协程 |
| `cycle()` | 主协程循环（更新统计、处理定时器） |
| `listen()` | 启动所有协议监听 |
| `on_tcp_client()` | TCP 连接回调 |
| `on_udp_packet()` | UDP 包回调 |
| `on_signal()` | 信号处理 |
| `on_publish()` / `on_unpublish()` | 直播源事件 |
| `dispose()` / `gracefully_dispose()` | 清理资源 |

## 3. 辅助类

### SrsSignalManager

信号管理器，将 UNIX 信号转换为 I/O 事件：

```cpp
class SrsSignalManager : public ISrsCoroutineHandler {
    int sig_pipe_[2];          // 信号管道
    srs_netfd_t signal_read_stfd_;
    SrsServer *server_;
    ISrsCoroutine *trd_;

    static void sig_catcher(int signo);  // 信号捕获函数
};
```

支持的信号：`SRS_SIGNAL_FAST_QUIT`(SIGTERM)、`SRS_SIGNAL_GRACEFULLY_QUIT`(SIGQUIT)、`SRS_SIGNAL_REOPEN_LOG`(SIGUSR1)、`SRS_SIGNAL_RELOAD`(SIGHUP)

### SrsInotifyWorker

基于 inotify 的配置文件自动重载：

```cpp
class SrsInotifyWorker : public ISrsCoroutineHandler {
    SrsServer *server_;
    srs_netfd_t inotify_fd_;
};
```

### SrsPidFileLocker

PID 文件管理器，防止多实例运行：

```cpp
class SrsPidFileLocker {
    int pid_fd_;
    std::string pid_file_;

    srs_error_t acquire();  // 获取 PID 文件锁
};
```

## 4. 启动流程

```
main() → srs_global_initialize() → SrsServer::initialize()
  ├── initialize_st()         // 初始化 ST 协程
  ├── initialize_signal()     // 初始化信号管理
  ├── listen()                // 启动所有监听器
  │   ├── rtmp_listener_
  │   ├── http_listener_
  │   ├── webrtc_listener_ (UDP)
  │   ├── srt_acceptors_
  │   └── ...
  ├── http_handle()           // 注册 HTTP 处理器
  ├── ingest()                // 启动拉流
  └── register_signal()       // 注册信号处理

SrsServer::run() → cycle()
  └── do_cycle()              // 主循环：更新统计、处理定时器
```

## 5. 相关文档

- 001_四层架构设计.md — SRS 整体架构
- 303_RTMP协议栈.md — RTMP 协议实现
- 310_HTTP连接.md — HTTP 连接处理
- 411_SRT连接.md — SRT 连接
- 404_RTC连接.md — WebRTC 连接
