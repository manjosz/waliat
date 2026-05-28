---
tags: ['srs', 'streaming', 'server']
---

# HTTP 流服务

## 概述

`SrsHttpStream` 是 SRS 的 HTTP 流媒体服务模块，支持 HTTP-FLV 和 HLS 两种流媒体协议的分发。

## 支持的协议

### HTTP-FLV

基于 HTTP 的 FLV 流媒体协议，特点：
- 低延迟（~1-3 秒）
- 支持实时直播
- 客户端兼容性好

### HLS (HTTP Live Streaming)

苹果公司推出的流媒体协议，特点：
- 高兼容性（支持 iOS、macOS、Safari）
- 自适应码率
- 支持时移播放

## 核心架构

### 组件层次

```
┌─────────────────────────────────────────────────────────────┐
│                    SrsHttpStream                            │
│              (HTTP 流服务控制器)                            │
│                        │                                    │
│         ┌──────────────┼──────────────┐                     │
│         ▼              ▼              ▼                     │
│    FLV 流服务      HLS 流服务      DASH 流服务               │
│         │              │              │                     │
│         ▼              ▼              ▼                     │
│    SrsLiveSource  SrsHlsController  SrsDashController       │
└─────────────────────────────────────────────────────────────┘
```

### 工作流程

#### HTTP-FLV 播放流程

```
客户端请求 → HTTP 连接建立 → 解析请求路径 → 
    查询流源 → 获取 SrsLiveSource → 
    发送 FLV Header → 循环发送 FLV Tag → 连接关闭
```

#### HLS 播放流程

```
客户端请求 → HTTP 连接建立 → 解析请求路径 → 
    ├─ .m3u8 请求 → 返回播放列表
    └─ .ts/.m4s 请求 → 返回分片文件
```

## 关键特性

### 流源管理

支持从本地流源和边缘流源获取数据：
- **本地流源**：直接从 `SrsOriginHub` 获取
- **边缘流源**：从 Edge 模块获取

### 并发控制

支持配置最大并发连接数，防止服务过载。

### 带宽控制

支持配置单连接带宽限制，保证服务稳定性。

### 超时处理

支持配置连接超时时间，自动清理空闲连接。

## 配置示例

```conf
http_server {
    enabled on;
    listen 8080;
    
    http_stream {
        enabled on;
        
        # HTTP-FLV 配置
        flv_live on;
        
        # HLS 配置
        hls_live on;
        hls_path ./objs/nginx/html;
        
        # 最大并发连接数
        max_connections 1000;
        
        # 连接超时时间(秒)
        timeout 30;
    }
}
```

## 设计要点

1. **协议抽象**：统一处理多种 HTTP 流媒体协议
2. **流源适配**：支持本地和边缘两种流源
3. **资源管理**：完善的连接和内存管理
4. **性能优化**：高效的数据流处理