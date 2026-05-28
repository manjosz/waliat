---
tags: ['srs', 'streaming', 'server']
---

# 95 RTC媒体源

> 对应源码：`src/app/srs_app_rtc_source.hpp`（1018行）

## 1. 模块概述

本模块实现SRS App层的WebRTC媒体源管理，包含媒体源生命周期管理（SrsRtcSourceManager单例/SrsRtcSource）、消费者模型（ISrsRtcConsumer/SrsRtcConsumer）、Payload类型体系（SrsCodecPayload及6个子类）、Track描述与发送/接收轨道层次结构、RTP抖动校正（SrsRtcJitter模板/SrsRtcTsJitter/SrsRtcSeqJitter）、SSRC生成器（SrsRtcSSRCGenerator），以及条件编译的帧构建器（SrsRtcRtpBuilder/SrsRtcFrameBuilder及视频/音频包缓存）。该模块是WebRTC发布和播放的媒体数据中枢。

## 2. 常量定义

| 常量名 | 类型 | 值 | 说明 |
|--------|------|----|------|
| kAudioPayloadType | int | 111 | 音频默认Payload Type（Chrome，Firefox为109） |
| kVideoPayloadType | int | 102 | 视频默认Payload Type（Chrome，Firefox为126） |
| KVideoPayloadTypeHevc | int | 49 | HEVC视频默认Payload Type（Chrome） |
| AUDIO_JITTER_BUFFER_SIZE | int | 100 | 音频抖动缓冲区大小（包数） |
| SLIDING_WINDOW_SIZE | int | 10 | 连续处理滑动窗口大小 |
| MAX_AUDIO_WAIT_MS | int | 100 | 乱序包最大等待时间（毫秒） |

## 3. 类定义

### 3.1 SrsNtp（无继承）

NTP时间戳封装，用于RTCP SR/RR报文中的时间同步计算。

#### 成员变量

```
public:
    uint64_t system_ms_;        // 系统时间（毫秒）
    uint64_t ntp_;              // NTP时间戳（64位）
    uint32_t ntp_second_;       // NTP秒部分
    uint32_t ntp_fractions_;    // NTP小数部分
```

#### 静态成员

```
public:
    static uint64_t kMagicNtpFractionalUnit;  // NTP小数单位魔法值
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsNtp | () |
| public virtual | | ~SrsNtp | () |
| public static | SrsNtp | from_time_ms | (uint64_t ms) |
| public static | SrsNtp | to_time_ms | (uint64_t ntp) |

---

### 3.2 ISrsRtcSourceChangeCallback（无继承）

流变更回调接口，当RTC流的轨道发生变更时通知订阅者。

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | ISrsRtcSourceChangeCallback | () |
| public virtual | | ~ISrsRtcSourceChangeCallback | () |
| public pure virtual | void | on_stream_change | (SrsRtcSourceDescription *desc) |

---

### 3.3 ISrsRtcSourceForConsumer（无继承）

RTC媒体源面向消费者的接口，定义消费者销毁通知和源ID查询。

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | ISrsRtcSourceForConsumer | () |
| public virtual | | ~ISrsRtcSourceForConsumer | () |
| public pure virtual | void | on_consumer_destroy | (ISrsRtcConsumer *consumer) |
| public pure virtual | SrsContextId | source_id | () |
| public pure virtual | SrsContextId | pre_source_id | () |

---

### 3.4 ISrsRtcConsumer（无继承）

RTC消费者接口，定义源ID更新、流变更通知、RTP包入队操作。

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | ISrsRtcConsumer | () |
| public virtual | | ~ISrsRtcConsumer | () |
| public pure virtual | void | update_source_id | () |
| public pure virtual | void | on_stream_change | (SrsRtcSourceDescription *desc) |
| public pure virtual | srs_error_t | enqueue | (SrsRtpPacket *pkt) |

---

### 3.5 SrsRtcConsumer（继承: public ISrsRtcConsumer）

RTC流消费者实现，从媒体源消费RTP包，支持合并写优化和流变更回调。

#### 成员变量

```
private:
    ISrsRtcSourceForConsumer *source_;    // 所属源（原始指针，由源引用此对象）

private:
    std::vector<SrsRtpPacket *> queue_;   // RTP包队列
    bool should_update_source_id_;        // 是否需要更新源ID
    srs_cond_t mw_wait_;                  // 合并写条件变量
    bool mw_waiting_;                     // 是否正在等待
    int mw_min_msgs_;                     // 合并写最小消息数

private:
    ISrsRtcSourceChangeCallback *handler_; // 流变更回调处理器
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtcConsumer | (ISrsRtcSourceForConsumer *s) |
| public virtual | | ~SrsRtcConsumer | () |
| public virtual | void | update_source_id | () |
| public | srs_error_t | enqueue | (SrsRtpPacket *pkt) |
| public virtual | srs_error_t | dump_packet | (SrsRtpPacket **ppkt) |
| public virtual | void | wait | (int nb_msgs) |
| public | void | set_handler | (ISrsRtcSourceChangeCallback *h) |
| public | void | on_stream_change | (SrsRtcSourceDescription *desc) |

