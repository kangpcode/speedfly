# SpeedFly UI (SFUI) Framework Specification & API Reference

**SpeedFly Language — Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.**

---

## 1. Introduction & Core Philosophy

**SpeedFly UI (SFUI)** is a modern declarative cross-platform UI framework built natively for the SpeedFly language. It combines the reactive elegance of Flutter and SwiftUI with the static typing and zero-overhead performance of SpeedFly native binaries.

Key Highlights:
- **Declarative Syntax:** Describe *what* the UI should look like based on state.
- **Three-Tier Architecture:** `UI View` -> `Component` -> `Element`.
- **SF-Diff Reconciliation:** High-performance diffing algorithm updating only modified elements.
- **Universal Multi-Target:** Renders to Native Desktop (Windows/macOS/Linux), Web (DOM/Canvas/WASM), Mobile, and Visual Terminal/CLI.

---

## 2. Core Hierarchy

```
+-------------------------------------------------------------------+
|                            UI Page / Screen                       |
|   (Top-level container declared with `ui PageName { ... }`)       |
+-------------------------------------------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|                        SpeedFly Component                         |
|   (Stateful / Stateless reusable building block declared with     |
|    `component Name(...) { ... }`)                                 |
+-------------------------------------------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|                         SpeedFly Element                          |
|   (Immutable virtual node: Text, Button, Box, Column, Row)        |
+-------------------------------------------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|                       SF-Render Engine Backend                    |
|   (Desktop Native Win32/Cocoa/GTK | Web DOM/Canvas | Terminal ANSI)|
+-------------------------------------------------------------------+
```

---

## 3. Built-In Element API Reference

### 3.1 Layout Elements
- `Column(children: [Element], spacing: Int = 0, align: String = "center")`
  - Vertical stacking layout.
- `Row(children: [Element], spacing: Int = 0, align: String = "center")`
  - Horizontal linear layout.
- `Box(children: [Element], padding: Int = 0, background: String = "", border: String = "")`
  - Container with styling, padding, and borders.
- `Spacer()`
  - Flexible space consumer.

### 3.2 Visual & Input Elements
- `Text(content: String)`
  - Methods: `.bold()`, `.italic()`, `.color(color: String)`, `.size(size: Int)`, `.muted()`
- `Button(label: String, onClick: func())`
  - Clickable interactive action button.
- `Input(placeholder: String, value: String, onChange: func(String))`
  - Text input field.
- `Image(src: String, width: Int, height: Int)`
  - Image renderer.

---

## 4. State Management & Lifecycle

### 4.1 State Declaration (`@state`)
Decorate reactive mutable variables within components using `@state`:
```speedfly
component Counter() {
    @state var count: Int = 0

    build() -> Element {
        return Column {
            Text("Nilai: ${count}").bold()
            Row {
                Button("+ Tambah") {
                    count = count + 1
                }
                Button("- Kurang") {
                    count = count - 1
                }
            }
        }
    }
}
```

### 4.2 Component Lifecycle Hooks
- `onMount()`: Invoked immediately after the element is attached to the active tree.
- `onUpdate()`: Invoked when reactive state changes trigger a re-render.
- `onUnmount()`: Invoked prior to element destruction for cleanup.

---

## 5. Event Handling (`spark`)
Event listeners and async handlers can be bound seamlessly:
```speedfly
component Fetcher() {
    @state var data: String = "Loading..."

    onMount {
        wing {
            // Background load
            let result = "Data loaded successfully!"
            data = result
        }
    }

    build() -> Element {
        return Box {
            Text(data)
        }
    }
}
```

---

**SpeedFly Language — Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.**
