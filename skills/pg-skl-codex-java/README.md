# Java Codex

> 提供 PANGGOU 体系下 Java 开发的完整标准。

## ✨ Features

- **编码规范**：Java >= 17、UTF-8 without BOM、PascalCase 文件命名
- **代码风格**：Google Java Style Guide 完整支持
- **文档规范**：Javadoc 文档字符串
- **质量工具**：Maven/Gradle、Checkstyle、SpotBugs、PMD
- **项目模板**：快速开始的模板和示例

## 📌 Status

**Stable** – Actively maintained.

## 📦 Quick Start

### Maven 项目
```xml
<plugin>
    <groupId>org.apache.maven.plugins</groupId>
    <artifactId>maven-checkstyle-plugin</artifactId>
    <version>3.3.0</version>
</plugin>
```

### Gradle 项目
```groovy
plugins {
    id 'checkstyle'
    id 'spotbugs'
    id 'pmd'
}
```

## 🛠 Usage

### 代码检查
```bash
# Maven
mvn checkstyle:check

# Gradle
gradle checkstyleMain spotbugsMain pmdMain
```

### 格式化
```bash
# Google Java Formatter
java -jar google-java-format.jar -i src/**/*.java
```

## 📖 Documentation

- [Full Specification](references/coding-standards.md)
- [Coding Standards Guide](references/coding-standards.md)

## 📄 License

[Apache-2.0 License](../../LICENSE)