---

### 3.6 SrsRtcSourceManager（继承: public ISrsHourGlass）

RTC媒体源管理器，全局单例，负责RTC媒体源的创建、查找和生命周期管理，通过沙漏定时器定期清理过期源。

#### 成员变量

```
private:
    srs_mutex_t lock_;                                    // 互斥锁
    std::map<std::string, SrsSharedPtr<SrsRtcSource> > pool_; // 源对象池（key=stream路径）
    SrsHourGlass *timer_;                                // 沙漏定时器
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtcSourceManager | () |
| public virtual | | ~SrsRtcSourceManager | () |
| public virtual | srs_error_t | initialize | () |
| private virtual | srs_error_t | setup_ticks | () |
| private virtual | srs_error_t | notify | (int event, srs_utime_t interval, srs_utime_t tick) |
| public virtual | srs_error_t | fetch_or_create | (ISrsRequest *r, SrsSharedPtr<SrsRtcSource> &pps) |
| public virtual | SrsSharedPtr<SrsRtcSource> | fetch | (ISrsRequest *r) |

#### 全局实例

```
extern SrsRtcSourceManager *_srs_rtc_sources;  // 全局单例
```

---

### 3.7 ISrsRtcPublishStream（无继承）

发布流接口，供媒体源回调请求关键帧（PLI）和获取上下文ID。

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | ISrsRtcPublishStream | () |
| public virtual | | ~ISrsRtcPublishStream | () |
| public pure virtual | void | request_keyframe | (uint32_t ssrc, SrsContextId cid) |
| public pure virtual | const SrsContextId & | context_id | () |

---

### 3.8 ISrsRtcSourceEventHandler（无继承）

RTC媒体源事件处理器接口，通知发布停止和消费者清空事件。

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | ISrsRtcSourceEventHandler | () |
| public virtual | | ~ISrsRtcSourceEventHandler | () |
| public pure virtual | void | on_unpublish | () |
| public pure virtual | void | on_consumers_finished | () |

---

### 3.9 SrsRtcSource（继承: public ISrsFastTimer, ISrsRtcSourceForConsumer）

RTC媒体源核心类，一个流对应一个Source，绑定到发布流和播放流。管理消费者列表、流描述、发布/取消发布生命周期，通过定时器驱动RTMP2RTC的PLI请求和源健康检查。条件编译支持帧构建器用于RTC2RTMP转码桥接。

#### 成员变量

```
private:
    ISrsCircuitBreaker *circuit_breaker_;     // 熔断器（保护服务器资源）
    SrsContextId _source_id;                  // 当前源ID（发布者/边缘回源ID）
    SrsContextId _pre_source_id;              // 上一个源ID
    ISrsRequest *req_;                        // 请求对象
    ISrsRtcPublishStream *publish_stream_;    // 发布流引用
    SrsRtcSourceDescription *stream_desc_;    // 流描述（轨道信息）

private:
    SrsRtcFrameBuilder *frame_builder_;       // 帧构建器（SRS_FFMPEG_FIT条件编译）
    ISrsStreamBridge *bridge_;               // 流桥接（转发到其他源）

private:
    std::vector<ISrsRtcConsumer *> consumers_;         // 消费者列表
    bool is_created_;                                   // 流是否已创建（SDP完成）
    bool is_delivering_packets_;                        // 是否正在投递数据（DTLS完成）
    std::vector<ISrsRtcSourceEventHandler *> event_handlers_; // 事件处理器列表

private:
    srs_utime_t pli_for_rtmp_;              // RTC2RTMP PLI周期
    srs_utime_t pli_elapsed_;               // PLI已过时间

private:
    srs_utime_t stream_die_at_;             // 流死亡时间（无发布者也无播放者）
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtcSource | () |
| public virtual | | ~SrsRtcSource | () |
| public virtual | srs_error_t | initialize | (ISrsRequest *r) |
| public virtual | bool | stream_is_dead | () |
| private | void | init_for_play_before_publishing | () |
| public virtual | void | update_auth | (ISrsRequest *r) |
| private virtual | srs_error_t | on_source_changed | () |
| public virtual | SrsContextId | source_id | () |
| public virtual | SrsContextId | pre_source_id | () |
| public | void | set_bridge | (ISrsStreamBridge *bridge) |
| public virtual | srs_error_t | create_consumer | (ISrsRtcConsumer *&consumer) |
| public virtual | srs_error_t | consumer_dumps | (ISrsRtcConsumer *consumer, bool ds=true, bool dm=true, bool dg=true) |
| public virtual | void | on_consumer_destroy | (ISrsRtcConsumer *consumer) |
| public virtual | bool | can_publish | () |
| public virtual | void | set_stream_created | () |
| public virtual | srs_error_t | on_publish | () |
| public virtual | void | on_unpublish | () |
| public | void | subscribe | (ISrsRtcSourceEventHandler *h) |
| public | void | unsubscribe | (ISrsRtcSourceEventHandler *h) |
| public | ISrsRtcPublishStream * | publish_stream | () |
| public | void | set_publish_stream | (ISrsRtcPublishStream *v) |
| public | srs_error_t | on_rtp | (SrsRtpPacket *pkt) |
| public | bool | has_stream_desc | () |
| public | void | set_stream_desc | (SrsRtcSourceDescription *stream_desc) |
| public | std::vector<SrsRtcTrackDescription *> | get_track_desc | (std::string type, std::string media_type) |
| private | srs_error_t | on_timer | (srs_utime_t interval) |

