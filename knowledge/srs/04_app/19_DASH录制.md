---
tags: ['srs', 'streaming', 'server']
---

# 419 DASH 录制

> 对应源码：`src/app/srs_app_dash.hpp`

## 1. 模块概述

DASH（Dynamic Adaptive Streaming over HTTP）录制模块将 RTMP 流转封装为 MPEG-DASH 格式输出，包括 FMP4（Fragmented MP4）分片和 MPD（Media Presentation Description）清单文件的生成。这是 SRS 现代流媒体输出格式之一。

## 2. 核心类

### SrsDash — DASH 编码器顶层入口

```cpp
class SrsDash {
    bool enabled_;                   // 是否启用
    bool disposable_;
    srs_utime_t last_update_time_;   // 上次更新时间
    ISrsRequest *req_;
    SrsOriginHub *hub_;              // 源数据中枢
    SrsDashController *controller_;  // DASH 控制器

    srs_error_t initialize(SrsOriginHub *h, ISrsRequest *r);
    srs_error_t on_publish();
    srs_error_t on_audio(SrsMediaPacket *shared_audio, SrsFormat *format);
    srs_error_t on_video(SrsMediaPacket *shared_video, SrsFormat *format);
    void on_unpublish();
    srs_error_t cycle();             // 主循环（定期清理过期分片）
    srs_utime_t cleanup_delay();     // 清理延迟时间
};
```

### SrsDashController — DASH 控制器

管理音视频分片和 MPD 更新：

```cpp
class SrsDashController {
    ISrsRequest *req_;
    SrsFormat *format_;
    SrsMpdWriter *mpd_;              // MPD 写入器

    // 视频分片
    SrsFragmentedMp4 *vcurrent_;     // 当前视频分片
    SrsFragmentWindow *vfragments_;  // 视频分片窗口

    // 音频分片
    SrsFragmentedMp4 *acurrent_;     // 当前音频分片
    SrsFragmentWindow *afragments_;  // 音频分片窗口

    uint64_t audio_dts_;             // 当前音频 DTS
    uint64_t video_dts_;             // 当前视频 DTS
    int64_t first_dts_;              // 首帧 DTS（用于计算 availabilityStartTime）
    bool video_reaped_;              // 视频是否已切割（用于音视频对齐）
    srs_utime_t fragment_;           // 分片时长

    std::string home_;               // 输出目录
    int video_track_id_;             // 视频轨道 ID
    int audio_track_id_;             // 音频轨道 ID

    srs_error_t on_audio(SrsMediaPacket *shared_audio, SrsFormat *format);
    srs_error_t on_video(SrsMediaPacket *shared_video, SrsFormat *format);
};
```

### SrsMpdWriter — MPD 清单写入器

生成和管理 DASH MPD 文件：

```cpp
class SrsMpdWriter {
    ISrsRequest *req_;

    // 配置参数
    srs_utime_t fragment_;           // 分片时长
    srs_utime_t update_period_;      // MPD 更新周期
    srs_utime_t timeshit_;           // 时移缓冲深度
    std::string home_;               // 输出根目录
    std::string mpd_file_;           // MPD 文件路径模板
    int window_size_;                // 窗口内分片数量

    srs_utime_t availability_start_time_;  // 可用开始时间
    uint64_t video_number_;          // 视频分片序号
    uint64_t audio_number_;          // 音频分片序号

    srs_error_t write(SrsFormat *format,
                      SrsFragmentWindow *afragments,
                      SrsFragmentWindow *vfragments);
    srs_error_t get_fragment(bool video, std::string &home,
                            std::string &filename, int64_t time, int64_t &sn);
};
```

### SrsFragmentedMp4 — FMP4 分片

单个 FMP4 分片的写入管理：

```cpp
class SrsFragmentedMp4 : public SrsFragment {
    SrsFileWriter *fw_;
    SrsMp4M2tsSegmentEncoder *enc_;

    srs_error_t initialize(ISrsRequest *r, bool video, int64_t time,
                           SrsMpdWriter *mpd, uint32_t tid);
    srs_error_t write(SrsMediaPacket *shared_msg, SrsFormat *format);
    srs_error_t reap(uint64_t &dts);   // 关闭分片并重命名
};
```

### SrsInitMp4 — 初始化 MP4

DASH 所需的初始化 MP4（包含编码参数）：

```cpp
class SrsInitMp4 : public SrsFragment {
    SrsFileWriter *fw_;
    SrsMp4M2tsInitEncoder *init_;

    srs_error_t write(SrsFormat *format, bool video, int tid);
};
```

## 3. DASH 输出流程

```
RTMP 流 (SrsOriginHub)
  │
  ├── on_video() → SrsDashController::on_video()
  │   ├── 写入 SrsFragmentedMp4
  │   ├── 分片时长到达 → reap() 关闭分片
  │   └── refresh_mpd() 更新 MPD 文件
  │
  └── on_audio() → SrsDashController::on_audio()
      ├── 写入 SrsFragmentedMp4
      ├── 分片时长到达 → reap() 关闭分片
      └── refresh_mpd() 更新 MPD 文件
```

## 4. 输出文件结构

```
{home}/
├── stream.mpd                          # MPD 清单文件
├── init_v1.mp4                         # 视频初始化 MP4
├── init_a1.mp4                         # 音频初始化 MP4
├── fragment_video_0001.m4s             # 视频分片
├── fragment_video_0002.m4s
├── fragment_audio_0001.m4s             # 音频分片
└── fragment_audio_0002.m4s
```

## 5. 与 HLS 的对比

| 特性 | DASH | HLS |
|------|------|-----|
| 封装格式 | FMP4 | MPEG-TS |
| 清单文件 | MPD (XML) | M3U8 |
| 编码要求 | H.264/H.265 + AAC | H.264 + AAC |
| 浏览器支持 | MSE 原生 | 需要 HLS.js |
| 延迟 | 可低于 HLS | 较高 |

## 6. 相关文档

- 30_分片管理.md — SrsFragment 基类
- 05_录制与DVR.md — HLS/DVR 录制概述
- 319_DASH与HDS流媒体.md — Protocol 层 DASH 协议
