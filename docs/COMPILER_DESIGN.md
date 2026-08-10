# SpeedFly Compiler (sfc) & Runtime Architecture Design

**SpeedFly Language — Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.**

---

## 1. Executive Summary

The **SpeedFly Compiler (`sfc`)** is an Ahead-of-Time (AOT) compiling system built to translate `.sf` source code into native machine executables (x86_64, ARM64, RISC-V, WASM) via an LLVM IR backend. By combining Go-like fast compilation and lightweight M:N thread concurrency with Java-style structured OOP, `sfc` achieves ultra-low startup overhead and near-C execution performance.

```mermaid
graph TD
    Source[".sf Source Files"] --> Lexer[1. Lexical Analyzer]
    Lexer -->|Token Stream| Parser[2. Recursive Descent Parser]
    Parser -->|Abstract Syntax Tree| Semantic[3. Semantic & Type Checker]
    Semantic -->|Typed AST + Symbol Table| Optimizer[4. Mid-Level Optimizer]
    Optimizer -->|Optimized AST| LLVM_Gen[5. LLVM IR Code Generator]
    LLVM_Gen -->|LLVM Module .ll| LLVM_Opt[6. LLVM Optimization Pass O2/O3]
    LLVM_Opt -->|Object Code .o / .obj| Linker[7. Platform Linker LLD]
    Runtime[SpeedFly Runtime sfr: SF-GC + SF-Scheduler] --> Linker
    Linker --> Binary["Single Executable (.exe / ELF / Mach-O / WASM)"]
```

---

## 2. Compiler Pipeline Stages

### 2.1 Stage 1: Lexical Analyzer (`Lexer`)
- **Input:** Source string or stream.
- **Responsibilities:**
  - Tokenize source code into distinct tokens with precise line and column metadata.
  - Process comments (`//`, `/* */`), string escapes, and template string interpolation (`${expr}`).
  - Recognize reserved keywords: `package`, `import`, `class`, `func`, `let`, `var`, `wing`, `flow`, `spark`, `nest`, `glide`, `ui`, `component`, `if`, `else`, `while`, `for`, `in`, `return`.
- **Pseudocode:**
  ```python
  class Lexer:
      def __init__(self, source: str):
          self.source = source
          self.pos = 0
          self.line = 1
          self.col = 1
      
      def next_token(self) -> Token:
          self.skip_whitespace_and_comments()
          if self.is_eof():
              return Token(TokenType.EOF, "", self.line, self.col)
          ch = self.peek()
          if ch.isalpha() or ch == '_':
              return self.lex_identifier_or_keyword()
          elif ch.isdigit():
              return self.lex_number()
          elif ch == '"':
              return self.lex_string_with_interpolation()
          return self.lex_operator_or_delimiter()
  ```

---

### 2.2 Stage 2: Recursive Descent Parser (`Parser`)
- **Input:** Token stream.
- **Output:** Abstract Syntax Tree (AST).
- **Technique:** Top-down recursive descent with Pratt parsing for operator precedence.
- **Error Recovery:** Panic-mode recovery synchronizing at statement boundaries (semicolon, newline, closing braces).

---

### 2.3 Stage 3: Semantic Analysis & Type System (`Semantic Analyzer`)
- **Responsibilities:**
  - **Symbol Table Management:** Scope hierarchies (Global, Package, Class, Method/Function, Block).
  - **Type Inference:** Deducing types for `let` and `var` statements without explicit type annotations.
  - **OOP Resolution:** Validating class hierarchies, constructor signatures, method overrides, and field access.
  - **Concurrency Safety:** Ensuring channels (`flow<T>`) are typed and communications match channel signatures.
- **Type Rules:**
  - Strict static typing with implicit widening where safe (e.g. `Int` to `Float` in arithmetic expressions).
  - Null-safety checks with optional types.

---

### 2.4 Stage 4: Optimizer (AST & IR Level)
1. **Dead Code Elimination (DCE):** Removing unreachable blocks post-return.
2. **Constant Folding & Propagation:** Evaluating constant arithmetic expressions at compile time.
3. **Escape Analysis:** Allocating short-lived objects on the call stack instead of heap memory.
4. **Inlining:** Inlining small function bodies and getter/setter accessors.

---

### 2.5 Stage 5: LLVM IR Code Generation (`Codegen`)
Translates typed AST nodes into LLVM IR instructions:
- **Functions:** `@func_name(i64 %arg) -> i64`
- **Classes:** LLVM Struct types `{ %vtable*, i64, ... }` with Virtual Method Tables.
- **Concurrency:** Emitting runtime calls to `__sf_wing_spawn(void* fn_ptr, void* ctx)` and `__sf_flow_send / __sf_flow_recv`.
- **String Interpolation:** Compiling into optimized buffer concatenation primitives `__sf_str_concat`.

---

### 2.6 Stage 6 & 7: LLVM Pass & Platform Linker
- Invokes LLVM optimization passes (`-O2` / `-O3`).
- Links against the lightweight SpeedFly Runtime (`libsfr.a` or `sfr.lib`).
- Generates a standalone, zero-dependency binary executable.

---

## 3. Runtime Engine (`SpeedFly Run - sfr`)

```
+-------------------------------------------------------------+
|                  SpeedFly Runtime (sfr)                     |
+------------------------------+------------------------------+
| SF-Scheduler (M:N Coroutine) | SF-GC (Generational Mark/Swp)|
+------------------------------+------------------------------+
| SF-Channel (flow<T> Engine)  | SF-Interop (C/Rust FFI)      |
+------------------------------+------------------------------+
```

1. **SF-Scheduler:**
   - M:N Work-stealing scheduler mapping $M$ lightweight `Wing` coroutines to $N$ OS worker threads.
   - Microsecond context switching overhead.
2. **SF-GC:**
   - Concurrent, tri-color mark-and-sweep garbage collector designed for low-pause execution (<1ms target).
3. **SF-Channel:**
   - Thread-safe FIFO ring buffer supporting non-blocking select, timeouts, and buffered/unbuffered transfers.

---

**SpeedFly Language — Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.**