---

### 3.10 SrsRtcRtpBuilder（无继承，`#ifdef SRS_FFMPEG_FIT`）

AV帧到RTC RTP包转换器，将RTMP/RTSP桥接过来的音视频帧打包为RTP包。

#### 成员变量

```
private:
    ISrsRequest *req_;                       // 请求对象
    SrsFrameToRtcBridge *bridge_;           // 帧-RTC桥接
    SrsRtmpFormat *format_;                 // 编解码格式信息
    SrsMetaCache *meta_;                    // 元数据缓存
    SrsRtpVideoBuilder *video_builder_;     // 视频RTP构建器

private:
    SrsAudioCodecId latest_codec_;           // 最新音频编解码器
    SrsAudioTranscoder *codec_;              // 音频转码器
    bool keep_bframe_;                       // 保留B帧
    bool keep_avc_nalu_sei_;                 // 保留AVC SEI NALU
    bool merge_nalus_;                       // 合并NALU
    uint16_t audio_sequence_;                // 音频RTP序列号

private:
    uint32_t audio_ssrc_;                    // 音频SSRC
    uint8_t audio_payload_type_;             // 音频Payload Type

private:
    SrsSharedPtr<SrsRtcSource> source_;      // 目标RTC源
    bool audio_initialized_;                 // 音频轨道是否已初始化
    bool video_initialized_;                 // 视频轨道是否已初始化
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtcRtpBuilder | (SrsFrameToRtcBridge *bridge, SrsSharedPtr<SrsRtcSource> source) |
| public virtual | | ~SrsRtcRtpBuilder | () |
| private | srs_error_t | initialize_audio_track | (SrsAudioCodecId codec) |
| private | srs_error_t | initialize_video_track | (SrsVideoCodecId codec) |
| public virtual | srs_error_t | initialize | (ISrsRequest *r) |
| public virtual | srs_error_t | on_publish | () |
| public virtual | void | on_unpublish | () |
| public virtual | srs_error_t | on_frame | (SrsMediaPacket *frame) |
| private | srs_error_t | on_audio | (SrsMediaPacket *msg) |
| private | srs_error_t | init_codec | (SrsAudioCodecId codec) |
| private | srs_error_t | transcode | (SrsParsedAudioPacket *audio) |
| private | srs_error_t | package_opus | (SrsParsedAudioPacket *audio, SrsRtpPacket *pkt) |
| private | srs_error_t | on_video | (SrsMediaPacket *msg) |
| private | srs_error_t | filter | (SrsMediaPacket *msg, SrsFormat *format, bool &has_idr, std::vector<SrsNaluSample *> &samples) |
| private | srs_error_t | package_stap_a | (SrsMediaPacket *msg, SrsRtpPacket *pkt) |
| private | srs_error_t | package_nalus | (SrsMediaPacket *msg, const std::vector<SrsNaluSample *> &samples, std::vector<SrsRtpPacket *> &pkts) |
| private | srs_error_t | package_single_nalu | (SrsMediaPacket *msg, SrsNaluSample *sample, std::vector<SrsRtpPacket *> &pkts) |
| private | srs_error_t | package_fu_a | (SrsMediaPacket *msg, SrsNaluSample *sample, int fu_payload_size, std::vector<SrsRtpPacket *> &pkts) |
| private | srs_error_t | consume_packets | (std::vector<SrsRtpPacket *> &pkts) |

---

### 3.11 SrsRtcFrameBuilderVideoPacketCache（无继承，`#ifdef SRS_FFMPEG_FIT`）

视频RTP包缓存，用于管理帧重建时的包缓存，支持NACK和丢包检测。

#### 成员变量

