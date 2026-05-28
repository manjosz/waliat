---
tags: ['srs', 'streaming', 'server']
---

# 97 RTMP源

> 对应源码：`src/app/srs_app_rtmp_source.hpp`（644行）

## 1. 模块概述

本模块实现SRS App层的RTMP流媒体源（Live Source）管理，是SRS直播的核心数据分发中枢。包含源管理器、消费者、消息队列、GOP缓存、时间抖动校正、Origin工具集（HLS/DVR/转发/转码）、元数据缓存等12个类，以及条件编译的快速向量优化。

## 2. 枚举

### 2.1 SrsRtmpJitterAlgorithm（时间抖动算法，3值）

```cpp
enum SrsRtmpJitterAlgorithm {
    SrsRtmpJitterAlgorithmFULL = 0x01,  // 全量校正：流从零开始，保证单调递增
    SrsRtmpJitterAlgorithmZERO,          // 零校正：仅保证流从零开始，忽略时间戳抖动
    SrsRtmpJitterAlgorithmOFF            // 关闭：不做时间抖动校正（类似ATC）
};
```

> 辅助函数：`srs_time_jitter_string2int(std::string)` 字符串转枚举。

## 3. 类定义

### 3.1 SrsRtmpJitter（无继承）

时间抖动检测与校正，确保RTMP流时间戳单调递增。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | int64_t | last_pkt_time_ | 上一个包的时间戳 |
| private | int64_t | last_pkt_correct_time_ | 上一个包校正后的时间戳 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtmpJitter | () |
| public | | ~SrsRtmpJitter | () |
| public | virtual srs_error_t | correct | (SrsMediaPacket *msg, SrsRtmpJitterAlgorithm ag) |
| public | virtual int64_t | get_time | () |

---

### 3.2 SrsFastVector（条件编译: SRS_PERF_QUEUE_FAST_VECTOR）

固定空间预分配的快速向量，用于消息发送队列的快速插入和删除。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | SrsMediaPacket ** | msgs_ | 消息指针数组 |
| private | int | nb_msgs_ | 消息数量 |
| private | int | count_ | 容量 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | virtual int | size | () |
| public | virtual int | begin | () |
| public | virtual int | end | () |
| public | virtual SrsMediaPacket ** | data | () |
| public | virtual SrsMediaPacket * | at | (int index) |
| public | virtual void | clear | () |
| public | virtual void | erase | (int _begin, int _end) |
| public | virtual void | push_back | (SrsMediaPacket *msg) |
| public | virtual void | free | () |

---

### 3.3 SrsMessageQueue（无继承）

消费者消息队列，按时间窗口限制大小，超限时丢弃整个GOP。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | srs_utime_t | av_start_time_ | 队列起始时间 |
| private | srs_utime_t | av_end_time_ | 队列结束时间 |
| private | bool | _ignore_shrink | 是否忽略收缩日志 |
| private | srs_utime_t | max_queue_size_ | 最大队列大小 |
| private | SrsFastVector / std::vector | msgs_ | 消息存储（条件编译切换） |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsMessageQueue | (bool ignore_shrink = false) |
| public | virtual int | size | () |
| public | virtual srs_utime_t | duration | () |
| public | virtual void | set_queue_size | (srs_utime_t queue_size) |
| public | virtual srs_error_t | enqueue | (SrsMediaPacket *msg, bool *is_overflow = NULL) |
| public | virtual srs_error_t | dump_packets | (int max_count, SrsMediaPacket **pmsgs, int &count) |
| public | virtual srs_error_t | dump_packets | (SrsLiveConsumer *consumer, bool atc, SrsRtmpJitterAlgorithm ag) |
| public | virtual void | clear | () |

---

### 3.4 ISrsWakable（抽象接口）

可唤醒接口，用于消费者在cond wait时能被接收线程唤醒。

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | virtual void | wakeup | () = 0 |

---

### 3.5 SrsLiveConsumer（继承: public ISrsWakable）

