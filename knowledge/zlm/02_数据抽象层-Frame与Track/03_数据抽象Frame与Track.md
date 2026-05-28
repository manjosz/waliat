---
tags: ['zlm', 'media', 'streaming', 'server']
---

# ZLMediaKit 数据抽象层详解 - Frame 与 Track

> 模块：src/Extension/
> 类数量：27 个定义
> 重要性：⭐⭐⭐⭐⭐（媒体数据处理的核心抽象）

---

## 一、模块概述

Extension 模块是 ZLMediaKit 的数据抽象层，定义了媒体数据（Frame）和媒体轨道（Track）的统一接口。所有协议（RTMP/RTSP/WebRTC 等）的媒体数据都通过这一层进行抽象，实现协议无关的媒体处理。

### 1.1 核心概念

| 概念 | 说明 | 类比 |
|------|------|------|
| **Frame** | 媒体帧，包含实际的音视频数据 | 一道菜 |
| **Track** | 媒体轨道，描述一路音频或视频流 | 菜系分类 |
| **Codec** | 编解码器标识 | 烹饪方式 |

### 1.2 设计目标

1. **协议无关**：Frame/Track 不依赖具体协议
2. **类型安全**：编译期区分音频/视频/不同编码格式
3. **零拷贝**：Buffer 共享，避免内存拷贝
4. **可扩展**：新编解码格式通过继承扩展

---

## 二、Frame 体系

### 2.1 Frame - 媒体帧基类

**文件**：`src/Extension/Frame.h`

**职责**：所有媒体帧的基类，定义通用接口。

```cpp
class Frame : public Buffer {
public:
    using Ptr = std::shared_ptr<Frame>;
    using KeyFrameFlag = char;
    
    // 关键帧标识
    static constexpr KeyFrameFlag KEY_FRAME = 1;
    static constexpr KeyFrameFlag NON_KEY_FRAME = 0;
    
    // 获取编解码器类型
    virtual CodecId getCodecId() const = 0;
    
    // 获取轨道类型（音频/视频）
    virtual TrackType getTrackType() const = 0;
    
    // 是否为关键帧
    virtual KeyFrameFlag keyFrame() const = 0;
    
    // 获取时间戳（毫秒）
    virtual uint64_t getStamp() const = 0;
    
    // 获取帧序号
    virtual uint64_t getIndex() const;
    
    // 获取前缀数据（如 H264 的 SPS/PPS）
    virtual Ptr getConfigFrame() const;
    
    // 是否可缓存
    virtual bool cacheAble() const;
    
    // 获取解码时间戳
    virtual uint64_t getDts() const;
};
```

### 2.2 FrameImp - 帧实现基类

**文件**：`src/Extension/Frame.h`

**职责**：Frame 的具体实现基类，提供通用成员变量。

```cpp
class FrameImp : public Frame {
public:
    // 编解码器类型
    CodecId _codec_id;
    
    // 轨道类型
    TrackType _track_type;
    
    // 时间戳（毫秒）
    uint64_t _pts;
    uint64_t _dts;
    
    // 关键帧标识
    KeyFrameFlag _key_frame;
    
    // 是否可缓存
    bool _cache_able = true;
    
    // 前缀数据（SPS/PPS 等）
    Ptr _config_frame;
    
    // Buffer 数据
    Buffer::Ptr _buffer;
};
```

### 2.3 FrameFromPtr - 指针帧

**文件**：`src/Extension/Frame.h`

**职责**：引用外部内存的帧，避免数据拷贝。

```cpp
class FrameFromPtr : public Frame {
public:
    using Ptr = std::shared_ptr<FrameFromPtr>;
    
    // 从指针创建（不拷贝数据）
    static Ptr create(const char *ptr, size_t len, uint64_t dts, uint64_t pts);
    
    // 获取数据指针
    char *data() override { return _ptr; }
    const char *data() const override { return _ptr; }
    
    // 获取数据大小
    size_t size() const override { return _len; }
    
private:
    char *_ptr;
    size_t _len;
};
```

