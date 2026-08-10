# SpeedFly Programming Language
# Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.

import unittest
from src.lexer import Lexer
from src.parser import Parser
from src.ast_nodes import Program
from src.interpreter import Interpreter
from src.stdlib import sf_json_stringify, sf_json_parse, db_engine, sf_http_new, SFRequest, SFResponse

class TestFullstack(unittest.TestCase):
    def test_json_and_db(self):
        source = '''
        import "sf/json"
        import "sf/db"

        func main() -> Int {
            let col = db.collection("test_items")
            col.clear()
            let doc = col.insert({"name": "Laptop", "price": 1200})
            let found = col.find({"name": "Laptop"})
            return col.count()
        }
        '''
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        program = parser.parse()
        interp = Interpreter()
        res = interp.execute_program(program)
        self.assertEqual(res, 1)

    def test_http_router_and_handlers(self):
        source = '''
        import "sf/http"
        import "sf/json"

        func main() {
            let app = http.new()
            
            app.get("/api/user/:id", func(req, res) {
                res.json({"user_id": req.params.id, "status": "active"})
            })

            return app
        }
        '''
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        program = parser.parse()
        interp = Interpreter()
        app = interp.execute_program(program)

        self.assertIsNotNone(app)
        handler, params = app._match_route("GET", "/api/user/42")
        self.assertIsNotNone(handler)
        self.assertEqual(params, {"id": "42"})

        req = SFRequest("GET", "/api/user/42", {}, b"", params=params)
        res = SFResponse()
        handler(req, res)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'"user_id": "42"', res.body_content)

    def test_fullstack_ssr_rendering(self):
        source = '''
        import "sf/ui"

        component Greeting(name: String) {
            build() -> Element {
                return Column {
                    Text("Halo, ${name}!").bold()
                }
            }
        }

        func main() -> String {
            let comp = Greeting("Dhafa")
            return ui.render(comp, "Test Title")
        }
        '''
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        program = parser.parse()
        interp = Interpreter()
        html_out = interp.execute_program(program)

        self.assertIn("Test Title", html_out)
        self.assertIn("Halo, Dhafa!", html_out)
        self.assertIn("sf-container", html_out)

    def test_fullstack_app_routes(self):
        with open("examples/fullstack_app.sf", "r", encoding="utf-8") as f:
            source = f.read()

        lexer = Lexer(source)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        program = parser.parse()
        interp = Interpreter()

        # Execute program without blocking listen
        # Register classes, functions, ui
        interp.execute_program(Program(package=program.package, imports=program.imports, declarations=[
            d for d in program.declarations if not (hasattr(d, 'name') and d.name == 'main')
        ]))

        # Call TaskDashboard
        comp = interp.ui_components["TaskDashboard"]
        res = interp.call_component(comp, [5, "SpeedFly App"], {}, interp.global_env)
        self.assertIsNotNone(res)
        html = interp.eval(parser.parse_expression() if False else None, interp.global_env)
        from src.sf_ui import WebRenderer
        html_page = WebRenderer.render_to_html(res, title="Test")
        self.assertIn("SpeedFly App", html_page)
        self.assertIn("Total Tasks: 5", html_page)

if __name__ == '__main__':
    unittest.main()
