# C# 编码规范

## 1. 版本和编码要求

### 1.1 .NET 版本要求（强制）
- **必须使用 .NET 8.0 或更高版本**
- 必须在项目文件中明确指定 `TargetFramework`

### 1.2 文件编码要求（强制）
- **必须使用 UTF-8 without BOM 编码**
- 禁止使用其他编码格式（如 GB2312、GBK、ANSI）
- 必须统一使用 LF 换行符（Unix 风格）

### 1.3 文件命名规范（强制）
- **必须使用 PascalCase 命名**
- 类文件应与类名一致：`UserManager.cs`
- 命名空间应与目录结构一致

## 2. 项目结构

### 2.1 标准项目结构
```
MyProject/
├── src/
│   └── MyProject/
│       ├── MyProject.csproj
│       ├── Models/
│       │   └── User.cs
│       ├── Services/
│       │   └── UserService.cs
│       └── Program.cs
├── tests/
│   └── MyProject.Tests/
│       ├── MyProject.Tests.csproj
│       └── UserServiceTests.cs
└── MyProject.sln
```

### 2.2 项目文件规范
- 必须使用 SDK 风格项目文件
- 必须明确指定版本信息
- 必须包含代码分析设置

## 3. 命名规则

### 3.1 命名约定
- **命名空间**：PascalCase，使用公司/项目前缀
- **类、接口、结构体、枚举**：PascalCase
- **方法、属性、事件**：PascalCase
- **局部变量、参数**：camelCase
- **常量**：PascalCase
- **私有字段**：camelCase，可选前缀 `_`

### 3.2 命名示例
```csharp
// 命名空间
namespace Panggou.MyProject;

// 类
public class UserManager
{
    // 私有字段
    private readonly ILogger _logger;
    
    // 常量
    public const int MaxRetries = 3;
    
    // 属性
    public string UserName { get; set; }
    
    // 方法
    public async Task<User> GetUserAsync(int userId, CancellationToken cancellationToken)
    {
        // 局部变量
        var user = await _repository.FindAsync(userId);
        return user;
    }
}
```

## 4. 类型和可空性

### 4.1 可空引用类型（强制）
- **必须启用可空引用类型**（`<Nullable>enable</Nullable>`）
- 必须明确处理可空值
- 必须避免不必要的可空类型

### 4.2 类型安全
- 优先使用强类型而非 object
- 使用泛型提高类型安全性
- 避免使用 dynamic 关键字（除非必要）

## 5. 异常处理

### 5.1 异常最佳实践
- 使用 try-catch-finally 或 using 语句管理资源
- 只捕获能处理的异常类型
- 避免空 catch 块
- 记录异常信息时包含上下文

### 5.2 资源管理
- 使用 using 语句确保资源释放
- 实现 IDisposable 接口时遵循标准模式

## 6. 文档注释

### 6.1 XML 文档注释（强制）
- **公共 API 必须有 XML 文档注释**
- 使用三斜杠 `///` 标记
- 包含 summary、param、returns 等标签

### 6.2 文档注释示例
```csharp
/// <summary>
/// 用户管理服务，提供用户CRUD操作
/// </summary>
public class UserManager
{
    /// <summary>
    /// 根据用户ID获取用户信息
    /// </summary>
    /// <param name="userId">用户唯一标识符</param>
    /// <param name="cancellationToken">取消令牌</param>
    /// <returns>用户对象，如果不存在则返回null</returns>
    /// <exception cref="ArgumentException">当userId小于等于0时抛出</exception>
    /// <exception cref="OperationCanceledException">当操作被取消时抛出</exception>
    public async Task<User?> GetUserAsync(int userId, CancellationToken cancellationToken)
    {
        // 实现...
    }
}
```

## 7. Microsoft C# 编码约定（完整支持）

### 7.1 格式规范
- 使用 4 空格缩进（不使用 Tab）
- 每行最多 120 字符
- 大括号必须位于新行（Allman 风格）
- 运算符前后加空格