### 2.4 FrameCacheAble - 可缓存帧

**文件**：`src/Extension/Frame.h`

**职责**：支持缓存的帧实现，数据存储在内部 Buffer。

```cpp
class FrameCacheAble : public FrameImp {
public:
    using Ptr = std::shared_ptr<FrameCacheAble>;
    
    // 从 Frame 创建缓存副本
    static Ptr create(const Frame::Ptr &frame);
    
    // 从指针创建
    static Ptr create(const char *ptr, size_t len, uint64_t dts, uint64_t pts);
    
    char *data() override;
    const char *data() const override;
    size_t size() const override;
};
```

### 2.5 FrameDispatcher - 帧分发器

**文件**：`src/Extension/Frame.h`

**职责**：将帧分发给多个消费者，支持添加/移除监听器。

```cpp
class FrameDispatcher {
public:
    using Ptr = std::shared_ptr<FrameDispatcher>;
    using onFrameCB = std::function<void(const Frame::Ptr &frame)>;
    
    // 添加帧监听器
    void addListener(void *key, onFrameCB cb);
    
    // 移除帧监听器
    void delListener(void *key);
    
    // 分发帧
    void dispatchFrame(const Frame::Ptr &frame);
    
    // 获取监听器数量
    size_t listenerCount() const;
    
private:
    std::unordered_map<void *, onFrameCB> _listeners;
};
```

### 2.6 FrameMerger - 帧合并器

**文件**：`src/Extension/Frame.h`

**职责**：合并多个小帧为一个大帧，减少系统调用。

```cpp
class FrameMerger {
public:
    using Ptr = std::shared_ptr<FrameMerger>;
    using onMergerCB = std::function<void(uint64_t dts, uint64_t pts, const Buffer::Ptr &buf)>;
    
    // 合并模式
    enum class MergerType {
        none = 0,       // 不合并
        h264 = 1,       // H264 模式（按 NALU 合并）
        mp4 = 2,        // MP4 模式
        rtp = 3,        // RTP 模式
    };
    
    FrameMerger(MergerType type, onMergerCB cb);
    
    // 输入帧
    void inputFrame(const Frame::Ptr &frame);
    
    // 清空缓冲区
    void flush();
    
private:
    MergerType _type;
    onMergerCB _cb;
    std::vector<Frame::Ptr> _frames;
};
```

### 2.7 FrameWriterInterface - 帧写入接口

**文件**：`src/Extension/Frame.h`

**职责**：定义帧写入接口，用于解复用器、编码器等。

```cpp
class FrameWriterInterface {
public:
    using Ptr = std::shared_ptr<FrameWriterInterface>;
    
    // 写入帧
    virtual void inputFrame(const Frame::Ptr &frame) = 0;
    
    // 添加轨道
    virtual void addTrack(const Track::Ptr &track) = 0;
    
    // 轨道添加完成
    virtual void addTrackCompleted() = 0;
    
    // 重置
    virtual void resetTracks() = 0;
};
```

---

## 三、Track 体系

### 3.1 Track - 轨道基类

**文件**：`src/Extension/Track.h`

**职责**：媒体轨道的基类，描述一路音频或视频流的元信息。

```cpp
class Track : public FrameDispatcher {
public:
    using Ptr = std::shared_ptr<Track>;
    
    // 获取编解码器类型
    virtual CodecId getCodecId() const = 0;
    
    // 获取轨道类型
    virtual TrackType getTrackType() const = 0;
    
    // 获取轨道索引
    virtual int getTrackIndex() const;
    
    // 获取编解码器名称
    virtual const std::string &getCodecName() const;
    
    // 获取采样率（音频）
    virtual int getAudioSampleRate() const;
    
    // 获取通道数（音频）
    virtual int getAudioChannel() const;
    
    // 获取采样位数（音频）
    virtual int getAudioSampleBit() const;
    
    // 获取帧率（视频）
    virtual float getVideoFps() const;
    
    // 获取宽度（视频）
    virtual int getVideoWidth() const;
    
    // 获取高度（视频）
    virtual int getVideoHeight() const;
    
    // 获取配置帧（SPS/PPS 等）
    virtual Frame::Ptr getConfigFrame() const;
    
    // 是否准备好（配置帧已接收）
    virtual bool ready() const;
};
```

