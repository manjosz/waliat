---
name: ssrd-performance-metrics-standard
description: 定义系统的性能目标与验收指标，确保非功能性需求 (NFR) 可量化。
license: Apache-2.0
compatibility: waliat-codex current standard
metadata:
  version: 2.0
  author: Performance Engineer
---

# SSRD 性能指标定义表 (SSRD Performance Metrics Table) v2.0

> **定位**: 定义系统的性能目标与验收指标，确保非功能性需求 (NFR) 可量化。
> **适用范围**: 所有系统的性能需求定义与压测验收。



## 1. 角色定义 (Role Definition)

### 1.1 Performance Engineer (性能工程师/SRE)
- **职责**: 定义性能基线，设计压测场景，分析瓶颈。
- **能力**: 熟悉系统底层原理，掌握压测工具 (JMeter, K6)。
- **Input**: 业务预估量 (DAU/QPS)、架构设计文档。
- **Output**: 性能指标定义文档 (SLO/SLA)。

---

## 2. 强制约束 (Mandatory Constraints)

### 2.1 核心模型 (L-T-C Model)
所有性能指标必须遵循 **L-T-C** 模型：
1.  **Latency (延迟)**: 必须使用百分位指标 (P50, P95, P99)，严禁使用“平均响应时间”。
2.  **Throughput (吞吐量)**: 明确 QPS (Queries Per Second) 或 TPS (Transactions Per Second)。
3.  **Concurrency (并发)**: 支持的最大并发用户数/连接数。
4.  **Resources (资源)**: 在满足上述指标时的 CPU/Memory/Network 使用率上限（如 "CPU < 70%"）。

### 2.2 质量约束
1.  **量化强制**: 禁止使用“快”、“流畅”、“高并发”等主观词汇。必须量化为数字 (e.g., "P99 < 200ms").
2.  **场景绑定**: 指标必须与具体场景绑定（如：“平时” vs “大促/峰值”）。
3.  **Sad Path (过载保护)**: 必须定义系统超过承载极限时的表现（如：限流、熔断、降级），严禁雪崩。

---

## 3. 验收标准 (Scorecard)

| 维度 | 权重 | 检查项 |
| :--- | :--- | :--- |
| **延迟指标** | 30% | - [ ] 是否使用了 P95/P99？<br>- [ ] 是否包含“平均值”违规项？ |
| **吞吐量/并发** | 30% | - [ ] 是否有明确 QPS/TPS？<br>- [ ] 是否区分了峰值/均值？ |
| **资源约束** | 20% | - [ ] 是否定义了硬件基线？ |
| **过载保护** | 20% | - [ ] 是否定义了 Sad Path (限流/熔断)？ |

> **Pass Line**: 遵循 [CBS-大模型产物审计]. 使用“平均响应时间”或模糊词汇为 Fatal Error。

## 4. 版本管理
- **v2.0** (2026-01-30): 架构升级，符合 本工程标准。
- **v1.0**: 初始版本。

---

## Appendix: 输出模板 (Output Template)

> **Note**: 文档编写者必须严格遵循以下 Markdown 结构，必须严格遵循以下 Markdown 结构，并将其保存至 `ProjectAssets/架构设计原理/system/`。

# 性能指标文档 (Performance Metrics) - [系统名称]

## 1. 基准环境 (Baseline Environment)
- **CPU**: 4 Core
- **RAM**: 8 GB
- **Network**: 1 Gbps

## 2. Key Performance Indicators (KPIs)

### 2.1 API Latency (延迟)
| Scenario | Metric | Target |
| :--- | :--- | :--- |
| Login API | P95 | < 200ms |
| Search API | P99 | < 500ms |

### 2.2 Throughput (吞吐量)
- **Normal Load**: 1000 QPS
- **Peak Load**: 5000 QPS

### 2.3 Concurrency (并发)
- **Max Active Connections**: 10,000

## 3. 资源约束 (Resource Constraints)
- **CPU Usage**: < 70% at Normal Load
- **Memory**: No leaks, stable at < 80%

## 4. 测试策略 (Test Strategy)
- Tool: JMeter / WRK
- Method: Step Load (Incremental)



