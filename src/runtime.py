# SpeedFly Programming Language
# Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.

import threading
import queue
import time
from typing import Any, Dict, Optional, List, Callable

class FlowChannel:
    """SpeedFly Flow Channel (flow<T>) for lightweight Wing-to-Wing communication."""
    def __init__(self, capacity: int = 0):
        self.capacity = capacity
        self.queue: queue.Queue = queue.Queue(maxsize=capacity if capacity > 0 else 0)
        self.is_closed = False

    def send(self, value: Any):
        if self.is_closed:
            raise RuntimeError("Cannot send on a closed flow channel")
        self.queue.put(value)

    def recv(self, timeout: Optional[float] = None) -> Any:
        try:
            return self.queue.get(block=True, timeout=timeout)
        except queue.Empty:
            if self.is_closed:
                return None
            raise TimeoutError("Flow receive timed out")

    def close(self):
        self.is_closed = True

    def __repr__(self) -> str:
        return f"<flow capacity={self.capacity} size={self.queue.qsize()}>"

class WingScheduler:
    """SpeedFly Wing Scheduler (SF-Scheduler) managing lightweight concurrent tasks."""
    def __init__(self):
        self.active_threads: List[threading.Thread] = []
        self.lock = threading.Lock()

    def spawn(self, target: Callable[[], Any]) -> threading.Thread:
        t = threading.Thread(target=target, daemon=True)
        with self.lock:
            self.active_threads.append(t)
        t.start()
        return t

    def wait_all(self, timeout: float = 10.0):
        with self.lock:
            threads = list(self.active_threads)
        for t in threads:
            t.join(timeout=timeout)

class SFEnvironment:
    """Lexical environment for variables and symbol lookup."""
    def __init__(self, parent: Optional['SFEnvironment'] = None, name: str = "scope"):
        self.parent = parent
        self.name = name
        self.values: Dict[str, Any] = {}
        self.constants: Dict[str, bool] = {}

    def define(self, name: str, value: Any, is_let: bool = False):
        self.values[name] = value
        self.constants[name] = is_let

    def get(self, name: str) -> Any:
        if name in self.values:
            return self.values[name]
        if self.parent:
            return self.parent.get(name)
        raise NameError(f"Undefined identifier '{name}'")

    def assign(self, name: str, value: Any):
        if name in self.values:
            if self.constants.get(name, False):
                raise TypeError(f"Cannot reassign to immutable constant '{name}'")
            self.values[name] = value
            return
        if self.parent:
            self.parent.assign(name, value)
            return
        raise NameError(f"Undefined identifier '{name}' during assignment")

class SFClass:
    """SpeedFly Class definition at runtime."""
    def __init__(self, name: str, fields: Dict[str, Any], constructor: Optional[Any], methods: Dict[str, Any], parent: Optional['SFClass'] = None):
        self.name = name
        self.fields = fields # default field expressions / values
        self.constructor = constructor
        self.methods = methods
        self.parent = parent

    def instantiate(self, interpreter, args: List[Any], kwargs: Dict[str, Any]) -> 'SFInstance':
        instance = SFInstance(self)
        # Initialize default fields
        for f_name, (is_let, init_expr) in self.fields.items():
            if init_expr is not None:
                instance.fields[f_name] = interpreter.eval(init_expr, instance.env)
            else:
                instance.fields[f_name] = None
        return instance

    def find_method(self, name: str):
        if name in self.methods:
            return self.methods[name]
        if self.parent:
            return self.parent.find_method(name)
        return None

    def __repr__(self) -> str:
        return f"<class {self.name}>"

class SFInstance:
    """SpeedFly Object Instance."""
    def __init__(self, klass: SFClass):
        self.klass = klass
        self.fields: Dict[str, Any] = {}
        self.env = SFEnvironment(name=f"instance_{klass.name}")

    def get_field(self, name: str) -> Any:
        if name in self.fields:
            return self.fields[name]
        method = self.klass.find_method(name)
        if method:
            # Bind method to this instance
            return BoundMethod(self, method)
        raise AttributeError(f"Instance of '{self.klass.name}' has no property or method '{name}'")

    def set_field(self, name: str, value: Any):
        self.fields[name] = value

    def __repr__(self) -> str:
        fields_str = ", ".join(f"{k}: {v!r}" for k, v in self.fields.items())
        return f"{self.klass.name}{{ {fields_str} }}"

class SFClosure:
    """Callable closure wrapping a SpeedFly FunctionDecl with captured lexical environment."""
    def __init__(self, interpreter, fn_decl: Any, env: SFEnvironment):
        self.interpreter = interpreter
        self.fn_decl = fn_decl
        self.env = env

    def __call__(self, *args, **kwargs):
        # Convert any kwargs to args or pass directly
        return self.interpreter.call_function(self.fn_decl, list(args), self.env)

    def __repr__(self) -> str:
        name = self.fn_decl.name if getattr(self.fn_decl, 'name', None) else '<anonymous>'
        return f"<func {name}>"

class BoundMethod:
    def __init__(self, instance: SFInstance, method_decl: Any):
        self.instance = instance
        self.method_decl = method_decl

    def __repr__(self) -> str:
        return f"<bound method {self.method_decl.name} of {self.instance.klass.name}>"
