# SpeedFly Programming Language
# Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.

import sys
import threading
from typing import Any, Dict, List, Optional, Tuple
from src.ast_nodes import (
    Program, ClassDecl, FieldDecl, FunctionDecl, ConstructorDecl, UIDecl, ComponentDecl,
    StateDecl, LifecycleHook, BlockStmt, VarDeclStmt, AssignmentStmt,
    IfStmt, WhileStmt, ForStmt, ForInStmt, ReturnStmt, WingStmt,
    FlowSendStmt, SparkStmt, ExprStmt, LiteralExpr, InterpolatedStringExpr,
    IdentifierExpr, BinaryExpr, UnaryExpr, FlowReceiveExpr, GlideExpr,
    CallExpr, MemberExpr, IndexExpr, ArrayExpr, MapExpr, StructInitExpr,
    UIElementExpr, ASTNode
)
from src.runtime import SFEnvironment, SFClass, SFInstance, BoundMethod, WingScheduler, FlowChannel
from src.stdlib import BUILTIN_MODULES, sf_flow_new

class ReturnSignal(Exception):
    def __init__(self, value: Any):
        self.value = value

class BreakSignal(Exception):
    pass

class ContinueSignal(Exception):
    pass

class RuntimeErrorWithLocation(Exception):
    def __init__(self, message: str, node: Optional[ASTNode] = None):
        if node and getattr(node, 'line', 0) > 0:
            super().__init__(f"RuntimeError at L{node.line}:C{node.col}: {message}")
        else:
            super().__init__(f"RuntimeError: {message}")
        self.node = node

