# SpeedFly Programming Language
# Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.

import unittest
from src.lexer import Lexer
from src.parser import Parser
from src.ast_nodes import Program, ClassDecl, FunctionDecl, WingStmt, ReturnStmt

class TestParser(unittest.TestCase):
    def test_class_parsing(self):
        source = '''
        class Robot {
            var name: String
            var speed: Int = 100

            func new(name: String) -> Robot {
                return Robot{ name: name }
            }

            func run() {
                io.print(name)
            }
        }
        '''
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        program = parser.parse()

        self.assertEqual(len(program.declarations), 1)
        cls = program.declarations[0]
        self.assertIsInstance(cls, ClassDecl)
        self.assertEqual(cls.name, "Robot")
        self.assertEqual(len(cls.fields), 2)
        self.assertIsNotNone(cls.constructor)
        self.assertEqual(len(cls.methods), 1)
        self.assertEqual(cls.methods[0].name, "run")

    def test_wing_concurrency_parsing(self):
        source = '''
        func main() {
            wing {
                io.print("Paralel")
            }
        }
        '''
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        program = parser.parse()

        fn = program.declarations[0]
        self.assertIsInstance(fn, FunctionDecl)
        stmt = fn.body.statements[0]
        self.assertIsInstance(stmt, WingStmt)

if __name__ == '__main__':
    unittest.main()
