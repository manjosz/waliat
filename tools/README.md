# Tools 目录标准规范

**版本**: v1.0  
**状态**: [Active]  
**适用范围**: wali-lns 项目所有工具链组件  
**上级规范**: [CBS-Agent-Memory.md](../rules/baselines/大模型规范/CBS-Agent-Memory.md)

---

## 1. 设计哲学

`tools/` 目录是 wali-lns 项目的**工具链基础设施目录**，用于存放项目运行所需的第三方工具、数据库、运行时环境等。

**核心原则**:
- **项目自包含**: 所有工具都在项目内部，不依赖系统环境
- **版本可控**: 工具版本与项目版本绑定，确保环境一致性
- **权限隔离**: 不需要系统管理员权限即可安装和使用
- **便于迁移**: 整个目录可以打包迁移到其他机器

---

## 2. 标准目录结构

```
wali-lns/                          # 项目根目录
├── tools/                         # 工具链目录（本目录）
│   ├── README.md                  # [必须] 本说明文件
│   ├── postgresql/                # [可选] PostgreSQL 数据库
│   │   ├── bin/                   # 可执行文件
│   │   ├── data/                  # 数据目录
│   │   ├── start.bat              # 启动脚本
│   │   └── stop.bat               # 停止脚本
│   ├── redis/                     # [可选] Redis 缓存
│   ├── nodejs/                    # [可选] Node.js 运行时
│   ├── python/                    # [可选] Python 运行时
│   └── ...                        # 其他工具
├── agents/                        # Agent 目录
├── skills/                        # Skill 目录
└── rules/                         # 规范目录
```

---

## 3. 强制性规范

### 3.1 路径规范

| 项目 | 规范 | 说明 |
|------|------|------|
| **根目录** | `wali-lns/tools/` | 固定路径，不可更改 |
| **子目录命名** | 小写 + 连字符 | 如 `postgresql`, `node-js` |
| **版本标识** | 目录名包含版本号 | 如 `postgresql-16.3` |

### 3.2 安装规范

**禁止**:
- ❌ 将工具安装到系统目录（如 `C:\Program Files`）
- ❌ 使用系统已有的工具实例
- ❌ 修改系统环境变量（PATH 除外，且仅当前会话有效）
- ❌ 需要管理员权限的操作

**必须**:
- ✅ 所有工具安装在 `tools/` 目录下
- ✅ 提供启动/停止脚本（`.bat` 或 `.ps1`）
- ✅ 提供环境变量配置脚本
- ✅ 数据与程序分离（数据在 `data/` 子目录）

### 3.3 数据管理

```
tools/{tool-name}/
├── bin/                           # 可执行文件（只读）
├── lib/                           # 库文件（只读）
├── data/                          # 数据目录（可写）
├── logs/                          # 日志目录（可写）
├── config/                        # 配置文件（可配置）
├── start.bat                      # 启动脚本
├── stop.bat                       # 停止脚本
└── set_env.ps1                    # 环境变量脚本
```

---

## 4. 当前已安装工具

### 4.1 PostgreSQL

**用途**: Agent 记忆存储后端  
**版本**: 16.3  
**端口**: 5433  
**路径**: `tools/postgresql/`

**使用方式**:
```powershell
# 启动
tools/postgresql/start.bat

# 停止
tools/postgresql/stop.bat

# 加载环境变量
. tools/postgresql/set_env.ps1
```

**数据位置**: `tools/postgresql/data/`  
**配置标准**: 参见 [CBS-Agent-Memory.md](../rules/baselines/大模型规范/CBS-Agent-Memory.md)

---

## 5. 新增工具流程

当需要新增工具时，遵循以下流程：

### 5.1 评估阶段

1. **必要性评估**: 是否必须？能否使用现有工具？
2. **兼容性评估**: 与现有工具是否冲突？
3. **体积评估**: 工具体积是否合理？（建议 < 500MB）

### 5.2 安装阶段

1. **创建目录**: `mkdir tools/{tool-name}`
2. **下载安装**: 使用便携版或解压版，**禁止安装程序**
3. **配置环境**: 创建 `set_env.ps1` 脚本
4. **创建脚本**: 提供 `start.bat` / `stop.bat`

### 5.3 文档阶段

1. **更新本文件**: 在 "当前已安装工具" 章节添加说明
2. **创建工具文档**: `tools/{tool-name}/README.md`
3. **更新上级规范**: 如涉及 Agent/Skill，更新相关 CBS 规范

### 5.4 验证阶段

```powershell
# 1. 验证安装
ls tools/{tool-name}/

# 2. 验证启动
tools/{tool-name}/start.bat

# 3. 验证环境变量
. tools/{tool-name}/set_env.ps1
{tool-command} --version

# 4. 验证停止
tools/{tool-name}/stop.bat
```

---

## 6. 合规检查清单

添加新工具后，必须检查：

- [ ] 工具安装在 `tools/{tool-name}/` 目录下
- [ ] 提供 `start.bat` 启动脚本
- [ ] 提供 `stop.bat` 停止脚本
- [ ] 提供 `set_env.ps1` 环境变量脚本
- [ ] 数据目录在 `tools/{tool-name}/data/`
- [ ] 日志目录在 `tools/{tool-name}/logs/`
- [ ] 更新本 README.md 文档
- [ ] 不依赖系统管理员权限
- [ ] 不修改系统环境变量（仅当前会话）

---

## 7. 与其他规范的关系

```
CBS-Agent-Memory.md
    ↓ 引用
tools/postgresql/  ← 必须符合本规范
    ↓ 依赖
agents/{agent-id}/  ← 使用 PostgreSQL 存储记忆
```

**规范层级**:
1. **CBS-Agent-Memory.md**: 定义记忆存储标准（PostgreSQL）
2. **tools/README.md**: 定义工具安装标准（本文件）
3. **具体工具文档**: 定义单个工具的使用方法

---

## 8. 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| v1.0 | 2026-02-12 | 初始版本，定义 tools 目录标准结构 |

---

**维护者**: Gaga (agt-wai-lns-gaga)  
**最后更新**: 2026-02-12  
**审核状态**: ✅ 已通过质量审计
