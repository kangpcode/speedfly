# SpeedFly Programming Language 🚀

**"Fly Fast. Build Simple. Scale Everywhere."**

**Copyright © kangpcode (Dhafa Nazula Permadi) — All rights reserved.**

---

## ⚡ Overview

**SpeedFly** is a modern general-purpose, fullstack programming language combining the structured object-oriented power of **Java** (Spring-style architecture, Controllers, Models/Repositories, strong typing) with the simplicity, lightning-fast compilation, and lightweight concurrency of **Go** (M:N coroutine `wing` threads, non-blocking HTTP engine, single binary deployment). It delivers an all-in-one developer ecosystem including compiler, runtime, package manager, standard fullstack library (`sf/http`, `sf/db`, `sf/json`, `sf/ui`), and a native declarative cross-platform UI framework.

```speedfly
package main

import "sf/http"
import "sf/json"
import "sf/db"
import "sf/ui"
import "sf/io"

component Dashboard(total: Int) {
    build() -> Element {
        return Column {
            Text("🚀 SpeedFly Enterprise Fullstack Dashboard").bold()
            Box { Text("Active Records: ${total}") }
            Button("Refresh Data")
        }
    }
}

func main() {
    let app = http.new()
    let db_store = db.collection("orders")

    // SSR Web Route
    app.get("/", func(req, res) {
        let view = Dashboard(db_store.count())
        res.html(ui.render(view, "Dashboard"))
    })

    // REST API Endpoint
    app.get("/api/orders", func(req, res) {
        res.json({"total": db_store.count(), "orders": db_store.all()})
    })

    io.println("🚀 SpeedFly Server running on http://localhost:8080")
    app.listen(8080)
}
```

---

## 🌟 Key Features

1. **Java Enterprise Power + Go Concurrency:** Clean OOP architecture with lightweight `wing` threads.
2. **Built-in Fullstack Web Engine (`sf/http`, `sf/web`):** High performance router, middleware, JSON body parsing, and request/response lifecycle.
3. **Integrated Model & Database Layer (`sf/db`):** High-speed document/KV collections, querying, UUID generation, and CRUD operations.
4. **SpeedFly UI (SFUI) & SSR:** Server-Side Rendering & Reactive client-side components with modern glassmorphism design.
5. **First-Class Concurrency:** Lightweight coroutine threads (`wing`) and typed FIFO communication channels (`flow<T>`).
6. **Batteries Included (`sf` CLI):** Unified tooling for project management, compilation, formatting, linting, testing, and documentation generation.

---

## 🛠️ Official SpeedFly CLI (`sf` / `sf.exe`)

SpeedFly provides an enterprise-grade build system combining the lifecycle reliability of **Maven/Gradle** with the speed of **Go**:

| Command | Lifecycle Phase | Description |
|---|---|---|
| `sf new <name>` | Scaffolding | Generate enterprise project structure (`sf.mod`, `src/`, `tests/`, `target/`) |
| `sf clean` | Clean | Clean build directories (`target/`, `dist/`, intermediate artifacts) |
| `sf compile [file]` | Compile | Perform syntax validation, AST analysis, and type checking |
| `sf test [dir]` | Test | Run automated unit test suite with full assertion verification |
| `sf package [file]` | Package | **Production Release** — Compile optimized native binary into `target/release/<name>.exe` |
| `sf run <file>` | Execute | Execute source code directly with fast runtime |
| `sf build <file> [-o]` | AOT Compile | Direct Ahead-of-Time native binary compilation (`sfc`) |
| `sf info` | Inspect | Inspect project metadata and dependencies from `sf.mod` |
| `sf fmt <file>` | Format | Automatic code formatter according to official style |
| `sf lint <file>` | Lint | Static analysis and linter |
| `sf doc <file>` | Document | Generate markdown API documentation |
| `sf ui <file>` | UI Render | Render declarative UI trees to Terminal or Web |

---

## 🏗️ Enterprise Build Lifecycle (Maven & Go Style)

SpeedFly projects follow standard enterprise layout conventions:

