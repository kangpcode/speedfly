# SpeedFly Fullstack Web & Enterprise Architecture Guide

**SpeedFly Language — Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.**

---

## 🌐 1. Overview: The Best of Java + The Best of Go

SpeedFly combines the **enterprise OOP structure of Java** (Spring-style architecture, Controllers, Services, Models/Repositories, strong typing) with the **high-performance simplicity of Go** (lightweight goroutine-like `wing` threads, fast HTTP engine, single binary deployment, minimal boilerplate).

```
+-------------------------------------------------------------------------+
|                        SpeedFly Fullstack Engine                        |
+------------------------------------+------------------------------------+
|   Java-like Enterprise Backend     |      Go-like Concurrency & Perf    |
| - MVC & Controller Architecture    | - Non-blocking M:N Wing Threads   |
| - Repository & ORM Data Layer      | - Lightning fast 'sf/http' server |
| - Middleware Pipelines             | - Zero-VM single native binary    |
+------------------------------------+------------------------------------+
|                     SpeedFly UI (SFUI) Web Tier                         |
| - Server-Side Rendering (SSR) & Reactive Client-Side Hydration          |
| - Glassmorphism & Modern UI Design Systems                              |
+-------------------------------------------------------------------------+
```

---

## 🛠️ 2. Built-in Fullstack Modules

### 2.1 `sf/http` — High Performance Web Server
```speedfly
package main

import "sf/http"
import "sf/json"
import "sf/io"

func main() {
    let app = http.new()

    // Middleware: Logging & Security Headers
    app.use(func(req, res) {
        io.println("[HTTP ${req.method}] ${req.path}")
    })

    // REST Endpoints
    app.get("/api/health", func(req, res) {
        res.json({"status": "ok", "uptime": "99.99%"})
    })

    app.post("/api/users", func(req, res) {
        let body = req.json()
        io.println("Created user: ${body}")
        res.status(201).json({"message": "User created successfully", "data": body})
    })

    // Start Server
    io.println("🚀 SpeedFly Server running on http://localhost:8080")
    app.listen(8080)
}
```

### 2.2 `sf/db` — Integrated Model & Database Engine
```speedfly
import "sf/db"

class User {
    var id: String
    var name: String
    var email: String

    func new(name: String, email: String) -> User {
        return User{ id: db.uuid(), name: name, email: email }
    }
}

// In-memory or persistent repository
let users_db = db.collection("users")
users_db.insert({"name": "Dhafa", "role": "Architect"})
let results = users_db.find({"role": "Architect"})
```

### 2.3 `sf/json` — Native Fast JSON Serialization
- `json.stringify(data)`: Serializes SpeedFly objects, maps, arrays to JSON.
- `json.parse(json_str)`: Deserializes JSON string into native SpeedFly structures.

---

## 🎨 3. Fullstack Reactive UI & SSR (`SFUI`)

SpeedFly seamlessly renders declarative UI components on the server (SSR) and delivers them with interactive client-side responsiveness:

```speedfly
import "sf/http"
import "sf/ui"

component Dashboard(totalUsers: Int, revenue: Float) {
    build() -> Element {
        return Column {
            Text("🚀 SpeedFly Enterprise Dashboard").bold()
            Row {
                Box { Text("Total Users: ${totalUsers}") }
                Box { Text("Revenue: $${revenue}") }
            }
            Button("Refresh Data")
        }
    }
}

func main() {
    let app = http.new()
    
    app.get("/", func(req, res) {
        let page = Dashboard(1420, 98500.50)
        res.html(ui.render(page))
    })

    app.listen(3000)
}
```

---

## ⚡ 4. Concurrency with Background Workers

Handle millions of concurrent requests while executing heavy background tasks in isolated `wing` threads:

```speedfly
app.post("/api/process-payment", func(req, res) {
    let paymentData = req.json()

    // Immediate HTTP response
    res.json({"status": "accepted", "message": "Processing in background"})

    // Background processing without blocking HTTP server
    wing {
        // Heavy email / external banking API call
        time.sleep(2.0)
        io.println("✅ Payment processed for order #${paymentData.order_id}")
    }
})
```

---

**SpeedFly Language — Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.**
