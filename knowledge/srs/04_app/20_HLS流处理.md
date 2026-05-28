---
tags: ['srs', 'streaming', 'server']
---

# HLS 流处理

## 概述

`SrsHls` 是 SRS 的 HTTP Live Streaming (HLS) 流处理模块，负责将 RTMP 流转换为 HLS 格式（m3u8 播放列表和 TS/fMP4 分片文件）。HLS 是苹果公司推出的流媒体协议，广泛应用于 iOS、macOS 和 Safari 浏览器。

## 核心架构

### 组件层次

```
┌─────────────────────────────────────────────────────────────┐
│                      SrsHls (主控制器)                       │
│                    ┌──────────────────────┐                 │
│                    │ ISrsHlsController    │                 │
│                    │   (控制器接口)        │                 │
│                    └──────────┬───────────┘                 │
│           ┌──────────────────┴──────────────────┐           │
│           ▼                                     ▼           │
│    SrsHlsController                      SrsHlsMp4Controller │
│    (TS 分片控制器)                       (fMP4 分片控制器)     │
│           │                                     │           │
│           ▼                                     ▼           │
│    SrsHlsMuxer                         SrsHlsFmp4Muxer      │
│    (TS 文件复用器)                     (fMP4 文件复用器)       │
│           │                                     │           │
│           ▼                                     ▼           │
│    SrsHlsSegment                          SrsHlsM4sSegment  │
│    SrsTsContextWriter                    SrsInitMp4Segment   │
└─────────────────────────────────────────────────────────────┘
```

### 核心类职责

| 类名 | 职责 |
|------|------|
| `SrsHls` | HLS 模块主入口，管理控制器生命周期 |
| `ISrsHlsController` | 控制器抽象接口 |
| `SrsHlsController` | TS 分片模式控制器 |
| `SrsHlsMp4Controller` | fMP4 分片模式控制器 |
| `SrsHlsMuxer` | TS 文件复用器，生成 m3u8 和 ts 文件 |
| `SrsHlsFmp4Muxer` | fMP4 文件复用器，生成 m3u8 和 m4s 文件 |
| `SrsHlsSegment` | TS 分片封装 |
| `SrsHlsM4sSegment` | fMP4 分片封装 |
| `SrsInitMp4Segment` | fMP4 init 文件封装 |

## 工作流程

### 发布流程

1. **初始化阶段**
   - `SrsHls::initialize()` - 初始化控制器和相关组件
   - 根据配置选择 TS 或 fMP4 模式

2. **发布事件**
   - `SrsHls::on_publish()` - 处理流发布事件
   - 创建并初始化 Muxer
   - 打开首个分片

3. **数据写入**
   - `SrsHls::on_audio()` - 写入音频数据
   - `SrsHls::on_video()` - 写入视频数据
   - 控制器决定是否需要切分新分片

4. **分片管理**
   - 当分片时长达到配置阈值时触发切分
   - 支持等待关键帧切分策略
   - 维护 m3u8 播放列表窗口

5. **取消发布**
   - `SrsHls::on_unpublish()` - 关闭当前分片
   - 更新最终的 m3u8 播放列表

## 关键特性

### 双模式支持

**TS 模式**：传统 HLS，生成 `.ts` 分片文件
- 兼容性好，支持所有 HLS 客户端
- 每个分片包含完整的 MPEG-TS 封装

**fMP4 模式**：CMAF 格式，生成 `.m4s` 分片文件
- 更高效的封装格式
- 支持 DASH 复用
- 需要 init.mp4 文件

### 加密支持

HLS 支持 AES-128 加密：
- `SrsHlsMuxer::write_hls_key()` - 生成密钥文件
- `config_cipher()` - 配置加密参数
- IV 向量每分片随机生成

### 时间戳处理

```cpp
// FLV 时间戳 (1/1000) 转换为 TS 时间戳 (1/90000)
// 音频需要缓存重算时间戳 @see SrsTsAacJitter
void update_duration(uint64_t dts);
```

### 回滚恢复

```cpp
// HLS 恢复模式，支持重启后继续写入
srs_error_t recover_hls();
```

## 配置参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `hls_fragment` | 分片时长(秒) | 10 |
| `hls_window` | 播放列表窗口大小(秒) | 60 |
| `hls_path` | 文件输出路径 | ./objs/nginx/html |
| `hls_ts_floor` | 是否向下取整时间戳 | false |
| `hls_cleanup` | 是否自动清理旧分片 | false |
| `hls_wait_keyframe` | 是否等待关键帧切分 | true |
| `hls_keys` | 是否启用加密 | false |
| `hls_fragments_per_key` | 每密钥加密分片数 | 10 |

## 异步通知

```cpp
// HLS 回调通知
class SrsDvrAsyncCallOnHls : public ISrsAsyncCallTask
{
    virtual srs_error_t call();  // 分片完成回调
};

class SrsDvrAsyncCallOnHlsNotify : public ISrsAsyncCallTask
{
    virtual srs_error_t call();  // 通知回调
};
```

## 代码示例

```cpp
// 创建 HLS 实例
SrsHls* hls = new SrsHls();
hls->initialize(hub, request);

// 处理发布
hls->on_publish();

// 写入媒体数据
hls->on_audio(audio_packet, format);
hls->on_video(video_packet, format);

// 处理取消发布
hls->on_unpublish();
hls->dispose();
```

## 设计要点

1. **职责分离**：控制器与复用器分离，便于扩展
2. **接口抽象**：`ISrsHlsController` 支持多种分片策略
3. **异步处理**：分片完成通知通过异步调用避免阻塞
4. **状态管理**：支持发布/取消发布、重载等生命周期事件
5. **错误恢复**：支持重启后的 HLS 状态恢复