直播流消费者，对应一个播放客户端。持有抖动校正器和消息队列。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | SrsLiveSource * | source_ | 所属源（直接指针） |
| private | SrsRtmpJitter * | jitter_ | 时间抖动校正器 |
| private | SrsMessageQueue * | queue_ | 消息队列 |
| private | bool | paused_ | 是否暂停 |
| private | bool | should_update_source_id_ | 源ID变更通知标记 |
| private | srs_cond_t | mw_wait_ | MW条件等待变量（条件编译） |
| private | bool | mw_waiting_ | MW等待中标记 |
| private | int | mw_min_msgs_ | MW最小消息数 |
| private | srs_utime_t | mw_duration_ | MW等待时长 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsLiveConsumer | (SrsLiveSource *s) |
| public | | ~SrsLiveConsumer | () |
| public | virtual void | set_queue_size | (srs_utime_t queue_size) |
| public | virtual void | update_source_id | () |
| public | virtual int64_t | get_time | () |
| public | virtual srs_error_t | enqueue | (SrsMediaPacket *shared_msg, bool atc, SrsRtmpJitterAlgorithm ag) |
| public | virtual srs_error_t | dump_packets | (SrsMessageArray *msgs, int &count) |
| public | virtual void | wait | (int nb_msgs, srs_utime_t msgs_duration) |
| public | virtual srs_error_t | on_play_client_pause | (bool is_pause) |
| public | virtual void | wakeup | () |

---

### 3.6 SrsGopCache（无继承）

GOP缓存，用于客户端快速启动。缓存最新的GOP（关键帧到下一个关键帧之前的所有音视频包）。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | bool | enable_gop_cache_ | 是否启用GOP缓存 |
| private | int | gop_cache_max_frames_ | 最大缓存帧数（防止无IDR帧时OOM） |
| private | int | cached_video_count_ | 已缓存视频帧数 |
| private | int | audio_after_last_video_count_ | 最后一个视频包之后的音频包数 |
| private | std::vector\<SrsMediaPacket *\> | gop_cache_ | GOP缓存 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | virtual void | dispose | () |
| public | virtual void | set | (bool v) |
| public | virtual void | set_gop_cache_max_frames | (int v) |
| public | virtual bool | enabled | () |
| public | virtual srs_error_t | cache | (SrsMediaPacket *shared_msg) |
| public | virtual void | clear | () |
| public | virtual srs_error_t | dump | (SrsLiveConsumer *consumer, bool atc, SrsRtmpJitterAlgorithm jitter_algorithm) |
| public | virtual bool | empty | () |
| public | virtual srs_utime_t | start_time | () |
| public | virtual bool | pure_audio | () |

---

### 3.7 ISrsLiveSourceHandler（抽象接口）

源事件处理器接口，监听发布/取消发布事件。

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | virtual srs_error_t | on_publish | (ISrsRequest *r) = 0 |
| public | virtual void | on_unpublish | (ISrsRequest *r) = 0 |

---

### 3.8 SrsMixQueue（无继承）

混合队列，用于mix_correct算法的时间戳校正。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | uint32_t | nb_videos_ | 视频包数 |
| private | uint32_t | nb_audios_ | 音频包数 |
| private | std::multimap\<int64_t, SrsMediaPacket *\> | msgs_ | 按时间戳排序的消息 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | virtual void | clear | () |
| public | virtual void | push | (SrsMediaPacket *msg) |
| public | virtual SrsMediaPacket * | pop | () |

---

### 3.9 SrsOriginHub（继承: public ISrsReloadHandler）

Origin服务器工具集合，包含HLS、DASH、DVR、转码、HDS（条件编译）、nginx-rtmp exec、转发等。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | SrsLiveSource * | source_ | 所属源 |
| private | ISrsRequest * | req_ | 请求对象 |
| private | bool | is_active_ | 是否活跃 |
| private | SrsHls * | hls_ | HLS处理器 |
| private | SrsDash * | dash_ | DASH处理器 |
| private | SrsDvr * | dvr_ | DVR处理器 |
| private | SrsEncoder * | encoder_ | 转码处理器 |
| private | SrsHds * | hds_ | HDS处理器（条件编译） |
| private | SrsNgExec * | ng_exec_ | nginx-rtmp exec |
| private | std::vector\<SrsForwarder *\> | forwarders_ | 转发器列表 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | virtual srs_error_t | initialize | (SrsSharedPtr\<SrsLiveSource\> s, ISrsRequest *r) |
| public | virtual void | dispose | () |
| public | virtual srs_error_t | cycle | () |
| public | virtual bool | active | () |
| public | srs_utime_t | cleanup_delay | () |
| public | virtual srs_error_t | on_meta_data | (SrsMediaPacket *shared_metadata, SrsOnMetaDataPacket *packet) |
| public | virtual srs_error_t | on_audio | (SrsMediaPacket *shared_audio) |
| public | virtual srs_error_t | on_video | (SrsMediaPacket *shared_video, bool is_sequence_header) |
| public | virtual srs_error_t | on_publish | () |
| public | virtual void | on_unpublish | () |
| public | virtual srs_error_t | on_forwarder_start | (SrsForwarder *forwarder) |
| public | virtual srs_error_t | on_dvr_request_sh | () |
| public | virtual srs_error_t | on_hls_request_sh | () |

