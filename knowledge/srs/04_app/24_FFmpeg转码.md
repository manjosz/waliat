---
tags: ['srs', 'streaming', 'server']
---

# FFmpeg 转码

## 概述

`SrsFFMPEG` 是 SRS 对 FFmpeg 命令行工具的封装，用于实现流媒体转码功能。该模块通过启动外部 FFmpeg 进程来完成转码任务。

## 编译条件

```cpp
#ifdef SRS_FFMPEG_STUB
// FFmpeg 转码功能实现
#endif
```

FFmpeg 转码功能需要在编译时启用 `SRS_FFMPEG_STUB` 宏。

## 核心结构

### 参数配置

```cpp
class SrsFFMPEG
{
    SrsProcess *process_;              // 进程管理
    std::vector<std::string> params_;  // 命令行参数列表
    
    std::string log_file_;             // 日志文件路径
    
    // FFmpeg 可执行文件路径
    std::string ffmpeg_;
    
    // 输入配置
    std::vector<std::string> iparams_;  // 输入参数
    std::vector<std::string> perfile_;  // 每文件参数
    std::string iformat_;               // 输入格式
    std::string input_;                 // 输入地址
    
    // 视频配置
    std::vector<std::string> vfilter_;  // 视频滤镜链
    std::string vcodec_;                // 视频编码器
    int vbitrate_;                      // 视频码率(kbps)
    double vfps_;                       // 帧率
    int vwidth_;                        // 宽度(像素)
    int vheight_;                       // 高度(像素)
    int vthreads_;                      // 编码线程数
    std::string vprofile_;              // H.264 profile
    std::string vpreset_;               // 编码预设
    std::vector<std::string> vparams_;  // 额外视频参数
    
    // 音频配置
    std::string acodec_;                // 音频编码器
    int abitrate_;                      // 音频码率(kbps)
    int asample_rate_;                  // 采样率(Hz)
    int achannels_;                     // 声道数
    std::vector<std::string> aparams_;  // 额外音频参数
    
    // 输出配置
    std::string oformat_;               // 输出格式
    std::string output_;                // 输出地址
};
```

## 支持的编码器

### 视频编码器

| 编码器 | 说明 | 适用场景 |
|--------|------|----------|
| `libx264` | H.264 编码器 | 通用场景 |
| `libx265` | H.265 编码器 | 高压缩率场景 |
| `libvpx` | VP8/VP9 编码器 | WebM 格式 |
| `copy` | 复制流 | 仅封装转换 |

### 音频编码器

| 编码器 | 说明 | 适用场景 |
|--------|------|----------|
| `aac` | AAC 编码器 | 通用场景 |
| `libmp3lame` | MP3 编码器 | 兼容旧设备 |
| `opus` | Opus 编码器 | 低延迟场景 |
| `copy` | 复制流 | 仅封装转换 |

## 预设配置

### H.264 Preset

| 预设 | 速度 | 压缩率 |
|------|------|--------|
| `ultrafast` | 最快 | 最低 |
| `superfast` | 很快 | 较低 |
| `veryfast` | 非常快 | 低 |
| `faster` | 更快 | 较低 |
| `fast` | 快 | 适中 |
| `medium` | 中等 | 适中 |
| `slow` | 慢 | 较高 |
| `slower` | 更慢 | 高 |
| `veryslow` | 非常慢 | 最高 |

## 工作流程

### 初始化

```cpp
// 基础初始化
virtual srs_error_t initialize(std::string in, std::string out, std::string log);

// 转码模式初始化
virtual srs_error_t initialize_transcode(SrsConfDirective *engine);

// 复制模式初始化
virtual srs_error_t initialize_copy();
```

### 启动与监控

```cpp
virtual srs_error_t start();     // 启动进程
virtual srs_error_t cycle();     // 监控进程状态
virtual void stop();             // 正常停止

virtual void fast_stop();        // 快速停止
virtual void fast_kill();        // 强制杀死
```

### 命令行参数构建

生成的 FFmpeg 命令行示例：

```bash
ffmpeg -i rtmp://127.0.0.1/live/input \
  -vcodec libx264 -vbitrate 500 -vf "crop=640:360" \
  -acodec aac -abitrate 64 -ar 44100 -ac 2 \
  rtmp://127.0.0.1/live/output
```

## 设计要点

1. **进程隔离**：每个转码任务独立进程，避免相互影响
2. **资源管理**：进程异常退出时自动清理
3. **日志分离**：转码日志独立存储，便于问题排查
4. **灵活配置**：支持丰富的 FFmpeg 参数配置
5. **条件编译**：通过宏控制是否启用转码功能