```
private:
    const static uint16_t cache_size_ = 512;   // 缓存槽位数
    struct RtcPacketCache {
        bool in_use_;           // 槽位是否占用
        uint16_t sn_;           // RTP序列号
        uint32_t ts_;           // 时间戳
        uint32_t rtp_ts_;       // RTP时间戳
        SrsRtpPacket *pkt_;     // RTP包指针
    };
    RtcPacketCache cache_pkts_[cache_size_];   // 环形缓存
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtcFrameBuilderVideoPacketCache | () |
| public virtual | | ~SrsRtcFrameBuilderVideoPacketCache | () |
| public | SrsRtpPacket * | get_packet | (uint16_t sequence_number) |
| public | void | store_packet | (SrsRtpPacket *pkt) |
| public | void | clear_all | () |
| public | SrsRtpPacket * | take_packet | (uint16_t sequence_number) |
| public | int32_t | find_next_lost_sn | (uint16_t current_sn, uint16_t header_sn, uint16_t &end_sn) |
| public | bool | check_frame_complete | (const uint16_t start, const uint16_t end) |
| private | bool | is_slot_in_use | (uint16_t sequence_number) |
| private | uint32_t | get_rtp_timestamp | (uint16_t sequence_number) |

---

### 3.12 SrsRtcFrameBuilderVideoFrameDetector（无继承，`#ifdef SRS_FFMPEG_FIT`）

视频帧边界检测器，管理关键帧识别和丢包检测。

#### 成员变量

```
private:
    SrsRtcFrameBuilderVideoPacketCache *video_cache_;   // 视频包缓存引用
    uint16_t header_sn_;                                // 当前帧头序列号
    uint16_t lost_sn_;                                  // 丢失的序列号
    int64_t rtp_key_frame_ts_;                          // RTP关键帧时间戳
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtcFrameBuilderVideoFrameDetector | (SrsRtcFrameBuilderVideoPacketCache *cache) |
| public virtual | | ~SrsRtcFrameBuilderVideoFrameDetector | () |
| public | void | on_keyframe_start | (SrsRtpPacket *pkt) |
| public | srs_error_t | detect_frame | (uint16_t received, uint16_t &frame_start, uint16_t &frame_end, bool &frame_ready) |
| public | srs_error_t | detect_next_frame | (uint16_t next_head, uint16_t &next_start, uint16_t &next_end, bool &next_ready) |
| public | void | on_keyframe_detached | () |
| public | bool | is_lost_sn | (uint16_t received) |

---

### 3.13 SrsRtcFrameBuilderAudioPacketCache（无继承，`#ifdef SRS_FFMPEG_FIT`）

音频包抖动缓冲区缓存，对乱序到达的音频包进行排序和超时处理。

#### 成员变量

```
private:
    std::map<uint16_t, SrsRtpPacket *> audio_buffer_;   // 音频抖动缓冲区
    uint16_t last_audio_seq_num_;                        // 上次处理的序列号
    srs_utime_t last_audio_process_time_;                // 上次处理时间
    bool initialized_;                                   // 是否已初始化
    srs_utime_t timeout_;                                // 乱序等待超时
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtcFrameBuilderAudioPacketCache | () |
| public virtual | | ~SrsRtcFrameBuilderAudioPacketCache | () |
| public | void | set_timeout | (srs_utime_t timeout) |
| public | srs_error_t | process_packet | (SrsRtpPacket *src, std::vector<SrsRtpPacket *> &ready_packets) |
| public | void | clear_all | () |

---

### 3.14 SrsRtcFrameBuilder（无继承，`#ifdef SRS_FFMPEG_FIT`）

RTC RTP包到AV帧的收集和构建器，将WebRTC RTP包组装为RTMP兼容的音视频帧。

#### 成员变量

```
private:
    ISrsStreamBridge *bridge_;           // 流桥接

private:
    bool is_first_audio_;                // 是否为首帧音频
    SrsAudioTranscoder *audio_transcoder_; // 音频转码器
    SrsVideoCodecId video_codec_;        // 视频编解码器

private:
    SrsRtcFrameBuilderAudioPacketCache *audio_cache_;           // 音频包缓存
    SrsRtcFrameBuilderVideoPacketCache *video_cache_;           // 视频包缓存
    SrsRtcFrameBuilderVideoFrameDetector *frame_detector_;     // 帧边界检测器

private:
    int sync_state_;                     // 时间戳同步状态（-1=初始化, 0=未同步, 1=已同步）

private:
    SrsRtpPacket *obs_whip_vps_;         // OBS WHIP VPS包缓存
    SrsRtpPacket *obs_whip_sps_;         // OBS WHIP SPS包缓存
    SrsRtpPacket *obs_whip_pps_;         // OBS WHIP PPS包缓存
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtcFrameBuilder | (ISrsStreamBridge *bridge) |
| public virtual | | ~SrsRtcFrameBuilder | () |
| public | srs_error_t | initialize | (ISrsRequest *r, SrsAudioCodecId audio_codec, SrsVideoCodecId video_codec) |
| public virtual | srs_error_t | on_publish | () |
| public virtual | void | on_unpublish | () |
| public virtual | srs_error_t | on_rtp | (SrsRtpPacket *pkt) |
| private | srs_error_t | packet_audio | (SrsRtpPacket *pkt) |
| private | srs_error_t | transcode_audio | (SrsRtpPacket *pkt) |
| private | void | packet_aac | (SrsRtmpCommonMessage *audio, char *data, int len, uint32_t pts, bool is_header) |
| private | srs_error_t | packet_video | (SrsRtpPacket *pkt) |
| private | srs_error_t | packet_video_key_frame | (SrsRtpPacket *pkt) |
| private | srs_error_t | packet_sequence_header_avc | (SrsRtpPacket *pkt) |
| private | srs_error_t | do_packet_sequence_header_avc | (SrsRtpPacket *pkt, SrsNaluSample *sps, SrsNaluSample *pps) |
| private | srs_error_t | packet_sequence_header_hevc | (SrsRtpPacket *pkt) |
| private | srs_error_t | do_packet_sequence_header_hevc | (SrsRtpPacket *pkt, SrsNaluSample *vps, SrsNaluSample *sps, SrsNaluSample *pps) |
| private | srs_error_t | packet_video_rtmp | (const uint16_t start, const uint16_t end) |
| private | int | calculate_packet_payload_size | (SrsRtpPacket *pkt) |
| private | void | write_packet_payload_to_buffer | (SrsRtpPacket *pkt, SrsBuffer &payload, int &nalu_len) |

---

### 3.15 SrsCodecPayload（无继承）

编解码器Payload描述基类，记录媒体编解码器的Payload Type、编解码名称、采样率等SDP协商信息。

#### 成员变量

```
public:
    std::string type_;            // 类型：audio/video
    uint8_t pt_;                  // Payload Type
    uint8_t pt_of_publisher_;     // 发布者的Payload Type（订阅时使用）
    std::string name_;            // 编解码名称（如opus, H264）
    int sample_;                  // 采样率

    std::vector<std::string> rtcp_fbs_;  // RTCP反馈类型列表

