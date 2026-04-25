# scripts 目录说明

## 概述
本目录包含 LNS Skill 全生命周期管理工具，用于创建、审计、修复和升级 Skill。

## 脚本列表

### 1. create_skill.py - Skill 生成器
**用途**: 创建符合 skill-protocol.md 规范的新 Skill

**功能**:
- 强制创建标准文件夹结构 (scripts/, references/, assets/data/, assets/examples/)
- 自动创建所有目录的 README.md
- 生成符合规范的 SKILL.md 模板

**用法**:
```bash
# 创建新 Skill
python create_skill.py my-skill --title "我的技能"

# 指定目标目录
python create_skill.py my-skill --title "我的技能" --dest ../skills/
```

**输出**:
```
my-skill/
├── SKILL.md
├── scripts/
│   └── README.md
├── references/
│   └── README.md
├── assets/
│   ├── data/
│   │   └── README.md
│   └── examples/
│       └── README.md
```

---

### 2. audit_engine.py - Skill 审计引擎
**用途**: 自动化审计 Skill 合规性

**功能**:
- 检查文件夹结构完整性
- 验证 SKILL.md 格式
- 检查 YAML frontmatter
- 验证相对路径使用

**用法**:
```bash
# 审计单个 Skill
python audit_engine.py --target ../skills/my-skill

# 输出详细报告
python audit_engine.py --target ../skills/my-skill --verbose
```

---

### 3. fix_skill.py - Skill 修复器
**用途**: 自动修复缺失的强制文件夹和辅助文件

**功能**:
- 检测缺失的文件夹和 README
- 自动创建缺失项
- 支持干运行模式（仅检查不修复）
- 支持批量修复模式

**用法**:
```bash
# 修复单个 Skill
python fix_skill.py --target ../skills/my-skill

# 干运行（仅检查）
python fix_skill.py --target ../skills/my-skill --dry-run

# 批量修复目录下所有 Skill
python fix_skill.py --target ../skills --batch
```

---

### 4. upgrade_skill.py - Skill 升级器
**用途**: 将现有 Skill 升级到最新 skill-protocol.md 规范

**功能**:
- 更新目录结构到 v2.0.0 标准
- 添加缺失的强制文件夹
- 更新 SKILL.md 模板
- 迁移旧版数据

**用法**:
```bash
# 升级单个 Skill
python upgrade_skill.py --target ../skills/my-skill

# 批量升级
python upgrade_skill.py --target ../skills --batch
```

---

### 5. quality_validator.py - 质量验证器
**用途**: 验证 Skill 输出质量

**功能**:
- 评估内容完整性
- 检查结构规范性
- 生成分数报告

**用法**:
```bash
python quality_validator.py --target ../skills/my-skill
```

---

### 6. batch_auditor.py - 批量审计器
**用途**: 批量审计多个 Skill

**功能**:
- 扫描目录下所有 Skill
- 生成批量审计报告
- 输出合规性统计

**用法**:
```bash
python batch_auditor.py --target ../skills
```

---

## 强制规范

根据 skill-protocol.md 规范，所有 Skill **必须**包含以下文件夹和文件：

### 强制文件夹
- `scripts/` - 脚本目录
- `references/` - 参考资料目录
- `assets/data/` - 数据目录
- `assets/examples/` - 示例目录

### 强制文件
每个文件夹必须包含 `README.md`

**注意**: 即使不使用这些文件夹，也必须创建！不允许以"不使用"为由省略。

---

## 版本历史

- **v2.0.0** (2026-02-11): 添加 fix_skill.py 和 upgrade_skill.py，强化强制结构要求
- **v1.0.0** (2026-02-10): Initial release