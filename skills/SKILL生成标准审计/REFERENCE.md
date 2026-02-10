# Reference: SKILL Generation Audit Philosophy

## 1.1 文档设计目标

#### 🎯 核心使命

**让大模型学会本规范，从而可生成符合标准得高质量代码。**

(Standard preamble omitted for brevity, but implied to be present in full implementation)

---

## Why Audit?
The quality of a SKILL directly determines the quality of the LLM's output. A poorly structured SKILL leads to:
1.  **Hallucinations**: Vague descriptions cause the model to guess.
2.  **Context Loss**: Missing atomic structure causes context window overflow.
3.  **Inconsistency**: Lack of strict rules leads to variable outputs.

## The 100-Point Standard
The "Audit -> Verify" process is the core mechanism to ensure quality. We do not accept "good enough"; we only accept "perfect compliance".
