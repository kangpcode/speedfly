# SpeedFly Programming Language
# Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.

from typing import List, Optional, Any, Dict, Tuple
from src.token_types import TokenType, Token
from src.ast_nodes import (
    Program, PackageDecl, ImportDecl, ClassDecl, FieldDecl, FunctionDecl, ConstructorDecl,
    Parameter, UIDecl, ComponentDecl, StateDecl, LifecycleHook, BlockStmt,
    VarDeclStmt, AssignmentStmt, IfStmt, WhileStmt, ForStmt, ForInStmt,
    ReturnStmt, WingStmt, FlowSendStmt, SparkStmt, ExprStmt,
    LiteralExpr, InterpolatedStringExpr, IdentifierExpr, BinaryExpr,
    UnaryExpr, FlowReceiveExpr, GlideExpr, CallExpr, MemberExpr,
    IndexExpr, ArrayExpr, MapExpr, StructInitExpr, UIElementExpr, ASTNode
)

class ParserError(Exception):
    def __init__(self, message: str, token: Optional[Token] = None):
        if token:
            super().__init__(f"ParserError at {token.line}:{token.column}: {message} (got {token.type.name} {token.value!r})")
        else:
            super().__init__(f"ParserError: {message}")
        self.token = token

class Parser:
    def __init__(self, tokens: List[Token], filename: str = "<stdin>"):
        self.tokens = tokens
        self.filename = filename
        self.pos = 0

    def peek(self, offset: int = 0) -> Token:
        idx = self.pos + offset
        if idx < len(self.tokens):
            return self.tokens[idx]
        return self.tokens[-1] # EOF

    def is_eof(self) -> bool:
        return self.peek().type == TokenType.EOF

    def advance(self) -> Token:
        tok = self.peek()
        if not self.is_eof():
            self.pos += 1
        return tok

    def match(self, *expected_types: TokenType) -> bool:
        if self.peek().type in expected_types:
            self.advance()
            return True
        return False

    def expect(self, expected_type: TokenType, err_msg: Optional[str] = None) -> Token:
        current = self.peek()
        if current.type == expected_type:
            return self.advance()
        msg = err_msg or f"Expected {expected_type.name}"
        raise ParserError(msg, current)

    # --- Program Level Parsing ---

    def parse(self) -> Program:
        package_decl: Optional[PackageDecl] = None
        imports: List[ImportDecl] = []
        declarations: List[ASTNode] = []

        # Parse package
        if self.peek().type == TokenType.PACKAGE:
            tok = self.advance()
            pkg_name = self.expect(TokenType.IDENTIFIER, "Expected package name").value
            package_decl = PackageDecl(name=pkg_name, line=tok.line, col=tok.column)
            self.match(TokenType.SEMICOLON)

        # Parse imports
        while self.peek().type == TokenType.IMPORT:
            tok = self.advance()
            import_path = self.expect(TokenType.STRING_LITERAL, "Expected import path string").value
            alias = None
            if self.match(TokenType.AS):
                alias = self.expect(TokenType.IDENTIFIER, "Expected import alias").value
            self.match(TokenType.SEMICOLON)
            imports.append(ImportDecl(path=import_path, alias=alias, line=tok.line, col=tok.column))

        # Parse top-level items
        while not self.is_eof():
            decl = self.parse_top_level_decl()
            if decl:
                declarations.append(decl)
            self.match(TokenType.SEMICOLON)

        return Program(package=package_decl, imports=imports, declarations=declarations)

    def parse_top_level_decl(self) -> Optional[ASTNode]:
        tok = self.peek()
        if tok.type == TokenType.CLASS:
            return self.parse_class_decl()
        elif tok.type == TokenType.FUNC:
            return self.parse_function_decl()
        elif tok.type == TokenType.UI:
            return self.parse_ui_decl()
        elif tok.type == TokenType.COMPONENT:
            return self.parse_component_decl()
        elif tok.type in (TokenType.VAR, TokenType.LET):
            return self.parse_var_decl_stmt()
        else:
            # Fallback to statement / expression
            return self.parse_statement()

    # --- Class & Function Declarations ---

    def parse_class_decl(self) -> ClassDecl:
        tok = self.expect(TokenType.CLASS)
        name = self.expect(TokenType.IDENTIFIER, "Expected class name").value
        parent = None
        if self.match(TokenType.EXTENDS):
            parent = self.expect(TokenType.IDENTIFIER, "Expected parent class name").value

        self.expect(TokenType.LBRACE, "Expected '{' after class signature")
        fields: List[FieldDecl] = []
        constructor: Optional[ConstructorDecl] = None
        methods: List[FunctionDecl] = []

        while not self.is_eof() and self.peek().type != TokenType.RBRACE:
            cur = self.peek()
            if cur.type in (TokenType.VAR, TokenType.LET):
                is_let = (cur.type == TokenType.LET)
                self.advance()
                f_name = self.expect(TokenType.IDENTIFIER, "Expected field name").value
                type_ann = None
                if self.match(TokenType.COLON):
                    type_ann = self.parse_type()
                init_val = None
                if self.match(TokenType.ASSIGN):
                    init_val = self.parse_expression()
                self.match(TokenType.SEMICOLON)
                fields.append(FieldDecl(is_let=is_let, name=f_name, type_annotation=type_ann, init_expr=init_val, line=cur.line, col=cur.column))
            elif cur.type == TokenType.FUNC:
                fn_tok = self.advance()
                if self.peek().type == TokenType.NEW or (self.peek().type == TokenType.IDENTIFIER and self.peek().value == "new"):
                    self.advance()
                    params = self.parse_parameter_list()
                    ret_type = None
                    if self.match(TokenType.ARROW):
                        ret_type = self.parse_type()
                    body = self.parse_block()
                    constructor = ConstructorDecl(params=params, return_type=ret_type, body=body, line=fn_tok.line, col=fn_tok.column)
                else:
                    m_name = self.expect(TokenType.IDENTIFIER, "Expected method name").value
                    params = self.parse_parameter_list()
                    ret_type = None
                    if self.match(TokenType.ARROW):
                        ret_type = self.parse_type()
                    body = self.parse_block()
                    methods.append(FunctionDecl(name=m_name, params=params, return_type=ret_type, body=body, line=fn_tok.line, col=fn_tok.column))
            else:
                raise ParserError(f"Unexpected token inside class: {cur.type.name}", cur)

        self.expect(TokenType.RBRACE, "Expected '}' at end of class")
        return ClassDecl(name=name, parent=parent, fields=fields, constructor=constructor, methods=methods, line=tok.line, col=tok.column)

    def parse_function_decl(self) -> FunctionDecl:
        tok = self.expect(TokenType.FUNC)
        name = self.expect(TokenType.IDENTIFIER, "Expected function name").value
        params = self.parse_parameter_list()
        ret_type = None
        if self.match(TokenType.ARROW):
            ret_type = self.parse_type()
        body = self.parse_block()
        return FunctionDecl(name=name, params=params, return_type=ret_type, body=body, line=tok.line, col=tok.column)

    def parse_parameter_list(self) -> List[Parameter]:
        self.expect(TokenType.LPAREN, "Expected '(' for parameter list")
        params: List[Parameter] = []
        if self.peek().type != TokenType.RPAREN:
            while True:
                p_tok = self.expect(TokenType.IDENTIFIER, "Expected parameter name")
                p_type = None
                if self.match(TokenType.COLON):
                    p_type = self.parse_type()
                default_expr = None
                if self.match(TokenType.ASSIGN):
                    default_expr = self.parse_expression()
                params.append(Parameter(name=p_tok.value, type_annotation=p_type, default_value=default_expr, line=p_tok.line, col=p_tok.column))
                if not self.match(TokenType.COMMA):
                    break
        self.expect(TokenType.RPAREN, "Expected ')' at end of parameter list")
        return params

    def parse_type(self) -> str:
        # Supports simple types, flow<T>, [T], etc.
        tok = self.advance()
        type_str = str(tok.value)
        if self.match(TokenType.LESS):
            inner = self.parse_type()
            self.expect(TokenType.GREATER)
            type_str += f"<{inner}>"
        elif tok.type == TokenType.LBRACKET:
            inner = self.parse_type()
            self.expect(TokenType.RBRACKET)
            type_str = f"[{inner}]"
        return type_str

    # --- UI & Component Declarations ---

    def parse_ui_decl(self) -> UIDecl:
        tok = self.expect(TokenType.UI)
        name = self.expect(TokenType.IDENTIFIER, "Expected UI name").value
        self.expect(TokenType.LBRACE, "Expected '{' for UI body")
        states: List[StateDecl] = []
        methods: List[FunctionDecl] = []
        build_body: Optional[BlockStmt] = None

        while not self.is_eof() and self.peek().type != TokenType.RBRACE:
            if self.peek().type == TokenType.AT_STATE:
                states.append(self.parse_state_decl())
            elif self.peek().type == TokenType.BUILD or (self.peek().type == TokenType.FUNC and self.peek(1).value == "build") or (self.peek().type == TokenType.IDENTIFIER and self.peek().value == "build"):
                if self.peek().type == TokenType.FUNC:
                    self.advance()
                self.advance() # build
                self.expect(TokenType.LPAREN)
                self.expect(TokenType.RPAREN)
                if self.match(TokenType.ARROW):
                    self.parse_type()
                build_body = self.parse_block()
            elif self.peek().type == TokenType.FUNC:
                methods.append(self.parse_function_decl())
            else:
                self.advance()

        self.expect(TokenType.RBRACE, "Expected '}' at end of UI")
        return UIDecl(name=name, states=states, methods=methods, build_body=build_body, line=tok.line, col=tok.column)

    def parse_component_decl(self) -> ComponentDecl:
        tok = self.expect(TokenType.COMPONENT)
        name = self.expect(TokenType.IDENTIFIER, "Expected component name").value
        params = self.parse_parameter_list() if self.peek().type == TokenType.LPAREN else []
        self.expect(TokenType.LBRACE, "Expected '{' for component body")
        states: List[StateDecl] = []
        hooks: List[LifecycleHook] = []
        methods: List[FunctionDecl] = []
        build_body: Optional[BlockStmt] = None

        while not self.is_eof() and self.peek().type != TokenType.RBRACE:
            if self.peek().type == TokenType.AT_STATE:
                states.append(self.parse_state_decl())
            elif self.peek().type in (TokenType.ON_MOUNT, TokenType.ON_UNMOUNT, TokenType.ON_UPDATE):
                h_tok = self.advance()
                hook_body = self.parse_block()
                hooks.append(LifecycleHook(hook_type=h_tok.value, body=hook_body, line=h_tok.line, col=h_tok.column))
            elif self.peek().type == TokenType.BUILD or (self.peek().type == TokenType.FUNC and self.peek(1).value == "build") or (self.peek().type == TokenType.IDENTIFIER and self.peek().value == "build"):
                if self.peek().type == TokenType.FUNC:
                    self.advance()
                self.advance()
                self.expect(TokenType.LPAREN)
                self.expect(TokenType.RPAREN)
                if self.match(TokenType.ARROW):
                    self.parse_type()
                build_body = self.parse_block()
            elif self.peek().type == TokenType.FUNC:
                methods.append(self.parse_function_decl())
            else:
                self.advance()

        self.expect(TokenType.RBRACE, "Expected '}' at end of component")
        return ComponentDecl(name=name, params=params, states=states, hooks=hooks, methods=methods, build_body=build_body, line=tok.line, col=tok.column)

    def parse_state_decl(self) -> StateDecl:
        tok = self.expect(TokenType.AT_STATE)
        is_let = False
        if self.peek().type in (TokenType.VAR, TokenType.LET):
            is_let = (self.advance().type == TokenType.LET)
        name = self.expect(TokenType.IDENTIFIER, "Expected state variable name").value
        type_ann = None
        if self.match(TokenType.COLON):
            type_ann = self.parse_type()
        self.expect(TokenType.ASSIGN, "Expected '=' for state initialization")
        init_expr = self.parse_expression()
        self.match(TokenType.SEMICOLON)
        return StateDecl(is_let=is_let, name=name, type_annotation=type_ann, init_expr=init_expr, line=tok.line, col=tok.column)

    # --- Statements ---

    def parse_statement(self) -> ASTNode:
        tok = self.peek()
        if tok.type in (TokenType.VAR, TokenType.LET):
            return self.parse_var_decl_stmt()
        elif tok.type == TokenType.IF:
            return self.parse_if_stmt()
        elif tok.type == TokenType.WHILE:
            return self.parse_while_stmt()
        elif tok.type == TokenType.FOR:
            return self.parse_for_stmt()
        elif tok.type == TokenType.RETURN:
            return self.parse_return_stmt()
        elif tok.type == TokenType.WING:
            return self.parse_wing_stmt()
        elif tok.type == TokenType.SPARK:
            return self.parse_spark_stmt()
        elif tok.type == TokenType.LBRACE:
            return self.parse_block()
        else:
            return self.parse_assignment_or_expr_stmt()

    def parse_block(self) -> BlockStmt:
        tok = self.expect(TokenType.LBRACE, "Expected '{'")
        stmts: List[ASTNode] = []
        while not self.is_eof() and self.peek().type != TokenType.RBRACE:
            stmts.append(self.parse_statement())
            self.match(TokenType.SEMICOLON)
        self.expect(TokenType.RBRACE, "Expected '}'")
        return BlockStmt(statements=stmts, line=tok.line, col=tok.column)

    def parse_var_decl_stmt(self) -> VarDeclStmt:
        tok = self.advance() # var or let
        is_let = (tok.type == TokenType.LET)
        name = self.expect(TokenType.IDENTIFIER, "Expected variable name").value
        type_ann = None
        if self.match(TokenType.COLON):
            type_ann = self.parse_type()
        init_expr = None
        if self.match(TokenType.ASSIGN):
            init_expr = self.parse_expression()
        self.match(TokenType.SEMICOLON)
        return VarDeclStmt(is_let=is_let, name=name, type_annotation=type_ann, init_expr=init_expr, line=tok.line, col=tok.column)

    def parse_if_stmt(self) -> IfStmt:
        tok = self.expect(TokenType.IF)
        has_paren = self.match(TokenType.LPAREN)
        cond = self.parse_expression()
        if has_paren:
            self.expect(TokenType.RPAREN, "Expected ')' after if condition")
        then_branch = self.parse_block()
        else_branch = None
        if self.match(TokenType.ELSE):
            if self.peek().type == TokenType.IF:
                else_branch = self.parse_if_stmt()
            else:
                else_branch = self.parse_block()
        return IfStmt(condition=cond, then_branch=then_branch, else_branch=else_branch, line=tok.line, col=tok.column)

    def parse_while_stmt(self) -> WhileStmt:
        tok = self.expect(TokenType.WHILE)
        has_paren = self.match(TokenType.LPAREN)
        cond = self.parse_expression()
        if has_paren:
            self.expect(TokenType.RPAREN, "Expected ')' after while condition")
        body = self.parse_block()
        return WhileStmt(condition=cond, body=body, line=tok.line, col=tok.column)

    def parse_for_stmt(self) -> ASTNode:
        tok = self.expect(TokenType.FOR)
        has_paren = self.match(TokenType.LPAREN)
        
        # Check for-in: for (x in list) or for x in list
        if self.peek().type == TokenType.IDENTIFIER and self.peek(1).type == TokenType.IN:
            var_name = self.advance().value
            self.advance() # in
            iterable = self.parse_expression()
            if has_paren:
                self.expect(TokenType.RPAREN)
            body = self.parse_block()
            return ForInStmt(var_name=var_name, iterable=iterable, body=body, line=tok.line, col=tok.column)

        # Classic for: for (init; cond; post)
        init_stmt = None
        if self.peek().type != TokenType.SEMICOLON:
            if self.peek().type in (TokenType.VAR, TokenType.LET):
                init_stmt = self.parse_var_decl_stmt()
            else:
                init_stmt = self.parse_assignment_or_expr_stmt()
        else:
            self.match(TokenType.SEMICOLON)

        cond_expr = None
        if self.peek().type != TokenType.SEMICOLON:
            cond_expr = self.parse_expression()
        self.expect(TokenType.SEMICOLON, "Expected ';' in for loop")

        post_stmt = None
        if self.peek().type != (TokenType.RPAREN if has_paren else TokenType.LBRACE):
            post_stmt = self.parse_assignment_or_expr_stmt()

        if has_paren:
            self.expect(TokenType.RPAREN, "Expected ')' in for loop")
        body = self.parse_block()
        return ForStmt(init=init_stmt, condition=cond_expr, post=post_stmt, body=body, line=tok.line, col=tok.column)

    def parse_return_stmt(self) -> ReturnStmt:
        tok = self.expect(TokenType.RETURN)
        val = None
        if self.peek().type not in (TokenType.SEMICOLON, TokenType.RBRACE, TokenType.EOF):
            val = self.parse_expression()
        self.match(TokenType.SEMICOLON)
        return ReturnStmt(value=val, line=tok.line, col=tok.column)

    def parse_wing_stmt(self) -> WingStmt:
        tok = self.expect(TokenType.WING)
        body = self.parse_block()
        return WingStmt(body=body, line=tok.line, col=tok.column)

    def parse_spark_stmt(self) -> SparkStmt:
        tok = self.expect(TokenType.SPARK)
        self.expect(TokenType.LPAREN)
        event_expr = self.parse_expression()
        self.expect(TokenType.RPAREN)
        body = self.parse_block()
        return SparkStmt(event_expr=event_expr, body=body, line=tok.line, col=tok.column)

    def parse_assignment_or_expr_stmt(self) -> ASTNode:
        expr = self.parse_expression()
        # Flow send: ch <- val
        if self.match(TokenType.FLOW_OP):
            val = self.parse_expression()
            self.match(TokenType.SEMICOLON)
            return FlowSendStmt(target=expr, value=val, line=expr.line, col=expr.col)

        # Assignment: target = val, +=, -=, etc.
        if self.peek().type in (TokenType.ASSIGN, TokenType.PLUS_ASSIGN, TokenType.MINUS_ASSIGN, TokenType.STAR_ASSIGN, TokenType.SLASH_ASSIGN):
            op_tok = self.advance()
            val = self.parse_expression()
            self.match(TokenType.SEMICOLON)
            return AssignmentStmt(target=expr, op=op_tok.value, value=val, line=expr.line, col=expr.col)

        self.match(TokenType.SEMICOLON)
        return ExprStmt(expr=expr, line=expr.line, col=expr.col)

    # --- Expressions & Precedence Climbing ---

    def parse_expression(self) -> Any:
        return self.parse_logical_or()

    def parse_logical_or(self) -> Any:
        left = self.parse_logical_and()
        while self.match(TokenType.OR):
            op_tok = self.tokens[self.pos - 1]
            right = self.parse_logical_and()
            left = BinaryExpr(left=left, op="||", right=right, line=op_tok.line, col=op_tok.column)
        return left

    def parse_logical_and(self) -> Any:
        left = self.parse_equality()
        while self.match(TokenType.AND):
            op_tok = self.tokens[self.pos - 1]
            right = self.parse_equality()
            left = BinaryExpr(left=left, op="&&", right=right, line=op_tok.line, col=op_tok.column)
        return left

    def parse_equality(self) -> Any:
        left = self.parse_relational()
        while self.peek().type in (TokenType.EQUAL, TokenType.NOT_EQUAL):
            op_tok = self.advance()
            right = self.parse_relational()
            left = BinaryExpr(left=left, op=op_tok.value, right=right, line=op_tok.line, col=op_tok.column)
        return left

    def parse_relational(self) -> Any:
        left = self.parse_additive()
        while self.peek().type in (TokenType.LESS, TokenType.LESS_EQUAL, TokenType.GREATER, TokenType.GREATER_EQUAL):
            op_tok = self.advance()
            right = self.parse_additive()
            left = BinaryExpr(left=left, op=op_tok.value, right=right, line=op_tok.line, col=op_tok.column)
        return left

    def parse_additive(self) -> Any:
        left = self.parse_multiplicative()
        while self.peek().type in (TokenType.PLUS, TokenType.MINUS):
            op_tok = self.advance()
            right = self.parse_multiplicative()
            left = BinaryExpr(left=left, op=op_tok.value, right=right, line=op_tok.line, col=op_tok.column)
        return left

    def parse_multiplicative(self) -> Any:
        left = self.parse_unary()
        while self.peek().type in (TokenType.STAR, TokenType.SLASH, TokenType.PERCENT):
            op_tok = self.advance()
            right = self.parse_unary()
            left = BinaryExpr(left=left, op=op_tok.value, right=right, line=op_tok.line, col=op_tok.column)
        return left

    def parse_unary(self) -> Any:
        if self.peek().type in (TokenType.NOT, TokenType.MINUS, TokenType.PLUS):
            tok = self.advance()
            operand = self.parse_unary()
            return UnaryExpr(op=tok.value, operand=operand, line=tok.line, col=tok.column)
        elif self.peek().type == TokenType.FLOW_OP:
            # Flow receive: <-ch
            tok = self.advance()
            ch = self.parse_unary()
            return FlowReceiveExpr(channel=ch, line=tok.line, col=tok.column)
        elif self.peek().type == TokenType.GLIDE:
            tok = self.advance()
            expr = self.parse_unary()
            return GlideExpr(expr=expr, line=tok.line, col=tok.column)
        return self.parse_postfix()

    def parse_postfix(self) -> Any:
        expr = self.parse_primary()
        while True:
            if self.match(TokenType.DOT):
                # Allow identifier or keyword as member name (e.g. Robot.new, flow.new, etc.)
                m_tok = self.advance()
                m_name = m_tok.raw or str(m_tok.value)
                expr = MemberExpr(object=expr, member=m_name, line=m_tok.line, col=m_tok.column)
            elif self.peek().type == TokenType.LPAREN:
                self.advance()
                args = []
                if self.peek().type != TokenType.RPAREN:
                    while True:
                        # Named or positional arg: e.g. (to: "next") or (x)
                        if self.peek().type in (TokenType.IDENTIFIER, TokenType.NEW) and self.peek(1).type == TokenType.COLON:
                            arg_tok = self.advance()
                            arg_name = arg_tok.raw or str(arg_tok.value)
                            self.advance() # :
                            arg_val = self.parse_expression()
                            args.append((arg_name, arg_val))
                        else:
                            args.append(self.parse_expression())
                        if not self.match(TokenType.COMMA):
                            break
                rparen = self.expect(TokenType.RPAREN, "Expected ')'")
                trailing = None
                # Trailing block support: Button("Mulai") { onClick: { ... } } or wing { ... }
                if self.peek().type == TokenType.LBRACE:
                    trailing = self.parse_block()
                expr = CallExpr(callee=expr, arguments=args, trailing_closure=trailing, line=expr.line, col=expr.col)
            elif self.match(TokenType.LBRACKET):
                idx = self.parse_expression()
                self.expect(TokenType.RBRACKET, "Expected ']'")
                expr = IndexExpr(object=expr, index=idx, line=expr.line, col=expr.col)
            elif isinstance(expr, IdentifierExpr) and self.peek().type == TokenType.LBRACE and expr.name[0].isupper():
                # Struct / UI element initialization: Robot{ name: name } or Column { ... }
                lbrace = self.advance()
                props: Dict[str, Any] = {}
                children: List[Any] = []
                while not self.is_eof() and self.peek().type != TokenType.RBRACE:
                    if (self.peek().type == TokenType.IDENTIFIER or self.peek().type in (TokenType.NEW, TokenType.VAR, TokenType.LET)) and self.peek(1).type == TokenType.COLON:
                        key_tok = self.advance()
                        key = key_tok.raw or str(key_tok.value)
                        self.advance() # :
                        val = self.parse_expression()
                        props[key] = val
                        self.match(TokenType.COMMA)
                    else:
                        child = self.parse_expression()
                        children.append(child)
                        self.match(TokenType.COMMA)
                self.expect(TokenType.RBRACE, "Expected '}'")
                if children:
                    expr = UIElementExpr(element_name=expr.name, props=props, children=children, line=lbrace.line, col=lbrace.column)
                else:
                    expr = StructInitExpr(type_name=expr.name, fields=props, line=lbrace.line, col=lbrace.column)
            else:
                break
        return expr

    def parse_primary(self) -> Any:
        tok = self.peek()

        if tok.type in (TokenType.INT_LITERAL, TokenType.FLOAT_LITERAL, TokenType.BOOL_LITERAL, TokenType.NULL_LITERAL, TokenType.STRING_LITERAL):
            self.advance()
            raw_t = "Int" if tok.type == TokenType.INT_LITERAL else (
                "Float" if tok.type == TokenType.FLOAT_LITERAL else (
                    "Bool" if tok.type == TokenType.BOOL_LITERAL else (
                        "Null" if tok.type == TokenType.NULL_LITERAL else "String"
                    )
                )
            )
            return LiteralExpr(value=tok.value, raw_type=raw_t, line=tok.line, col=tok.column)

        if tok.type == TokenType.INTERPOLATED_STRING:
            self.advance()
            parts: List[Tuple[bool, Any]] = []
            for is_expr, content in tok.value:
                if is_expr:
                    # Parse expression from sub-source
                    from src.lexer import Lexer
                    sub_lex = Lexer(content, filename=self.filename)
                    sub_tokens = sub_lex.tokenize()
                    sub_parser = Parser(sub_tokens, filename=self.filename)
                    expr_ast = sub_parser.parse_expression()
                    parts.append((True, expr_ast))
                else:
                    parts.append((False, content))
            return InterpolatedStringExpr(parts=parts, line=tok.line, col=tok.column)

        if tok.type in (TokenType.IDENTIFIER, TokenType.FLOW, TokenType.THIS, TokenType.NEW, TokenType.UI, TokenType.COMPONENT):
            self.advance()
            name = tok.raw or str(tok.value)
            return IdentifierExpr(name=name, line=tok.line, col=tok.column)

        if tok.type == TokenType.LPAREN:
            self.advance()
            expr = self.parse_expression()
            self.expect(TokenType.RPAREN, "Expected ')'")
            return expr

        if tok.type == TokenType.LBRACKET:
            # Array literal: [1, 2, 3]
            self.advance()
            elements = []
            if self.peek().type != TokenType.RBRACKET:
                while True:
                    elements.append(self.parse_expression())
                    if not self.match(TokenType.COMMA):
                        break
            self.expect(TokenType.RBRACKET, "Expected ']'")
            return ArrayExpr(elements=elements, line=tok.line, col=tok.column)

        if tok.type == TokenType.FUNC:
            fn_tok = self.advance()
            fn_name = ""
            if self.peek().type == TokenType.IDENTIFIER:
                fn_name = self.advance().value
            params = self.parse_parameter_list()
            ret_type = None
            if self.match(TokenType.ARROW):
                ret_type = self.parse_type()
            body = self.parse_block()
            return FunctionDecl(name=fn_name, params=params, return_type=ret_type, body=body, line=fn_tok.line, col=fn_tok.column)

        if tok.type == TokenType.LBRACE:
            # Map literal: {"a": 1, "b": 2} or Block
            self.advance()
            entries: List[Tuple[Any, Any]] = []
            if self.peek().type != TokenType.RBRACE:
                while True:
                    key = self.parse_expression()
                    self.expect(TokenType.COLON, "Expected ':' in map entry")
                    val = self.parse_expression()
                    entries.append((key, val))
                    if not self.match(TokenType.COMMA):
                        break
            self.expect(TokenType.RBRACE, "Expected '}'")
            return MapExpr(entries=entries, line=tok.line, col=tok.column)

        raise ParserError(f"Unexpected token in expression: {tok.type.name} ({tok.value!r})", tok)