private:
    int8_t codec_;                // 缓存的编解码器ID（-1表示未初始化）
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsCodecPayload | () |
| public | | SrsCodecPayload | (uint8_t pt, std::string encode_name, int sample) |
| public virtual | | ~SrsCodecPayload | () |
| public | int8_t | codec | (bool video) |
| public virtual | SrsCodecPayload * | copy | () |
| public virtual | SrsMediaPayloadType | generate_media_payload_type | () |

---

### 3.16 SrsVideoPayload（继承: public SrsCodecPayload）

视频编解码器Payload描述，扩展H.264/H.265特定参数（SPS/PPS/VPS等fmtp解析）。

#### 成员变量

```
public:
    H264SpecificParam h264_param_;     // H.264特定参数（SPS/PPS等）
    H265SpecificParam h265_param_;     // H.265特定参数（VPS/SPS/PPS等）
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsVideoPayload | () |
| public | | SrsVideoPayload | (uint8_t pt, std::string encode_name, int sample) |
| public virtual | | ~SrsVideoPayload | () |
| public virtual | SrsVideoPayload * | copy | () |
| public virtual | SrsMediaPayloadType | generate_media_payload_type | () |
| public virtual | SrsMediaPayloadType | generate_media_payload_type_h265 | () |
| public | srs_error_t | set_h264_param_desc | (std::string fmtp) |
| public | srs_error_t | set_h265_param_desc | (std::string fmtp) |

---

### 3.17 SrsAudioPayload（继承: public SrsCodecPayload）

音频编解码器Payload描述，扩展Opus特定参数和AAC配置。

#### 成员变量

```
public:
    int channel_;                      // 声道数
    SrsOpusParameter opus_param_;      // Opus参数
    std::string aac_config_hex_;       // AAC配置十六进制字符串（SDP fmtp行）
```

其中 `SrsOpusParameter` 为内嵌结构体：

```
struct SrsOpusParameter {
    int minptime_;          // 最小打包时间
    bool use_inband_fec_;   // 是否使用带内FEC
    bool stereo_;           // 是否立体声
    bool usedtx_;           // 是否使用DTX
};
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsAudioPayload | () |
| public | | SrsAudioPayload | (uint8_t pt, std::string encode_name, int sample, int channel) |
| public virtual | | ~SrsAudioPayload | () |
| public virtual | SrsAudioPayload * | copy | () |
| public virtual | SrsMediaPayloadType | generate_media_payload_type | () |
| public | srs_error_t | set_opus_param_desc | (std::string fmtp) |

---

### 3.18 SrsRedPayload（继承: public SrsCodecPayload）

RED（Redundant Encoding）冗余编码Payload描述。

#### 成员变量

```
public:
    int channel_;          // 冗余通道数
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRedPayload | () |
| public | | SrsRedPayload | (uint8_t pt, std::string encode_name, int sample, int channel) |
| public virtual | | ~SrsRedPayload | () |
| public virtual | SrsRedPayload * | copy | () |
| public virtual | SrsMediaPayloadType | generate_media_payload_type | () |

---

### 3.19 SrsRtxPayloadDes（继承: public SrsCodecPayload）

RTX（Retransmission）重传Payload描述，记录关联的主Payload Type。

#### 成员变量

```
public:
    uint8_t apt_;          // 关联的主Payload Type（apt=associated payload type）
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtxPayloadDes | () |
| public | | SrsRtxPayloadDes | (uint8_t pt, uint8_t apt) |
| public virtual | | ~SrsRtxPayloadDes | () |
| public virtual | SrsRtxPayloadDes * | copy | () |
| public virtual | SrsMediaPayloadType | generate_media_payload_type | () |

