# 框架分析模板

## A. 架构理念（Philosophy）
- 设计目标  
- 面向场景  
- 核心价值观（性能？稳定性？易用性？可扩展性？）  
- 设计哲学（事件驱动？协程？模块化？插件化？）  

## B. 架构设计（Architecture Design）
- 线程模型  
- 网络 IO 模型  
- 协议栈结构  
- 媒体管线结构  
- Session / Stream / Track 抽象  
- 内存管理策略  
- 事件系统  
- 配置系统  
- 插件/模块系统  
- 日志/监控/统计系统  

## C. 业务流程（Business Flow）
- 推流流程（RTMP/RTSP/WebRTC/SRT/GB28181…）  
- 拉流流程  
- 转封装流程  
- 转推流程  
- 录制流程  
- WebRTC 信令流程  
- GB28181 注册/心跳/目录/Invite 流程  
- SRT 握手/重传/拥塞控制流程