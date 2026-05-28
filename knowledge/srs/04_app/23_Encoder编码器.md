---
tags: ['srs', 'streaming', 'server']
---

# Encoder 编码器

## 概述

`SrsEncoder` 是 SRS 的转码编码器模块，负责使用 FFmpeg 对直播流进行转码处理。支持配置多个转码引擎，实现同一源流的多种输出规格。

## 核心架构

### 组件层次

```
┌─────────────────────────────────────────────────────────────┐
│                      SrsEncoder                             │
│                  (转码控制器)                                │
│                        │                                    │
│         ┌──────────────┼──────────────┐                     │
│         ▼              ▼              ▼                     │
│    SrsFFMPEG      SrsFFMPEG      SrsFFMPEG                  │
│    (转码引擎1)     (转码引擎2)     (转码引擎N)               │
│         │              │              │                     │
│         └──────────────┴──────────────┘                     │
│                        │                                    │
│                        ▼                                    │
│                  SrsProcess                                 │
│              (进程管理)                                       │
└─────────────────────────────────────────────────────────────┘
```

### 核心类职责

| 类名 | 职责 |
|------|------|
| `SrsEncoder` | 转码控制器，管理多个 FFmpeg 转码引擎 |
| `SrsFFMPEG` | FFmpeg 转码引擎封装 |
| `SrsProcess` | 外部进程管理 |

## 工作流程

### 初始化阶段

```cpp
class SrsEncoder : public ISrsCoroutineHandler
{
    std::string input_stream_name_;
    std::vector<SrsFFMPEG *> ffmpegs_;  // 转码引擎列表
    
    virtual srs_error_t on_publish(ISrsRequest *req);
};
```

**流程**：
1. 解析配置中的转码引擎列表
2. 为每个引擎创建 `SrsFFMPEG` 实例
3. 初始化转码参数

### 转码协程

```cpp
// 协程主循环
virtual srs_error_t cycle();
virtual srs_error_t do_cycle();
```

**流程**：
1. 启动所有 FFmpeg 进程
2. 监控进程状态
3. 处理进程退出和重启
4. 输出转码日志

### 配置解析

```cpp
virtual srs_error_t parse_scope_engines(ISrsRequest *req);
virtual srs_error_t parse_ffmpeg(ISrsRequest *req, SrsConfDirective *conf);
virtual srs_error_t initialize_ffmpeg(SrsFFMPEG *ffmpeg, ISrsRequest *req, SrsConfDirective *engine);
```

## FFmpeg 转码引擎

### 核心参数

```cpp
class SrsFFMPEG
{
    std::string ffmpeg_;        // FFmpeg 可执行文件路径
    
    // 输入参数
    std::vector<std::string> iparams_;
    std::string iformat_;
    std::string input_;
    
    // 视频参数
    std::vector<std::string> vfilter_;  // 视频滤镜
    std::string vcodec_;                // 视频编码器
    int vbitrate_;                      // 视频码率
    double vfps_;                       // 帧率
    int vwidth_;                        // 宽度
    int vheight_;                       // 高度
    int vthreads_;                      // 线程数
    std::string vprofile_;              // 视频 profile
    std::string vpreset_;               // 预设
    std::vector<std::string> vparams_;  // 额外视频参数
    
    // 音频参数
    std::string acodec_;                // 音频编码器
    int abitrate_;                      // 音频码率
    int asample_rate_;                  // 采样率
    int achannels_;                     // 声道数
    std::vector<std::string> aparams_;  // 额外音频参数
    
    // 输出参数
    std::string oformat_;
    std::string output_;
};
```

### 启动与管理

```cpp
virtual srs_error_t initialize(std::string in, std::string out, std::string log);
virtual srs_error_t initialize_transcode(SrsConfDirective *engine);
virtual srs_error_t initialize_copy();  // 纯复制模式（不转码）

virtual srs_error_t start();
virtual srs_error_t cycle();
virtual void stop();

virtual void fast_stop();  // 快速停止
virtual void fast_kill();  // 强制杀死进程
```

## 配置示例

```conf
vhost __defaultVhost__ {
    encoder {
        enabled on;
        engine ff {
            enabled on;
            vfilter {
                crop=640:360;
            }
            vcodec libx264;
            vbitrate 500;
            vfps 25;
            vwidth 640;
            vheight 360;
            vthreads 2;
            vprofile baseline;
            vpreset fast;
            acodec aac;
            abitrate 64;
            asample_rate 44100;
            achannels 2;
            output rtmp://127.0.0.1/live/livestream_ff;
        }
    }
}
```

## 转码模式

### 转码模式

```cpp
virtual srs_error_t initialize_transcode(SrsConfDirective *engine);
```

完整转码流程，支持视频和音频参数配置。

### 复制模式

```cpp
virtual srs_error_t initialize_copy();
```

仅封装格式转换，不进行编码，性能更高。

## 设计要点

1. **多引擎支持**：单个流可配置多个转码输出
2. **进程隔离**：每个转码引擎独立进程，互不影响
3. **监控重启**：进程异常退出自动重启
4. **日志管理**：支持独立的转码日志文件
5. **灵活配置**：支持丰富的视频和音频参数