#### Payload类型继承关系

```
SrsCodecPayload（基类）
├── SrsVideoPayload       // 视频（H.264/H.265参数）
├── SrsAudioPayload       // 音频（Opus参数/AAC配置）
├── SrsRedPayload         // 冗余编码
└── SrsRtxPayloadDes      // 重传编码
```

---

### 3.20 SrsRtcTrackDescription（无继承）

RTC轨道描述，记录单个轨道的SSRC、方向、编码Payload、RTP扩展等完整信息。

#### 成员变量

```
public:
    std::string type_;                        // 类型：audio/video
    std::string id_;                          // 轨道ID
    uint32_t ssrc_;                           // 主SSRC
    uint32_t fec_ssrc_;                       // FEC SSRC（FEC src-group第二个SSRC，无则为0）
    uint32_t rtx_ssrc_;                       // RTX SSRC（FID src-group第二个SSRC，无则为0）
    std::map<int, std::string> extmaps_;      // RTP扩展映射（id → uri）
    bool is_active_;                          // 轨道是否活跃（默认active）
    std::string direction_;                   // 方向
    std::string mid_;                         // BUNDLE中的媒体ID
    std::string msid_;                        // 轨道所属流ID

    SrsCodecPayload *media_;                  // 主媒体Payload
    SrsCodecPayload *red_;                    // RED Payload
    SrsCodecPayload *rtx_;                    // RTX Payload
    SrsCodecPayload *ulpfec_;                 // ULPFEC Payload
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtcTrackDescription | () |
| public virtual | | ~SrsRtcTrackDescription | () |
| public | bool | has_ssrc | (uint32_t ssrc) |
| public | void | add_rtp_extension_desc | (int id, std::string uri) |
| public | void | del_rtp_extension_desc | (std::string uri) |
| public | void | set_direction | (std::string direction) |
| public | void | set_codec_payload | (SrsCodecPayload *payload) |
| public | void | create_auxiliary_payload | (const std::vector<SrsMediaPayloadType> payload_types) |
| public | void | set_rtx_ssrc | (uint32_t ssrc) |
| public | void | set_fec_ssrc | (uint32_t ssrc) |
| public | void | set_mid | (std::string mid) |
| public | int | get_rtp_extension_id | (std::string uri) |
| public | SrsRtcTrackDescription * | copy | () |

---

### 3.21 SrsRtcSourceDescription（无继承）

RTC流描述，记录一个流的完整轨道信息（一个音频轨道 + 多个视频轨道）。

#### 成员变量

```
public:
    std::string id_;                                            // 流ID
    SrsRtcTrackDescription *audio_track_desc_;                  // 音频轨道描述
    std::vector<SrsRtcTrackDescription *> video_track_descs_;   // 视频轨道描述列表
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtcSourceDescription | () |
| public virtual | | ~SrsRtcSourceDescription | () |
| public | SrsRtcSourceDescription * | copy | () |
| public | SrsRtcTrackDescription * | find_track_description_by_ssrc | (uint32_t ssrc) |

---

### 3.22 SrsRtcRecvTrack（无继承）

RTC接收轨道基类，管理NACK缓冲区、RTCP SR时间同步和RTP统计。

#### 成员变量

