---
tags: ['srs', 'streaming', 'server']
---

# 319 DASH与HDS流媒体

> 对应源码：`src/app/srs_app_dash.hpp`、`src/app/srs_app_hds.hpp`

## 1. 模块概述

DASH（Dynamic Adaptive Streaming over HTTP）和HDS（HTTP Dynamic Streaming）是两种基于HTTP的自适应流媒体协议。SRS提供对应的封装模块。

## 2. DASH（srs_app_dash.hpp）

DASH协议实现，将媒体流切片为MP4片段，生成MPD清单文件。

## 3. HDS（srs_app_hds.hpp）

HDS协议实现（Adobe HTTP Dynamic Streaming），将媒体流封装为f4m清单和f4v片段。

> 注意：DASH和HDS是相对次要的协议支持模块，SRS的核心协议栈是RTMP、HTTP-FLV、HLS、WebRTC和SRT。这两个模块的具体源码审计将在后续补充。

---

*关联文档：[211_MP4_PS封装](211_MP4_PS封装.md)*
*对应源码文件：`src/app/srs_app_dash.hpp`, `src/app/srs_app_hds.hpp`*