```
my_enterprise_app/
├── sf.mod              # Enterprise Project Manifest & Dependencies
├── src/
│   └── main.sf         # Application Entrypoint
├── tests/
│   └── test_main.sf    # Unit Tests
└── target/
    └── release/
        └── main.exe    # Standalone Native Release Binary
```

### Typical Workflow:
```powershell
# 1. Create a new enterprise project
.\sf.exe new myapp
cd myapp

# 2. Validate and compile
..\sf.exe compile src\main.sf

# 3. Run automated tests
..\sf.exe test

# 4. Package for production release (target/release/main.exe)
..\sf.exe package src\main.sf

# 5. Run the native release binary anywhere
.\target\release\main.exe

# 6. Clean build targets
..\sf.exe clean
```

---

## 📁 Repository Structure

```
speedfly/
├── AGENTS.md                   # Master Language Design Prompt
├── README.md                   # Project Overview & Usage
├── Benchmark.md                # Performance Benchmarks & Comparison Charts (vs Java, Go, Node, Python)
├── sf                          # Unix CLI Launcher
├── sf.bat                      # Windows CLI Launcher
├── sf.exe                      # Standalone Native CLI Binary
├── docs/
│   ├── GRAMMAR.md              # Formal EBNF Grammar Specification
│   ├── COMPILER_DESIGN.md      # Compiler Pipeline & LLVM IR Codegen Design
│   ├── SFUI_API.md             # SpeedFly UI Framework Specification
│   ├── FULLSTACK_GUIDE.md      # Enterprise Fullstack Web & Microservice Guide
│   └── ROADMAP.md              # 5-Phase Development Roadmap
├── src/
│   ├── token_types.py          # Token & keyword definitions (wing, flow, etc.)
│   ├── lexer.py                # Lexer with string interpolation (${expr})
│   ├── ast_nodes.py            # AST Node hierarchy
│   ├── parser.py               # Recursive descent parser
│   ├── semantic.py             # Semantic analyzer & scope resolution
│   ├── runtime.py              # Scheduler, Wings & Flow channels
│   ├── interpreter.py          # OOP runtime execution engine
│   ├── compiler.py             # AOT Native Compiler Orchestrator (sfc)
│   ├── codegen_go.py           # High-Performance Native Code Generator
│   ├── stdlib.py               # Standard Library (sf/http, sf/db, sf/json, sf/ui, sf/io, sf/time, sf/math)
│   ├── sf_ui.py                # Declarative UI Engine & Multi-target renderer
│   ├── formatter.py            # Code Formatter (sf fmt)
│   ├── docgen.py               # Documentation Generator (sf doc)
│   └── cli.py                  # Unified CLI Entrypoint
├── examples/
│   ├── hello.sf                # Hello World
│   ├── fibonacci.sf            # Recursive Fibonacci Benchmark
│   ├── oop_robot.sf            # OOP Robot with Wings
│   ├── concurrency.sf          # Multi-worker Wing & Flow demo
│   ├── ui_counter.sf           # SpeedFly UI Reactive Counter
│   ├── api_server.sf           # High-Throughput REST API Microservice
│   └── fullstack_app.sf        # Fullstack Web App (SSR Web + REST API)
└── tests/                      # 21 Automated Unit & Integration Tests (100% Passing)
```

---

## 🚀 Quickstart

### 1. Run Examples
```powershell
# Windows
.\sf.bat run examples\hello.sf
.\sf.bat run examples\fibonacci.sf
.\sf.bat run examples\oop_robot.sf
.\sf.bat run examples\concurrency.sf
```

### 2. Format & Lint
```powershell
.\sf.bat fmt examples\oop_robot.sf
.\sf.bat lint examples\oop_robot.sf
```

### 3. Generate Documentation
```powershell
.\sf.bat doc examples\oop_robot.sf
```

### 4. Render UI
```powershell
.\sf.bat ui examples\ui_counter.sf --target terminal
.\sf.bat ui examples\ui_counter.sf --target web
```

### 5. Run Test Suite
```powershell
.\sf.bat test
```

---

## 📜 License & Copyright

```
SpeedFly Programming Language
Copyright (c) 2025–2026 kangpcode (Dhafa Nazula Permadi)
All rights reserved.

Created by kangpcode (Dhafa Nazula Permadi).
```
