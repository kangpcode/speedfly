# SpeedFly Programming Language — Native AOT Compiler (sfc)
# Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.

import os
import sys
import subprocess
import time
import shutil
from typing import Optional, Dict, Any
from src.lexer import Lexer
from src.parser import Parser
from src.semantic import SemanticAnalyzer
from src.codegen_go import NativeGoCodegen

class SpeedFlyCompiler:
    """SpeedFly Ahead-of-Time (AOT) Native Compiler (sfc)."""

    def __init__(self):
        self.codegen = NativeGoCodegen()

    def compile(self, source_path: str, output_path: Optional[str] = None, target: str = "windows") -> Dict[str, Any]:
        start_time = time.time()

        if not os.path.exists(source_path):
            raise FileNotFoundError(f"Source file not found: '{source_path}'")

        with open(source_path, "r", encoding="utf-8") as f:
            source = f.read()

        # 1. Lexical Analysis
        lexer = Lexer(source, filename=source_path)
        tokens = lexer.tokenize()

        # 2. Syntax Parsing (AST)
        parser = Parser(tokens, filename=source_path)
        program = parser.parse()

        # 3. Semantic & Type Analysis
        analyzer = SemanticAnalyzer()
        diagnostics = analyzer.analyze(program)
        errors = [d for d in diagnostics if d.severity == "ERROR"]
        if errors:
            err_msgs = [f"L{d.line}:C{d.col}: {d.message}" for d in errors]
            raise RuntimeError("Semantic Errors:\n  " + "\n  ".join(err_msgs))

        # 4. Native Code Generation
        native_code = self.codegen.generate(program)

        # 5. Output file setup
        base_name = os.path.splitext(os.path.basename(source_path))[0]
        out_dir = os.path.dirname(os.path.abspath(source_path))
        if output_path is None:
            ext = ".exe" if (target == "windows" or sys.platform == "win32") else ""
            output_path = os.path.join(out_dir, base_name + ext)

        # Write intermediate native source
        temp_go_file = os.path.join(out_dir, f"sf_build_{base_name}.go")
        with open(temp_go_file, "w", encoding="utf-8") as f:
            f.write(native_code)

        # 6. Native Toolchain Invocation (AOT Machine Code Compilation)
        env = os.environ.copy()
        if target == "windows":
            env["GOOS"] = "windows"
            env["GOARCH"] = "amd64"
        elif target == "linux":
            env["GOOS"] = "linux"
            env["GOARCH"] = "amd64"
        elif target == "macos":
            env["GOOS"] = "darwin"
            env["GOARCH"] = "arm64"
        elif target == "wasm":
            env["GOOS"] = "js"
            env["GOARCH"] = "wasm"

        build_cmd = ["go", "build", "-o", os.path.abspath(output_path), os.path.basename(temp_go_file)]
        proc = subprocess.run(build_cmd, capture_output=True, text=True, env=env, cwd=out_dir)

        # Clean up temporary intermediate file
        if os.path.exists(temp_go_file):
            try:
                os.remove(temp_go_file)
            except Exception:
                pass

        if proc.returncode != 0:
            raise RuntimeError(f"Native compilation failed:\n{proc.stderr}\n{proc.stdout}")

        elapsed = time.time() - start_time
        binary_size = os.path.getsize(output_path) if os.path.exists(output_path) else 0

        return {
            "success": True,
            "output_binary": output_path,
            "compile_time": elapsed,
            "binary_size": binary_size,
            "target": target,
        }