### 7.2 语言特性
- 优先使用 var 进行类型推断
- 优先使用对象和集合初始化器
- 优先使用字符串插值
- 优先使用 async/await 而非回调

## 8. 性能和最佳实践

### 8.1 性能优化
- 避免不必要的对象分配
- 使用 ValueTask 而非 Task 用于高频调用
- 使用 String Builder 进行大量字符串拼接
- 避免在循环中创建对象

### 8.2 安全最佳实践
- 验证所有输入参数
- 使用参数化查询防止 SQL 注入
- 正确处理敏感数据
- 使用 HTTPS 和适当的加密

## 9. 异步编程

### 9.1 异步模式
- 异步方法名以 Async 后缀结尾
- 使用 CancellationToken 支持取消
- 正确配置 ConfigureAwait(false)
- 避免 async void（除事件处理程序外）

### 9.2 异步示例
```csharp
public async Task ProcessDataAsync(IEnumerable<Data> data, CancellationToken cancellationToken)
{
    foreach (var item in data)
    {
        cancellationToken.ThrowIfCancellationRequested();
        await ProcessItemAsync(item).ConfigureAwait(false);
    }
}
```

## 10. 依赖注入

### 10.1 DI 模式
- 使用构造函数注入
- 避免服务定位器模式
- 注册服务时考虑生命周期（Singleton、Scoped、Transient）

## 11. 测试

### 11.1 测试规范
- 使用 xUnit 作为测试框架
- 测试命名采用：`MethodName_StateUnderTest_ExpectedBehavior`
- 测试应独立、可重复、快速
- 使用 AAA 模式（Arrange、Act、Assert）

### 11.2 测试示例
```csharp
public class UserManagerTests
{
    [Fact]
    public async Task GetUserAsync_ValidUserId_ReturnsUser()
    {
        // Arrange
        var userId = 1;
        var manager = new UserManager();
        
        // Act
        var user = await manager.GetUserAsync(userId);
        
        // Assert
        Assert.NotNull(user);
        Assert.Equal(userId, user.Id);
    }
}
```

## 12. 代码质量工具

### 12.1 dotnet format - 代码格式化和检查
- **工具用途**：自动格式化 C# 代码，确保符合编码约定
- **触发场景**：
  - Git 提交前
  - CI/CD 流水线
  - PR 审查时
  - 手动触发

- **使用命令**：
  ```bash
  # 格式化所有代码
  dotnet format
  
  # 检查是否需要格式化（不修改文件）
  dotnet format --verify-no-changes
  
  # 检查特定项目
  dotnet format MyProject.sln
  ```

### 12.2 StyleCop - 静态代码检查
- **工具用途**：强制执行 C# 编码样式和规则
- **触发场景**：
  - IDE 中实时检查
  - Git 提交前
  - CI/CD 流水线
  - 代码审查时

- **配置文件**：`.stylecop.json`
- **使用方式**：通过 NuGet 包集成到项目中

### 12.3 xUnit - 测试框架
- **工具用途**：编写和运行单元测试、集成测试
- **触发场景**：
  - CI/CD 流水线（每次提交自动运行）
  - PR 检查（合并前必须通过）
  - Git 提交前（可选的预提交钩子）
  - 代码保存后（IDE 中运行相关测试）
  - 手动触发（开发过程中、重构后、发布前）

- **使用命令**：
  ```bash
  # 运行所有测试
  dotnet test
  
  # 运行特定测试项目
  dotnet test tests/MyProject.Tests
  
  # 运行特定测试类
  dotnet test --filter "FullyQualifiedName~UserManagerTests"
  ```

## 13. 验证标准

### 13.1 必须通过的检查清单
- ✅ 代码使用 UTF-8 without BOM 编码
- ✅ 可空引用类型已启用
- ✅ dotnet format 检查通过
- ✅ 所有编译警告已解决
- ✅ 所有 xUnit 测试通过
- ✅ 公共 API 有 XML 文档注释
- ✅ 没有敏感信息硬编码

### 13.2 推荐检查
- 代码覆盖率报告
- 性能基准测试
- 安全扫描
