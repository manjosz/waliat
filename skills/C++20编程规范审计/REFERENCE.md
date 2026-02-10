# C++20 Audit Philosophy & Context

## Why Audit?
The goal is not just to "catch bugs", but to enforce a **Senior Engineering Mindset** in AI-generated code.
AI models often suffer from:
1.  **Version Confusion**: Mixing C++17/20/23 features.
2.  **Safety Blindness**: Using raw pointers or unchecked array access.
3.  **Performance Ignorance**: Unnecessary copies or heap allocations.

## Audit Strategy
We use a **"Defense in Depth"** strategy:
1.  **Level 0 (Compiler)**: Syntax, Type Safety (assumed passed).
2.  **Level 1 (Linter)**: Clang-Tidy compatible rules (P0/P1).
3.  **Level 2 (Semantic)**: Design patterns, Resource management, ABI safety.
4.  **Level 3 (Context)**: Business logic alignment, "Why" explanations.

This skill focuses on **Level 1, 2, and 3**.

## Key Concepts
- **Safety**: No raw pointers ownership, RAII everywhere, Span safety.
- **Modernity**: Concepts over SFINAE, Modules (if supported) over Headers, Ranges over Iterators.
- **Performance**: Zero-copy parsing, Compile-time computation (consteval).