---

### 3.10 SrsMetaCache（无继承）

元数据缓存，缓存metadata、视频/音频序列头及其格式信息，支持previous缓存用于编码参数变更通知。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | SrsMediaPacket * | meta_ | 缓存的metadata |
| private | SrsMediaPacket * | video_ | 缓存的视频序列头（SPS/PPS） |
| private | SrsMediaPacket * | previous_video_ | 上一个视频序列头 |
| private | SrsMediaPacket * | audio_ | 缓存的音频序列头（ASC） |
| private | SrsMediaPacket * | previous_audio_ | 上一个音频序列头 |
| private | SrsRtmpFormat * | vformat_ | 视频格式信息 |
| private | SrsRtmpFormat * | aformat_ | 音频格式信息 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | virtual void | dispose | () |
| public | virtual void | clear | () |
| public | virtual SrsMediaPacket * | data | () |
| public | virtual SrsMediaPacket * | vsh | () |
| public | virtual SrsFormat * | vsh_format | () |
| public | virtual SrsMediaPacket * | ash | () |
| public | virtual SrsFormat * | ash_format | () |
| public | virtual srs_error_t | dumps | (SrsLiveConsumer *consumer, bool atc, SrsRtmpJitterAlgorithm ag, bool dm, bool ds) |
| public | virtual SrsMediaPacket * | previous_vsh | () |
| public | virtual SrsMediaPacket * | previous_ash | () |
| public | virtual void | update_previous_vsh | () |
| public | virtual void | update_previous_ash | () |
| public | virtual srs_error_t | update_data | (SrsMessageHeader *header, SrsOnMetaDataPacket *metadata, bool &updated) |
| public | virtual srs_error_t | update_ash | (SrsMediaPacket *msg) |
| public | virtual srs_error_t | update_vsh | (SrsMediaPacket *msg) |

---

### 3.11 SrsLiveSourceManager（继承: public ISrsHourGlass）

直播源管理器（全局单例），负责创建和回收所有流源。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | srs_mutex_t | lock_ | 互斥锁 |
| private | std::map\<std::string, SrsSharedPtr\<SrsLiveSource\>\> | pool_ | 源池 |
| private | SrsHourGlass * | timer_ | 定时器 |

#### 全局实例

