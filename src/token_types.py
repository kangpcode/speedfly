# SpeedFly Programming Language
# Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.

from enum import Enum, auto
from dataclasses import dataclass
from typing import Any, Optional

class TokenType(Enum):
    # Special
    EOF = auto()
    ERROR = auto()

    # Literals
    IDENTIFIER = auto()
    INT_LITERAL = auto()
    FLOAT_LITERAL = auto()
    STRING_LITERAL = auto()
    INTERPOLATED_STRING = auto()
    BOOL_LITERAL = auto()
    NULL_LITERAL = auto()

    # Keywords - Core & OOP
    PACKAGE = auto()
    IMPORT = auto()
    AS = auto()
    CLASS = auto()
    EXTENDS = auto()
    FUNC = auto()
    NEW = auto()
    RETURN = auto()
    THIS = auto()
    LET = auto()
    VAR = auto()

    # Keywords - Concurrency & Unique SpeedFly
    WING = auto()       # Concurrency block
    FLOW = auto()       # Channel primitive
    SPARK = auto()      # Event listener / trigger
    NEST = auto()       # Internal module / package
    GLIDE = auto()      # Async/await primitive

    # Keywords - UI Framework (SFUI)
    UI = auto()
    COMPONENT = auto()
    BUILD = auto()
    AT_STATE = auto()   # @state
    ON_MOUNT = auto()
    ON_UNMOUNT = auto()
    ON_UPDATE = auto()

    # Keywords - Control Flow
    IF = auto()
    ELSE = auto()
    WHILE = auto()
    FOR = auto()
    IN = auto()

    # Operators
    PLUS = auto()           # +
    MINUS = auto()          # -
    STAR = auto()           # *
    SLASH = auto()          # /
    PERCENT = auto()        # %
    ASSIGN = auto()         # =
    PLUS_ASSIGN = auto()    # +=
    MINUS_ASSIGN = auto()   # -=
    STAR_ASSIGN = auto()    # *=
    SLASH_ASSIGN = auto()   # /=

    EQUAL = auto()          # ==
    NOT_EQUAL = auto()      # !=
    LESS = auto()           # <
    LESS_EQUAL = auto()     # <=
    GREATER = auto()        # >
    GREATER_EQUAL = auto()  # >=

    AND = auto()            # &&
    OR = auto()             # ||
    NOT = auto()            # !

    ARROW = auto()          # ->
    FLOW_OP = auto()        # <-

    # Delimiters
    LPAREN = auto()         # (
    RPAREN = auto()         # )
    LBRACE = auto()         # {
    RBRACE = auto()         # }
    LBRACKET = auto()       # [
    RBRACKET = auto()       # ]
    COMMA = auto()          # ,
    DOT = auto()            # .
    COLON = auto()          # :
    SEMICOLON = auto()      # ;
    AT = auto()             # @

KEYWORDS = {
    "package": TokenType.PACKAGE,
    "import": TokenType.IMPORT,
    "as": TokenType.AS,
    "class": TokenType.CLASS,
    "extends": TokenType.EXTENDS,
    "func": TokenType.FUNC,
    "new": TokenType.NEW,
    "return": TokenType.RETURN,
    "this": TokenType.THIS,
    "let": TokenType.LET,
    "var": TokenType.VAR,
    "wing": TokenType.WING,
    "flow": TokenType.FLOW,
    "spark": TokenType.SPARK,
    "nest": TokenType.NEST,
    "glide": TokenType.GLIDE,
    "ui": TokenType.UI,
    "component": TokenType.COMPONENT,
    "build": TokenType.BUILD,
    "onMount": TokenType.ON_MOUNT,
    "onUnmount": TokenType.ON_UNMOUNT,
    "onUpdate": TokenType.ON_UPDATE,
    "if": TokenType.IF,
    "else": TokenType.ELSE,
    "while": TokenType.WHILE,
    "for": TokenType.FOR,
    "in": TokenType.IN,
    "true": TokenType.BOOL_LITERAL,
    "false": TokenType.BOOL_LITERAL,
    "null": TokenType.NULL_LITERAL,
}

@dataclass
class Token:
    type: TokenType
    value: Any
    line: int
    column: int
    raw: Optional[str] = None

    def __repr__(self) -> str:
        return f"Token({self.type.name}, {self.value!r}, L{self.line}:{self.column})"