class Interpreter:
    def __init__(self):
        self.global_env = SFEnvironment(name="global")
        self.wing_scheduler = WingScheduler()
        self.classes: Dict[str, SFClass] = {}
        self.functions: Dict[str, FunctionDecl] = {}
        self.ui_components: Dict[str, Any] = {}
        self.init_globals()

    def init_globals(self):
        # Register standard library modules
        for mod_name, mod_obj in BUILTIN_MODULES.items():
            self.global_env.define(mod_name, mod_obj, is_let=True)
            # Also register simple alias: "io" for "sf/io"
            if "/" in mod_name:
                simple_alias = mod_name.split("/")[-1]
                self.global_env.define(simple_alias, mod_obj, is_let=True)

        # Register flow channel constructor
        self.global_env.define("flow", SFModuleFlow(), is_let=True)

        # Register built-in SpeedFly UI element constructors
        from src.sf_ui import Text, Button, Column, Row, Box
        self.global_env.define("Text", Text, is_let=True)
        self.global_env.define("Button", Button, is_let=True)
        self.global_env.define("Column", Column, is_let=True)
        self.global_env.define("Row", Row, is_let=True)
        self.global_env.define("Box", Box, is_let=True)

    def execute_program(self, program: Program) -> Any:
        # 1. Process Imports
        for imp in program.imports:
            mod_name = imp.path
            if mod_name in BUILTIN_MODULES:
                mod = BUILTIN_MODULES[mod_name]
                alias = imp.alias or (mod_name.split("/")[-1] if "/" in mod_name else mod_name)
                self.global_env.define(alias, mod, is_let=True)

        # 2. Register Classes and Top-level Declarations
        for decl in program.declarations:
            if isinstance(decl, ClassDecl):
                fields_dict = {f.name: (f.is_let, f.init_expr) for f in decl.fields}
                methods_dict = {m.name: m for m in decl.methods}
                parent_class = self.classes.get(decl.parent) if decl.parent else None
                klass = SFClass(
                    name=decl.name,
                    fields=fields_dict,
                    constructor=decl.constructor,
                    methods=methods_dict,
                    parent=parent_class
                )
                self.classes[decl.name] = klass
                self.global_env.define(decl.name, klass, is_let=True)
            elif isinstance(decl, FunctionDecl):
                self.functions[decl.name] = decl
                self.global_env.define(decl.name, decl, is_let=True)
            elif isinstance(decl, (UIDecl, ComponentDecl)):
                self.ui_components[decl.name] = decl
                self.global_env.define(decl.name, decl, is_let=True)

        # 3. Execute Top-level statements / variables
        for decl in program.declarations:
            if isinstance(decl, (VarDeclStmt, AssignmentStmt, ExprStmt, WingStmt, IfStmt, WhileStmt, ForStmt, ForInStmt)):
                self.execute(decl, self.global_env)

        # 4. Invoke main() function if present
        if "main" in self.functions:
            main_fn = self.functions["main"]
            res = self.call_function(main_fn, [], self.global_env)
            # Wait for any spawned background wings to complete
            self.wing_scheduler.wait_all(timeout=10.0)
            return res

        self.wing_scheduler.wait_all(timeout=10.0)
        return None

    def execute(self, stmt: ASTNode, env: SFEnvironment):
        if stmt is None:
            return

        if isinstance(stmt, BlockStmt):
            block_env = SFEnvironment(parent=env, name="block")
            for s in stmt.statements:
                self.execute(s, block_env)

        elif isinstance(stmt, VarDeclStmt):
            val = None
            if stmt.init_expr is not None:
                val = self.eval(stmt.init_expr, env)
            env.define(stmt.name, val, is_let=stmt.is_let)

        elif isinstance(stmt, AssignmentStmt):
            val = self.eval(stmt.value, env)
            if isinstance(stmt.target, IdentifierExpr):
                var_name = stmt.target.name
                if stmt.op == '=':
                    # Check if variable exists in env, or if we are inside a method and it's a field
                    try:
                        env.assign(var_name, val)
                    except NameError:
                        if "this" in env.values and isinstance(env.get("this"), SFInstance):
                            instance = env.get("this")
                            instance.set_field(var_name, val)
                        else:
                            raise
                else:
                    cur = env.get(var_name)
                    new_val = self.apply_op(stmt.op.rstrip('='), cur, val)
                    env.assign(var_name, new_val)
            elif isinstance(stmt.target, MemberExpr):
                obj = self.eval(stmt.target.object, env)
                if isinstance(obj, SFInstance):
                    if stmt.op == '=':
                        obj.set_field(stmt.target.member, val)
                    else:
                        cur = obj.get_field(stmt.target.member)
                        new_val = self.apply_op(stmt.op.rstrip('='), cur, val)
                        obj.set_field(stmt.target.member, new_val)
                elif isinstance(obj, dict):
                    obj[stmt.target.member] = val
                else:
                    setattr(obj, stmt.target.member, val)
            elif isinstance(stmt.target, IndexExpr):
                obj = self.eval(stmt.target.object, env)
                idx = self.eval(stmt.target.index, env)
                if stmt.op == '=':
                    obj[idx] = val
                else:
                    cur = obj[idx]
                    new_val = self.apply_op(stmt.op.rstrip('='), cur, val)
                    obj[idx] = new_val

        elif isinstance(stmt, IfStmt):
            cond = self.eval(stmt.condition, env)
            if bool(cond):
                self.execute(stmt.then_branch, env)
            elif stmt.else_branch:
                self.execute(stmt.else_branch, env)

        elif isinstance(stmt, WhileStmt):
            while bool(self.eval(stmt.condition, env)):
                try:
                    self.execute(stmt.body, env)
                except BreakSignal:
                    break
                except ContinueSignal:
                    continue

        elif isinstance(stmt, ForStmt):
            loop_env = SFEnvironment(parent=env, name="for")
            if stmt.init:
                self.execute(stmt.init, loop_env)
            while True:
                if stmt.condition:
                    if not bool(self.eval(stmt.condition, loop_env)):
                        break
                try:
                    self.execute(stmt.body, loop_env)
                except BreakSignal:
                    break
                except ContinueSignal:
                    pass
                if stmt.post:
                    self.execute(stmt.post, loop_env)

        elif isinstance(stmt, ForInStmt):
            iterable = self.eval(stmt.iterable, env)
            for item in iterable:
                loop_env = SFEnvironment(parent=env, name="for_in")
                loop_env.define(stmt.var_name, item, is_let=False)
                try:
                    self.execute(stmt.body, loop_env)
                except BreakSignal:
                    break
                except ContinueSignal:
                    continue

        elif isinstance(stmt, ReturnStmt):
            val = None
            if stmt.value:
                val = self.eval(stmt.value, env)
            raise ReturnSignal(val)

        elif isinstance(stmt, WingStmt):
            # Asynchronous concurrency block 'wing { ... }'
            # Capture environment snapshot for the wing
            wing_env = SFEnvironment(parent=env, name="wing")
            def wing_runner():
                try:
                    self.execute(stmt.body, wing_env)
                except Exception as e:
                    print(f"[Wing Error]: {e}", file=sys.stderr)
            self.wing_scheduler.spawn(wing_runner)

        elif isinstance(stmt, FlowSendStmt):
            target = self.eval(stmt.target, env)
            val = self.eval(stmt.value, env)
            if isinstance(target, FlowChannel):
                target.send(val)
            else:
                raise RuntimeErrorWithLocation(f"Cannot send to non-flow target: {type(target).__name__}", stmt)

        elif isinstance(stmt, SparkStmt):
            # Event trigger
            self.execute(stmt.body, env)

        elif isinstance(stmt, ExprStmt):
            self.eval(stmt.expr, env)

    def eval(self, expr: ASTNode, env: SFEnvironment) -> Any:
        if expr is None:
            return None

        if isinstance(expr, LiteralExpr):
            return expr.value

        if isinstance(expr, FunctionDecl):
            from src.runtime import SFClosure
            return SFClosure(self, expr, env)

        if isinstance(expr, IdentifierExpr):
            try:
                return env.get(expr.name)
            except NameError:
                # If identifier is not found in env, check if 'this' is in env and has this field
                try:
                    this_inst = env.get("this")
                    if isinstance(this_inst, SFInstance):
                        return this_inst.get_field(expr.name)
                except (NameError, AttributeError):
                    pass
                raise RuntimeErrorWithLocation(f"Undefined identifier '{expr.name}'", expr)

        if isinstance(expr, InterpolatedStringExpr):
            result = []
            for is_expr, part in expr.parts:
                if is_expr:
                    val = self.eval(part, env)
                    result.append(str(val))
                else:
                    result.append(part)
            return "".join(result)

        if isinstance(expr, BinaryExpr):
            # Short-circuit logical operators
            if expr.op == "&&":
                left = self.eval(expr.left, env)
                if not bool(left):
                    return left
                return self.eval(expr.right, env)
            if expr.op == "||":
                left = self.eval(expr.left, env)
                if bool(left):
                    return left
                return self.eval(expr.right, env)

            left = self.eval(expr.left, env)
            right = self.eval(expr.right, env)
            return self.apply_op(expr.op, left, right, expr)

        if isinstance(expr, UnaryExpr):
            val = self.eval(expr.operand, env)
            if expr.op == "!":
                return not bool(val)
            elif expr.op == "-":
                return -val
            elif expr.op == "+":
                return +val
            elif expr.op == "<-":
                if isinstance(val, FlowChannel):
                    return val.recv()
                raise RuntimeErrorWithLocation(f"Cannot receive from non-flow channel: {type(val).__name__}", expr)
            raise RuntimeErrorWithLocation(f"Unsupported unary operator: {expr.op}", expr)

        if isinstance(expr, FlowReceiveExpr):
            ch = self.eval(expr.channel, env)
            if isinstance(ch, FlowChannel):
                return ch.recv()
            raise RuntimeErrorWithLocation(f"Cannot receive from non-flow: {type(ch).__name__}", expr)

        if isinstance(expr, GlideExpr):
            # Async await expression
            return self.eval(expr.expr, env)

        if isinstance(expr, CallExpr):
            # Resolve callee
            callee = self.eval(expr.callee, env) if not isinstance(expr.callee, MemberExpr) else None

            # Evaluate arguments (positional and named)
            args = []
            kwargs = {}
            for arg in expr.arguments:
                if isinstance(arg, tuple) and len(arg) == 2 and isinstance(arg[0], str):
                    kwargs[arg[0]] = self.eval(arg[1], env)
                else:
                    args.append(self.eval(arg, env))

            # Case A: Call member method (e.g. Robot.new(...) or r.run() or io.print(...))
            if isinstance(expr.callee, MemberExpr):
                obj = self.eval(expr.callee.object, env)
                member_name = expr.callee.member

                # Class Constructor via static method: Robot.new(...)
                if isinstance(obj, SFClass):
                    if member_name == "new":
                        if obj.constructor:
                            return self.call_constructor(obj, obj.constructor, args, kwargs, env)
                        else:
                            # Default constructor
                            instance = obj.instantiate(self, args, kwargs)
                            return instance
                    else:
                        method = obj.find_method(member_name)
                        if method:
                            return self.call_function(method, args, env)
                        raise RuntimeErrorWithLocation(f"Class '{obj.name}' has no static method '{member_name}'", expr)

                # Instance method invocation: r.run() or obj.bold()
                elif isinstance(obj, SFInstance):
                    method = obj.klass.find_method(member_name)
                    if method:
                        return self.call_method(obj, method, args, kwargs)
                    # Property getter / chaining
                    field_val = obj.get_field(member_name)
                    if callable(field_val):
                        return field_val(*args, **kwargs)
                    return field_val

                # Standard library / Module call: io.print(...)
                elif hasattr(obj, 'get_field'):
                    member_val = obj.get_field(member_name)
                    if callable(member_val):
                        return member_val(*args, **kwargs)
                    return member_val

                # Python object fallback
                elif hasattr(obj, member_name):
                    fn = getattr(obj, member_name)
                    if callable(fn):
                        return fn(*args, **kwargs)
                    return fn

                raise RuntimeErrorWithLocation(f"Cannot access member '{member_name}' on {type(obj).__name__}", expr)

            # Case B: Call direct class constructor: Robot(...)
            if isinstance(callee, SFClass):
                if callee.constructor:
                    return self.call_constructor(callee, callee.constructor, args, kwargs, env)
                return callee.instantiate(self, args, kwargs)

            # Case C: Call user function: FunctionDecl
            if isinstance(callee, FunctionDecl):
                return self.call_function(callee, args, env)

            # Case D: Call ComponentDecl or UIDecl
            if isinstance(callee, (ComponentDecl, UIDecl)):
                return self.call_component(callee, args, kwargs, env)

            # Case E: Call BoundMethod
            if isinstance(callee, BoundMethod):
                return self.call_method(callee.instance, callee.method_decl, args, kwargs)

            # Case F: Native Python callable
            if callable(callee):
                return callee(*args, **kwargs)

            raise RuntimeErrorWithLocation(f"Expression is not callable: {type(callee).__name__}", expr)

        if isinstance(expr, MemberExpr):
            obj = self.eval(expr.object, env)
            if isinstance(obj, SFInstance):
                return obj.get_field(expr.member)
            if hasattr(obj, 'get_field'):
                return obj.get_field(expr.member)
            if isinstance(obj, dict) and expr.member in obj:
                return obj[expr.member]
            if hasattr(obj, expr.member):
                return getattr(obj, expr.member)
            raise RuntimeErrorWithLocation(f"Property or member '{expr.member}' not found on {type(obj).__name__}", expr)

        if isinstance(expr, IndexExpr):
            obj = self.eval(expr.object, env)
            idx = self.eval(expr.index, env)
            try:
                return obj[idx]
            except Exception as e:
                raise RuntimeErrorWithLocation(f"Index access error: {e}", expr)

        if isinstance(expr, ArrayExpr):
            return [self.eval(elem, env) for elem in expr.elements]

        if isinstance(expr, MapExpr):
            return {self.eval(k, env): self.eval(v, env) for k, v in expr.entries}

        if isinstance(expr, StructInitExpr):
            # Struct/Class instantiation: Robot{ name: name }
            klass = self.classes.get(expr.type_name)
            if klass:
                instance = SFInstance(klass)
                # Initialize default fields
                for f_name, (is_let, init_expr) in klass.fields.items():
                    if init_expr is not None:
                        instance.fields[f_name] = self.eval(init_expr, instance.env)
                    else:
                        instance.fields[f_name] = None
                # Set explicit fields
                for k, v_node in expr.fields.items():
                    instance.fields[k] = self.eval(v_node, env)
                return instance
            else:
                # Dynamic struct map
                return {k: self.eval(v, env) for k, v in expr.fields.items()}

        if isinstance(expr, UIElementExpr):
            # SpeedFly UI Element tree construction
            props = {k: self.eval(v, env) for k, v in expr.props.items()}
            children = [self.eval(c, env) for c in expr.children]
            from src.sf_ui import SFElementNode
            return SFElementNode(element_type=expr.element_name, props=props, children=children)

        raise RuntimeErrorWithLocation(f"Cannot evaluate AST expression: {type(expr).__name__}", expr)

    def call_function(self, fn: FunctionDecl, args: List[Any], caller_env: Optional[SFEnvironment] = None) -> Any:
        fn_env = SFEnvironment(parent=caller_env or self.global_env, name=f"func_{fn.name}")
        for i, param in enumerate(fn.params):
            if i < len(args):
                fn_env.define(param.name, args[i], is_let=False)
            elif param.default_value is not None:
                fn_env.define(param.name, self.eval(param.default_value, fn_env), is_let=False)
            else:
                fn_env.define(param.name, None, is_let=False)

        try:
            self.execute(fn.body, fn_env)
        except ReturnSignal as ret:
            return ret.value
        return None

    def call_component(self, comp: Any, args: List[Any], kwargs: Dict[str, Any], caller_env: Optional[SFEnvironment] = None) -> Any:
        comp_env = SFEnvironment(parent=caller_env or self.global_env, name=f"comp_{comp.name}")
        # Parameters
        for i, param in enumerate(getattr(comp, "params", [])):
            if param.name in kwargs:
                comp_env.define(param.name, kwargs[param.name], is_let=False)
            elif i < len(args):
                comp_env.define(param.name, args[i], is_let=False)
            elif param.default_value is not None:
                comp_env.define(param.name, self.eval(param.default_value, comp_env), is_let=False)
            else:
                comp_env.define(param.name, None, is_let=False)

        # State variables
        for s in getattr(comp, "states", []):
            comp_env.define(s.name, self.eval(s.init_expr, comp_env), is_let=s.is_let)

        # Build method execution
        if getattr(comp, "build_body", None):
            try:
                self.execute(comp.build_body, comp_env)
            except ReturnSignal as ret:
                return ret.value
        return None

    def call_constructor(self, klass: SFClass, constructor: ConstructorDecl, args: List[Any], kwargs: Dict[str, Any], caller_env: SFEnvironment) -> SFInstance:
        fn_env = SFEnvironment(parent=self.global_env, name=f"ctor_{klass.name}")
        for i, param in enumerate(constructor.params):
            if param.name in kwargs:
                fn_env.define(param.name, kwargs[param.name], is_let=False)
            elif i < len(args):
                fn_env.define(param.name, args[i], is_let=False)
            elif param.default_value is not None:
                fn_env.define(param.name, self.eval(param.default_value, fn_env), is_let=False)
            else:
                fn_env.define(param.name, None, is_let=False)

        try:
            self.execute(constructor.body, fn_env)
        except ReturnSignal as ret:
            if isinstance(ret.value, SFInstance):
                return ret.value
            return ret.value
        return klass.instantiate(self, args, kwargs)

    def call_method(self, instance: SFInstance, method: FunctionDecl, args: List[Any], kwargs: Dict[str, Any]) -> Any:
        method_env = SFEnvironment(parent=self.global_env, name=f"method_{method.name}")
        method_env.define("this", instance, is_let=True)

        # Make instance fields accessible directly in the method scope
        for f_name, f_val in instance.fields.items():
            method_env.define(f_name, f_val, is_let=False)

        for i, param in enumerate(method.params):
            if param.name in kwargs:
                method_env.define(param.name, kwargs[param.name], is_let=False)
            elif i < len(args):
                method_env.define(param.name, args[i], is_let=False)
            elif param.default_value is not None:
                method_env.define(param.name, self.eval(param.default_value, method_env), is_let=False)
            else:
                method_env.define(param.name, None, is_let=False)

        try:
            self.execute(method.body, method_env)
        except ReturnSignal as ret:
            # Sync back any modified fields
            for f_name in instance.fields:
                if f_name in method_env.values:
                    instance.fields[f_name] = method_env.values[f_name]
            return ret.value

        # Sync back fields
        for f_name in instance.fields:
            if f_name in method_env.values:
                instance.fields[f_name] = method_env.values[f_name]
        return None

    def apply_op(self, op: str, left: Any, right: Any, node: Optional[ASTNode] = None) -> Any:
        try:
            if op == '+':
                if isinstance(left, str) or isinstance(right, str):
                    return str(left) + str(right)
                return left + right
            elif op == '-':
                return left - right
            elif op == '*':
                return left * right
            elif op == '/':
                return left / right
            elif op == '%':
                return left % right
            elif op == '==':
                return left == right
            elif op == '!=':
                return left != right
            elif op == '<':
                return left < right
            elif op == '<=':
                return left <= right
            elif op == '>':
                return left > right
            elif op == '>=':
                return left >= right
            else:
                raise RuntimeErrorWithLocation(f"Unsupported binary operator: {op}", node)
        except Exception as e:
            raise RuntimeErrorWithLocation(f"Operation '{op}' failed between {left!r} and {right!r}: {e}", node)

class SFModuleFlow:
    def new(self, capacity: int = 0) -> FlowChannel:
        return FlowChannel(capacity=capacity)

    def __call__(self, *args, **kwargs):
        return sf_flow_new(*args, **kwargs)