```cpp
extern SrsLiveSourceManager *_srs_sources;
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | virtual srs_error_t | initialize | () |
| public | virtual srs_error_t | fetch_or_create | (ISrsRequest *r, SrsSharedPtr\<SrsLiveSource\> &pps) |
| public | virtual SrsSharedPtr\<SrsLiveSource\> | fetch | (ISrsRequest *r) |
| public | virtual void | dispose | () |
| public | virtual void | destroy | () |

---

### 3.12 SrsLiveSource（继承: public ISrsReloadHandler）

直播流源，一个流对应一个`SrsLiveSource`实例。管理发布者、消费者、GOP缓存、Origin工具集、元数据缓存、边缘代理等。

#### Friend声明

| Friend类 | 说明 |
|----------|------|
| SrsOriginHub | 允许Origin工具集直接访问源 |

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | SrsContextId | _source_id | 发布客户端ID |
| private | SrsContextId | _pre_source_id | 上一个源ID |
| private | ISrsRequest * | req_ | 深拷贝的请求对象 |
| private | std::vector\<SrsLiveConsumer *\> | consumers_ | 消费者列表 |
| private | SrsRtmpJitterAlgorithm | jitter_algorithm_ | 时间抖动算法 |
| private | bool | mix_correct_ | 是否启用混合校正 |
| private | SrsMixQueue * | mix_queue_ | 混合校正队列 |
| private | bool | atc_ | 是否启用ATC（绝对时间） |
| private | bool | is_monotonically_increase_ | 流是否单调递增 |
| private | int64_t | last_packet_time_ | 最后一个包的时间戳 |
| private | ISrsStreamBridge * | bridge_ | 流桥接 |
| private | SrsPlayEdge * | play_edge_ | 播放边缘控制 |
| private | SrsPublishEdge * | publish_edge_ | 发布边缘控制 |
| private | SrsGopCache * | gop_cache_ | GOP缓存 |
| private | SrsOriginHub * | hub_ | Origin工具集 |
| private | SrsMetaCache * | meta_ | 元数据缓存 |
| private | SrsRtmpFormat * | format_ | 编解码格式信息 |
| private | bool | can_publish_ | 是否可发布 |
| private | srs_utime_t | stream_die_at_ | 流死亡时间 |
| private | srs_utime_t | publisher_idle_at_ | 发布者空闲时间 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | virtual void | dispose | () |
| public | virtual srs_error_t | cycle | () |
| public | virtual bool | stream_is_dead | () |
| public | bool | publisher_is_idle_for | (srs_utime_t timeout) |
| public | virtual srs_error_t | initialize | (SrsSharedPtr\<SrsLiveSource\> wrapper, ISrsRequest *r) |
| public | void | set_bridge | (ISrsStreamBridge *v) |
| public | virtual srs_error_t | on_source_id_changed | (SrsContextId id) |
| public | virtual SrsContextId | source_id | () |
| public | virtual SrsContextId | pre_source_id | () |
| public | virtual bool | inactive | () |
| public | virtual void | update_auth | (ISrsRequest *r) |
| public | virtual bool | can_publish | (bool is_edge) |
| public | virtual srs_error_t | on_meta_data | (SrsRtmpCommonMessage *msg, SrsOnMetaDataPacket *metadata) |
| public | virtual srs_error_t | on_audio | (SrsRtmpCommonMessage *audio) |
| public | srs_error_t | on_frame | (SrsMediaPacket *msg) |
| public | virtual srs_error_t | on_video | (SrsRtmpCommonMessage *video) |
| public | virtual srs_error_t | on_aggregate | (SrsRtmpCommonMessage *msg) |
| public | virtual srs_error_t | on_publish | () |
| public | virtual void | on_unpublish | () |
| public | virtual srs_error_t | create_consumer | (SrsLiveConsumer *&consumer) |
| public | virtual srs_error_t | consumer_dumps | (SrsLiveConsumer *consumer, bool ds, bool dm, bool dg) |
| public | virtual void | on_consumer_destroy | (SrsLiveConsumer *consumer) |
| public | virtual void | set_cache | (bool enabled) |
| public | virtual void | set_gop_cache_max_frames | (int v) |
| public | virtual SrsRtmpJitterAlgorithm | jitter | () |
| public | virtual srs_error_t | on_edge_start_publish | () |
| public | virtual srs_error_t | on_edge_proxy_publish | (SrsRtmpCommonMessage *msg) |
| public | virtual void | on_edge_proxy_unpublish | () |

## 4. 类层次关系

```
SrsLiveSourceManager (单例 _srs_sources)
    └── pool_: map<string, SrsLiveSource>

SrsLiveSource
    ├── consumers_: vector<SrsLiveConsumer*>
    ├── gop_cache_: SrsGopCache*
    ├── hub_: SrsOriginHub*
    │       ├── hls_: SrsHls*
    │       ├── dash_: SrsDash*
    │       ├── dvr_: SrsDvr*
    │       ├── encoder_: SrsEncoder*
    │       ├── forwarders_: vector<SrsForwarder*>
    │       └── ng_exec_: SrsNgExec*
    ├── meta_: SrsMetaCache*
    ├── format_: SrsRtmpFormat*
    ├── play_edge_: SrsPlayEdge*
    ├── publish_edge_: SrsPublishEdge*
    ├── bridge_: ISrsStreamBridge*
    └── mix_queue_: SrsMixQueue*

SrsLiveConsumer
    ├── jitter_: SrsRtmpJitter*
    └── queue_: SrsMessageQueue*
```

---

*对应源码文件：srs_app_rtmp_source.hpp/cpp*
