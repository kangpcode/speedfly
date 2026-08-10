# SpeedFly Programming Language
# Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.

import unittest
from src.lexer import Lexer
from src.parser import Parser
from src.interpreter import Interpreter

class TestInterpreter(unittest.TestCase):
    def run_source(self, source: str):
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        program = parser.parse()
        interp = Interpreter()
        return interp.execute_program(program), interp

    def test_arithmetic_and_variables(self):
        source = '''
        func main() -> Int {
            let a = 10
            let b = 20
            var c = a + b * 2
            return c
        }
        '''
        res, _ = self.run_source(source)
        self.assertEqual(res, 50)

    def test_fibonacci_recursion(self):
        source = '''
        func fib(n: Int) -> Int {
            if (n <= 1) {
                return n
            }
            return fib(n - 1) + fib(n - 2)
        }

        func main() -> Int {
            return fib(7)
        }
        '''
        res, _ = self.run_source(source)
        self.assertEqual(res, 13)

    def test_oop_instantiation_and_methods(self):
        source = '''
        class Counter {
            var val: Int = 0

            func new(start: Int) -> Counter {
                return Counter{ val: start }
            }

            func inc(amount: Int) {
                val += amount
            }

            func get_val() -> Int {
                return val
            }
        }

        func main() -> Int {
            let c = Counter.new(10)
            c.inc(5)
            c.inc(10)
            return c.get_val()
        }
        '''
        res, _ = self.run_source(source)
        self.assertEqual(res, 25)

if __name__ == '__main__':
    unittest.main()
