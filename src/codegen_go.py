# SpeedFly Programming Language — Native Go-Backend Code Generator (sfc)
# Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.

import re
from typing import List, Dict, Any, Optional
from src.ast_nodes import (
    Program, ClassDecl, FieldDecl, FunctionDecl, ConstructorDecl, UIDecl, ComponentDecl,
    StateDecl, LifecycleHook, BlockStmt, VarDeclStmt, AssignmentStmt,
    IfStmt, WhileStmt, ForStmt, ForInStmt, ReturnStmt, WingStmt,
    FlowSendStmt, SparkStmt, ExprStmt, LiteralExpr, InterpolatedStringExpr,
    IdentifierExpr, BinaryExpr, UnaryExpr, FlowReceiveExpr, GlideExpr,
    CallExpr, MemberExpr, IndexExpr, ArrayExpr, MapExpr, StructInitExpr,
    UIElementExpr, ASTNode
)

class NativeGoCodegen:
    """SpeedFly AOT Native Code Generator targeting standalone machine executables."""

    def __init__(self):
        self.output_lines: List[str] = []
        self.indent_level = 0
        self.has_time = False
        self.has_http = False
        self.has_json = False
        self.has_sync = False
        self.has_db = False

    def emit(self, line: str = ""):
        if line:
            self.output_lines.append(("    " * self.indent_level) + line)
        else:
            self.output_lines.append("")

    def generate(self, program: Program) -> str:
        body_lines: List[str] = []
        classes = [d for d in program.declarations if isinstance(d, ClassDecl)]
        functions = [d for d in program.declarations if isinstance(d, FunctionDecl)]
        self.classes_dict = {cls.name: cls for cls in classes}

        # Scan for imported modules
        for imp in program.imports:
            if "time" in imp.path: self.has_time = True
            if "http" in imp.path or "web" in imp.path: self.has_http = True
            if "json" in imp.path: self.has_json = True
            if "db" in imp.path: self.has_db = True

        # Render Header
        self.output_lines.append("// SpeedFly Programming Language — Native Binary Executable")
        self.output_lines.append("// Compiled via SpeedFly Compiler (sfc)")
        self.output_lines.append("// Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.")
        self.output_lines.append("")
        self.output_lines.append("package main")
        self.output_lines.append("")
        self.output_lines.append("import (")
        self.output_lines.append('    "fmt"')
        self.output_lines.append('    "time"')
        self.output_lines.append('    "sync"')
        self.output_lines.append('    "encoding/json"')
        self.output_lines.append('    "net/http"')
        self.output_lines.append('    "math"')
        self.output_lines.append('    "strings"')
        self.output_lines.append(")")
        self.output_lines.append("")
        self.output_lines.append("// Suppress unused imports")
        self.output_lines.append("var (")
        self.output_lines.append("    _ = fmt.Sprintf")
        self.output_lines.append("    _ = time.Second")
        self.output_lines.append("    _ = sync.Mutex{}")
        self.output_lines.append("    _ = json.Marshal")
        self.output_lines.append("    _ = http.ListenAndServe")
        self.output_lines.append("    _ = math.Pi")
        self.output_lines.append('    _ = strings.Split("", "")')
        self.output_lines.append(")")
        self.output_lines.append("")

        # Helper runtime primitives
        self.output_lines.append(self._get_runtime_helpers())
        self.output_lines.append("")

        # Generate UI Components
        uis = [d for d in program.declarations if isinstance(d, (UIDecl, ComponentDecl))]
        for u in uis:
            self.generate_ui_component(u)

        # Generate Classes
        for cls in classes:
            self.generate_class(cls)

        # Generate Functions
        for fn in functions:
            if fn.name == "main":
                self.generate_main(fn, program.declarations)
            else:
                self.generate_function(fn)

        # If no explicit main function, wrap top-level statements
        if not any(fn.name == "main" for fn in functions):
            self.generate_main_fallback(program.declarations)

        return "\n".join(self.output_lines) + "\n"

    def generate_ui_component(self, u: Any):
        params_str = ", ".join(f"{p.name} interface{{}}" for p in getattr(u, 'params', []))
        self.emit(f"func {u.name}({params_str}) string {{")
        self.indent_level += 1
        for s in getattr(u, 'states', []):
            self.emit(f"{s.name} := {self.generate_expression(s.init_expr)}")
            self.emit(f"_ = {s.name}")
        if u.build_body:
            for s in u.build_body.statements:
                self.generate_statement(s)
        else:
            self.emit('return ""')
        self.indent_level -= 1
        self.emit("}")
        self.emit("")

    def _get_runtime_helpers(self) -> str:
        return """// --- SpeedFly Native Runtime Helpers (sfr) ---
var __sf_wg sync.WaitGroup

type SFMap = map[string]interface{}
type SFArray = []interface{}

// Flow channel constructor
func sf_flow_new(cap ...int) chan interface{} {
    if len(cap) > 0 && cap[0] > 0 {
        return make(chan interface{}, cap[0])
    }
    return make(chan interface{}, 100)
}

// Module io
type SFModuleIO struct{}
func (io SFModuleIO) Println(args ...interface{}) {
    fmt.Println(args...)
}
func (io SFModuleIO) Print(args ...interface{}) {
    fmt.Print(args...)
}
var io = SFModuleIO{}

// Module ui
type SFModuleUI struct{}
func (u SFModuleUI) Render(view interface{}, title ...string) string {
    t := "SpeedFly App"
    if len(title) > 0 { t = title[0] }
    return fmt.Sprintf(`<!DOCTYPE html><html><head><meta charset="utf-8"><title>%s</title><style>body{font-family:sans-serif;background:#0f172a;color:#f8fafc;display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0;}.sf-box{background:rgba(30,41,59,0.7);padding:30px;border-radius:20px;box-shadow:0 10px 40px rgba(0,0,0,0.5);}</style></head><body><div class="sf-box">%v</div></body></html>`, t, view)
}
func (u SFModuleUI) render(view interface{}, title ...string) string { return u.Render(view, title...) }
var ui = SFModuleUI{}
var ui_mod = ui

// UI Elements
func Column(children ...interface{}) string {
    var sb strings.Builder
    sb.WriteString("<div style='display:flex;flex-direction:column;gap:12px;align-items:center;'>")
    for _, c := range children { sb.WriteString(fmt.Sprint(c)) }
    sb.WriteString("</div>")
    return sb.String()
}
func Row(children ...interface{}) string {
    var sb strings.Builder
    sb.WriteString("<div style='display:flex;flex-direction:row;gap:12px;justify-content:center;'>")
    for _, c := range children { sb.WriteString(fmt.Sprint(c)) }
    sb.WriteString("</div>")
    return sb.String()
}
func Box(children ...interface{}) string {
    var sb strings.Builder
    sb.WriteString("<div style='background:rgba(15,23,42,0.6);padding:16px;border-radius:12px;border:1px solid rgba(255,255,255,0.1);margin:8px 0;'>")
    for _, c := range children { sb.WriteString(fmt.Sprint(c)) }
    sb.WriteString("</div>")
    return sb.String()
}
type SFTextObj struct { val string; isBold bool; isMuted bool }
func Text(content interface{}) *SFTextObj { return &SFTextObj{val: fmt.Sprint(content)} }
func (t *SFTextObj) Bold() *SFTextObj { t.isBold = true; return t }
func (t *SFTextObj) bold() *SFTextObj { return t.Bold() }
func (t *SFTextObj) Muted() *SFTextObj { t.isMuted = true; return t }
func (t *SFTextObj) muted() *SFTextObj { return t.Muted() }
func (t *SFTextObj) String() string {
    style := ""
    if t.isBold { style += "font-weight:bold;" }
    if t.isMuted { style += "color:#94a3b8;" }
    return fmt.Sprintf("<div style='%s'>%s</div>", style, t.val)
}
func Button(label interface{}) string {
    return fmt.Sprintf("<button style='background:linear-gradient(135deg,#0284c7,#6366f1);color:white;border:none;padding:10px 20px;border-radius:8px;cursor:pointer;font-weight:600;'>%v</button>", label)
}

// Module time
type SFModuleTime struct{}
func (t SFModuleTime) Sleep(seconds float64) {
    time.Sleep(time.Duration(seconds * float64(time.Second)))
}
func (t SFModuleTime) Now() float64 {
    return float64(time.Now().UnixNano()) / 1e9
}
func (t SFModuleTime) Since(start float64) float64 {
    return (float64(time.Now().UnixNano()) / 1e9) - start
}
var time_mod = SFModuleTime{}

// Module db
type SFDatabase struct {
    collections map[string]*SFCollection
    mu sync.Mutex
}
type SFCollection struct {
    name string
    docs map[string]SFMap
    mu sync.Mutex
}
func (c *SFCollection) Insert(doc SFMap) SFMap {
    c.mu.Lock()
    defer c.mu.Unlock()
    id := fmt.Sprintf("%d", time.Now().UnixNano())
    doc["id"] = id
    c.docs[id] = doc
    return doc
}
func (c *SFCollection) Count() int {
    c.mu.Lock()
    defer c.mu.Unlock()
    return len(c.docs)
}
func (c *SFCollection) All() []SFMap {
    c.mu.Lock()
    defer c.mu.Unlock()
    res := make([]SFMap, 0, len(c.docs))
    for _, d := range c.docs {
        res = append(res, d)
    }
    return res
}
func (c *SFCollection) FindById(id string) (SFMap, bool) {
    c.mu.Lock()
    defer c.mu.Unlock()
    d, ok := c.docs[id]
    return d, ok
}
func (c *SFCollection) Update(id string, updates SFMap) {
    c.mu.Lock()
    defer c.mu.Unlock()
    if d, ok := c.docs[id]; ok {
        for k, v := range updates {
            d[k] = v
        }
    }
}
func (c *SFCollection) insert(doc interface{}) SFMap {
    docMap := make(SFMap)
    bytes, _ := json.Marshal(doc)
    json.Unmarshal(bytes, &docMap)
    return c.Insert(docMap)
}
func (c *SFCollection) count() int { return c.Count() }
func (c *SFCollection) all() []SFMap { return c.All() }
func (c *SFCollection) find_by_id(id interface{}) interface{} {
    if id == nil { return nil }
    if d, ok := c.FindById(fmt.Sprint(id)); ok { return d }
    return nil
}
func (c *SFCollection) update(id interface{}, updates interface{}) {
    if id == nil { return }
    upMap := make(SFMap)
    bytes, _ := json.Marshal(updates)
    json.Unmarshal(bytes, &upMap)
    c.Update(fmt.Sprint(id), upMap)
}

var __global_db = &SFDatabase{collections: make(map[string]*SFCollection)}
func sf_db_collection(name string) *SFCollection {
    __global_db.mu.Lock()
    defer __global_db.mu.Unlock()
    if c, ok := __global_db.collections[name]; ok {
        return c
    }
    col := &SFCollection{name: name, docs: make(map[string]SFMap)}
    __global_db.collections[name] = col
    return col
}
func sf_db_uuid() string {
    return fmt.Sprintf("sf-%d", time.Now().UnixNano())
}
func sf_get(obj interface{}, key string) interface{} {
    if obj == nil { return nil }
    if m, ok := obj.(SFMap); ok { return m[key] }
    if m, ok := obj.(map[string]string); ok { return m[key] }
    if m, ok := obj.(map[string]interface{}); ok { return m[key] }
    return nil
}
func sf_index(obj interface{}, idx interface{}) interface{} {
    if obj == nil { return nil }
    if m, ok := obj.(SFMap); ok { return m[fmt.Sprint(idx)] }
    if m, ok := obj.(map[string]interface{}); ok { return m[fmt.Sprint(idx)] }
    if arr, ok := obj.(SFArray); ok {
        if i, ok := idx.(int); ok && i >= 0 && i < len(arr) { return arr[i] }
    }
    if arr, ok := obj.([]interface{}); ok {
        if i, ok := idx.(int); ok && i >= 0 && i < len(arr) { return arr[i] }
    }
    return nil
}
func sf_to_slice(v interface{}) []interface{} {
    if v == nil { return nil }
    if s, ok := v.([]interface{}); ok { return s }
    if s, ok := v.([]SFMap); ok {
        res := make([]interface{}, len(s))
        for i, item := range s { res[i] = item }
        return res
    }
    return nil
}
func sf_str(v interface{}) string {
    if v == nil { return "" }
    return fmt.Sprintf("%v", v)
}
func sf_float(v interface{}) float64 {
    if v == nil { return 0 }
    if f, ok := v.(float64); ok { return f }
    if i, ok := v.(int); ok { return float64(i) }
    var f float64
    fmt.Sscanf(fmt.Sprint(v), "%f", &f)
    return f
}
func sf_int(v interface{}) int {
    if v == nil { return 0 }
    if i, ok := v.(int); ok { return i }
    if f, ok := v.(float64); ok { return int(f) }
    var i int
    fmt.Sscanf(fmt.Sprint(v), "%d", &i)
    return i
}

// Module json
type SFModuleJSON struct{}
func (j SFModuleJSON) Stringify(v interface{}) string {
    bytes, _ := json.Marshal(v)
    return string(bytes)
}
func (j SFModuleJSON) Parse(s string) interface{} {
    var v interface{}
    json.Unmarshal([]byte(s), &v)
    return v
}
var json_mod = SFModuleJSON{}

// Module http
type SFHttpApp struct {
    routes map[string]map[string]func(req *SFHttpRequest, res *SFHttpResponse)
    middlewares []func(req *SFHttpRequest, res *SFHttpResponse)
}
type SFHttpRequest struct {
    method string
    path string
    params map[string]string
    body string
}
func (r *SFHttpRequest) json() SFMap {
    var m SFMap
    json.Unmarshal([]byte(r.body), &m)
    return m
}
func (r *SFHttpRequest) Json() SFMap { return r.json() }
func (r *SFHttpRequest) Method() string { return r.method }
func (r *SFHttpRequest) Path() string { return r.path }

type SFHttpResponse struct {
    w http.ResponseWriter
    StatusCode int
    Headers map[string]string
    Sent bool
}
func (res *SFHttpResponse) status(code int) *SFHttpResponse {
    res.StatusCode = code
    return res
}
func (res *SFHttpResponse) Status(code int) *SFHttpResponse { return res.status(code) }

func (res *SFHttpResponse) json(data interface{}) *SFHttpResponse {
    res.w.Header().Set("Content-Type", "application/json")
    res.w.WriteHeader(res.StatusCode)
    bytes, _ := json.Marshal(data)
    res.w.Write(bytes)
    res.Sent = true
    return res
}
func (res *SFHttpResponse) Json(data interface{}) *SFHttpResponse { return res.json(data) }

func (res *SFHttpResponse) html(content string) *SFHttpResponse {
    res.w.Header().Set("Content-Type", "text/html; charset=utf-8")
    res.w.WriteHeader(res.StatusCode)
    res.w.Write([]byte(content))
    res.Sent = true
    return res
}
func (res *SFHttpResponse) Html(content string) *SFHttpResponse { return res.html(content) }

func sf_http_new() *SFHttpApp {
    return &SFHttpApp{
        routes: map[string]map[string]func(*SFHttpRequest, *SFHttpResponse){
            "GET": {}, "POST": {}, "PUT": {}, "DELETE": {},
        },
    }
}
func (app *SFHttpApp) use(mw func(*SFHttpRequest, *SFHttpResponse)) {
    app.middlewares = append(app.middlewares, mw)
}
func (app *SFHttpApp) Use(mw func(*SFHttpRequest, *SFHttpResponse)) { app.use(mw) }

func (app *SFHttpApp) get(path string, h func(*SFHttpRequest, *SFHttpResponse)) {
    app.routes["GET"][path] = h
}
func (app *SFHttpApp) Get(path string, h func(*SFHttpRequest, *SFHttpResponse)) { app.get(path, h) }

func (app *SFHttpApp) post(path string, h func(*SFHttpRequest, *SFHttpResponse)) {
    app.routes["POST"][path] = h
}
func (app *SFHttpApp) Post(path string, h func(*SFHttpRequest, *SFHttpResponse)) { app.post(path, h) }

func (app *SFHttpApp) listen(port int) { app.Listen(port) }
func (app *SFHttpApp) Listen(port int) {
    server := &http.Server{
        Addr: fmt.Sprintf(":%d", port),
        Handler: http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
            req := &SFHttpRequest{method: r.Method, path: r.URL.Path, params: make(map[string]string)}
            res := &SFHttpResponse{w: w, StatusCode: 200, Headers: make(map[string]string)}
            for _, mw := range app.middlewares {
                mw(req, res)
                if res.Sent { return }
            }
            if handler, ok := app.routes[r.Method][r.URL.Path]; ok {
                handler(req, res)
            } else {
                res.status(404).json(map[string]string{"error": "Not Found"})
            }
        }),
    }
    fmt.Printf("⚡ [SpeedFly Native Server] Listening on http://localhost:%d\\n", port)
    server.ListenAndServe()
}"""

    def generate_class(self, cls: ClassDecl):
        # Generate Struct
        self.emit(f"type {cls.name} struct {{")
        self.indent_level += 1
        for field in cls.fields:
            go_type = self._map_type(field.type_annotation)
            self.emit(f"{field.name} {go_type}")
        self.indent_level -= 1
        self.emit("}")
        self.emit("")

        # Constructor
        if cls.constructor:
            self.current_class_fields = set()
            params_str = ", ".join(f"{p.name} {self._map_type(p.type_annotation)}" for p in cls.constructor.params)
            self.emit(f"func {cls.name}_New({params_str}) *{cls.name} {{")
            self.indent_level += 1
            for stmt in cls.constructor.body.statements:
                self.generate_statement(stmt)
            self.indent_level -= 1
            self.emit("}")
            self.emit("")

        # Methods
        class_fields = {f.name for f in cls.fields}
        for m in cls.methods:
            param_names = {p.name for p in m.params}
            self.current_class_fields = class_fields - param_names
            params_str = ", ".join(f"{p.name} {self._map_type(p.type_annotation)}" for p in m.params)
            ret_str = f" {self._map_type(m.return_type)}" if m.return_type else ""
            self.emit(f"func (this *{cls.name}) {m.name}({params_str}){ret_str} {{")
            self.indent_level += 1
            for stmt in m.body.statements:
                self.generate_statement(stmt)
            self.indent_level -= 1
            self.emit("}")
            self.emit("")
        self.current_class_fields = set()

    def generate_function(self, fn: FunctionDecl):
        params_str = ", ".join(f"{p.name} {self._map_type(p.type_annotation)}" for p in fn.params)
        ret_str = f" {self._map_type(fn.return_type)}" if fn.return_type else ""
        self.emit(f"func {fn.name}({params_str}){ret_str} {{")
        self.indent_level += 1
        for stmt in fn.body.statements:
            self.generate_statement(stmt)
        self.indent_level -= 1
        self.emit("}")
        self.emit("")

    def generate_main(self, fn: FunctionDecl, declarations: List[ASTNode]):
        self.emit("func main() {")
        self.indent_level += 1
        # Run top-level var decls
        for decl in declarations:
            if isinstance(decl, (VarDeclStmt, AssignmentStmt, ExprStmt)):
                self.generate_statement(decl)

        for stmt in fn.body.statements:
            self.generate_statement(stmt)

        self.emit("__sf_wg.Wait()")
        self.indent_level -= 1
        self.emit("}")
        self.emit("")

    def generate_main_fallback(self, declarations: List[ASTNode]):
        self.emit("func main() {")
        self.indent_level += 1
        for decl in declarations:
            if isinstance(decl, (VarDeclStmt, AssignmentStmt, ExprStmt, WingStmt, IfStmt, WhileStmt, ForStmt, ForInStmt)):
                self.generate_statement(decl)
        self.emit("__sf_wg.Wait()")
        self.indent_level -= 1
        self.emit("}")
        self.emit("")

    def generate_statement(self, stmt: ASTNode):
        if isinstance(stmt, BlockStmt):
            self.emit("{")
            self.indent_level += 1
            for s in stmt.statements:
                self.generate_statement(s)
            self.indent_level -= 1
            self.emit("}")

        elif isinstance(stmt, VarDeclStmt):
            init_code = self.generate_expression(stmt.init_expr) if stmt.init_expr else "nil"
            self.emit(f"{stmt.name} := {init_code}")
            self.emit(f"_ = {stmt.name}")

        elif isinstance(stmt, AssignmentStmt):
            target_code = self.generate_expression(stmt.target)
            val_code = self.generate_expression(stmt.value)
            self.emit(f"{target_code} {stmt.op} {val_code}")

        elif isinstance(stmt, IfStmt):
            cond_code = self.generate_expression(stmt.condition)
            self.emit(f"if {cond_code} {{")
            self.indent_level += 1
            for s in stmt.then_branch.statements:
                self.generate_statement(s)
            self.indent_level -= 1
            if stmt.else_branch:
                self.emit("} else {")
                self.indent_level += 1
                if isinstance(stmt.else_branch, BlockStmt):
                    for s in stmt.else_branch.statements:
                        self.generate_statement(s)
                else:
                    self.generate_statement(stmt.else_branch)
                self.indent_level -= 1
            self.emit("}")

        elif isinstance(stmt, WhileStmt):
            cond_code = self.generate_expression(stmt.condition)
            self.emit(f"for {cond_code} {{")
            self.indent_level += 1
            for s in stmt.body.statements:
                self.generate_statement(s)
            self.indent_level -= 1
            self.emit("}")

        elif isinstance(stmt, ForStmt):
            # For classic
            init_str = ""
            if stmt.init and isinstance(stmt.init, VarDeclStmt):
                init_str = f"{stmt.init.name} := {self.generate_expression(stmt.init.init_expr)}"
            elif stmt.init and isinstance(stmt.init, AssignmentStmt):
                init_str = f"{self.generate_expression(stmt.init.target)} {stmt.init.op} {self.generate_expression(stmt.init.value)}"

            cond_str = self.generate_expression(stmt.condition) if stmt.condition else ""
            post_str = ""
            if stmt.post and isinstance(stmt.post, AssignmentStmt):
                post_str = f"{self.generate_expression(stmt.post.target)} {stmt.post.op} {self.generate_expression(stmt.post.value)}"

            self.emit(f"for {init_str}; {cond_str}; {post_str} {{")
            self.indent_level += 1
            for s in stmt.body.statements:
                self.generate_statement(s)
            self.indent_level -= 1
            self.emit("}")

        elif isinstance(stmt, ForInStmt):
            iter_str = self.generate_expression(stmt.iterable)
            item_var = stmt.item_name
            self.emit(f"for _, __sf_elem := range sf_to_slice({iter_str}) {{")
            self.indent_level += 1
            self.emit(f"{item_var} := __sf_elem")
            self.emit(f"_ = {item_var}")
            for s in stmt.body.statements:
                self.generate_statement(s)
            self.indent_level -= 1
            self.emit("}")

        elif isinstance(stmt, ReturnStmt):
            val_str = f" {self.generate_expression(stmt.value)}" if stmt.value else ""
            self.emit(f"return{val_str}")

        elif isinstance(stmt, WingStmt):
            # SpeedFly Wing maps directly to Go goroutine with waitgroup
            self.emit("__sf_wg.Add(1)")
            self.emit("go func() {")
            self.indent_level += 1
            self.emit("defer __sf_wg.Done()")
            for s in stmt.body.statements:
                self.generate_statement(s)
            self.indent_level -= 1
            self.emit("}()")

        elif isinstance(stmt, FlowSendStmt):
            target_str = self.generate_expression(stmt.target)
            val_str = self.generate_expression(stmt.value)
            self.emit(f"{target_str} <- {val_str}")

        elif isinstance(stmt, ExprStmt):
            expr_str = self.generate_expression(stmt.expr)
            self.emit(expr_str)

    def generate_expression(self, expr: Any) -> str:
        if expr is None:
            return "nil"

        if isinstance(expr, LiteralExpr):
            if expr.raw_type == "String":
                return f'"{expr.value}"'
            elif expr.raw_type == "Bool":
                return "true" if expr.value else "false"
            elif expr.raw_type == "Null":
                return "nil"
            elif expr.raw_type == "Float":
                return f"{float(expr.value)}"
            return str(expr.value)

        if isinstance(expr, IdentifierExpr):
            if expr.name == "time": return "time_mod"
            if expr.name == "json": return "json_mod"
            if expr.name == "flow": return "sf_flow_new"
            if hasattr(self, 'current_class_fields') and expr.name in self.current_class_fields:
                return f"this.{expr.name}"
            return expr.name

        if isinstance(expr, InterpolatedStringExpr):
            # String interpolation maps to fmt.Sprintf
            format_parts = []
            arg_parts = []
            for is_expr, part in expr.parts:
                if is_expr:
                    format_parts.append("%v")
                    arg_parts.append(self.generate_expression(part))
                else:
                    format_parts.append(part.replace("%", "%%").replace('"', '\\"').replace("\n", "\\n"))
            fmt_str = "".join(format_parts)
            args_str = ", ".join(arg_parts)
            if arg_parts:
                return f'fmt.Sprintf("{fmt_str}", {args_str})'
            return f'"{fmt_str}"'

        if isinstance(expr, BinaryExpr):
            left_str = self.generate_expression(expr.left)
            right_str = self.generate_expression(expr.right)
            return f"({left_str} {expr.op} {right_str})"

        if isinstance(expr, UnaryExpr):
            op_str = expr.op
            val_str = self.generate_expression(expr.operand)
            return f"({op_str}{val_str})"

        if isinstance(expr, FlowReceiveExpr):
            ch_str = self.generate_expression(expr.channel)
            return f"(<-{ch_str})"

        if isinstance(expr, CallExpr):
            # Constructor call: Robot.new(...) -> Robot_New(...)
            if isinstance(expr.callee, MemberExpr):
                if expr.callee.member == "new":
                    obj_str = self.generate_expression(expr.callee.object)
                    if obj_str in ("flow", "sf_flow_new"):
                        args_str = ", ".join(self.generate_expression(a) if not isinstance(a, tuple) else self.generate_expression(a[1]) for a in expr.arguments)
                        return f"sf_flow_new({args_str})"
                    elif obj_str in ("http", "web"):
                        args_str = ", ".join(self.generate_expression(a) if not isinstance(a, tuple) else self.generate_expression(a[1]) for a in expr.arguments)
                        return f"sf_http_new({args_str})"
                    elif hasattr(self, 'classes_dict') and obj_str in self.classes_dict:
                        cls_def = self.classes_dict[obj_str]
                        typed_args = []
                        for i, a in enumerate(expr.arguments):
                            arg_val = a if not isinstance(a, tuple) else a[1]
                            arg_code = self.generate_expression(arg_val)
                            p_type = cls_def.constructor.params[i].type_annotation if cls_def.constructor and i < len(cls_def.constructor.params) else None
                            if p_type == "String":
                                typed_args.append(f"sf_str({arg_code})")
                            elif p_type == "Float":
                                typed_args.append(f"sf_float({arg_code})")
                            elif p_type == "Int":
                                typed_args.append(f"sf_int({arg_code})")
                            else:
                                typed_args.append(arg_code)
                        args_str = ", ".join(typed_args)
                        return f"{obj_str}_New({args_str})"
                    else:
                        args_str = ", ".join(self.generate_expression(a) if not isinstance(a, tuple) else self.generate_expression(a[1]) for a in expr.arguments)
                        return f"{obj_str}_New({args_str})"
                elif expr.callee.member == "collection":
                    arg = self.generate_expression(expr.arguments[0])
                    return f"sf_db_collection({arg})"
                elif expr.callee.member == "uuid":
                    return "sf_db_uuid()"
                elif expr.callee.member == "stringify":
                    arg = self.generate_expression(expr.arguments[0])
                    return f"json_mod.Stringify({arg})"
                elif expr.callee.member == "parse":
                    arg = self.generate_expression(expr.arguments[0])
                    return f"json_mod.Parse({arg})"
                elif expr.callee.member == "println":
                    obj_str = self.generate_expression(expr.callee.object)
                    args_str = ", ".join(self.generate_expression(a) if not isinstance(a, tuple) else self.generate_expression(a[1]) for a in expr.arguments)
                    return f"fmt.Println({args_str})"
                elif expr.callee.member == "print":
                    obj_str = self.generate_expression(expr.callee.object)
                    args_str = ", ".join(self.generate_expression(a) if not isinstance(a, tuple) else self.generate_expression(a[1]) for a in expr.arguments)
                    return f"fmt.Print({args_str})"
                elif expr.callee.member == "sleep":
                    args_str = ", ".join(self.generate_expression(a) if not isinstance(a, tuple) else self.generate_expression(a[1]) for a in expr.arguments)
                    return f"time_mod.Sleep(float64({args_str}))"
                elif expr.callee.member == "now":
                    return "time_mod.Now()"
                elif expr.callee.member == "since":
                    arg = self.generate_expression(expr.arguments[0])
                    return f"time_mod.Since({arg})"
                else:
                    obj_str = self.generate_expression(expr.callee.object)
                    args_str = ", ".join(self.generate_expression(a) if not isinstance(a, tuple) else self.generate_expression(a[1]) for a in expr.arguments)
                    return f"{obj_str}.{expr.callee.member}({args_str})"

            callee_str = self.generate_expression(expr.callee)
            args_str = ", ".join(self.generate_expression(a) if not isinstance(a, tuple) else self.generate_expression(a[1]) for a in expr.arguments)
            return f"{callee_str}({args_str})"

        if isinstance(expr, MemberExpr):
            obj_str = self.generate_expression(expr.object)
            if obj_str == "time": return f"time_mod.{expr.member}"
            if obj_str == "json": return f"json_mod.{expr.member}"
            if obj_str == "io": return f"io.{expr.member}"
            if obj_str in ("ui", "ui_mod"): return f"ui_mod.{expr.member}"
            if obj_str in ("req", "req.params"):
                if expr.member in ("method", "Method"): return "req.method"
                if expr.member in ("path", "Path"): return "req.path"
                if expr.member in ("params", "Params"): return "req.params"
            if obj_str == "req.params":
                return f'req.params["{expr.member}"]'
            return f'sf_get({obj_str}, "{expr.member}")'

        if isinstance(expr, UIElementExpr):
            children_str = ", ".join(self.generate_expression(c) for c in expr.children)
            return f"{expr.element_name}({children_str})"

        if isinstance(expr, StructInitExpr):
            fields_to_emit = dict(expr.fields)
            if hasattr(self, 'classes_dict') and expr.type_name in self.classes_dict:
                cls_def = self.classes_dict[expr.type_name]
                for f in cls_def.fields:
                    if f.name not in fields_to_emit and f.init_expr is not None:
                        fields_to_emit[f.name] = f.init_expr

            fields_str = ", ".join(f"{k}: {self.generate_expression(v)}" for k, v in fields_to_emit.items())
            return f"&{expr.type_name}{{{fields_str}}}"

        if isinstance(expr, MapExpr):
            entries = []
            for k, v in expr.entries:
                k_code = self.generate_expression(k)
                v_code = self.generate_expression(v)
                entries.append(f"{k_code}: {v_code}")
            entries_str = ", ".join(entries)
            return f"SFMap{{{entries_str}}}"

        if isinstance(expr, ArrayExpr):
            elems = [self.generate_expression(e) for e in expr.elements]
            elems_str = ", ".join(elems)
            return f"SFArray{{{elems_str}}}"

        if isinstance(expr, IndexExpr):
            obj_str = self.generate_expression(expr.object)
            idx_str = self.generate_expression(expr.index)
            return f"sf_index({obj_str}, {idx_str})"

        if isinstance(expr, FunctionDecl):
            # Anonymous closure function
            params = []
            for p in expr.params:
                if p.name == "req":
                    params.append(f"{p.name} *SFHttpRequest")
                elif p.name == "res":
                    params.append(f"{p.name} *SFHttpResponse")
                else:
                    params.append(f"{p.name} interface{{}}")
            params_str = ", ".join(params)
            closure_body = "\n".join(("    " * (self.indent_level + 1)) + self._gen_stmt_str(s) for s in expr.body.statements)
            return f"func({params_str}) {{\n{closure_body}\n" + ("    " * self.indent_level) + "}"

        return "nil"

    def _gen_stmt_str(self, stmt: ASTNode) -> str:
        if isinstance(stmt, ReturnStmt):
            return f"return {self.generate_expression(stmt.value)}" if stmt.value else "return"
        elif isinstance(stmt, ExprStmt):
            return self.generate_expression(stmt.expr)
        elif isinstance(stmt, VarDeclStmt):
            return f"{stmt.name} := {self.generate_expression(stmt.init_expr)}\n" + ("    " * (self.indent_level + 1)) + f"_ = {stmt.name}"
        elif isinstance(stmt, AssignmentStmt):
            return f"{self.generate_expression(stmt.target)} {stmt.op} {self.generate_expression(stmt.value)}"
        elif isinstance(stmt, WingStmt):
            wing_lines = ["__sf_wg.Add(1)", "go func() {", "    defer __sf_wg.Done()"]
            for s in stmt.body.statements:
                wing_lines.append("    " + self._gen_stmt_str(s))
            wing_lines.append("}()")
            return ("\n" + ("    " * (self.indent_level + 1))).join(wing_lines)
        elif isinstance(stmt, IfStmt):
            cond_str = self.generate_expression(stmt.condition)
            then_stmts = "\n".join(("    " * (self.indent_level + 2)) + self._gen_stmt_str(s) for s in stmt.then_branch.statements)
            res_if = f"if {cond_str} {{\n{then_stmts}\n" + ("    " * (self.indent_level + 1)) + "}"
            if stmt.else_branch:
                if isinstance(stmt.else_branch, BlockStmt):
                    else_stmts = "\n".join(("    " * (self.indent_level + 2)) + self._gen_stmt_str(s) for s in stmt.else_branch.statements)
                    res_if += f" else {{\n{else_stmts}\n" + ("    " * (self.indent_level + 1)) + "}"
            return res_if
        return ""

    def _map_type(self, type_str: Optional[str]) -> str:
        if not type_str: return "interface{}"
        if type_str == "Int": return "int"
        if type_str == "Float": return "float64"
        if type_str == "String": return "string"
        if type_str == "Bool": return "bool"
        if type_str == "Void": return ""
        if type_str.startswith("flow<") or type_str == "flow":
            return "chan interface{}"
        return f"*{type_str}"
