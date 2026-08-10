# SpeedFly Programming Language
# Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.

from dataclasses import dataclass, field
from typing import List, Optional, Any, Dict, Tuple

class ASTNode:
    line: int = 0
    col: int = 0

# --- Declarations ---

@dataclass
class Parameter(ASTNode):
    name: str
    type_annotation: Optional[str] = None
    default_value: Optional[Any] = None
    line: int = 0
    col: int = 0

@dataclass
class FieldDecl(ASTNode):
    is_let: bool
    name: str
    type_annotation: Optional[str]
    init_expr: Optional[Any]
    line: int = 0
    col: int = 0

@dataclass
class FunctionDecl(ASTNode):
    name: str
    params: List[Parameter]
    return_type: Optional[str]
    body: 'BlockStmt'
    line: int = 0
    col: int = 0

@dataclass
class ConstructorDecl(ASTNode):
    params: List[Parameter]
    return_type: Optional[str]
    body: 'BlockStmt'
    line: int = 0
    col: int = 0

@dataclass
class ClassDecl(ASTNode):
    name: str
    parent: Optional[str]
    fields: List[FieldDecl]
    constructor: Optional[ConstructorDecl]
    methods: List[FunctionDecl]
    line: int = 0
    col: int = 0

@dataclass
class StateDecl(ASTNode):
    is_let: bool
    name: str
    type_annotation: Optional[str]
    init_expr: Any
    line: int = 0
    col: int = 0

@dataclass
class LifecycleHook(ASTNode):
    hook_type: str # 'onMount', 'onUnmount', 'onUpdate'
    body: 'BlockStmt'
    line: int = 0
    col: int = 0

@dataclass
class ComponentDecl(ASTNode):
    name: str
    params: List[Parameter]
    states: List[StateDecl]
    hooks: List[LifecycleHook]
    methods: List[FunctionDecl]
    build_body: Optional['BlockStmt']
    line: int = 0
    col: int = 0

@dataclass
class UIDecl(ASTNode):
    name: str
    states: List[StateDecl]
    methods: List[FunctionDecl]
    build_body: Optional['BlockStmt']
    line: int = 0
    col: int = 0

@dataclass
class ImportDecl(ASTNode):
    path: str
    alias: Optional[str] = None
    line: int = 0
    col: int = 0

@dataclass
class PackageDecl(ASTNode):
    name: str
    line: int = 0
    col: int = 0

@dataclass
class Program(ASTNode):
    package: Optional[PackageDecl]
    imports: List[ImportDecl]
    declarations: List[ASTNode]
    line: int = 0
    col: int = 0

# --- Statements ---

@dataclass
class BlockStmt(ASTNode):
    statements: List[ASTNode]
    line: int = 0
    col: int = 0

@dataclass
class VarDeclStmt(ASTNode):
    is_let: bool
    name: str
    type_annotation: Optional[str]
    init_expr: Optional[Any]
    line: int = 0
    col: int = 0

@dataclass
class AssignmentStmt(ASTNode):
    target: Any
    op: str # '=', '+=', '-=', '*=', '/='
    value: Any
    line: int = 0
    col: int = 0

@dataclass
class IfStmt(ASTNode):
    condition: Any
    then_branch: BlockStmt
    else_branch: Optional[ASTNode] # BlockStmt or IfStmt
    line: int = 0
    col: int = 0

@dataclass
class WhileStmt(ASTNode):
    condition: Any
    body: BlockStmt
    line: int = 0
    col: int = 0

@dataclass
class ForStmt(ASTNode):
    init: Optional[ASTNode]
    condition: Optional[Any]
    post: Optional[ASTNode]
    body: BlockStmt
    line: int = 0
    col: int = 0

@dataclass
class ForInStmt(ASTNode):
    var_name: str
    iterable: Any
    body: BlockStmt
    line: int = 0
    col: int = 0

@dataclass
class ReturnStmt(ASTNode):
    value: Optional[Any]
    line: int = 0
    col: int = 0

@dataclass
class WingStmt(ASTNode):
    body: BlockStmt
    line: int = 0
    col: int = 0

@dataclass
class FlowSendStmt(ASTNode):
    target: Any
    value: Any
    line: int = 0
    col: int = 0

@dataclass
class SparkStmt(ASTNode):
    event_expr: Any
    body: BlockStmt
    line: int = 0
    col: int = 0

@dataclass
class ExprStmt(ASTNode):
    expr: Any
    line: int = 0
    col: int = 0

# --- Expressions ---

@dataclass
class LiteralExpr(ASTNode):
    value: Any
    raw_type: str # 'Int', 'Float', 'String', 'Bool', 'Null'
    line: int = 0
    col: int = 0

@dataclass
class InterpolatedStringExpr(ASTNode):
    parts: List[Tuple[bool, Any]] # (is_expr, string_or_ast_node)
    line: int = 0
    col: int = 0

@dataclass
class IdentifierExpr(ASTNode):
    name: str
    line: int = 0
    col: int = 0

@dataclass
class BinaryExpr(ASTNode):
    left: Any
    op: str
    right: Any
    line: int = 0
    col: int = 0

@dataclass
class UnaryExpr(ASTNode):
    op: str
    operand: Any
    line: int = 0
    col: int = 0

@dataclass
class FlowReceiveExpr(ASTNode):
    channel: Any
    line: int = 0
    col: int = 0

@dataclass
class GlideExpr(ASTNode):
    expr: Any
    line: int = 0
    col: int = 0

@dataclass
class CallExpr(ASTNode):
    callee: Any
    arguments: List[Any]
    trailing_closure: Optional[BlockStmt] = None
    line: int = 0
    col: int = 0

@dataclass
class MemberExpr(ASTNode):
    object: Any
    member: str
    line: int = 0
    col: int = 0

@dataclass
class IndexExpr(ASTNode):
    object: Any
    index: Any
    line: int = 0
    col: int = 0

@dataclass
class ArrayExpr(ASTNode):
    elements: List[Any]
    line: int = 0
    col: int = 0

@dataclass
class MapExpr(ASTNode):
    entries: List[Tuple[Any, Any]]
    line: int = 0
    col: int = 0

@dataclass
class StructInitExpr(ASTNode):
    type_name: str
    fields: Dict[str, Any]
    line: int = 0
    col: int = 0

@dataclass
class UIElementExpr(ASTNode):
    element_name: str
    props: Dict[str, Any]
    children: List[Any]
    line: int = 0
    col: int = 0
