# SpeedFly Programming Language
# Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.

import unittest
from src.lexer import Lexer
from src.parser import Parser
from src.interpreter import Interpreter

class TestConcurrency(unittest.TestCase):
    def test_wing_and_flow_communication(self):
        source = '''
        func worker(ch: flow<Int>, num: Int) {
            ch <- num * 10
        }

        func main() -> Int {
            let ch = flow.new()
            wing {
                worker(ch, 5)
            }
            let res = <-ch
            return res
        }
        '''
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        program = parser.parse()
        interp = Interpreter()
        res = interp.execute_program(program)
        self.assertEqual(res, 50)

if __name__ == '__main__':
    unittest.main()
