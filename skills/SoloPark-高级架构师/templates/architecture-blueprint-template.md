# 新一代全媒体服务器架构蓝图模板

## A. 顶层架构图（文字版）
all-media-server/
├── core/                # 协程调度、事件循环、内存管理
├── net/                 # 网络 IO 抽象（TCP/UDP/QUIC/WebSocket）
├── proto/               # 协议栈（RTSP/RTMP/WebRTC/SRT/GB28181…）
├── media/               # 媒体抽象（Source/Track/Frame/Transcoder）
├── pipeline/            # 媒体处理管线（拉流/推流/转封装/转码）
├── control/             # 控制面（API、配置、监控）
├── apps/                # 业务应用（直播、点播、会议、网关）
└── compat/              # 兼容层（ZLMediaKit/SRS/ABLMediaServer）

## B. 模块职责说明
每个模块必须包含：
- 动机  
- 核心能力  
- 解决痛点  
- 能力边界  
- 触发时机  

## C. 新架构优势总结
- 性能提升点  
- 可维护性提升点  
- 可扩展性提升点  
- 协程化优势  
- concepts 抽象优势  
- ranges 媒体处理优势  
- 跨协议复用能力提升  
- 模块化能力提升