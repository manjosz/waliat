---
tags: ['srs', 'streaming', 'server']
---

# SRS 录制与DVR

> **版本**: v1.0  
> **更新日期**: 2026-04-20  
> **适用版本**: SRS 最新版  
> **相关源码**: src/app/srs_app_hls.cpp, src/app/srs_app_dvr.cpp

---

## 1. 录制功能概述

### 1.1 SRS 支持的录制类型

| 类型 | 说明 | 用途 |
|------|------|------|
| **HLS** | HTTP Live Streaming | Web 播放，CDN分发 |
| **DVR** | 录制到 MP4/FLV 文件 | 点播，回看 |
| **DASH** | Dynamic Adaptive Streaming over HTTP | 现代流媒体 |

### 1.2 录制架构

```
SrsRtmpSource (媒体源)
  ↓
数据分发给各个 Consumer
  ↓
┌──────────────────┬──────────────────┬──────────────────┐
│   播放Consumer   │   HLS Consumer   │   DVR Consumer   │
└──────────────────┴──────────────────┴──────────────────┘
      ↓                   ↓                   ↓
   播放器            TS切片 + m3u8     MP4/FLV文件
```

---

## 2. HLS 录制

### 2.1 HLS 简介

**HLS** (HTTP Live Streaming) 是 Apple 开发的流媒体协议：
- 将流切分成小的 TS 切片
- m3u8 播放列表索引这些切片
- 通过 HTTP 传输

**优势**:
- ✅ 防火墙友好
- ✅ CDN 支持好
- ✅ Apple 设备原生支持
- ❌ 延迟较高 (10-30秒)

### 2.2 SRS HLS 实现

```
媒体数据 (音视频)
  ↓
SrsHls::on_audio/on_video()
  ↓
SrsHlsSegment (切片)
  ↓
TS 切片文件 (xxxxx.ts)
  ↓
更新 m3u8 播放列表
```

### 2.3 配置示例

```conf
# conf/hls.conf
vhost __defaultVhost__ {
    hls {
        enabled         on;
        hls_path        ./objs/nginx/html;
        hls_fragment    10;
        hls_window      60;
        hls_ts_file     [app]/[stream]-[seq].ts;
    }
}
```

### 2.4 m3u8 格式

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

---

## 3. DVR 录制

### 3.1 DVR 简介

**DVR** (Digital Video Recorder) 是将流录制到文件：
- 支持 MP4 格式
- 支持 FLV 格式
- 支持自定义文件路径

### 3.2 SRS DVR 实现

```cpp
// src/app/srs_app_dvr.cpp
class SrsDvr
{
private:
    SrsDvrPlan* plan;
    
public:
    // 打开
    srs_error_t on_publish(SrsRequest* req);
    
    // 音频
    srs_error_t on_audio(SrsSharedPtrMessage* msg);
    
    // 视频
    srs_error_t on_video(SrsSharedPtrMessage* msg);
    
    // 关闭
    srs_error_t on_unpublish();
};
```

### 3.3 配置示例

```conf
# conf/dvr.conf
vhost __defaultVhost__ {
    dvr {
        enabled         on;
        dvr_path        ./objs/nginx/html;
        dvr_plan        session;
        dvr_duration    30;
        dvr_wait_keyframe on;
    }
}
```

---

## 4. Source-Consumer 集成

### 4.1 录制作为 Consumer

HLS 和 DVR 都是 Source 的 Consumer：

```cpp
// src/app/srs_app_rtmp_source.cpp
srs_error_t SrsRtmpSource::on_publish()
{
    // 如果 HLS 开启，添加 hls consumer
    if (hls_enabled) {
        SrsHlsConsumer* hls = new SrsHlsConsumer();
        consumers.push_back(hls);
    }
    
    // 如果 DVR 开启，添加 dvr consumer
    if (dvr_enabled) {
        SrsDvrConsumer* dvr = new SrsDvrConsumer();
        consumers.push_back(dvr);
    }
}
```

---

## 5. 知识检查清单

学习完本文档后，您应该能够：

- [ ] 理解 HLS 的原理
- [ ] 理解 DVR 的原理
- [ ] 说明 HLS 和 DVR 如何作为 Consumer 集成
- [ ] 配置 HLS 录制
- [ ] 配置 DVR 录制
- [ ] 理解 m3u8 的格式
- [ ] 说明 TS 切片的过程

---

## 6. 下一步

- 如果想理解 HTTP 接口 → [06_HTTP接口与回调.md](./06_HTTP接口与回调.md)
- 如果想理解性能优化 → [08_性能优化技术.md](./08_性能优化技术.md)
- 如果想理解 HTTP 流媒体 → [11_HTTP协议与流媒体.md](./11_HTTP协议与流媒体.md)

---

**文档版本**: v1.0  
**更新日期**: 2026-04-20  
**维护者**: SRS 学习文档项目组

---

*祝您学习愉快！🚀
