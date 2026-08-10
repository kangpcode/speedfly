# SpeedFly Programming Language
# Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.

import unittest
from src.lexer import Lexer
from src.token_types import TokenType

class TestLexer(unittest.TestCase):
    def test_basic_tokens(self):
        source = 'let x: Int = 42\nvar y: Float = 3.14'
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        self.assertEqual(tokens[0].type, TokenType.LET)
        self.assertEqual(tokens[1].type, TokenType.IDENTIFIER)
        self.assertEqual(tokens[1].value, 'x')
        self.assertEqual(tokens[2].type, TokenType.COLON)
        self.assertEqual(tokens[3].type, TokenType.IDENTIFIER)
        self.assertEqual(tokens[3].value, 'Int')
        self.assertEqual(tokens[4].type, TokenType.ASSIGN)
        self.assertEqual(tokens[5].type, TokenType.INT_LITERAL)
        self.assertEqual(tokens[5].value, 42)

    def test_speedfly_keywords(self):
        source = 'wing flow spark nest glide'
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        self.assertEqual(tokens[0].type, TokenType.WING)
        self.assertEqual(tokens[1].type, TokenType.FLOW)
        self.assertEqual(tokens[2].type, TokenType.SPARK)
        self.assertEqual(tokens[3].type, TokenType.NEST)
        self.assertEqual(tokens[4].type, TokenType.GLIDE)

    def test_operators(self):
        source = '<- -> += == != && ||'
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        self.assertEqual(tokens[0].type, TokenType.FLOW_OP)
        self.assertEqual(tokens[1].type, TokenType.ARROW)
        self.assertEqual(tokens[2].type, TokenType.PLUS_ASSIGN)
        self.assertEqual(tokens[3].type, TokenType.EQUAL)
        self.assertEqual(tokens[4].type, TokenType.NOT_EQUAL)
        self.assertEqual(tokens[5].type, TokenType.AND)
        self.assertEqual(tokens[6].type, TokenType.OR)

    def test_string_interpolation(self):
        source = '"Hello, ${name} is ${speed} km/h"'
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        
        self.assertEqual(tokens[0].type, TokenType.INTERPOLATED_STRING)
        segments = tokens[0].value
        self.assertEqual(len(segments), 5)
        self.assertEqual(segments[0], (False, "Hello, "))
        self.assertEqual(segments[1], (True, "name"))
        self.assertEqual(segments[2], (False, " is "))
        self.assertEqual(segments[3], (True, "speed"))
        self.assertEqual(segments[4], (False, " km/h"))

if __name__ == '__main__':
    unittest.main()
