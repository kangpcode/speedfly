# SpeedFly Programming Language
# Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.

from typing import Dict, List, Optional, Any, Set
from dataclasses import dataclass, field
from src.ast_nodes import (
    Program, ClassDecl, FunctionDecl, ConstructorDecl, UIDecl, ComponentDecl,
    BlockStmt, VarDeclStmt, AssignmentStmt, IfStmt, WhileStmt, ForStmt, ForInStmt,
    ReturnStmt, WingStmt, FlowSendStmt, SparkStmt, ExprStmt,
    LiteralExpr, InterpolatedStringExpr, IdentifierExpr, BinaryExpr,
    UnaryExpr, FlowReceiveExpr, GlideExpr, CallExpr, MemberExpr,
    IndexExpr, ArrayExpr, MapExpr, StructInitExpr, UIElementExpr, ASTNode
)

@dataclass
class Symbol:
    name: str
    symbol_type: str # 'var', 'let', 'func', 'class', 'ui', 'component', 'param'
    type_annotation: Optional[str] = None
    is_mutable: bool = True
    line: int = 0
    col: int = 0

class Scope:
    def __init__(self, parent: Optional['Scope'] = None, scope_name: str = "block"):
        self.parent = parent
        self.scope_name = scope_name
        self.symbols: Dict[str, Symbol] = {}

    def define(self, symbol: Symbol) -> bool:
        if symbol.name in self.symbols:
            return False
        self.symbols[symbol.name] = symbol
        return True

    def resolve(self, name: str) -> Optional[Symbol]:
        if name in self.symbols:
            return self.symbols[name]
        if self.parent:
            return self.parent.resolve(name)
        return None

@dataclass
class Diagnostic:
    severity: str # 'ERROR', 'WARNING', 'INFO'
    message: str
    line: int
    col: int