### 3.2 AudioTrack - 音频轨道基类

**文件**：`src/Extension/Track.h`

**职责**：音频轨道的基类。

```cpp
class AudioTrack : public Track {
public:
    TrackType getTrackType() const override {
        return TrackAudio;
    }
};
```

### 3.3 VideoTrack - 视频轨道基类

**文件**：`src/Extension/Track.h`

**职责**：视频轨道的基类。

```cpp
class VideoTrack : public Track {
public:
    TrackType getTrackType() const override {
        return TrackVideo;
    }
};
```

### 3.4 TrackImp - 轨道实现基类

**文件**：`src/Extension/Track.h`

**职责**：Track 的具体实现基类。

```cpp
template<typename Codec, typename Audio = void, typename Video = void>
class TrackImp : public Track {
public:
    CodecId getCodecId() const override {
        return Codec::getCodecId();
    }
    
    const std::string &getCodecName() const override {
        return Codec::getCodecName();
    }
};
```

---

## 四、具体编解码器实现

### 4.1 H264 支持

#### H264Frame

**文件**：`src/Extension/H264.h`

```cpp
class H264Frame : public FrameImp {
public:
    using Ptr = std::shared_ptr<H264Frame>;
    
    // 创建 H264 帧
    static Ptr create(const char *ptr, size_t len, uint64_t dts, uint64_t pts);
    
    // 获取 NALU 类型
    int getNalType() const;
    
    // 是否为 SPS
    bool isSps() const;
    
    // 是否为 PPS
    bool isPps() const;
    
    // 是否为 IDR 帧
    bool isIdr() const;
    
    CodecId getCodecId() const override { return CodecH264; }
    TrackType getTrackType() const override { return TrackVideo; }
};
```

#### H264Track

**文件**：`src/Extension/H264.h`

```cpp
class H264Track : public VideoTrack {
public:
    using Ptr = std::shared_ptr<H264Track>;
    
    // 从 SPS/PPS 创建
    static Ptr create(const std::string &sps, const std::string &pps);
    
    // 从配置帧创建
    static Ptr create(const Frame::Ptr &sps, const Frame::Ptr &pps);
    
    // 输入帧（提取 SPS/PPS）
    void inputFrame(const Frame::Ptr &frame) override;
    
    CodecId getCodecId() const override { return CodecH264; }
    
    int getVideoWidth() const override;
    int getVideoHeight() const override;
    float getVideoFps() const override;
    
private:
    std::string _sps;
    std::string _pps;
};
```

### 4.2 H265 支持

#### H265Frame

**文件**：`src/Extension/H265.h`

```cpp
class H265Frame : public FrameImp {
public:
    using Ptr = std::shared_ptr<H265Frame>;
    
    static Ptr create(const char *ptr, size_t len, uint64_t dts, uint64_t pts);
    
    int getNalType() const;
    bool isVps() const;
    bool isSps() const;
    bool isPps() const;
    bool isIdr() const;
    
    CodecId getCodecId() const override { return CodecH265; }
    TrackType getTrackType() const override { return TrackVideo; }
};
```

#### H265Track

**文件**：`src/Extension/H265.h`

```cpp
class H265Track : public VideoTrack {
public:
    using Ptr = std::shared_ptr<H265Track>;
    
    static Ptr create(const std::string &vps, const std::string &sps, const std::string &pps);
    
    void inputFrame(const Frame::Ptr &frame) override;
    
    CodecId getCodecId() const override { return CodecH265; }
    
private:
    std::string _vps;
    std::string _sps;
    std::string _pps;
};
```

