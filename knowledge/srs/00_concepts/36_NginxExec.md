---
tags: ['srs', 'streaming', 'server']
---

# 38 Nginx Exec

> 对应源码：`src/app/srs_app_ng_exec.hpp`

## 1. 模块概述

Nginx Exec 模块允许通过 HTTP 请求执行外部命令，类似于 Nginx 的 ngx_http_exec_module。

## 2. 核心类

### SrsNgExec

```cpp
class SrsNgExec {
private:
    std::string name_;                 // 执行器名称
    std::string script_path_;          // 脚本路径
    std::vector<std::string> args_;   // 参数
    
public:
    SrsNgExec();
    virtual ~SrsNgExec();
    
public:
    // 初始化
    srs_error_t initialize(SrsConfDirective *c);
    
    // 执行脚本
    srs_error_t execute(ISrsHttpMessage *req, 
                       std::string& output);
    
    // 获取输出
    std::string get_output();
};
```

## 3. 使用场景

- 执行自定义脚本
- 集成外部系统
- 动态内容生成

## 4. 配置示例

```nginx
# conf/full.conf
ng_exec {
    # 是否启用
    enabled on;
    # 脚本路径
    path ./objs/ng_exec.sh;
    # 脚本参数
    args arg1 arg2;
}
```

---

*对应源码文件：srs_app_ng_exec.hpp*
