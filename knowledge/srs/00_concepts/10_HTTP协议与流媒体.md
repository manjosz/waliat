---
tags: ['srs', 'streaming', 'server', 'protocol']
---

# SRS HTTP协议与流媒体

> **版本**: v1.0  
> **更新日期**: 2026-04-20  
> **适用版本**: SRS 最新版  
> **相关源码**: src/app/srs_app_http.cpp, src/app/srs_app_hls.cpp

---

## 1. HTTP 流媒体概述

### 1.1 常见 HTTP 流媒体协议

| 协议 | 说明 | 延迟 | 兼容性 |
|------|------|------|--------|
| **HTTP-FLV** | FLV 通过 HTTP 传输 | 低 (1-3秒) | 需插件/自研 |
| **HLS** | TS 切片 + m3u8 | 高 (10-30秒) | 好 |
| **DASH** | 类似 HLS，更灵活 | 中 | 好 |

---

## 2. HTTP-FLV

### 2.1 什么是 HTTP-FLV

将 FLV 封装在 HTTP 响应中，使用 Chunked 编码持续传输。

**优势**:
- ✅ 低延迟
- ✅ 简单，易实现
- ❌ 需特定播放器

### 2.2 播放地址

```
http://server:8080/live/livestream.flv
```

### 2.3 HTTP 响应格式

```
HTTP/1.1 200 OK
Content-Type: video/x-flv
Connection: keep-alive
Transfer-Encoding: chunked

[FLV Header]
[Previous Tag Size 0]
[Video Tag (Keyframe)]
[Previous Tag Size]
[Audio Tag]
[Previous Tag Size]
...
```

### 2.4 SRS HTTP-FLV 实现

```cpp
// src/app/srs_app_http_flv.cpp
class SrsHttpFlvConn
{
private:
    SrsConsumer* consumer;
    
public:
    srs_error_t service_http_flv()
    {
        // 1. 发送 FLV header
        // 2. 发送 metadata (onMetaData)
        // 3. 发送 GOP (秒开)
        // 4. 循环发送音视频数据
    }
};
```

---

## 3. HLS

### 3.1 什么是 HLS

**HLS** (HTTP Live Streaming) 是 Apple 开发的协议：
- 将流切成小的 TS 切片
- m3u8 播放列表索引切片
- 通过 HTTP 传输

**优势**:
- ✅ 兼容性好 (Apple 原生)
- ✅ CDN 友好
- ❌ 延迟高

### 3.2 播放地址

```
http://server:8080/live/livestream.m3u8
```

### 3.3 m3u8 格式

```m3u8
#EXTM3U
#EXT-X-VERSION:3
#EXT-X-MEDIA-SEQUENCE:100
#EXT-X-TARGETDURATION:10
#EXTINF:10.0,
live/livestream-100.ts
#EXTINF:10.0,
live/livestream-101.ts
#EXTINF:10.0,
live/livestream-102.ts
```

**标签说明**:
- `#EXT-X-MEDIA-SEQUENCE`: 第一个切片的序号
- `#EXT-X-TARGETDURATION`: 切片最大时长
- `#EXTINF`: 单个切片时长

### 3.4 SRS HLS 实现

```cpp
// src/app/srs_app_hls.cpp
class SrsHls
{
private:
    SrsHlsSegment* segment;
    SrsM3u8* m3u8;
    
public:
    srs_error_t on_video(SrsSharedPtrMessage* msg)
    {
        // 1. 写入当前 TS 切片
        // 2. 检查是否需要切片
        // 3. 关闭并更新 m3u8
    }
};
```

---

## 4. DASH

### 4.1 什么是 DASH

**DASH** (Dynamic Adaptive Streaming over HTTP) 类似于 HLS：
- 更灵活
- 支持多种编码
- 支持自适应码率

SRS 也支持 DASH，但使用相对较少。

---

## 5. 对比分析

### 5.1 HTTP-FLV vs HLS

| 特性 | HTTP-FLV | HLS |
|------|----------|-----|
| 延迟 | 1-3秒 | 10-30秒 |
| 兼容性 | 需定制播放器 | 好 |
| CDN 支持 | 需支持流 | 好 |
| 实现复杂度 | 简单 | 中等 |
| 适用场景 | 互动直播 | 普通直播/点播 |

---

## 6. SRS HTTP 服务架构

### 6.1 HTTP 服务端口

```conf
http_server {
    enabled on;
    listen 8080;
}

http_api {
    enabled on;
    listen 1985;
}
```

### 6.2 HTTP 服务路由

```
/:8080/
  ├─ /live/livestream.flv  → HTTP-FLV
  ├─ /live/livestream.m3u8 → HLS
  ├─ /live/livestream-100.ts → TS 切片
  └─ /console → 管理界面
```

---

## 7. 知识检查清单

学习完本文档后，您应该能够：

- [ ] 理解 HTTP-FLV 的原理
- [ ] 理解 HLS 的原理
- [ ] 知道 m3u8 的格式
- [ ] 对比 HTTP-FLV 和 HLS
- [ ] 理解 SRS HTTP 服务架构
- [ ] 配置 HTTP 服务
- [ ] 理解 DASH 基础

---

## 8. 下一步

- 如果想理解 WebRTC → [12_WebRTC协议实现.md](./12_WebRTC协议实现.md)
- 如果想理解 GB28181 → [13_GB28181协议实现.md](./13_GB28181协议实现.md)
- 如果想理解 SRT → [14_SRT协议实现.md](./14_SRT协议实现.md)

---

**文档版本**: v1.0  
**更新日期**: 2026-04-20  
**维护者**: SRS 学习文档项目组

---

*祝您学习愉快！🚀
