---
tags: ['srs', 'streaming', 'server', 'protocol']
---

# 305 SDP协议

> 对应源码：`src/protocol/srs_protocol_sdp.hpp`（288行）

## 1. 模块概述

完整实现RFC 4566 SDP会话描述协议，支持WebRTC和GB28181场景，包含会话级和媒体级描述的解析与编码。

## 2. 常量与全局函数

| 名称 | 类型 | 说明 |
|:---|:---|:---|
| `kTWCCExt` | `const std::string` | Transport-Wide CC扩展URI |
| `split_str()` | `extern std::vector<std::string>` | 按分隔符拆分字符串 |
| `srs_parse_h264_fmtp()` | `extern srs_error_t` | 解析H.264 fmtp参数到`H264SpecificParam` |
| `srs_parse_h265_fmtp()` | `extern srs_error_t` | 解析H.265 fmtp参数到`H265SpecificParam` |

## 3. 核心类

### 3.1 SrsSessionConfig（会话配置）

```cpp
class SrsSessionConfig {
public:
    std::string dtls_role_;      // DTLS角色（active/passive）
    std::string dtls_version_;   // DTLS版本
};
```

### 3.2 SrsSessionInfo（会话信息）

```cpp
class SrsSessionInfo {
public:
    srs_error_t parse_attribute(const std::string &attribute, const std::string &value);
    srs_error_t encode(std::ostringstream &os);
    bool operator==(const SrsSessionInfo &rhs);
    SrsSessionInfo &operator=(SrsSessionInfo other);  // copy-and-swap

    std::string ice_ufrag_;          // ICE用户名碎片
    std::string ice_pwd_;            // ICE密码
    std::string ice_options_;        // ICE选项
    std::string fingerprint_algo_;   // DTLS指纹算法
    std::string fingerprint_;        // DTLS指纹值
    std::string setup_;              // DTLS setup角色（active/passive/actpass）
};
```

### 3.3 SrsSSRCInfo（SSRC信息）

```cpp
class SrsSSRCInfo {
public:
    uint32_t ssrc_;            // 同步源标识符
    std::string cname_;        // 规范名称
    std::string msid_;         // 媒体流ID
    std::string msid_tracker_; // 媒体流中的轨道ID
    std::string mslabel_;      // 媒体标签
    std::string label_;        // 轨道标签
};
```

### 3.4 SrsSSRCGroup（SSRC组）

```cpp
class SrsSSRCGroup {
public:
    std::string semantic_;              // 语义：FID/FEC/SIM等
    std::vector<uint32_t> ssrcs_;       // 组内SSRC列表
};
```

### 3.5 编解码参数结构体

```cpp
struct H264SpecificParam {
    std::string profile_level_id_;
    std::string packetization_mode_;
    std::string level_asymmetry_allow_;
};

struct H265SpecificParam {
    std::string level_id_;
    std::string profile_id_;
    std::string tier_flag_;
    std::string tx_mode_;
};
```

### 3.6 SrsMediaPayloadType（媒体载荷类型）

```cpp
class SrsMediaPayloadType {
public:
    int payload_type_;                      // RTP载荷类型编号
    std::string encoding_name_;             // 编码名称（如H264/VP8/opus）
    int clock_rate_;                        // 时钟频率
    std::string encoding_param_;            // 编码参数
    std::vector<std::string> rtcp_fb_;      // RTCP反馈机制列表
    std::string format_specific_param_;     // 格式特定参数（fmtp）
};
```

### 3.7 SrsCandidate（ICE候选）

```cpp
struct SrsCandidate {
    std::string protocol_;   // 传输协议（udp/tcp）
    std::string ip_;         // IP地址
    int port_;               // 端口号
    std::string type_;       // 候选类型（host/srflx/relay）
};
```

### 3.8 SrsMediaDesc（媒体描述）

