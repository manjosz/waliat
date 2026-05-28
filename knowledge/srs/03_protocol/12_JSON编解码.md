---
tags: ['srs', 'streaming', 'server']
---

# 313 JSON编解码

> 对应源码：`src/protocol/srs_protocol_json.hpp`

## 1. 模块概述

基于[json-parser](https://github.com/udp/json-parser)实现的轻量JSON编解码库。

## 2. SrsJsonAny（JSON值基类）

```cpp
class SrsJsonAny {
public:
    char marker_;  // 类型标记
protected:
    SrsJsonAny();  // protected构造，只能通过工厂创建
public:
    // 7种类型判断
    virtual bool is_string/boolean/integer/number/object/array/null();
    // 6种类型转换
    virtual std::string to_str();
    virtual bool to_boolean();
    virtual int64_t to_integer();
    virtual double to_number();
    virtual SrsJsonObject *to_object();
    virtual SrsJsonArray *to_array();
    // 序列化
    virtual std::string dumps();
    virtual SrsAmf0Any *to_amf0();  // 转AMF0
    // 6个工厂方法
    static SrsJsonAny *str(const char *value = NULL);
    static SrsJsonAny *boolean(bool value = false);
    static SrsJsonAny *integer(int64_t value = 0);
    static SrsJsonAny *number(double value = 0.0);
    static SrsJsonAny *null();
    static SrsJsonObject *object();
    static SrsJsonArray *array();
    // 解析
    static SrsJsonAny *loads(std::string str);
};
```

## 3. SrsJsonObject（键值对容器）

```cpp
class SrsJsonObject : public SrsJsonAny {
private:
    std::vector<std::pair<std::string, SrsJsonAny*>> properties_;
public:
    virtual int count();
    virtual std::string key_at(int index);
    virtual SrsJsonAny *value_at(int index);
    virtual SrsJsonObject *set(std::string key, SrsJsonAny *value);
    virtual SrsJsonAny *get_property(std::string name);
    // 6个ensure_property_xxx()方法（不存在则创建默认值）
};
```

## 4. SrsJsonArray（有序数组）

```cpp
class SrsJsonArray : public SrsJsonAny {
private:
    std::vector<SrsJsonAny*> properties_;
public:
    virtual int count();
    virtual SrsJsonAny *at(int index);
    virtual SrsJsonArray *add(SrsJsonAny *value);
    virtual SrsJsonArray *append(SrsJsonAny *value);
};
```

## 5. 设计要点

- **工厂方法模式**：`SrsJsonAny`通过静态工厂方法创建不同类型的JSON值，构造函数为protected
- **to_amf0互转**：JSON对象可转换为AMF0对象，支持HTTP API和RTMP协议间的数据互通

## 6. 工程参考

- **JSON↔AMF0互转**在混合协议场景中非常实用

---

*关联文档：[302_AMF0编解码](302_AMF0编解码.md)*
*对应源码文件：`src/protocol/srs_protocol_json.hpp`*
