# Node.js Codex

> 提供 PANGGOU 体系下 Node.js（JavaScript/TypeScript）开发的完整标准。

## ✨ Features

- **编码规范**：Node.js >= 18、UTF-8 without BOM、camelCase/kebab-case 文件命名
- **代码风格**：ESLint + Prettier 完整支持
- **类型支持**：TypeScript >= 5.0 完整支持
- **文档规范**：JSDoc 文档字符串
- **质量工具**：ESLint、Prettier、Jest
- **项目模板**：快速开始的模板和示例

## 📌 Status

**Stable** – Actively maintained.

## 📦 Quick Start

### 安装依赖
```bash
npm install
```

### 代码检查
```bash
npm run lint
```

### 代码格式化
```bash
npm run format
```

### 运行测试
```bash
npm test
```

## 🛠 Usage

### package.json 脚本
```json
{
  "scripts": {
    "lint": "eslint . --ext .js,.ts",
    "format": "prettier --write \"src/**/*.{js,ts}\"",
    "type-check": "tsc --noEmit",
    "test": "jest",
    "full-check": "npm run lint && npm run format && npm run type-check && npm test"
  }
}
```

## 📖 Documentation

- [Full Specification](references/coding-standards.md)
- [Coding Standards Guide](references/coding-standards.md)

## 📄 License

[Apache-2.0 License](../../LICENSE)
