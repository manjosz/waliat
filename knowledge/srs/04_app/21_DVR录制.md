---
tags: ['srs', 'streaming', 'server']
---

# DVR 录制

## 概述

`SrsDvr` 是 SRS 的 Digital Video Recorder (DVR) 录制模块，负责将 RTMP 流录制为 FLV 或 MP4 文件。支持会话级录制和分段录制两种模式。

## 核心架构

### 组件层次

```
┌─────────────────────────────────────────────────────────────┐
│                      SrsDvr (主控制器)                       │
│                        │                                    │
│                        ▼                                    │
│              ┌──────────────────┐                           │
│              │   SrsDvrPlan     │                           │
│              │   (录制策略)      │                           │
│              └────────┬─────────┘                           │
│           ┌───────────┴───────────┐                         │
│           ▼                       ▼                         │
│  SrsDvrSessionPlan        SrsDvrSegmentPlan                 │
│  (会话级录制)              (分段录制)                        │
│           │                       │                         │
│           └───────────┬───────────┘                         │
│                       ▼                                     │
│              ┌──────────────────┐                           │
│              │ SrsDvrSegmenter  │                           │
│              │   (分片器)        │                           │
│              └────────┬─────────┘                           │
│           ┌───────────┴───────────┐                         │
│           ▼                       ▼                         │
│  SrsDvrFlvSegmenter    SrsDvrMp4Segmenter                   │
│  (FLV 编码器)           (MP4 编码器)                         │
└─────────────────────────────────────────────────────────────┘
```

### 核心类职责

| 类名 | 职责 |
|------|------|
| `SrsDvr` | DVR 模块主入口，管理录制生命周期 |
| `SrsDvrPlan` | 录制策略抽象接口 |
| `SrsDvrSessionPlan` | 会话级录制策略（流结束时生成文件） |
| `SrsDvrSegmentPlan` | 分段录制策略（定时生成文件） |
| `SrsDvrSegmenter` | 分片器抽象基类 |
| `SrsDvrFlvSegmenter` | FLV 格式分片器 |
| `SrsDvrMp4Segmenter` | MP4 格式分片器 |

## 录制模式

### 会话级录制 (Session Plan)

```cpp
class SrsDvrSessionPlan : public SrsDvrPlan
{
    // 整个发布会话录制为单个文件
    virtual void on_unpublish();  // 会话结束时关闭文件
};
```

适用场景：
- 需要完整保留单个直播会话
- 录制文件需要完整的元数据

### 分段录制 (Segment Plan)

```cpp
class SrsDvrSegmentPlan : public SrsDvrPlan
{
    srs_utime_t cduration_;     // 分片时长
    bool wait_keyframe_;        // 是否等待关键帧切分
    
    virtual srs_error_t on_audio(...);
    virtual srs_error_t on_video(...);
};
```

适用场景：
- 长时间直播录制
- 需要定期生成可回放的片段
- 便于文件管理和存储

## 工作流程

### 初始化阶段

```cpp
// 创建 DVR 实例
SrsDvr* dvr = new SrsDvr();
dvr->initialize(hub, request);
```

### 录制流程

1. **发布事件**
   ```cpp
   dvr->on_publish(request);
   ```

2. **写入元数据**
   ```cpp
   dvr->on_meta_data(metadata_packet);
   ```

3. **写入媒体数据**
   ```cpp
   dvr->on_audio(audio_packet, format);
   dvr->on_video(video_packet, format);
   ```

4. **元数据刷新**（分段录制时定期更新）
   ```cpp
   segmenter->refresh_metadata();
   ```

5. **取消发布**
   ```cpp
   dvr->on_unpublish();
   ```

## 核心实现

### FLV 录制

```cpp
class SrsDvrFlvSegmenter : public SrsDvrSegmenter
{
    SrsFlvTransmuxer *enc_;      // FLV 编码器
    int64_t duration_offset_;    // 时长字段偏移
    int64_t filesize_offset_;   // 文件大小字段偏移
    bool has_keyframe_;          // 是否包含关键帧
};
```

**特性**：
- 支持实时更新 FLV 头部的 duration 和 filesize
- 通过 `refresh_metadata()` 定期刷新

### MP4 录制

```cpp
class SrsDvrMp4Segmenter : public SrsDvrSegmenter
{
    SrsMp4Encoder *enc_;  // MP4 编码器
};
```

**特性**：
- 使用 MP4 封装格式
- 支持更精确的时间戳

### 抖动处理

```cpp
class SrsDvrSegmenter
{
    SrsRtmpJitter *jitter_;                    // 抖动缓冲
    SrsRtmpJitterAlgorithm jitter_algorithm_;  // 抖动算法
};
```

## 配置参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `dvr_path` | 录制文件路径 | ./objs/nginx/html |
| `dvr_fragment` | 分段时长(秒) | 0（会话级） |
| `dvr_wait_keyframe` | 是否等待关键帧切分 | true |
| `dvr_apply` | 应用过滤条件 | all |
| `dvr_plan` | 录制策略 | session |
| `dvr_format` | 输出格式 | flv |

## 异步回调

```cpp
class SrsDvrAsyncCallOnDvr : public ISrsAsyncCallTask
{
    SrsContextId cid_;
    std::string path_;     // 录制文件路径
    ISrsRequest *req_;
    
    virtual srs_error_t call();  // DVR 完成回调
};
```

## 设计要点

1. **策略模式**：通过 `SrsDvrPlan` 实现不同录制策略
2. **模板方法**：`SrsDvrSegmenter` 定义录制流程，子类实现具体编码
3. **异步通知**：录制完成后通过回调通知业务层
4. **抖动缓冲**：处理网络抖动保证录制质量
5. **热重载支持**：实现 `ISrsReloadHandler` 接口支持配置热更新