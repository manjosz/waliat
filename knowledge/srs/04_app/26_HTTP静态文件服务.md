---
tags: ['srs', 'streaming', 'server']
---

# HTTP 静态文件服务

## 概述

`SrsHttpStatic` 是 SRS 的 HTTP 静态文件服务模块，负责处理 HTTP 请求中的静态文件访问，如 HLS 分片文件、DVR 录制文件等。

## 核心功能

### 文件访问

支持通过 HTTP 协议访问服务器上的静态文件，包括：
- HLS 播放列表文件 (.m3u8)
- HLS 分片文件 (.ts, .m4s)
- DVR 录制文件 (.flv, .mp4)
- 其他静态资源

### MIME 类型支持

| 文件扩展名 | MIME 类型 |
|------------|-----------|
| .html | text/html |
| .htm | text/html |
| .txt | text/plain |
| .js | application/javascript |
| .css | text/css |
| .xml | text/xml |
| .json | application/json |
| .m3u8 | application/vnd.apple.mpegurl |
| .ts | video/MP2T |
| .mp4 | video/mp4 |
| .m4s | video/iso.segment |
| .flv | video/x-flv |
| .jpg | image/jpeg |
| .jpeg | image/jpeg |
| .png | image/png |
| .gif | image/gif |

### 目录列表

当请求路径为目录时，自动生成目录列表页面。

### 缓存控制

支持设置 HTTP Cache-Control 响应头，优化客户端缓存。

## 工作流程

```
HTTP 请求 → SrsHttpStatic → 路径解析 → 文件存在检查 → 
    ├─ 是目录 → 生成目录列表
    └─ 是文件 → 读取文件内容 → 返回 HTTP 响应
```

## 安全特性

- **路径遍历防护**：防止通过 `../` 访问上级目录
- **文件类型限制**：可配置允许访问的文件扩展名
- **访问控制**：支持基于路径的访问控制列表

## 配置示例

```conf
http_server {
    enabled on;
    listen 8080;
    dir ./objs/nginx/html;
    
    # 静态文件服务配置
    http_static {
        enabled on;
        # 允许访问的文件扩展名
        allow_types *;
        # 目录列表功能
        dir_list on;
        # 缓存时间(秒)
        expires 3600;
    }
}
```

## 设计要点

1. **高性能**：使用高效的文件读取方式
2. **安全性**：防止路径遍历攻击
3. **兼容性**：支持多种浏览器和客户端
4. **可配置**：灵活的配置选项