### 4.3 AAC 支持

#### AACFrame

**文件**：`src/Extension/AAC.h`

```cpp
class AACFrame : public FrameImp {
public:
    using Ptr = std::shared_ptr<AACFrame>;
    
    static Ptr create(const char *ptr, size_t len, uint64_t dts, uint64_t pts);
    
    // 获取 ADTS 头
    std::string getAdtsHeader() const;
    
    // 获取音频特定配置
    uint16_t getAacCfg() const;
    
    CodecId getCodecId() const override { return CodecAAC; }
    TrackType getTrackType() const override { return TrackAudio; }
};
```

#### AACTrack

**文件**：`src/Extension/AAC.h`

```cpp
class AACTrack : public AudioTrack {
public:
    using Ptr = std::shared_ptr<AACTrack>;
    
    // 从音频特定配置创建
    static Ptr create(int sample_rate, int channels, int sample_bit = 16);
    static Ptr create(const std::string &aac_cfg);
    
    // 从 ADTS 头创建
    static Ptr createFromAdts(const char *adts, int len);
    
    void inputFrame(const Frame::Ptr &frame) override;
    
    CodecId getCodecId() const override { return CodecAAC; }
    
    int getAudioSampleRate() const override;
    int getAudioChannel() const override;
    int getAudioSampleBit() const override;
    
private:
    int _sample_rate;
    int _channels;
    int _sample_bit;
    uint16_t _aac_cfg;
};
```

### 4.4 G711 支持

#### G711ATrack / G711UTrack

**文件**：`src/Extension/G711.h`

```cpp
class G711ATrack : public AudioTrack {
public:
    using Ptr = std::shared_ptr<G711ATrack>;
    
    static Ptr create(int sample_rate = 8000, int channels = 1);
    
    CodecId getCodecId() const override { return CodecG711A; }
    int getAudioSampleRate() const override;
    int getAudioChannel() const override;
};

class G711UTrack : public AudioTrack {
public:
    using Ptr = std::shared_ptr<G711UTrack>;
    
    static Ptr create(int sample_rate = 8000, int channels = 1);
    
    CodecId getCodecId() const override { return CodecG711U; }
    int getAudioSampleRate() const override;
    int getAudioChannel() const override;
};
```

### 4.5 Opus 支持

#### OpusTrack

**文件**：`src/Extension/Opus.h`

```cpp
class OpusTrack : public AudioTrack {
public:
    using Ptr = std::shared_ptr<OpusTrack>;
    
    static Ptr create(int sample_rate = 48000, int channels = 2);
    
    CodecId getCodecId() const override { return CodecOpus; }
    int getAudioSampleRate() const override;
    int getAudioChannel() const override;
};
```

### 4.6 H26X 通用基类

#### H26XFrame

**文件**：`src/Extension/H26X.h`

**职责**：H264/H265 的通用基类，提取公共逻辑。

```cpp
class H26XFrame : public FrameImp {
public:
    // 分割 NALU
    static std::vector<std::pair<const char *, size_t>> splitNalu(const char *ptr, size_t len);
    
    // 查找 NALU 起始码
    static const char *findNaluStartCode(const char *ptr, size_t len);
};
```

#### H26XTrack

**文件**：`src/Extension/H26X.h`

```cpp
class H26XTrack : public VideoTrack {
public:
    // 解析 SPS 获取视频信息
    static bool getVideoInfo(const std::string &sps, int &width, int &height, float &fps);
};
```

---

## 五、类清单

### 5.1 Frame 相关类

| 类名 | 文件 | 职责 |
|------|------|------|
| `Frame` | Frame.h | 帧基类 |
| `FrameImp` | Frame.h | 帧实现基类 |
| `FrameFromPtr` | Frame.h | 指针帧（零拷贝） |
| `FrameCacheAble` | Frame.h | 可缓存帧 |
| `FrameDispatcher` | Frame.h | 帧分发器 |
| `FrameMerger` | Frame.h | 帧合并器 |
| `FrameMergerInput` | Frame.h | 合并输入结构 |
| `FrameWriterInterface` | Frame.h | 帧写入接口 |
| `H264Frame` | H264.h | H264 帧 |
| `H265Frame` | H265.h | H265 帧 |
| `AACFrame` | AAC.h | AAC 帧 |
| `H26XFrame` | H26X.h | H26X 通用帧 |

