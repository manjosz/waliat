---
tags: ['srs', 'streaming', 'server']
---

# Hook 机制

## 概述

`SrsHttpHooks` 是 SRS 的 HTTP Hook 机制，允许在特定事件发生时触发外部 HTTP 请求。通过 Hook 机制，可以实现自定义的业务逻辑，如认证、统计、通知等。

## Hook 事件类型

### 发布/播放事件

| 事件 | 触发时机 | 说明 |
|------|----------|------|
| `on_publish` | 客户端发布流时 | 用于流发布认证 |
| `on_unpublish` | 客户端停止发布时 | 用于清理资源 |
| `on_play` | 客户端播放流时 | 用于播放认证 |
| `on_stop` | 客户端停止播放时 | 用于统计 |

### 录制事件

| 事件 | 触发时机 | 说明 |
|------|----------|------|
| `on_dvr` | DVR 录制完成时 | 通知录制完成 |
| `on_hls` | HLS 分片完成时 | 通知分片生成 |

### 心跳事件

| 事件 | 触发时机 | 说明 |
|------|----------|------|
| `on_heartbeat` | 定时发送心跳 | 上报服务器状态 |

## Hook 工作流程

```
事件触发 → 构建请求参数 → 发送 HTTP 请求 → 处理响应 → 
    ├─ 成功 → 继续正常流程
    └─ 失败 → 根据配置决定是否中断
```

### 请求参数

所有 Hook 请求都会携带以下参数：

| 参数 | 说明 |
|------|------|
| `vhost` | 虚拟主机名 |
| `app` | 应用名称 |
| `stream` | 流名称 |
| `client_ip` | 客户端 IP 地址 |
| `client_port` | 客户端端口 |
| `tcUrl` | 完整的 RTMP URL |
| `pageUrl` | 来源页面 URL |
| `swfUrl` | SWF 文件 URL |

### 响应格式

Hook 服务应返回 JSON 格式响应：

```json
{
    "code": 0,
    "data": {
        "allow": true
    }
}
```

**响应字段**：
- `code`: 错误码，0 表示成功
- `data.allow`: 是否允许操作（仅认证事件需要）

## 认证流程

### 发布认证

```
客户端请求发布 → 触发 on_publish Hook → 
    ├─ Hook 返回允许 → 继续发布流程
    └─ Hook 返回拒绝 → 断开连接
```

### 播放认证

```
客户端请求播放 → 触发 on_play Hook → 
    ├─ Hook 返回允许 → 继续播放流程
    └─ Hook 返回拒绝 → 断开连接
```

## 配置示例

```conf
vhost __defaultVhost__ {
    http_hooks {
        enabled on;
        
        # 发布认证
        on_publish http://127.0.0.1:8080/api/v1/auth/publish;
        
        # 取消发布通知
        on_unpublish http://127.0.0.1:8080/api/v1/log/unpublish;
        
        # 播放认证
        on_play http://127.0.0.1:8080/api/v1/auth/play;
        
        # 停止播放通知
        on_stop http://127.0.0.1:8080/api/v1/log/stop;
        
        # DVR 录制完成通知
        on_dvr http://127.0.0.1:8080/api/v1/log/dvr;
        
        # HLS 分片完成通知
        on_hls http://127.0.0.1:8080/api/v1/log/hls;
        
        # 心跳上报
        on_heartbeat http://127.0.0.1:8080/api/v1/heartbeat;
        
        # Hook 超时时间(毫秒)
        hook_timeout 10000;
        
        # 是否忽略 Hook 失败
        hook_ignore_invalid on;
    }
}
```

## Hook 超时处理

### 超时配置

```conf
hook_timeout 10000;  # 10 秒超时
```

### 超时策略

| 策略 | 说明 |
|------|------|
| 等待超时 | 等待 Hook 响应直到超时 |
| 忽略失败 | `hook_ignore_invalid on` 时忽略失败继续流程 |
| 失败拒绝 | `hook_ignore_invalid off` 时失败则拒绝操作 |

## 设计要点

1. **解耦设计**：业务逻辑与流媒体服务解耦
2. **异步处理**：支持异步 Hook 调用，不阻塞主流程
3. **可配置性**：灵活的超时和失败处理策略
4. **扩展性**：支持自定义 Hook 事件