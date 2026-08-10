# SpeedFly Programming Language — Standard Library
# Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.

import time
import math as py_math
import sys
import os
import json as py_json
import uuid
import hashlib
import secrets
import urllib.request
import urllib.parse
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading
from typing import Dict, Any, List, Optional, Callable, Tuple
from src.runtime import FlowChannel, SFInstance, SFClass

class SFModule:
    def __init__(self, name: str, members: Dict[str, Any]):
        self.name = name
        self.members = members

    def get_field(self, name: str) -> Any:
        if name in self.members:
            return self.members[name]
        raise AttributeError(f"Module '{self.name}' has no member '{name}'")

    def __repr__(self) -> str:
        return f"<module '{self.name}'>"

# --- Module: sf/io ---
def sf_io_print(*args):
    out = " ".join(str(a) for a in args)
    try:
        print(out)
    except UnicodeEncodeError:
        print(out.encode(sys.stdout.encoding or 'ascii', errors='replace').decode(sys.stdout.encoding or 'ascii'))
    try:
        sys.stdout.flush()
    except Exception:
        pass

def sf_io_println(*args):
    sf_io_print(*args)

def sf_io_read(prompt: str = "") -> str:
    return input(prompt)

def sf_io_read_file(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def sf_io_write_file(path: str, content: str):
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

io_module = SFModule("sf/io", {
    "print": sf_io_print,
    "println": sf_io_println,
    "read": sf_io_read,
    "readFile": sf_io_read_file,
    "writeFile": sf_io_write_file,
})

# --- Module: sf/math ---
math_module = SFModule("sf/math", {
    "PI": py_math.pi,
    "E": py_math.e,
    "sqrt": py_math.sqrt,
    "pow": py_math.pow,
    "sin": py_math.sin,
    "cos": py_math.cos,
    "tan": py_math.tan,
    "abs": abs,
    "floor": py_math.floor,
    "ceil": py_math.ceil,
    "round": round,
    "max": max,
    "min": min,
})

# --- Module: sf/time ---
def sf_time_sleep(seconds: float):
    time.sleep(seconds)

def sf_time_now() -> float:
    return time.time()

def sf_time_since(start: float) -> float:
    return time.time() - start

time_module = SFModule("sf/time", {
    "sleep": sf_time_sleep,
    "now": sf_time_now,
    "since": sf_time_since,
})

# --- Module: sf/json ---
def to_serializable(obj: Any) -> Any:
    if isinstance(obj, SFInstance):
        return {k: to_serializable(v) for k, v in obj.fields.items()}
    elif isinstance(obj, dict):
        return {k: to_serializable(v) for k, v in obj.items()}
    elif isinstance(obj, (list, tuple)):
        return [to_serializable(x) for x in obj]
    return obj

def sf_json_stringify(obj: Any, indent: Optional[int] = None) -> str:
    return py_json.dumps(to_serializable(obj), indent=indent, ensure_ascii=False)

def sf_json_parse(json_str: str) -> Any:
    return py_json.loads(json_str)

json_module = SFModule("sf/json", {
    "stringify": sf_json_stringify,
    "parse": sf_json_parse,
})

# --- Module: sf/crypto ---
def sf_crypto_sha256(text: str) -> str:
    return hashlib.sha256(str(text).encode('utf-8')).hexdigest()

def sf_crypto_md5(text: str) -> str:
    return hashlib.md5(str(text).encode('utf-8')).hexdigest()

def sf_crypto_token(length: int = 32) -> str:
    return secrets.token_hex(length // 2)

crypto_module = SFModule("sf/crypto", {
    "sha256": sf_crypto_sha256,
    "md5": sf_crypto_md5,
    "token": sf_crypto_token,
    "uuid": lambda: str(uuid.uuid4()),
})

# --- Module: sf/db ---
class SFCollection:
    def __init__(self, name: str):
        self.name = name
        self.documents: Dict[str, Dict[str, Any]] = {}
        self.lock = threading.Lock()

    def insert(self, doc: Dict[str, Any]) -> Dict[str, Any]:
        with self.lock:
            doc_copy = dict(to_serializable(doc))
            if "_id" not in doc_copy and "id" not in doc_copy:
                doc_copy["id"] = str(uuid.uuid4())
            doc_id = str(doc_copy.get("id") or doc_copy.get("_id"))
            self.documents[doc_id] = doc_copy
            return doc_copy

    def find(self, query: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        with self.lock:
            if not query:
                return list(self.documents.values())
            results = []
            for doc in self.documents.values():
                match = True
                for k, v in query.items():
                    if doc.get(k) != v:
                        match = False
                        break
                if match:
                    results.append(doc)
            return results

    def find_by_id(self, doc_id: str) -> Optional[Dict[str, Any]]:
        with self.lock:
            return self.documents.get(str(doc_id))

    def update(self, doc_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        with self.lock:
            doc_id = str(doc_id)
            if doc_id in self.documents:
                self.documents[doc_id].update(to_serializable(updates))
                return self.documents[doc_id]
            return None

    def delete(self, doc_id: str) -> bool:
        with self.lock:
            doc_id = str(doc_id)
            if doc_id in self.documents:
                del self.documents[doc_id]
                return True
            return False

    def count(self) -> int:
        with self.lock:
            return len(self.documents)

    def all(self) -> List[Dict[str, Any]]:
        return self.find()

    def clear(self):
        with self.lock:
            self.documents.clear()

class SFDatabaseEngine:
    def __init__(self):
        self.collections: Dict[str, SFCollection] = {}
        self.lock = threading.Lock()

    def collection(self, name: str) -> SFCollection:
        with self.lock:
            if name not in self.collections:
                self.collections[name] = SFCollection(name)
            return self.collections[name]

    def uuid(self) -> str:
        return str(uuid.uuid4())

db_engine = SFDatabaseEngine()
db_module = SFModule("sf/db", {
    "collection": db_engine.collection,
    "uuid": db_engine.uuid,
})

# --- Module: sf/http & sf/web ---
class SFRequest:
    def __init__(self, method: str = "GET", path: str = "/", headers: Optional[Dict[str, str]] = None, body: bytes = b"", params: Optional[Dict[str, str]] = None, query: Optional[Dict[str, str]] = None):
        self.method = method
        self.path = path
        self.headers = headers or {}
        self.raw_body = body
        self.params = params or {}
        self.query = query or {}
        self._parsed_json = None

    def json(self) -> Any:
        if self._parsed_json is None:
            if self.raw_body:
                self._parsed_json = py_json.loads(self.raw_body.decode('utf-8'))
            else:
                self._parsed_json = {}
        return self._parsed_json

    def text(self) -> str:
        return self.raw_body.decode('utf-8') if self.raw_body else ""

class SFResponse:
    def __init__(self):
        self.status_code = 200
        self.headers: Dict[str, str] = {"Content-Type": "application/json; charset=utf-8"}
        self.body_content: bytes = b""
        self.sent = False

    def status(self, code: int) -> 'SFResponse':
        self.status_code = code
        return self

    def header(self, key: str, value: str) -> 'SFResponse':
        self.headers[key] = value
        return self

    def json(self, data: Any) -> 'SFResponse':
        self.headers["Content-Type"] = "application/json; charset=utf-8"
        json_str = sf_json_stringify(data)
        self.body_content = json_str.encode('utf-8')
        self.sent = True
        return self

    def html(self, content: str) -> 'SFResponse':
        self.headers["Content-Type"] = "text/html; charset=utf-8"
        self.body_content = str(content).encode('utf-8')
        self.sent = True
        return self

    def text(self, content: str) -> 'SFResponse':
        self.headers["Content-Type"] = "text/plain; charset=utf-8"
        self.body_content = str(content).encode('utf-8')
        self.sent = True
        return self

    def send(self, content: Any) -> 'SFResponse':
        if isinstance(content, (dict, list, SFInstance)):
            return self.json(content)
        return self.text(str(content))

class SFHttpServerApp:
    def __init__(self):
        self.routes: Dict[str, Dict[str, Any]] = {
            "GET": {},
            "POST": {},
            "PUT": {},
            "DELETE": {},
            "PATCH": {},
        }
        self.middlewares: List[Callable] = []
        self.server: Optional[HTTPServer] = None
        self.is_running = False

    def use(self, middleware: Callable):
        self.middlewares.append(middleware)

    def get(self, path: str, handler: Callable):
        self.routes["GET"][path] = handler

    def post(self, path: str, handler: Callable):
        self.routes["POST"][path] = handler

    def put(self, path: str, handler: Callable):
        self.routes["PUT"][path] = handler

    def delete(self, path: str, handler: Callable):
        self.routes["DELETE"][path] = handler

    def patch(self, path: str, handler: Callable):
        self.routes["PATCH"][path] = handler

    def _match_route(self, method: str, req_path: str) -> Tuple[Optional[Callable], Dict[str, str]]:
        routes_for_method = self.routes.get(method, {})
        # Exact match
        if req_path in routes_for_method:
            return routes_for_method[req_path], {}

        # Parametric match: e.g. /api/users/:id
        req_parts = [p for p in req_path.split('/') if p]
        for route_pattern, handler in routes_for_method.items():
            pattern_parts = [p for p in route_pattern.split('/') if p]
            if len(pattern_parts) != len(req_parts):
                continue
            params = {}
            matched = True
            for pat, req_p in zip(pattern_parts, req_parts):
                if pat.startswith(':'):
                    params[pat[1:]] = urllib.parse.unquote(req_p)
                elif pat != req_p:
                    matched = False
                    break
            if matched:
                return handler, params

        return None, {}

    def handle_http_request(self, handler_instance, method: str):
        parsed_url = urllib.parse.urlparse(handler_instance.path)
        path = parsed_url.path
        query = dict(urllib.parse.parse_qsl(parsed_url.query))

        content_len = int(handler_instance.headers.get('Content-Length', 0))
        body = handler_instance.rfile.read(content_len) if content_len > 0 else b""
        headers = dict(handler_instance.headers)

        route_handler, params = self._match_route(method, path)
        req = SFRequest(method=method, path=path, headers=headers, body=body, params=params, query=query)
        res = SFResponse()

        # Execute middlewares
        for mw in self.middlewares:
            try:
                mw(req, res)
                if res.sent:
                    break
            except Exception as e:
                sf_io_println(f"[Middleware Error]: {e}")

        if not res.sent:
            if route_handler:
                try:
                    route_handler(req, res)
                except Exception as e:
                    sf_io_println(f"[HTTP Handler Error]: {e}")
                    import traceback
                    traceback.print_exc()
                    res.status(500).json({"error": "Internal Server Error", "detail": str(e)})
            else:
                res.status(404).json({"error": "Not Found", "path": path})

        # Send response
        handler_instance.send_response(res.status_code)
        for k, v in res.headers.items():
            handler_instance.send_header(k, v)
        handler_instance.send_header("Access-Control-Allow-Origin", "*")
        handler_instance.send_header("Access-Control-Allow-Headers", "*")
        handler_instance.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, PATCH, OPTIONS")
        handler_instance.end_headers()
        handler_instance.wfile.write(res.body_content)

    def listen(self, port: int = 8080, host: str = "0.0.0.0", block: bool = True):
        app_self = self

        class CustomHandler(BaseHTTPRequestHandler):
            def do_GET(self):
                app_self.handle_http_request(self, "GET")

            def do_POST(self):
                app_self.handle_http_request(self, "POST")

            def do_PUT(self):
                app_self.handle_http_request(self, "PUT")

            def do_DELETE(self):
                app_self.handle_http_request(self, "DELETE")

            def do_PATCH(self):
                app_self.handle_http_request(self, "PATCH")

            def do_OPTIONS(self):
                self.send_response(200)
                self.send_header("Access-Control-Allow-Origin", "*")
                self.send_header("Access-Control-Allow-Headers", "*")
                self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, PATCH, OPTIONS")
                self.end_headers()

            def log_message(self, format, *args):
                # Suppress default noisy stdlib logging
                pass

        self.server = HTTPServer((host, port), CustomHandler)
        self.is_running = True
        sf_io_println(f"⚡ SpeedFly Fullstack Server started at http://localhost:{port}")

        if block:
            try:
                self.server.serve_forever()
            except KeyboardInterrupt:
                sf_io_println("\n🛑 SpeedFly Server stopping...")
                self.server.server_close()
        else:
            t = threading.Thread(target=self.server.serve_forever, daemon=True)
            t.start()
            return t

    def stop(self):
        if self.server:
            self.server.shutdown()
            self.is_running = False

def sf_http_new() -> SFHttpServerApp:
    return SFHttpServerApp()

http_module = SFModule("sf/http", {
    "new": sf_http_new,
    "Server": SFHttpServerApp,
})

web_module = SFModule("sf/web", {
    "new": sf_http_new,
    "Server": SFHttpServerApp,
})

# --- Module: sf/ui ---
def sf_ui_render(element: Any, title: str = "SpeedFly App") -> str:
    from src.sf_ui import WebRenderer
    return WebRenderer.render_to_html(element, title=title)

ui_module = SFModule("sf/ui", {
    "render": sf_ui_render,
})

# --- Built-in Channel Constructor ---
def sf_flow_new(capacity: int = 0) -> FlowChannel:
    return FlowChannel(capacity=capacity)

BUILTIN_MODULES: Dict[str, SFModule] = {
    "sf/io": io_module,
    "io": io_module,
    "sf/math": math_module,
    "math": math_module,
    "sf/time": time_module,
    "time": time_module,
    "sf/json": json_module,
    "json": json_module,
    "sf/crypto": crypto_module,
    "crypto": crypto_module,
    "sf/db": db_module,
    "db": db_module,
    "sf/http": http_module,
    "http": http_module,
    "sf/web": web_module,
    "web": web_module,
    "sf/ui": ui_module,
    "ui": ui_module,
}