### 5.2 Track 相关类

| 类名 | 文件 | 职责 |
|------|------|------|
| `Track` | Track.h | 轨道基类 |
| `AudioTrack` | Track.h | 音频轨道基类 |
| `VideoTrack` | Track.h | 视频轨道基类 |
| `TrackImp` | Track.h | 轨道实现模板 |
| `H264Track` | H264.h | H264 轨道 |
| `H265Track` | H265.h | H265 轨道 |
| `AACTrack` | AAC.h | AAC 轨道 |
| `G711ATrack` | G711.h | G711A 轨道 |
| `G711UTrack` | G711.h | G711U 轨道 |
| `OpusTrack` | Opus.h | Opus 轨道 |
| `L16Track` | L16.h | L16 轨道 |
| `H26XTrack` | H26X.h | H26X 通用轨道 |

### 5.3 RTP 相关类

| 类名 | 文件 | 职责 |
|------|------|------|
| `AACRtpEncoder` | AACRtp.h | AAC RTP 编码器 |
| `AACRtpDecoder` | AACRtp.h | AAC RTP 解码器 |

---

## 六、架构设计

### 6.1 继承体系

```
Frame (基类)
├── FrameImp
│   ├── H264Frame
│   ├── H265Frame
│   ├── AACFrame
│   └── ... (其他格式)
├── FrameFromPtr
└── FrameCacheAble

Track (基类)
├── AudioTrack
│   ├── AACTrack
│   ├── G711ATrack
│   ├── G711UTrack
│   ├── OpusTrack
│   └── L16Track
└── VideoTrack
    ├── H264Track
    ├── H265Track
    └── H26XTrack
```

### 6.2 数据流向

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   协议层    │────▶│    Frame    │────▶│    Track    │
│(RtmpSession)│     │(H264Frame)  │     │(H264Track)  │
└─────────────┘     └─────────────┘     └──────┬──────┘
                                               │
                                               ▼
                                        ┌─────────────┐
                                        │FrameDispatcher
                                        │(分发到多个消费者)
                                        └──────┬──────┘
                                               │
                    ┌──────────────────────────┼──────────────────────────┐
                    │                          │                          │
                    ▼                          ▼                          ▼
             ┌─────────────┐           ┌─────────────┐           ┌─────────────┐
             │   录制器    │           │   播放器    │           │   转码器    │
             │(MP4Recorder)│           │(FlvPlayer)  │           │(FFmpeg)     │
             └─────────────┘           └─────────────┘           └─────────────┘
```

---

## 七、参考信息

### 7.1 关键源码路径

| 文件 | 说明 |
|------|------|
| `src/Extension/Frame.h` | Frame 定义 |
| `src/Extension/Track.h` | Track 定义 |
| `src/Extension/H264.h/cpp` | H264 实现 |
| `src/Extension/H265.h/cpp` | H265 实现 |
| `src/Extension/AAC.h/cpp` | AAC 实现 |
| `src/Extension/G711.h/cpp` | G711 实现 |

### 7.2 与其他模块关系

```
Extension (数据抽象)
    │
    ├──▶ 所有协议模块（Rtmp/Rtsp/Http/webrtc）
    │       输入 Frame，输出 Frame
    │
    ├──▶ Record 模块
    │       Frame 写入文件
    │
    ├──▶ Codec 模块
    │       Frame 编解码
    │
    └──▶ ext-codec 模块
            扩展编解码器支持
```

---

**文档版本**: v1.0
**更新日期**: 2026-04-22
**覆盖类数**: 27 个
