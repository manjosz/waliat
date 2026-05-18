# Go 编码规范

> 本规范源自 PANGGOU 体系，定义 Go 代码的编写标准。

## 1. 版本和编码要求

### 1.1 Go 版本
**强制**：Go >= 1.21

| 要求 | 标准 |
| :--- | :--- |
| **语言** | Go >= 1.21 |
| **格式** | 仅 `.go` 文件 |
| **包声明** | 必须包含 `package` 声明 |

### 1.2 文件编码（强制）
**必须使用 UTF-8 without BOM 编码**

| 编码类型 | 状态 | 说明 |
|---------|------|------|
| **UTF-8 without BOM** | ✅ 正确 | PANGGOU 强制要求 |
| UTF-8 with BOM | ❌ 禁止 | Windows 某些工具会产生 BOM |
| 其他编码 | ❌ 禁止 | 必须使用 UTF-8 |

## 2. 文件命名规范（强制）

**Go 文件必须使用 snake_case 命名**

| 命名类型 | 正确示例 | 错误示例 |
|---------|---------|---------|
| **Go 文件** | `user_manager.go` | `UserManager.go` / `userManager.go` / `user-manager.go` |
| 包名 | `usermanager` / `user_manager` | `UserManager` |
| 函数名 | `GetUserById()` | `get_user_by_id()` / `getUserById()` |
| 变量名 | `userName` | `user_name` / `UserName` |
| 常量名 | `MaxRetries` 或 `maxRetries` | `MAX_RETRIES` |

**Go 命名规则**：
- 包名：简洁、全小写、无下划线
- 文件名：snake_case
- 函数/变量：PascalCase 或 camelCase（根据可见性）
- 导出：PascalCase
- 不导出：camelCase

**禁止**：
- ❌ PascalCase 用于文件名（如 `UserManager.go`）
- ❌ camelCase 用于文件名（如 `userManager.go`）
- ❌ kebab-case（如 `user-manager.go`）

## 3. 命名规则

| 类型 | 命名风格 | 示例 |
| :--- | :--- | :--- |
| 包名 | 全小写、简洁 | `userManager` 或 `usermanager` |
| 文件名 | **snake_case** | **`user_manager.go`** |
| 导出函数 | PascalCase | `GetUserById()` |
| 不导出函数 | camelCase | `getUserById()` |
| 导出变量 | PascalCase 或 camelCase | `MaxRetries` 或 `maxRetries` |
| 不导出变量 | camelCase | `maxRetries` |
| 结构体 | PascalCase | `UserManager` |
| 接口 | PascalCase | `UserRepository` |
| 常量 | PascalCase 或 camelCase | `MaxRetries` 或 `maxRetries` |

## 4. Go Doc 注释

### 4.1 包文档注释
```go
// Package usermanager provides user management functionality.
//
// This package implements user CRUD operations including:
//   - User creation
//   - User query
//   - User update
//   - User deletion
//
// Example
//
//	manager := NewUserManager(db)
//	user, err := manager.GetUserById(123)
package usermanager
```

### 4.2 函数文档注释
```go
// GetUserById retrieves a user by their ID.
//
// This function queries the database for a user with the given ID.
// Returns nil if the user does not exist.
//
// Parameters:
//   - id: the user ID to search for
//
// Returns:
//   - *User: the user if found, nil otherwise
//   - error: any error encountered during the query
//
// Example
//
//	user, err := GetUserById(123)
//	if err != nil {
//	    log.Fatal(err)
//	}
//	fmt.Println(user.Name)
func GetUserById(id int64) (*User, error) {
    // ...
}
```

### 4.3 结构体文档注释
```go
// User represents a user in the system.
//
// The User struct contains all the necessary information about a user
// including their personal details and account status.
type User struct {
    ID        int64  // User's unique identifier
    Name      string // User's full name
    Email     string // User's email address
    Status    Status // User's account status
}
```

## 5. gofmt + go vet

### 5.1 gofmt 规则
```bash
# 格式化代码
go fmt ./...

# 检查格式（不修改）
gofmt -l ./...
```

### 5.2 go vet 规则
```bash
# 检查代码
go vet ./...
```

### 5.3 golangci-lint 配置
```yaml
linters-settings:
  errcheck:
    check-type-assertions: true
  govet:
    check-shadowing: true
  golint:
    min-confidence: 0
  gocyclo:
    min-complexity: 15
  maligned:
    suggest-new: true
  dupl:
    threshold: 100
  goconst:
    min-len: 2
    min-occurrences: 2
  misspell:
    locale: US
  lll:
    line-length: 120
  gocritic:
    enabled-tags:
      - diagnostic
      - experimental
      - opinionated
      - performance
      - style

linters:
  enable:
    - errcheck
    - gosimple
    - govet
    -golint
    - gocyclo
    - maligned
    - dupl
    - goconst
    - gocritic
    - misspell
    - lll

run:
  timeout: 5m
  skip-dirs:
    - vendor
    - docs
```

## 6. 代码质量工具

### 6.1 go fmt
**触发条件**：编码后、提交前、CI/CD 流水线

```bash
# 格式化所有文件
go fmt ./...

# 检查格式
gofmt -l .
```

### 6.2 go vet
**触发条件**：编码后、提交前、CI/CD 流水线

```bash
# 检查代码
go vet ./...
```

### 6.3 golangci-lint
**触发条件**：编码后、提交前、CI/CD 流水线

```bash
# 安装
go install github.com/golangci/golangci-lint/cmd/golangci-lint@latest

# 运行
golangci-lint run ./...
```

### 6.4 go test
**触发条件**：编码后、提交前、CI/CD 流水线

```bash
# 运行所有测试
go test -v ./...

# 运行带覆盖率的测试
go test -cover -coverprofile=coverage.out ./...
go tool cover -html=coverage.out -o coverage.html

# 运行特定包
go test -v ./pkg/user_manager

# 运行特定测试
go test -v -run TestGetUserById ./...
```

## Verification

### 必须通过的检查
- [ ] **Go 版本 >= 1.21**
- [ ] **文件编码为 UTF-8 without BOM**
- [ ] **文件命名符合 snake_case**（如 `user_manager.go`）
- [ ] **包名简洁、全小写**
- [ ] **导出函数/变量使用 PascalCase**
- [ ] **不导出函数/变量使用 camelCase**
- [ ] **Go Doc 文档完整**
- [ ] **go fmt 格式化通过**
- [ ] **go vet 检查通过**
- [ ] **golangci-lint 检查通过**
- [ ] **go test 测试通过**
- [ ] **无敏感信息硬编码**

### 验证命令
```bash
# 代码格式化
go fmt ./...

# 代码检查
go vet ./...
golangci-lint run

# 测试
go test -v ./...

# 完整检查
go fmt ./... && go vet ./... && golangci-lint run && go test ./...
```
