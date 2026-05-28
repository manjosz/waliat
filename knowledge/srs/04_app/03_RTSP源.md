---
tags: ['srs', 'streaming', 'server']
---

# 99 RTSP源

> 对应源码：`src/app/srs_app_rtsp_source.hpp`（291行）

## 1. 模块概述

本模块实现SRS App层的RTSP流媒体源管理，包含消费者、源管理器、RTSP源、RTP构建器、发送Track层次结构（基类/音频/视频）。RTSP源复用RTC基础设施，支持从RTMP/RTC源转封装为RTSP RTP包。

## 2. 类定义

### 2.1 SrsRtspConsumer（无继承）

RTSP流消费者，从RTSP源消费RTP包。与RTC消费者结构类似，但直接处理RTP包而非媒体包。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | SrsRtspSource * | source_ | 所属源（直接指针） |
| private | std::vector\<SrsRtpPacket *\> | queue_ | RTP包队列 |
| private | bool | should_update_source_id_ | 源ID变更通知标记 |
| private | srs_cond_t | mw_wait_ | MW条件等待 |
| private | bool | mw_waiting_ | MW等待中标记 |
| private | int | mw_min_msgs_ | MW最小消息数 |
| private | ISrsRtcSourceChangeCallback * | handler_ | 流变更回调处理器 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtspConsumer | (SrsRtspSource *s) |
| public | | ~SrsRtspConsumer | () |
| public | virtual void | update_source_id | () |
| public | srs_error_t | enqueue | (SrsRtpPacket *pkt) |
| public | virtual srs_error_t | dump_packet | (SrsRtpPacket **ppkt) |
| public | virtual void | wait | (int nb_msgs) |
| public | void | set_handler | (ISrsRtcSourceChangeCallback *h) |
| public | void | on_stream_change | (SrsRtcSourceDescription *desc) |

---

### 2.2 SrsRtspSourceManager（继承: public ISrsHourGlass）

RTSP源管理器（全局单例），负责创建和回收所有RTSP流源。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | srs_mutex_t | lock_ | 互斥锁 |
| private | std::map\<std::string, SrsSharedPtr\<SrsRtspSource\>\> | pool_ | 源池 |
| private | SrsHourGlass * | timer_ | 定时器 |

#### 全局实例