```
protected:
    SrsRtcTrackDescription *track_desc_;        // 轨道描述

protected:
    SrsRtcConnection *session_;                // 所属连接
    SrsRtpRingBuffer *rtp_queue_;              // NACK ARQ环形缓冲区
    SrsRtpNackForReceiver *nack_receiver_;      // NACK接收器

private:
    bool nack_no_copy_;                        // NACK是否零拷贝

protected:
    SrsNtp last_sender_report_ntp_;            // 最新SR的NTP时间
    int64_t last_sender_report_rtp_time_;      // 最新SR的RTP时间
    SrsNtp last_sender_report_ntp1_;           // 上一次SR的NTP时间
    int64_t last_sender_report_rtp_time1_;     // 上一次SR的RTP时间
    double rate_;                              // 比特率
    uint64_t last_sender_report_sys_time_;     // 上次SR的系统时间
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtcRecvTrack | (SrsRtcConnection *session, SrsRtcTrackDescription *stream_descs, bool is_audio) |
| public virtual | | ~SrsRtcRecvTrack | () |
| public | void | set_nack_no_copy | (bool v) |
| public | bool | has_ssrc | (uint32_t ssrc) |
| public | uint32_t | get_ssrc | () |
| public | void | update_rtt | (int rtt) |
| public | void | update_send_report_time | (const SrsNtp &ntp, uint32_t rtp_time) |
| public | int64_t | cal_avsync_time | (uint32_t rtp_time) |
| public | srs_error_t | send_rtcp_rr | () |
| public | srs_error_t | send_rtcp_xr_rrtr | () |
| public | bool | set_track_status | (bool active) |
| public | bool | get_track_status | () |
| public | std::string | get_track_id | () |
| public | srs_error_t | on_nack | (SrsRtpPacket **ppkt) |
| public pure virtual | srs_error_t | on_rtp | (SrsSharedPtr<SrsRtcSource> &source, SrsRtpPacket *pkt) |
| public pure virtual | srs_error_t | check_send_nacks | () |
| protected virtual | srs_error_t | do_check_send_nacks | (uint32_t &timeout_nacks) |

---

### 3.23 SrsRtcAudioRecvTrack（继承: public SrsRtcRecvTrack, ISrsRtpPacketDecodeHandler）

音频接收轨道，处理音频RTP包解码和入队。

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtcAudioRecvTrack | (SrsRtcConnection *session, SrsRtcTrackDescription *track_desc) |
| public virtual | | ~SrsRtcAudioRecvTrack | () |
| public virtual | void | on_before_decode_payload | (SrsRtpPacket *pkt, SrsBuffer *buf, ISrsRtpPayloader **ppayload, SrsRtpPacketPayloadType *ppt) |
| public virtual | srs_error_t | on_rtp | (SrsSharedPtr<SrsRtcSource> &source, SrsRtpPacket *pkt) |
| public virtual | srs_error_t | check_send_nacks | () |

---

### 3.24 SrsRtcVideoRecvTrack（继承: public SrsRtcRecvTrack, ISrsRtpPacketDecodeHandler）

视频接收轨道，处理视频RTP包解码和入队。

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtcVideoRecvTrack | (SrsRtcConnection *session, SrsRtcTrackDescription *stream_descs) |
| public virtual | | ~SrsRtcVideoRecvTrack | () |
| public virtual | void | on_before_decode_payload | (SrsRtpPacket *pkt, SrsBuffer *buf, ISrsRtpPayloader **ppayload, SrsRtpPacketPayloadType *ppt) |
| public virtual | srs_error_t | on_rtp | (SrsSharedPtr<SrsRtcSource> &source, SrsRtpPacket *pkt) |
| public virtual | srs_error_t | check_send_nacks | () |

---

### 3.25 SrsRtcJitter\<T, ST\>（模板类）

RTC抖动校正模板，仅校正基准值并保持原始顺序。T为值类型（uint32_t时间戳或uint16_t序列号），ST为距离类型（int32_t或int16_t）。

#### 成员变量

```
private:
    ST threshold_;                  // 抖动阈值（超过则重置基准）
    typedef ST (*PFN)(const T &, const T &);
    PFN distance_;                  // 距离计算函数指针

private:
    T pkt_base_;                    // 包原始基准
    T pkt_last_;                    // 上一个包值
    T correct_base_;                // 校正后基准
    T correct_last_;                // 上一个校正值
    T base_;                        // 配置的起始基准
    bool init_;                     // 是否已初始化
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtcJitter | (T base, ST threshold, PFN distance) |
| public virtual | | ~SrsRtcJitter | () |
| public | T | correct | (T value) |

---

### 3.26 SrsRtcTsJitter（无继承）

RTC时间戳抖动校正器，内部封装`SrsRtcJitter<uint32_t, int32_t>`。

#### 成员变量

```
private:
    SrsRtcJitter<uint32_t, int32_t> *jitter_;   // 内部抖动校正器
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtcTsJitter | (uint32_t base) |
| public virtual | | ~SrsRtcTsJitter | () |
| public | uint32_t | correct | (uint32_t value) |

---

### 3.27 SrsRtcSeqJitter（无继承）

RTC序列号抖动校正器，内部封装`SrsRtcJitter<uint16_t, int16_t>`。

#### 成员变量

```
private:
    SrsRtcJitter<uint16_t, int16_t> *jitter_;   // 内部抖动校正器
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtcSeqJitter | (uint16_t base) |
| public virtual | | ~SrsRtcSeqJitter | () |
| public | uint16_t | correct | (uint16_t value) |

---

### 3.28 SrsRtcSendTrack（无继承）

RTC发送轨道基类，管理NACK环形缓冲区和抖动校正，负责包缓存、重传和轨道状态管理。

#### 成员变量

