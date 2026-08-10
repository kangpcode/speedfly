# SpeedFly Programming Language
# Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.

import re
from typing import List, Optional, Tuple, Any
from src.token_types import TokenType, Token, KEYWORDS

class LexerError(Exception):
    def __init__(self, message: str, line: int, column: int):
        super().__init__(f"LexerError at {line}:{column}: {message}")
        self.line = line
        self.column = column

class Lexer:
    def __init__(self, source: str, filename: str = "<stdin>"):
        self.source = source
        self.filename = filename
        self.pos = 0
        self.line = 1
        self.column = 1
        self.length = len(source)

    def peek(self, offset: int = 0) -> str:
        idx = self.pos + offset
        if idx < self.length:
            return self.source[idx]
        return ""

    def advance(self) -> str:
        if self.pos < self.length:
            ch = self.source[self.pos]
            self.pos += 1
            if ch == '\n':
                self.line += 1
                self.column = 1
            else:
                self.column += 1
            return ch
        return ""

    def match(self, expected: str) -> bool:
        if self.peek() == expected:
            self.advance()
            return True
        return False

    def skip_whitespace_and_comments(self):
        while self.pos < self.length:
            ch = self.peek()
            if ch in (' ', '\t', '\r', '\n'):
                self.advance()
            elif ch == '/' and self.peek(1) == '/':
                # Single-line comment
                while self.pos < self.length and self.peek() != '\n':
                    self.advance()
            elif ch == '/' and self.peek(1) == '*':
                # Multi-line comment
                self.advance() # /
                self.advance() # *
                while self.pos < self.length:
                    if self.peek() == '*' and self.peek(1) == '/':
                        self.advance() # *
                        self.advance() # /
                        break
                    self.advance()
            else:
                break

    def tokenize(self) -> List[Token]:
        tokens: List[Token] = []
        while self.pos < self.length:
            self.skip_whitespace_and_comments()
            if self.pos >= self.length:
                break

            start_line = self.line
            start_col = self.column
            ch = self.advance()

            # Handle @state decorator
            if ch == '@':
                name = ""
                while self.pos < self.length and (self.peek().isalnum() or self.peek() == '_'):
                    name += self.advance()
                if name == "state":
                    tokens.append(Token(TokenType.AT_STATE, "@state", start_line, start_col))
                else:
                    tokens.append(Token(TokenType.AT, "@" + name, start_line, start_col))
                continue

            # Identifiers and keywords
            if ch.isalpha() or ch == '_':
                ident = ch
                while self.pos < self.length and (self.peek().isalnum() or self.peek() == '_'):
                    ident += self.advance()
                
                tok_type = KEYWORDS.get(ident, TokenType.IDENTIFIER)
                val: Any = ident
                if tok_type == TokenType.BOOL_LITERAL:
                    val = (ident == "true")
                elif tok_type == TokenType.NULL_LITERAL:
                    val = None
                tokens.append(Token(tok_type, val, start_line, start_col, raw=ident))
                continue

            # Numbers
            if ch.isdigit():
                num_str = ch
                is_float = False
                if ch == '0' and (self.peek() in ('x', 'X')):
                    num_str += self.advance()
                    while self.pos < self.length and (self.peek().isdigit() or self.peek().lower() in 'abcdef'):
                        num_str += self.advance()
                    val = int(num_str, 16)
                    tokens.append(Token(TokenType.INT_LITERAL, val, start_line, start_col, raw=num_str))
                    continue

                while self.pos < self.length and self.peek().isdigit():
                    num_str += self.advance()
                
                if self.peek() == '.' and self.peek(1).isdigit():
                    is_float = True
                    num_str += self.advance() # .
                    while self.pos < self.length and self.peek().isdigit():
                        num_str += self.advance()

                if is_float:
                    tokens.append(Token(TokenType.FLOAT_LITERAL, float(num_str), start_line, start_col, raw=num_str))
                else:
                    tokens.append(Token(TokenType.INT_LITERAL, int(num_str), start_line, start_col, raw=num_str))
                continue

            # Strings (with interpolation ${...})
            if ch == '"':
                segments = []
                current_text = ""
                has_interpolation = False

                while self.pos < self.length and self.peek() != '"':
                    if self.peek() == '\\':
                        self.advance() # \
                        escaped = self.advance()
                        if escaped == 'n':
                            current_text += '\n'
                        elif escaped == 't':
                            current_text += '\t'
                        elif escaped == 'r':
                            current_text += '\r'
                        elif escaped == '"':
                            current_text += '"'
                        elif escaped == '\\':
                            current_text += '\\'
                        elif escaped == '$':
                            current_text += '$'
                        else:
                            current_text += escaped
                    elif self.peek() == '$' and self.peek(1) == '{':
                        has_interpolation = True
                        if current_text:
                            segments.append((False, current_text))
                            current_text = ""
                        self.advance() # $
                        self.advance() # {
                        expr_src = ""
                        brace_depth = 1
                        while self.pos < self.length and brace_depth > 0:
                            next_ch = self.advance()
                            if next_ch == '{':
                                brace_depth += 1
                                expr_src += next_ch
                            elif next_ch == '}':
                                brace_depth -= 1
                                if brace_depth > 0:
                                    expr_src += next_ch
                            else:
                                expr_src += next_ch
                        segments.append((True, expr_src.strip()))
                    else:
                        current_text += self.advance()

                if self.pos >= self.length or self.peek() != '"':
                    raise LexerError("Unterminated string literal", start_line, start_col)
                self.advance() # closing quote

                if current_text or not segments:
                    segments.append((False, current_text))

                if has_interpolation:
                    tokens.append(Token(TokenType.INTERPOLATED_STRING, segments, start_line, start_col))
                else:
                    tokens.append(Token(TokenType.STRING_LITERAL, current_text, start_line, start_col))
                continue

            # Single or multi-character operators
            if ch == '+':
                if self.match('='):
                    tokens.append(Token(TokenType.PLUS_ASSIGN, "+=", start_line, start_col))
                else:
                    tokens.append(Token(TokenType.PLUS, "+", start_line, start_col))
            elif ch == '-':
                if self.match('>'):
                    tokens.append(Token(TokenType.ARROW, "->", start_line, start_col))
                elif self.match('='):
                    tokens.append(Token(TokenType.MINUS_ASSIGN, "-=", start_line, start_col))
                else:
                    tokens.append(Token(TokenType.MINUS, "-", start_line, start_col))
            elif ch == '*':
                if self.match('='):
                    tokens.append(Token(TokenType.STAR_ASSIGN, "*=", start_line, start_col))
                else:
                    tokens.append(Token(TokenType.STAR, "*", start_line, start_col))
            elif ch == '/':
                if self.match('='):
                    tokens.append(Token(TokenType.SLASH_ASSIGN, "/=", start_line, start_col))
                else:
                    tokens.append(Token(TokenType.SLASH, "/", start_line, start_col))
            elif ch == '%':
                tokens.append(Token(TokenType.PERCENT, "%", start_line, start_col))
            elif ch == '=':
                if self.match('='):
                    tokens.append(Token(TokenType.EQUAL, "==", start_line, start_col))
                else:
                    tokens.append(Token(TokenType.ASSIGN, "=", start_line, start_col))
            elif ch == '!':
                if self.match('='):
                    tokens.append(Token(TokenType.NOT_EQUAL, "!=", start_line, start_col))
                else:
                    tokens.append(Token(TokenType.NOT, "!", start_line, start_col))
            elif ch == '<':
                if self.match('-'):
                    tokens.append(Token(TokenType.FLOW_OP, "<-", start_line, start_col))
                elif self.match('='):
                    tokens.append(Token(TokenType.LESS_EQUAL, "<=", start_line, start_col))
                else:
                    tokens.append(Token(TokenType.LESS, "<", start_line, start_col))
            elif ch == '>':
                if self.match('='):
                    tokens.append(Token(TokenType.GREATER_EQUAL, ">=", start_line, start_col))
                else:
                    tokens.append(Token(TokenType.GREATER, ">", start_line, start_col))
            elif ch == '&':
                if self.match('&'):
                    tokens.append(Token(TokenType.AND, "&&", start_line, start_col))
                else:
                    raise LexerError(f"Unexpected character '&', did you mean '&&'?", start_line, start_col)
            elif ch == '|':
                if self.match('|'):
                    tokens.append(Token(TokenType.OR, "||", start_line, start_col))
                else:
                    raise LexerError(f"Unexpected character '|', did you mean '||'?", start_line, start_col)
            elif ch == '(':
                tokens.append(Token(TokenType.LPAREN, "(", start_line, start_col))
            elif ch == ')':
                tokens.append(Token(TokenType.RPAREN, ")", start_line, start_col))
            elif ch == '{':
                tokens.append(Token(TokenType.LBRACE, "{", start_line, start_col))
            elif ch == '}':
                tokens.append(Token(TokenType.RBRACE, "}", start_line, start_col))
            elif ch == '[':
                tokens.append(Token(TokenType.LBRACKET, "[", start_line, start_col))
            elif ch == ']':
                tokens.append(Token(TokenType.RBRACKET, "]", start_line, start_col))
            elif ch == ',':
                tokens.append(Token(TokenType.COMMA, ",", start_line, start_col))
            elif ch == '.':
                tokens.append(Token(TokenType.DOT, ".", start_line, start_col))
            elif ch == ':':
                tokens.append(Token(TokenType.COLON, ":", start_line, start_col))
            elif ch == ';':
                tokens.append(Token(TokenType.SEMICOLON, ";", start_line, start_col))
            else:
                raise LexerError(f"Unexpected character: {ch!r}", start_line, start_col)

        tokens.append(Token(TokenType.EOF, "", self.line, self.column))
        return tokens