```cpp
extern SrsRtspSourceManager *_srs_rtsp_sources;
extern SrsResourceManager *_srs_rtsp_manager;
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | virtual srs_error_t | initialize | () |
| public | virtual srs_error_t | fetch_or_create | (ISrsRequest *r, SrsSharedPtr\<SrsRtspSource\> &pps) |
| public | virtual SrsSharedPtr\<SrsRtspSource\> | fetch | (ISrsRequest *r) |

---

### 2.3 SrsRtspSource（无继承）

RTSP流源，一个流对应一个实例。管理消费者、音视频Track描述、发布状态。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | SrsContextId | _source_id | 发布客户端ID |
| private | SrsContextId | _pre_source_id | 上一个源ID |
| private | ISrsRequest * | req_ | 请求对象 |
| private | SrsRtcTrackDescription * | audio_desc_ | 音频Track描述 |
| private | SrsRtcTrackDescription * | video_desc_ | 视频Track描述 |
| private | std::vector\<SrsRtspConsumer *\> | consumers_ | 消费者列表 |
| private | bool | is_created_ | 流是否已创建（SDP完成） |
| private | bool | is_delivering_packets_ | 是否正在投递数据（DTLS完成） |
| private | srs_utime_t | stream_die_at_ | 流死亡时间 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | virtual srs_error_t | initialize | (ISrsRequest *r) |
| public | virtual bool | stream_is_dead | () |
| public | virtual void | update_auth | (ISrsRequest *r) |
| public | virtual SrsContextId | source_id | () |
| public | virtual SrsContextId | pre_source_id | () |
| public | virtual srs_error_t | create_consumer | (SrsRtspConsumer *&consumer) |
| public | virtual srs_error_t | consumer_dumps | (SrsRtspConsumer *consumer, bool ds, bool dm, bool dg) |
| public | virtual void | on_consumer_destroy | (SrsRtspConsumer *consumer) |
| public | virtual bool | can_publish | () |
| public | virtual void | set_stream_created | () |
| public | virtual srs_error_t | on_publish | () |
| public | virtual void | on_unpublish | () |
| public | srs_error_t | on_rtp | (SrsRtpPacket *pkt) |
| public | SrsRtcTrackDescription * | audio_desc | () |
| public | void | set_audio_desc | (SrsRtcTrackDescription *audio_desc) |
| public | SrsRtcTrackDescription * | video_desc | () |
| public | void | set_video_desc | (SrsRtcTrackDescription *video_desc) |

---

### 2.4 SrsRtspRtpBuilder（无继承）

RTP包构建器，将AV帧转换为RTSP RTP包。支持AAC音频打包和H.264视频的STAP-A/FU-A分片。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | ISrsRequest * | req_ | 请求对象 |
| private | SrsFrameToRtspBridge * | bridge_ | RTSP桥接 |
| private | SrsRtmpFormat * | format_ | 编解码格式 |
| private | SrsMetaCache * | meta_ | 元数据缓存 |
| private | SrsRtpVideoBuilder * | video_builder_ | 视频RTP构建器 |
| private | uint16_t | audio_sequence_ | 音频RTP序列号 |
| private | uint32_t | audio_ssrc_ | 音频SSRC |
| private | uint8_t | audio_payload_type_ | 音频Payload Type |
| private | int | audio_sample_rate_ | 音频采样率 |
| private | SrsSharedPtr\<SrsRtspSource\> | source_ | RTSP源 |
| private | bool | audio_initialized_ | 音频是否已初始化 |
| private | bool | video_initialized_ | 视频是否已初始化 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtspRtpBuilder | (SrsFrameToRtspBridge *bridge, SrsSharedPtr\<SrsRtspSource\> source) |
| public | | ~SrsRtspRtpBuilder | () |
| public | virtual srs_error_t | initialize | (ISrsRequest *r) |
| public | virtual srs_error_t | on_publish | () |
| public | virtual void | on_unpublish | () |
| public | virtual srs_error_t | on_frame | (SrsMediaPacket *frame) |

---

### 2.5 SrsRtspSendTrack（无继承，抽象类）

RTSP发送Track基类，管理Track描述和状态。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| public | SrsRtcTrackDescription * | track_desc_ | Track描述 |
| protected | SrsRtspConnection * | session_ | 所属连接 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtspSendTrack | (SrsRtspConnection *session, SrsRtcTrackDescription *track_desc, bool is_audio) |
| public | | ~SrsRtspSendTrack | () |
| public | bool | has_ssrc | (uint32_t ssrc) |
| public | bool | set_track_status | (bool active) |
| public | bool | get_track_status | () |
| public | std::string | get_track_id | () |
| public | virtual srs_error_t | on_rtp | (SrsRtpPacket *pkt) = 0 |

---

### 2.6 SrsRtspAudioSendTrack（继承: public SrsRtspSendTrack）

音频发送Track。

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtspAudioSendTrack | (SrsRtspConnection *session, SrsRtcTrackDescription *track_desc) |
| public | virtual srs_error_t | on_rtp | (SrsRtpPacket *pkt) |

---

### 2.7 SrsRtspVideoSendTrack（继承: public SrsRtspSendTrack）

视频发送Track。

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtspVideoSendTrack | (SrsRtspConnection *session, SrsRtcTrackDescription *track_desc) |
| public | virtual srs_error_t | on_rtp | (SrsRtpPacket *pkt) |

## 3. 类层次关系

```
SrsRtspSourceManager (单例 _srs_rtsp_sources)
    └── pool_: map<string, SrsRtspSource>

SrsRtspSource
    ├── audio_desc_: SrsRtcTrackDescription*
    ├── video_desc_: SrsRtcTrackDescription*
    └── consumers_: vector<SrsRtspConsumer*>

SrsRtspRtpBuilder (RTMP→RTSP转封装)
    ├── video_builder_: SrsRtpVideoBuilder*
    ├── format_: SrsRtmpFormat*
    └── meta_: SrsMetaCache*

SrsRtspSendTrack (抽象基类)
    ├── SrsRtspAudioSendTrack
    └── SrsRtspVideoSendTrack
```

---

*对应源码文件：srs_app_rtsp_source.hpp/cpp*
