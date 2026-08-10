# SpeedFly Ecosystem — Development Roadmap

**SpeedFly Language — Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.**

---

## Roadmap Overview

```
Phase 1: Core Foundation & Reference Interpreter  [ COMPLETED / READY ]
Phase 2: AOT Compiler & LLVM IR Code Generation    [ IN DESIGN / NEXT ]
Phase 3: High-Performance Runtime & Concurrency Engine
Phase 4: SpeedFly UI Native Engine & WebAssembly Target
Phase 5: Package Manager Ecosystem & Global Registry
```

---

## 📅 Phase 1: Core Foundation & Reference Interpreter (Current)
- [x] Formal Language Specification & Grammar (EBNF).
- [x] Lexer with full tokenization and `${expr}` string interpolation.
- [x] Parser producing structured Abstract Syntax Trees (AST).
- [x] Semantic Analyzer with symbol tables and type validation.
- [x] Tree-walking reference interpreter with full OOP (classes, constructors, methods).
- [x] Concurrency primitives (`wing` thread scheduler and `flow` channels).
- [x] Built-in standard library (`sf/io`, `sf/math`, `sf/time`, `sf/net`).
- [x] Declarative UI prototype (`SFUI`) with multi-backend rendering.
- [x] Unified CLI tool (`sf`) supporting `new`, `run`, `build`, `fmt`, `lint`, `test`, `doc`, `pack`, `ui`.

---

## 📅 Phase 2: Native Compiler (AOT & LLVM Backend)
- [ ] LLVM IR Code Generator translating AST to LLVM intermediate representation.
- [ ] Optimization passes (Inlining, Dead Code Elimination, Escape Analysis).
- [ ] Static type checker with Hindley-Milner type inference.
- [ ] Target code emission for x86_64, ARM64, and Apple Silicon.
- [ ] Single standalone binary generation without external runtime dependencies.

---

## 📅 Phase 3: High-Performance Runtime & Concurrency Engine
- [ ] M:N Work-Stealing coroutine scheduler (`SF-Scheduler`).
- [ ] Generational low-latency concurrent mark-sweep garbage collector (`SF-GC`).
- [ ] Lock-free multi-producer multi-consumer channel queues (`flow<T>`).
- [ ] Native C/Rust FFI interoperability bridge (`SF-Interop`).

---

## 📅 Phase 4: SpeedFly UI Native Engine & WebAssembly Target
- [ ] Hardware-accelerated native rendering backend via Skia/Vulkan/DirectX.
- [ ] WebAssembly (WASM) compiler target with Canvas/WebGL output.
- [ ] Visual designer & Hot-Reload daemon (`sf run --watch`).
- [ ] Mobile bindings for Android NDK & iOS Swift/Objective-C runtime.

---

## 📅 Phase 5: Package Manager & Ecosystem Hub
- [ ] Decentralized dependency manager (`SpeedFly Pack - sfpm`).
- [ ] Official package registry (`sfpm.dev`).
- [ ] Cryptographic package signing and checksum verification.
- [ ] Language Server Protocol (LSP) implementation for VS Code, JetBrains, and Neovim.

---

**SpeedFly Language — Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.**