```
public:
    SrsRtcTrackDescription *track_desc_;     // 发送轨道描述

protected:
    SrsRtcConnection *session_;              // 所属连接
    SrsRtpRingBuffer *rtp_queue_;            // NACK ARQ环形缓冲区

protected:
    SrsRtcTsJitter *jitter_ts_;              // 时间戳抖动校正
    SrsRtcSeqJitter *jitter_seq_;            // 序列号抖动校正

private:
    bool nack_no_copy_;                      // NACK是否零拷贝
    SrsErrorPithyPrint *nack_epp;            // NACK错误精简打印
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtcSendTrack | (SrsRtcConnection *session, SrsRtcTrackDescription *track_desc, bool is_audio) |
| public virtual | | ~SrsRtcSendTrack | () |
| public | void | set_nack_no_copy | (bool v) |
| public | bool | has_ssrc | (uint32_t ssrc) |
| public | SrsRtpPacket * | fetch_rtp_packet | (uint16_t seq) |
| public | bool | set_track_status | (bool active) |
| public | bool | get_track_status | () |
| public | std::string | get_track_id | () |
| protected | void | rebuild_packet | (SrsRtpPacket *pkt) |
| public | srs_error_t | on_nack | (SrsRtpPacket **ppkt) |
| public pure virtual | srs_error_t | on_rtp | (SrsRtpPacket *pkt) |
| public pure virtual | srs_error_t | on_rtcp | (SrsRtpPacket *pkt) |
| public pure virtual | srs_error_t | on_recv_nack | (const std::vector<uint16_t> &lost_seqs) |

---

### 3.29 SrsRtcAudioSendTrack（继承: public SrsRtcSendTrack）

音频发送轨道，处理音频RTP包发送和RTCP反馈。

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtcAudioSendTrack | (SrsRtcConnection *session, SrsRtcTrackDescription *track_desc) |
| public virtual | | ~SrsRtcAudioSendTrack | () |
| public virtual | srs_error_t | on_rtp | (SrsRtpPacket *pkt) |
| public virtual | srs_error_t | on_rtcp | (SrsRtpPacket *pkt) |

---

### 3.30 SrsRtcVideoSendTrack（继承: public SrsRtcSendTrack）

视频发送轨道，处理视频RTP包发送和RTCP反馈。

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtcVideoSendTrack | (SrsRtcConnection *session, SrsRtcTrackDescription *track_desc) |
| public virtual | | ~SrsRtcVideoSendTrack | () |
| public virtual | srs_error_t | on_rtp | (SrsRtpPacket *pkt) |
| public virtual | srs_error_t | on_rtcp | (SrsRtpPacket *pkt) |

---

### 3.31 SrsRtcSSRCGenerator（无继承）

SSRC生成器，全局单例，生成唯一的SSRC值。

#### 成员变量

```
private:
    static SrsRtcSSRCGenerator *instance_;     // 单例实例
private:
    uint32_t ssrc_num_;                        // SSRC计数器
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| private | | SrsRtcSSRCGenerator | () |
| private virtual | | ~SrsRtcSSRCGenerator | () |
| public static | SrsRtcSSRCGenerator * | instance | () |
| public | uint32_t | generate_ssrc | () |

## 4. 架构关系

```
SrsRtcSourceManager（全局单例）
└── SrsRtcSource（媒体源核心）
    ├── ISrsRtcPublishStream ← SrsRtcPublishStream（发布流）
    ├── ISrsRtcConsumer ← SrsRtcConsumer（消费者）
    │   └── ISrsRtcSourceChangeCallback
    ├── ISrsRtcSourceEventHandler
    ├── SrsRtcSourceDescription（流描述）
    │   ├── SrsRtcTrackDescription（音频轨道描述）
    │   │   └── SrsAudioPayload / SrsCodecPayload
    │   └── SrsRtcTrackDescription[]（视频轨道描述）
    │       └── SrsVideoPayload / SrsCodecPayload
    ├── [条件编译 SRS_FFMPEG_FIT]
    │   ├── SrsRtcFrameBuilder
    │   │   ├── SrsRtcFrameBuilderAudioPacketCache
    │   │   ├── SrsRtcFrameBuilderVideoPacketCache
    │   │   └── SrsRtcFrameBuilderVideoFrameDetector
    │   └── SrsRtcRtpBuilder
    └── SrsRtcSSRCGenerator（SSRC生成器）

Track层次结构：
SrsRtcRecvTrack（接收轨道基类）
├── SrsRtcAudioRecvTrack（音频接收）
└── SrsRtcVideoRecvTrack（视频接收）

SrsRtcSendTrack（发送轨道基类）
├── SrsRtcAudioSendTrack（音频发送）
└── SrsRtcVideoSendTrack（视频发送）

抖动校正：
SrsRtcJitter<T, ST>（模板基类）
├── SrsRtcTsJitter → SrsRtcJitter<uint32_t, int32_t>
└── SrsRtcSeqJitter → SrsRtcJitter<uint16_t, int16_t>
```

## 5. 媒体流转路径

```
发布方向：
  RTP包 → SrsRtcConnection → SrsRtcPublishStream
    → SrsRtcAudioRecvTrack / SrsRtcVideoRecvTrack（解码/入队）
    → SrsRtcSource（分发）
    → SrsRtcConsumer → SrsRtcPlayStream
    → SrsRtcAudioSendTrack / SrsRtcVideoSendTrack（NACK缓冲/发送）

RTC2RTMP桥接（条件编译）：
  SrsRtcSource → SrsRtcFrameBuilder（RTP→AV帧）
    → ISrsStreamBridge → SrsLiveSource

RTMP2RTC桥接（条件编译）：
  SrsLiveSource → SrsRtcRtpBuilder（AV帧→RTP包）
    → SrsRtcSource
```
