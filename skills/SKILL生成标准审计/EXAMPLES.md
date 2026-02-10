# Examples: Using the SKILL Audit Expert

## 1.1 文档设计目标

#### 🎯 核心使命

**让大模型学会本规范，从而可生成符合标准得高质量代码。**

(Standard preamble omitted for brevity)

---

## Scenario 1: Auditing a New Skill

**User Input:**
"Audit the new 'cpp20-expert' skill I just created."

**Expert Action:**
1.  **Initialize**: Load `cpp20-expert` files.
2.  **Audit**: Run `standards/audit-criteria.md` checks.
3.  **Report**:
    ```markdown
    # Audit Report
    - Score: 85/100
    - [FAIL] RULE-SKILL-P0-001: Missing `templates/` directory.
    - [FAIL] RULE-SKILL-P1-001: Description is pure Chinese.
    ```
4.  **Fix**: Auto-create `templates/` and suggest description rewrite.
5.  **Verify**: Re-run audit until score is 100.

## Scenario 2: Fixing an Existing Skill

**User Input:**
"Why is the 'python-expert' skill hallucinating APIs?"

**Expert Action:**
1.  **Audit**: Check for `RULE-SKILL-P1-004` (Anti-Hallucination Scorecard).
2.  **Find**: Scorecard missing Anti-Hallucination dimension.
3.  **Fix**: Add "Anti-Hallucination" to Scorecard with 25% weight.
