# JavaScript/TypeScript 编码规范

> 本规范源自 PANGGOU 体系，定义 Node.js（JavaScript/TypeScript）代码的编写标准。

## 1. 版本和编码要求

### 1.1 Node.js 版本
**强制**：Node.js >= 18

| 要求 | 标准 |
| :--- | :--- |
| **语言** | JavaScript (ES2022+) 或 TypeScript >= 5.0 |
| **格式** | `.js` / `.ts` / `.jsx` / `.tsx` 文件 |
| **运行时** | Node.js >= 18 |

### 1.2 文件编码（强制）
**必须使用 UTF-8 without BOM 编码**

| 编码类型 | 状态 | 说明 |
|---------|------|------|
| **UTF-8 without BOM** | ✅ 正确 | PANGGOU 强制要求 |
| UTF-8 with BOM | ❌ 禁止 | Windows 某些工具会产生 BOM |
| 其他编码 | ❌ 禁止 | 必须使用 UTF-8 |

## 2. 文件命名规范（强制）

**JavaScript/TypeScript 文件必须使用 camelCase 或 kebab-case 命名**

| 命名类型 | 正确示例 | 错误示例 |
|---------|---------|---------|
| **JavaScript/TypeScript 文件** | `userManager.js` / `user-manager.js` | `UserManager.js` / `User_Manager.js` |
| 目录 | `user-manager` / `userManager` | `UserManager` |
| 函数名 | `getUserById()` | `GetUserById()` / `get_user_by_id()` |
| 类名 | `UserManager` | `userManager` / `user_manager` |
| 变量名 | `userName` | `user_name` / `UserName` |
| 常量名 | `MAX_RETRIES` | `maxRetries` / `max_retries` |

**camelCase 规则**：
- 首字母小写
- 每个后续单词首字母大写
- 示例：`userManager`、`httpClient`、`dataProcessor`

**kebab-case 规则**：
- 全小写
- 单词之间用连字符 `-` 分隔
- 示例：`user-manager`、`http-client`、`data-processor`

**禁止**：
- ❌ PascalCase 用于文件名（如 `UserManager.js`）
- ❌ snake_case 用于文件名（如 `user_manager.js`）

## 3. 命名规则

| 类型 | 命名风格 | 示例 |
| :--- | :--- | :--- |
| 文件名 | **camelCase 或 kebab-case** | **`userManager.js`** 或 **`user-manager.js`** |
| 函数名 | camelCase | `getUserById()` |
| 类名 | PascalCase | `UserManager` |
| 接口名 | PascalCase | `IUserData` 或 `UserData` |
| 类型名 | PascalCase | `UserRole` |
| 变量名 | camelCase | `userName` |
| 常量名 | UPPER_SNAKE_CASE | `MAX_RETRIES` |
| 枚举名 | PascalCase | `UserStatus` |
| 枚举值 | UPPER_SNAKE_CASE | `USER_STATUS.ACTIVE` |

## 4. JSDoc 文档

### 4.1 函数文档字符串
```javascript
/**
 * 根据用户ID获取用户信息。
 *
 * @param {number} userId - 用户ID
 * @returns {Promise<User | null>} 用户信息对象，如果用户不存在返回 null
 * @throws {Error} 当数据库访问失败时抛出错误
 *
 * @example
 * ```javascript
 * const user = await getUserById(123);
 * console.log(user.name);
 * ```
 */
async function getUserById(userId) {
  // ...
}
```

### 4.2 类文档字符串
```javascript
/**
 * 用户管理器类。
 *
 * 负责用户的创建、查询、更新和删除操作。
 *
 * @example
 * ```javascript
 * const manager = new UserManager();
 * const user = await manager.getUserById(123);
 * ```
 */
class UserManager {
  /**
   * 创建用户管理器实例。
   *
   * @param {Object} options - 配置选项
   * @param {string} options.connectionString - 数据库连接字符串
   */
  constructor(options) {
    this.connectionString = options.connectionString;
  }
}
```

## 5. ESLint + Prettier

### 5.1 ESLint 配置
```json
{
  "env": {
    "node": true,
    "es2022": true
  },
  "extends": [
    "eslint:recommended",
    "plugin:@typescript-eslint/recommended"
  ],
  "parser": "@typescript-eslint/parser",
  "plugins": [
    "@typescript-eslint"
  ],
  "rules": {
    "no-console": "warn",
    "no-unused-vars": "off",
    "@typescript-eslint/no-unused-vars": "error"
  }
}
```

### 5.2 Prettier 配置
```json
{
  "semi": true,
  "singleQuote": true,
  "tabWidth": 2,
  "trailingComma": "es5",
  "printWidth": 100,
  "arrowParens": "avoid"
}
```

### 5.3 TypeScript 配置
```json
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "commonjs",
    "lib": ["ES2022"],
    "strict": true,
    "esModuleInterop": true,
    "skipLibCheck": true,
    "forceConsistentCasingInFileNames": true,
    "outDir": "./dist",
    "rootDir": "./src"
  },
  "include": ["src/**/*"],
  "exclude": ["node_modules", "dist"]
}
```

## 6. 代码质量工具

### 6.1 ESLint
**触发条件**：编码后、提交前、CI/CD 流水线

```bash
# 安装
npm install eslint @typescript-eslint/parser @typescript-eslint/eslint-plugin --save-dev

# 运行检查
npx eslint . --ext .js,.ts
```

### 6.2 Prettier
**触发条件**：编码后、提交前、CI/CD 流水线

```bash
# 安装
npm install prettier --save-dev

# 格式化
npx prettier --write "src/**/*.{js,ts}"

# 检查格式
npx prettier --check "src/**/*.{js,ts}"
```

### 6.3 Jest
**触发条件**：编码后、提交前、CI/CD 流水线

```bash
# 安装
npm install jest @types/jest ts-jest --save-dev

# 运行测试
npm test

# 生成覆盖率报告
npm test -- --coverage
```

## Verification

### 必须通过的检查
- [ ] **Node.js 版本 >= 18**
- [ ] **文件编码为 UTF-8 without BOM**
- [ ] **文件命名符合 camelCase 或 kebab-case**（如 `userManager.js` 或 `user-manager.js`）
- [ ] **函数名符合 camelCase**
- [ ] **类名符合 PascalCase**
- [ ] **变量名符合 camelCase**
- [ ] **常量名符合 UPPER_SNAKE_CASE**
- [ ] **JSDoc 文档完整**
- [ ] **ESLint 检查通过**
- [ ] **Prettier 格式化通过**
- [ ] **TypeScript 类型检查通过**
- [ ] **Jest 测试通过**
- [ ] **无敏感信息硬编码**

### 验证命令
```bash
# 代码检查
npm run lint

# 代码格式化
npm run format

# 类型检查
npm run type-check

# 测试
npm test

# 完整检查
npm run full-check
```
