---
tags: ['srs', 'streaming', 'server']
---

# 105 SRT源

> 对应源码：`src/app/srs_app_srt_source.hpp`（234行）

## 1. 模块概述

本模块实现SRS App层的SRT流媒体源管理，包含SRT包封装、源管理器、消费者、TS帧构建器、SRT源。SRT基于MPEG-TS封装，通过`SrsSrtFrameBuilder`解析TS流提取AV帧，支持H.264/H.265视频和AAC音频。

## 2. 类定义

### 2.1 SrsSrtPacket（无继承）

SRT包封装，管理共享消息缓冲区，支持多种数据来源的包装。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | SrsMediaPacket * | shared_buffer_ | 共享消息缓冲区 |
| private | int | actual_buffer_size_ | 实际SRT包/载荷大小 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | char * | wrap | (int size) |
| public | char * | wrap | (char *data, int size) |
| public | char * | wrap | (SrsMediaPacket *msg) |
| public | virtual SrsSrtPacket * | copy | () |
| public | char * | data | () |
| public | int | size | () |

---

### 2.2 SrsSrtSourceManager（继承: public ISrsHourGlass）

SRT源管理器（全局单例）。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | srs_mutex_t | lock_ | 互斥锁 |
| private | std::map\<std::string, SrsSharedPtr\<SrsSrtSource\>\> | pool_ | 源池 |
| private | SrsHourGlass * | timer_ | 定时器 |

#### 全局实例

```cpp
extern SrsSrtSourceManager *_srs_srt_sources;
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | virtual srs_error_t | initialize | () |
| public | virtual srs_error_t | fetch_or_create | (ISrsRequest *r, SrsSharedPtr\<SrsSrtSource\> &pps) |
| public | virtual SrsSharedPtr\<SrsSrtSource\> | fetch | (ISrsRequest *r) |

---

### 2.3 SrsSrtConsumer（无继承）

SRT流消费者，从SRT源消费SRT包。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | SrsSrtSource * | source_ | 所属源 |
| private | std::vector\<SrsSrtPacket *\> | queue_ | SRT包队列 |
| private | bool | should_update_source_id_ | 源ID变更通知标记 |
| private | srs_cond_t | mw_wait_ | MW条件等待 |
| private | bool | mw_waiting_ | MW等待中标记 |
| private | int | mw_min_msgs_ | MW最小消息数 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsSrtConsumer | (SrsSrtSource *source) |
| public | | ~SrsSrtConsumer | () |
| public | void | update_source_id | () |
| public | srs_error_t | enqueue | (SrsSrtPacket *packet) |
| public | virtual srs_error_t | dump_packet | (SrsSrtPacket **ppkt) |
| public | virtual void | wait | (int nb_msgs, srs_utime_t timeout) |

---

### 2.4 SrsSrtFrameBuilder（继承: public ISrsTsHandler）

SRT TS帧构建器，解析MPEG-TS包提取AV帧。支持H.264和H.265视频、AAC音频，检测SPS/PPS/VPS变更并生成序列头。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | ISrsStreamBridge * | bridge_ | 流桥接 |
| private | SrsTsContext * | ts_ctx_ | TS解析上下文 |
| private | bool | sps_pps_change_ | H.264 SPS/PPS是否变更 |
| private | std::string | sps_ | 缓存SPS |
| private | std::string | pps_ | 缓存PPS |
| private | bool | vps_sps_pps_change_ | H.265 VPS/SPS/PPS是否变更 |
| private | std::string | hevc_vps_ | 缓存VPS |
| private | std::string | hevc_sps_ | 缓存SPS |
| private | std::vector\<std::string\> | hevc_pps_ | 缓存PPS列表 |
| private | bool | audio_sh_change_ | 音频序列头是否变更 |
| private | std::string | audio_sh_ | 缓存音频序列头 |
| private | ISrsRequest * | req_ | 请求对象 |
| private | int | video_streamid_ | 视频流ID |
| private | int | audio_streamid_ | 音频流ID |
| private | SrsAlonePithyPrint * | pp_audio_duration_ | 音频时长打印控制 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsSrtFrameBuilder | (ISrsStreamBridge *bridge) |
| public | | ~SrsSrtFrameBuilder | () |
| public | srs_error_t | initialize | (ISrsRequest *r) |
| public | virtual srs_error_t | on_publish | () |
| public | virtual srs_error_t | on_packet | (SrsSrtPacket *pkt) |
| public | virtual void | on_unpublish | () |
| public | virtual srs_error_t | on_ts_message | (SrsTsMessage *msg) |

---

### 2.5 SrsSrtSource（无继承）

SRT流源，一个流对应一个实例。管理消费者、源ID、发布状态，通过`SrsSrtFrameBuilder`解析TS包并桥接到RTMP源。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | SrsContextId | _source_id | 源ID |
| private | SrsContextId | _pre_source_id | 上一个源ID |
| private | ISrsRequest * | req_ | 请求对象 |
| private | std::vector\<SrsSrtConsumer *\> | consumers_ | 消费者列表 |
| private | bool | can_publish_ | 是否可发布 |
| private | srs_utime_t | stream_die_at_ | 流死亡时间 |
| private | SrsSrtFrameBuilder * | frame_builder_ | TS帧构建器 |
| private | ISrsStreamBridge * | bridge_ | 流桥接 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsSrtSource | () |
| public | | ~SrsSrtSource | () |
| public | virtual srs_error_t | initialize | (ISrsRequest *r) |
| public | virtual bool | stream_is_dead | () |
| public | virtual srs_error_t | on_source_id_changed | (SrsContextId id) |
| public | virtual SrsContextId | source_id | () |
| public | virtual SrsContextId | pre_source_id | () |
| public | virtual void | update_auth | (ISrsRequest *r) |
| public | void | set_bridge | (ISrsStreamBridge *bridge) |
| public | virtual srs_error_t | create_consumer | (SrsSrtConsumer *&consumer) |
| public | virtual srs_error_t | consumer_dumps | (SrsSrtConsumer *consumer) |
| public | virtual void | on_consumer_destroy | (SrsSrtConsumer *consumer) |
| public | virtual bool | can_publish | () |
| public | virtual srs_error_t | on_publish | () |
| public | virtual void | on_unpublish | () |
| public | srs_error_t | on_packet | (SrsSrtPacket *packet) |

## 3. 类层次关系

```
SrsSrtSourceManager (单例 _srs_srt_sources)
    └── pool_: map<string, SrsSrtSource>

SrsSrtSource
    ├── consumers_: vector<SrsSrtConsumer*>
    ├── frame_builder_: SrsSrtFrameBuilder* : ISrsTsHandler
    └── bridge_: ISrsStreamBridge* → 桥接到SrsLiveSource
```

---

*对应源码文件：srs_app_srt_source.hpp/cpp*
