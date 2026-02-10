# C++20 Software R&D Reference

## 1. LNS v3.0 Philosophy
This skill follows the **LNS (LLM-Native Standards) v3.0** architecture:
- **Context-First**: Always analyze the deployment context (Embedded vs Server) before suggesting code.
- **Verification-Driven**: All generated code must be self-verifying via `static_assert` or unit tests.
- **Prompt-Friendly**: Outputs are structured to be easily parsed by downstream LLM agents.

## 2. C++20 Core Concepts
### 2.1 Concepts (The Foundation)
Concepts are the backbone of C++20, replacing SFINAE for template constraints. They improve readability and error messages.
- **Why**: SFINAE is verbose and hard to debug. Concepts are declarative.
- **When**: Use for all template interfaces.

### 2.2 Coroutines (Asynchronous Model)
C++20 Coroutines provide a stackless mechanism for async programming.
- **Why**: Callbacks lead to "callback hell". Coroutines look synchronous.
- **When**: High-concurrency IO-bound tasks.

### 2.3 Modules (Build System)
Modules replace header files to improve build times and encapsulation.
- **Why**: Headers are textual inclusion (slow, macro pollution). Modules are compiled interfaces.
- **When**: New projects or gradual migration.

### 2.4 Ranges (Functional Composition)
Ranges provide a functional way to manipulate sequences.
- **Why**: Raw loops are error-prone. Ranges are composable and readable.
- **When**: Any collection manipulation.

## 3. Libwalicpp Memory Model
The project mandates `libwalicpp` for all memory operations to ensure thread safety and performance via memory pooling (mimalloc).
- **No Raw New/Delete**: Prevent fragmentation and leaks.
- **Custom Allocators**: Ensure STL containers use the pool.