```cpp
class SrsMediaDesc {
public:
    SrsMediaDesc(const std::string &type);  // type="audio"/"video"/"application"

    srs_error_t parse_line(const std::string &line);
    srs_error_t encode(std::ostringstream &os);
    SrsMediaPayloadType *find_media_with_payload_type(int payload_type);
    std::vector<SrsMediaPayloadType> find_media_with_encoding_name(const std::string &encoding_name) const;
    const std::map<int, std::string> &get_extmaps() const;
    srs_error_t update_msid(std::string id);
    bool is_audio() const;
    bool is_video() const;

    SrsSessionInfo session_info_;          // 媒体级ICE/DTLS会话信息
    std::string type_;                     // 媒体类型
    int port_;                             // 端口号
    bool rtcp_mux_, rtcp_rsize_;           // RTCP复用/缩减标记
    bool sendonly_, recvonly_, sendrecv_, inactive_;  // 方向标记
    std::string control_;                  // 控制URL（RTSP专用）
    std::string mid_;                      // BUNDLE组中的媒体ID
    std::string msid_, msid_tracker_;      // WebRTC媒体流ID/轨道ID
    std::string protos_;                   // 传输协议
    std::vector<SrsMediaPayloadType> payload_types_;
    std::string connection_;               // 连接数据
    std::vector<SrsCandidate> candidates_;
    std::vector<SrsSSRCGroup> ssrc_groups_;
    std::vector<SrsSSRCInfo> ssrc_infos_;
    std::map<int, std::string> extmaps_;   // RTP头扩展映射

private:
    // 9个属性解析器
    srs_error_t parse_attr_rtpmap/rtcp/rtcp_fb/fmtp/mid/msid/ssrc/ssrc_group/extmap();
};
```

### 3.9 SrsSdp（SDP顶层类）

```cpp
class SrsSdp {
public:
    srs_error_t parse(const std::string &sdp_str);
    srs_error_t encode(std::ostringstream &os);
    std::vector<SrsMediaDesc *> find_media_descs(const std::string &type);

    // 批量设置（遍历所有media_descs_）
    void set_ice_ufrag/pwd/dtls_role/fingerprint_algo/fingerprint();
    void add_candidate();

    // 获取
    std::string get_ice_ufrag/pwd/dtls_role() const;

private:
    bool in_media_session_;  // 状态标记：是否进入m=行后的媒体描述区

public:
    std::string version_;
    std::string username_, session_id_, session_version_;  // o= 行
    std::string nettype_, addrtype_, unicast_address_;
    std::string session_name_;  // s= 行
    int64_t start_time_, end_time_;  // t= 行
    std::string connection_;  // c= 行
    SrsSessionInfo session_info_;
    SrsSessionConfig session_config_, session_negotiate_;
    std::vector<std::string> groups_;
    std::string group_policy_;
    std::string ice_lite_;
    std::string msid_semantic_;
    std::vector<std::string> msids_;
    std::string control_;
    std::vector<SrsMediaDesc> media_descs_;
};
```

## 4. 类关系总览

```
SDP层:
  SrsSdp
    ├── SrsSessionConfig ×2 (session_config_, session_negotiate_)
    ├── SrsSessionInfo (session_info_)
    └── std::vector<SrsMediaDesc> (media_descs_)
          ├── SrsSessionInfo (session_info_)
          ├── std::vector<SrsMediaPayloadType>
          │     └── rtcp_fb_, format_specific_param_
          ├── std::vector<SrsSSRCInfo>
          ├── std::vector<SrsSSRCGroup>
          ├── std::vector<SrsCandidate>
          └── std::map<int, std::string> (extmaps_)
```

## 5. 设计要点

- **SDP状态机解析**：`SrsSdp`使用`in_media_session_`布尔标记区分会话级属性和媒体级属性
- **ICE/DTLS双层级**：`SrsSdp`持有会话级`SrsSessionInfo`，每个`SrsMediaDesc`也持有媒体级`SrsSessionInfo`
- **GB28181兼容**：`parse_gb28181_ssrc()`方法专门处理GB28181国标协议的SSRC格式
- **copy-and-swap**：`SrsSessionInfo`的赋值运算符使用copy-and-swap惯用法实现异常安全的拷贝赋值

## 6. 工程参考

- **SDP解析器的状态机设计**值得借鉴：使用简单布尔标记+行级分发，比复杂的parser combinator更易维护
- **WebRTC SDP的ICE/DTLS双层级设计**在跨协议场景中需要特别注意一致性维护

---

*关联文档：[306_RTSP协议栈](306_RTSP协议栈.md)*
*对应源码文件：`src/protocol/srs_protocol_sdp.hpp`*
