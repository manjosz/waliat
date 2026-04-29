# 闭环验证完整检查清单

## 验证步骤

### 步骤 1: 结构检查
- [ ] scripts/ 目录存在
- [ ] references/ 目录存在
- [ ] tests/ 目录存在
- [ ] assets/ 目录存在

### 步骤 2: 文件完整性检查
- [ ] SKILL.md 存在且格式正确
- [ ] references/specs.md 存在
- [ ] references/specs-audit.md 存在
- [ ] references/specs-closure-checklist.md 存在

### 步骤 3: 跨平台检查
- [ ] 所有脚本包含 UTF-8 编码声明
- [ ] 脚本使用 pathlib 处理路径
- [ ] 脚本设置 UTF-8 输出编码

### 步骤 4: 测试验证
- [ ] 所有测试脚本可正常执行

## 通过标准

- 审计得分 = 100/100
- 所有检查项通过
- 跨平台兼容性评估通过