class SemanticAnalyzer:
    def __init__(self):
        self.global_scope = Scope(scope_name="global")
        self.current_scope = self.global_scope
        self.diagnostics: List[Diagnostic] = []
        self.current_class: Optional[str] = None
        self.init_builtin_symbols()

    def init_builtin_symbols(self):
        # Register standard built-in types & globals
        builtins = [
            "Int", "Float", "String", "Bool", "Void", "Any", "Element",
            "flow", "io", "math", "time", "net", "http", "web", "json", "db", "crypto", "ui"
        ]
        for b in builtins:
            self.global_scope.define(Symbol(name=b, symbol_type="builtin", is_mutable=False))

    def error(self, msg: str, node: ASTNode):
        self.diagnostics.append(Diagnostic(severity="ERROR", message=msg, line=node.line, col=node.col))

    def warning(self, msg: str, node: ASTNode):
        self.diagnostics.append(Diagnostic(severity="WARNING", message=msg, line=node.line, col=node.col))

    def analyze(self, program: Program) -> List[Diagnostic]:
        self.diagnostics.clear()
        self.current_scope = self.global_scope

        # Pass 1: Register top-level classes, functions, and components
        for decl in program.declarations:
            if isinstance(decl, ClassDecl):
                if not self.current_scope.define(Symbol(name=decl.name, symbol_type="class", line=decl.line, col=decl.col)):
                    self.error(f"Duplicate class declaration '{decl.name}'", decl)
            elif isinstance(decl, FunctionDecl):
                if not self.current_scope.define(Symbol(name=decl.name, symbol_type="func", type_annotation=decl.return_type, line=decl.line, col=decl.col)):
                    self.error(f"Duplicate function declaration '{decl.name}'", decl)
            elif isinstance(decl, (UIDecl, ComponentDecl)):
                if not self.current_scope.define(Symbol(name=decl.name, symbol_type="ui", line=decl.line, col=decl.col)):
                    self.error(f"Duplicate UI/Component declaration '{decl.name}'", decl)

        # Pass 2: Analyze bodies and expressions
        for decl in program.declarations:
            self.visit(decl)

        return self.diagnostics

    def visit(self, node: Any):
        if node is None:
            return

        method_name = f"visit_{type(node).__name__}"
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node: Any):
        pass

    def visit_ClassDecl(self, node: ClassDecl):
        prev_class = self.current_class
        self.current_class = node.name
        class_scope = Scope(parent=self.current_scope, scope_name=f"class_{node.name}")
        self.current_scope = class_scope

        # Fields
        for field in node.fields:
            if not self.current_scope.define(Symbol(name=field.name, symbol_type="var", is_mutable=(not field.is_let), type_annotation=field.type_annotation, line=field.line, col=field.col)):
                self.error(f"Duplicate field '{field.name}' in class '{node.name}'", field)
            if field.init_expr:
                self.visit(field.init_expr)

        # Constructor
        if node.constructor:
            fn_scope = Scope(parent=self.current_scope, scope_name="constructor")
            self.current_scope = fn_scope
            for p in node.constructor.params:
                self.current_scope.define(Symbol(name=p.name, symbol_type="param", is_mutable=False, type_annotation=p.type_annotation, line=p.line, col=p.col))
            self.visit(node.constructor.body)
            self.current_scope = class_scope

        # Methods
        for m in node.methods:
            fn_scope = Scope(parent=self.current_scope, scope_name=f"method_{m.name}")
            self.current_scope = fn_scope
            for p in m.params:
                self.current_scope.define(Symbol(name=p.name, symbol_type="param", is_mutable=False, type_annotation=p.type_annotation, line=p.line, col=p.col))
            self.visit(m.body)
            self.current_scope = class_scope

        self.current_scope = class_scope.parent or self.global_scope
        self.current_class = prev_class

    def visit_FunctionDecl(self, node: FunctionDecl):
        fn_scope = Scope(parent=self.current_scope, scope_name=f"func_{node.name}")
        self.current_scope = fn_scope
        for p in node.params:
            self.current_scope.define(Symbol(name=p.name, symbol_type="param", is_mutable=False, type_annotation=p.type_annotation, line=p.line, col=p.col))
        self.visit(node.body)
        self.current_scope = fn_scope.parent or self.global_scope

    def visit_UIDecl(self, node: UIDecl):
        ui_scope = Scope(parent=self.current_scope, scope_name=f"ui_{node.name}")
        self.current_scope = ui_scope
        for s in node.states:
            self.current_scope.define(Symbol(name=s.name, symbol_type="state", is_mutable=(not s.is_let), type_annotation=s.type_annotation, line=s.line, col=s.col))
            self.visit(s.init_expr)
        for m in node.methods:
            self.visit(m)
        if node.build_body:
            self.visit(node.build_body)
        self.current_scope = ui_scope.parent or self.global_scope

    def visit_ComponentDecl(self, node: ComponentDecl):
        comp_scope = Scope(parent=self.current_scope, scope_name=f"component_{node.name}")
        self.current_scope = comp_scope
        for p in node.params:
            self.current_scope.define(Symbol(name=p.name, symbol_type="param", is_mutable=False, type_annotation=p.type_annotation, line=p.line, col=p.col))
        for s in node.states:
            self.current_scope.define(Symbol(name=s.name, symbol_type="state", is_mutable=(not s.is_let), type_annotation=s.type_annotation, line=s.line, col=s.col))
            self.visit(s.init_expr)
        for h in node.hooks:
            self.visit(h.body)
        for m in node.methods:
            self.visit(m)
        if node.build_body:
            self.visit(node.build_body)
        self.current_scope = comp_scope.parent or self.global_scope

    def visit_BlockStmt(self, node: BlockStmt):
        block_scope = Scope(parent=self.current_scope, scope_name="block")
        self.current_scope = block_scope
        for s in node.statements:
            self.visit(s)
        self.current_scope = block_scope.parent or self.global_scope

    def visit_VarDeclStmt(self, node: VarDeclStmt):
        if node.init_expr:
            self.visit(node.init_expr)
        if not self.current_scope.define(Symbol(name=node.name, symbol_type="let" if node.is_let else "var", is_mutable=(not node.is_let), type_annotation=node.type_annotation, line=node.line, col=node.col)):
            self.error(f"Variable '{node.name}' already declared in this scope", node)

    def visit_AssignmentStmt(self, node: AssignmentStmt):
        self.visit(node.value)
        if isinstance(node.target, IdentifierExpr):
            sym = self.current_scope.resolve(node.target.name)
            if sym is None:
                self.error(f"Assignment to undeclared identifier '{node.target.name}'", node)
            elif not sym.is_mutable:
                self.error(f"Cannot reassign to immutable variable/constant '{node.target.name}'", node)
        else:
            self.visit(node.target)

    def visit_IfStmt(self, node: IfStmt):
        self.visit(node.condition)
        self.visit(node.then_branch)
        if node.else_branch:
            self.visit(node.else_branch)

    def visit_WhileStmt(self, node: WhileStmt):
        self.visit(node.condition)
        self.visit(node.body)

    def visit_ForStmt(self, node: ForStmt):
        loop_scope = Scope(parent=self.current_scope, scope_name="for_loop")
        self.current_scope = loop_scope
        if node.init:
            self.visit(node.init)
        if node.condition:
            self.visit(node.condition)
        if node.post:
            self.visit(node.post)
        self.visit(node.body)
        self.current_scope = loop_scope.parent or self.global_scope

    def visit_ForInStmt(self, node: ForInStmt):
        self.visit(node.iterable)
        loop_scope = Scope(parent=self.current_scope, scope_name="for_in")
        self.current_scope = loop_scope
        self.current_scope.define(Symbol(name=node.var_name, symbol_type="var", is_mutable=False, line=node.line, col=node.col))
        self.visit(node.body)
        self.current_scope = loop_scope.parent or self.global_scope

    def visit_ReturnStmt(self, node: ReturnStmt):
        if node.value:
            self.visit(node.value)

    def visit_WingStmt(self, node: WingStmt):
        self.visit(node.body)

    def visit_FlowSendStmt(self, node: FlowSendStmt):
        self.visit(node.target)
        self.visit(node.value)

    def visit_SparkStmt(self, node: SparkStmt):
        self.visit(node.event_expr)
        self.visit(node.body)

    def visit_ExprStmt(self, node: ExprStmt):
        self.visit(node.expr)

    def visit_IdentifierExpr(self, node: IdentifierExpr):
        sym = self.current_scope.resolve(node.name)
        if sym is None:
            # Check if this could be standard namespace or unresolved
            if node.name not in ("this", "io", "math", "time", "net", "Element", "Text", "Button", "Column", "Row", "Box"):
                self.error(f"Undeclared identifier '{node.name}'", node)

    def visit_BinaryExpr(self, node: BinaryExpr):
        self.visit(node.left)
        self.visit(node.right)

    def visit_UnaryExpr(self, node: UnaryExpr):
        self.visit(node.operand)

    def visit_CallExpr(self, node: CallExpr):
        self.visit(node.callee)
        for arg in node.arguments:
            if isinstance(arg, tuple) and len(arg) == 2:
                self.visit(arg[1])
            else:
                self.visit(arg)
        if node.trailing_closure:
            self.visit(node.trailing_closure)

    def visit_MemberExpr(self, node: MemberExpr):
        self.visit(node.object)

    def visit_InterpolatedStringExpr(self, node: InterpolatedStringExpr):
        for is_expr, item in node.parts:
            if is_expr and isinstance(item, ASTNode):
                self.visit(item)

    def visit_StructInitExpr(self, node: StructInitExpr):
        for k, v in node.fields.items():
            self.visit(v)

    def visit_UIElementExpr(self, node: UIElementExpr):
        for k, v in node.props.items():
            self.visit(v)
        for c in node.children:
            self.visit(c)
