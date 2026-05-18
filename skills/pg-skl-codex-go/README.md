# Go Codex

> 提供 PANGGOU 体系下 Go 开发的完整标准。

## ✨ Features

- **编码规范**：Go >= 1.21、UTF-8 without BOM、snake_case 文件命名
- **代码风格**：go fmt + gofmt 完整支持
- **文档规范**：Go Doc 注释
- **质量工具**：go vet、golangci-lint、go test
- **项目模板**：快速开始的模板和示例

## 📌 Status

**Stable** – Actively maintained.

## 📦 Quick Start

### 安装 golangci-lint
```bash
# binary release
curl -sSfL https://raw.githubusercontent.com/golangci/golangci-lint/master/install.sh | sh -s -- -b $(go env GOPATH)/bin

# or use go install
go install github.com/golangci/golangci-lint/cmd/golangci-lint@latest
```

### 代码检查
```bash
go fmt ./...
go vet ./...
golangci-lint run
```

### 运行测试
```bash
go test -v ./...
```

## 🛠 Usage

### Makefile 快捷命令
```makefile
.PHONY: fmt lint test coverage

fmt:
	go fmt ./...

lint:
	go vet ./...
	golangci-lint run

test:
	go test -v -race ./...

coverage:
	go test -coverprofile=coverage.out ./...
	go tool cover -html=coverage.out -o coverage.html
```

## 📖 Documentation

- [Full Specification](references/coding-standards.md)
- [Coding Standards Guide](references/coding-standards.md)

## 📄 License

[Apache-2.0 License](../../LICENSE)
