# Java 编码规范

> 本规范源自 PANGGOU 体系，定义 Java 代码的编写标准。

## 1. 版本和编码要求

### 1.1 Java 版本
**强制**：Java >= 17

| 要求 | 标准 |
| :--- | :--- |
| **语言** | Java >= 17 |
| **格式** | 仅 `.java` 文件 |
| **包声明** | 必须包含 `package` 声明 |

### 1.2 文件编码（强制）
**必须使用 UTF-8 without BOM 编码**

| 编码类型 | 状态 | 说明 |
|---------|------|------|
| **UTF-8 without BOM** | ✅ 正确 | PANGGOU 强制要求 |
| UTF-8 with BOM | ❌ 禁止 | Windows 某些工具会产生 BOM |
| GBK | ❌ 禁止 | 中文 Windows 默认编码 |
| 其他编码 | ❌ 禁止 | 必须使用 UTF-8 |

## 2. 文件命名规范（强制）

**Java 类文件必须使用 PascalCase 命名**

| 命名类型 | 正确示例 | 错误示例 |
|---------|---------|---------|
| **Java 类文件** | `UserManager.java` | `userManager.java` / `user_manager.java` / `user-manager.java` |
| 类名 | `UserManager` | `userManager` / `user_manager` |
| 方法名 | `getUserById()` | `GetUserById()` / `get_user_by_id()` |
| 变量名 | `userName` | `user_name` / `UserName` |
| 常量名 | `MAX_RETRIES` | `maxRetries` / `max_retries` |

**PascalCase 规则**：
- 首字母大写
- 每个单词首字母大写
- 示例：`UserManager`、`HttpClient`、`DataProcessor`

**禁止**：
- ❌ camelCase（如 `userManager.java`）
- ❌ snake_case（如 `user_manager.java`）
- ❌ kebab-case（如 `user-manager.java`）

## 3. 命名规则

| 类型 | 命名风格 | 示例 |
| :--- | :--- | :--- |
| 类/接口名 | **PascalCase** | **`UserManager`** |
| 方法名 | camelCase | `getUserById()` |
| 变量名 | camelCase | `userName` |
| 常量名 | UPPER_SNAKE_CASE | `MAX_RETRIES` |
| 包名 | 全小写 | `com.example.project` |

## 4. Javadoc 文档

### 4.1 类文档字符串
```java
/**
 * 用户管理器类。
 * 负责用户的创建、查询、更新和删除操作。
 *
 * <p>此类提供完整的用户管理功能，包括：</p>
 * <ul>
 *   <li>用户创建</li>
 *   <li>用户查询</li>
 *   <li>用户更新</li>
 *   <li>用户删除</li>
 * </ul>
 *
 * @author PANGGOU
 * @version 1.0
 * @since 2024-01-01
 */
public class UserManager {
    // ...
}
```

### 4.2 方法文档字符串
```java
/**
 * 根据用户ID获取用户信息。
 *
 * <p>此方法从数据库中查询指定ID的用户信息。</p>
 *
 * @param userId 用户ID，必须为正整数
 * @return 用户信息对象，如果用户不存在返回 null
 * @throws IllegalArgumentException 当 userId 不合法时抛出
 * @throws DataAccessException 当数据库访问失败时抛出
 *
 * @example
 * <pre>
 * UserManager manager = new UserManager();
 * User user = manager.getUserById(123);
 * </pre>
 */
public User getUserById(long userId) {
    // ...
}
```

## 5. Google Java Style Guide

### 5.1 缩进
- **标准**：使用 4 个空格
- **禁止**：使用 Tab

### 5.2 行长度
- **标准**：最大 100 字符

### 5.3 括号使用
```java
// 正确 - 括号换行
public void method() {
    if (condition) {
        doSomething();
    }
}

// 正确 - else 在同一行
} else {
    doOther();
}
```

### 5.4 导入语句
```java
// 正确 - 按字母顺序分组导入
import java.io.IOException;
import java.io.InputStream;
import java.util.List;

import com.example.project.service.UserService;

// 静态导入
import static java.util.Collections.emptyList;
```

### 5.5 字段声明
```java
// 正确 - 每行声明一个字段
private int id;
private String name;
private List<User> users;

// 错误 - 不应该一行声明多个
private int id; private String name; private List<User> users;
```

## 6. 代码质量工具

### 6.1 Checkstyle
**触发条件**：编码后、提交前、CI/CD 流水线

```xml
<plugin>
    <groupId>org.apache.maven.plugins</groupId>
    <artifactId>maven-checkstyle-plugin</artifactId>
    <configuration>
        <configLocation>checkstyle.xml</configLocation>
    </configuration>
</plugin>
```

### 6.2 SpotBugs
**触发条件**：编码后、提交前、CI/CD 流水线

```xml
<plugin>
    <groupId>com.github.spotbugs</groupId>
    <artifactId>spotbugs-maven-plugin</artifactId>
</plugin>
```

### 6.3 PMD
**触发条件**：编码后、提交前、CI/CD 流水线

```xml
<plugin>
    <groupId>org.apache.maven.plugins</groupId>
    <artifactId>maven-pmd-plugin</artifactId>
</plugin>
```

## Verification

### 必须通过的检查
- [ ] **Java 版本 >= 17**
- [ ] **文件编码为 UTF-8 without BOM**
- [ ] **文件命名符合 PascalCase**（如 `UserManager.java`）
- [ ] **类名符合 PascalCase**
- [ ] **方法名符合 camelCase**
- [ ] **变量名符合 camelCase**
- [ ] **常量名符合 UPPER_SNAKE_CASE**
- [ ] **Javadoc 文档完整**
- [ ] **Checkstyle 检查通过**
- [ ] **SpotBugs 检查通过**
- [ ] **PMD 检查通过**
- [ ] **无敏感信息硬编码**

### 验证命令
```bash
# Maven
mvn checkstyle:check
mvn spotbugs:check
mvn pmd:check

# Gradle
gradle check
```
