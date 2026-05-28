---
tags: ['srs', 'streaming', 'server']
---

# 315 Protobuf

> 对应源码：`src/protocol/srs_protocol_protobuf.hpp`

## 1. 模块概述

Protobuf底层编码工具，无状态工具类，所有方法均为static。提供Varint、Fixed64、Length-delimited、嵌入对象的编码支持。

## 2. SrsProtobufField（字段类型枚举）

| 值 | 名称 | 对应Protobuf类型 |
|:---|:---|:---|
| 0 | SrsProtobufFieldVarint | int32/64, uint32/64, sint32/64, bool, enum |
| 1 | SrsProtobufField64bit | fixed64, sfixed64, double |
| 2 | SrsProtobufFieldLengthDelimited | string, bytes, embedded messages, packed |
| 5 | SrsProtobufField32bit | fixed32, sfixed32, float |

## 3. 工具类

| 类 | 方法 | 功能 |
|:---|:---|:---|
| `SrsProtobufVarints` | `sizeof_varint(v)`, `encode(buf, v)` | Varint编码 |
| `SrsProtobufFixed64` | `sizeof_int(v)`, `encode(buf, v)` | 64-bit固定编码 |
| `SrsProtobufString` | `sizeof_string(v)`, `encode(buf, v)` | Length-delimited编码 |
| `SrsProtobufObject` | `sizeof_object(obj)`, `encode(buf, obj)` | 嵌入对象编码 |
| `SrsProtobufKey` | `sizeof_key()`, `encode(buf, fieldId, type)` | 字段key编码 |

## 4. 设计要点

- **无状态Protobuf工具**：5个工具类全部为static方法，无成员变量，纯函数式设计
- 适合作为低级编码原语

## 5. 工程参考

- **Protobuf无状态工具类**设计简洁，适合作为低级编码原语

---

*关联文档：[316_协议工具](316_协议工具.md)*
*对应源码文件：`src/protocol/srs_protocol_protobuf.hpp`*
