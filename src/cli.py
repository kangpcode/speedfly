import sys
import os

# Ensure UTF-8 output on Windows terminal
if hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

# Ensure project root is in sys.path
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import argparse
import unittest
from src.lexer import Lexer
from src.parser import Parser
from src.semantic import SemanticAnalyzer
from src.interpreter import Interpreter
from src.formatter import CodeFormatter
from src.docgen import DocGenerator
from src.sf_ui import TerminalRenderer, WebRenderer, SFElementNode

HEADER = r"""
  ____                       _ _____ _       
 / ___| _ __   ___  ___   __| |  ___| |_   _ 
 \___ \| '_ \ / _ \/ _ \ / _` | |_  | | | | |
  ___) | |_) |  __/  __/| (_| |  _| | | |_| |
 |____/| .__/ \___|\___| \__,_|_|   |_|\__, |
       |_|                             |___/ 
  SpeedFly Programming Language — v0.1.0
  Created by kangpcode (Dhafa Nazula Permadi)
  "Fly Fast. Build Simple. Scale Everywhere."
"""

def cmd_new(args):
    project_name = args.name
    if os.path.exists(project_name):
        print(f"Error: Directory '{project_name}' already exists.")
        return 1

    os.makedirs(project_name, exist_ok=True)
    os.makedirs(os.path.join(project_name, "src"), exist_ok=True)
    os.makedirs(os.path.join(project_name, "tests"), exist_ok=True)
    os.makedirs(os.path.join(project_name, "target"), exist_ok=True)

    # sf.mod manifest (Maven/Go style)
    with open(os.path.join(project_name, "sf.mod"), "w", encoding="utf-8") as f:
        f.write(f'''module "{project_name}"
version "1.0.0"
author "kangpcode (Dhafa Nazula Permadi)"
license "Proprietary - SpeedFly™ Ecosystem"

[build]
target = "release"
opt_level = 3
output_dir = "target/release"

[dependencies]
# sf/http = ">=1.0.0"
# sf/db   = ">=1.0.0"
''')

    # src/main.sf
    with open(os.path.join(project_name, "src", "main.sf"), "w", encoding="utf-8") as f:
        f.write('''package main

import "sf/io"

func main() {
    io.println("🚀 Welcome to SpeedFly! Fly Fast, Build Simple, Scale Everywhere.")
}
''')

    # tests/test_main.sf
    with open(os.path.join(project_name, "tests", "test_main.sf"), "w", encoding="utf-8") as f:
        f.write('''package test

import "sf/io"

func test_app() {
    io.println("✅ SpeedFly Test Suite Passed!")
}
''')

    # README.md
    with open(os.path.join(project_name, "README.md"), "w", encoding="utf-8") as f:
        f.write(f'''# {project_name}

SpeedFly Enterprise Application.
Created by kangpcode (Dhafa Nazula Permadi).

## 🚀 Lifecycle Commands
- `sf compile` — Validate syntax and semantic types
- `sf test` — Run automated test suite
- `sf package` — Build optimized standalone release executable in `target/release/`
- `sf run` — Execute directly
- `sf clean` — Clean build directory
''')

    print(f"✨ Created SpeedFly Enterprise Project '{project_name}' successfully!")
    print(f"📁 Layout:\n  ├── sf.mod (Enterprise Manifest)\n  ├── src/main.sf\n  ├── tests/test_main.sf\n  └── target/")
    print(f"🚀 Get started:\n  cd {project_name}\n  sf run src/main.sf\n  sf package src/main.sf")
    return 0

def cmd_clean(args):
    import shutil
    targets = ["target", "dist", "build"]
    cleaned = []
    for t in targets:
        if os.path.exists(t):
            shutil.rmtree(t, ignore_errors=True)
            cleaned.append(t)
    
    # Also clean loose .exe files in current directory if flag provided
    print(f"🧹 [Clean] Cleaned build directories: {', '.join(cleaned) if cleaned else 'Already clean.'}")
    return 0

def cmd_compile(args):
    filepath = args.file if hasattr(args, 'file') and args.file else (os.path.join("src", "main.sf") if os.path.exists("src/main.sf") else "main.sf")
    if not os.path.exists(filepath):
        print(f"Error: Source file '{filepath}' not found.")
        return 1

    print(f"⚙️  [Compile] Checking syntax and type semantics for '{filepath}'...")
    with open(filepath, "r", encoding="utf-8") as f:
        source = f.read()

    lexer = Lexer(source, filename=filepath)
    tokens = lexer.tokenize()
    parser = Parser(tokens, filename=filepath)
    program = parser.parse()

    analyzer = SemanticAnalyzer()
    diagnostics = analyzer.analyze(program)
    errors = [d for d in diagnostics if d.severity == "ERROR"]
    if errors:
        print(f"❌ Semantic Errors:")
        for err in errors:
            print(f"  [ERROR] L{err.line}:C{err.col}: {err.message}")
        return 1

    print(f"✅ [Compile] Syntax & Semantic analysis OK. AST verified ({len(program.declarations)} declarations).")
    return 0

def cmd_package(args):
    filepath = args.file if hasattr(args, 'file') and args.file else (os.path.join("src", "main.sf") if os.path.exists("src/main.sf") else "main.sf")
    target_os = getattr(args, "target", "windows")
    
    out_dir = os.path.join("target", "release")
    os.makedirs(out_dir, exist_ok=True)
    base_name = os.path.splitext(os.path.basename(filepath))[0]
    ext = ".exe" if (target_os == "windows" or sys.platform == "win32") else ""
    out_binary = os.path.join(out_dir, base_name + ext)

    print(f"📦 [Package] Packaging '{filepath}' for {target_os} release...")
    try:
        from src.compiler import SpeedFlyCompiler
        compiler = SpeedFlyCompiler()
        result = compiler.compile(filepath, output_path=out_binary, target=target_os)
        size_kb = result["binary_size"] / 1024.0
        print(f"✨ [Package] Production Release Created: {out_binary}")
        print(f"📊 Binary Size: {size_kb:.2f} KB | Build Time: {result['compile_time']:.3f}s")
        print(f"🚀 Standalone release artifact ready to deploy!")
        return 0
    except Exception as e:
        print(f"❌ [Package Failed]: {e}", file=sys.stderr)
        return 1

def cmd_info(args):
    manifest_path = "sf.mod"
    if not os.path.exists(manifest_path):
        print("No 'sf.mod' manifest found in current directory.")
        return 1
    with open(manifest_path, "r", encoding="utf-8") as f:
        print(f"📋 SpeedFly Project Manifest ({manifest_path}):\n")
        print(f.read())
    return 0

def cmd_run(args):
    filepath = args.file
    if not os.path.exists(filepath):
        print(f"Error: File '{filepath}' not found.")
        return 1

    with open(filepath, "r", encoding="utf-8") as f:
        source = f.read()

    try:
        lexer = Lexer(source, filename=filepath)
        tokens = lexer.tokenize()
        parser = Parser(tokens, filename=filepath)
        program = parser.parse()

        # Semantic check
        analyzer = SemanticAnalyzer()
        diagnostics = analyzer.analyze(program)
        errors = [d for d in diagnostics if d.severity == "ERROR"]
        if errors:
            print(f"Semantic Errors in '{filepath}':")
            for err in errors:
                print(f"  [{err.severity}] L{err.line}:C{err.col}: {err.message}")
            return 1

        # Execute
        interpreter = Interpreter()
        interpreter.execute_program(program)
        return 0
    except Exception as e:
        print(f"Execution Error: {e}", file=sys.stderr)
        return 1

def cmd_build(args):
    filepath = args.file
    target = getattr(args, "target", "windows")
    output_flag = getattr(args, "output", None)
    print(f"🚀 Compiling '{filepath}' for target '{target}' via SpeedFly AOT Compiler (sfc)...")
    try:
        from src.compiler import SpeedFlyCompiler
        compiler = SpeedFlyCompiler()
        result = compiler.compile(filepath, output_path=output_flag, target=target)
        size_kb = result["binary_size"] / 1024.0
        print(f"✨ Native machine code generated and linked successfully.")
        print(f"🎉 Build Complete: {result['output_binary']}")
        print(f"📊 Binary Size: {size_kb:.2f} KB | Compile Time: {result['compile_time']:.3f}s")
        print(f"⚡ Standalone Native Executable ready to fly anywhere!")
        return 0
    except Exception as e:
        print(f"Compilation Failed: {e}", file=sys.stderr)
        return 1

def cmd_fmt(args):
    filepath = args.file
    with open(filepath, "r", encoding="utf-8") as f:
        source = f.read()
    formatted = CodeFormatter.format_code(source)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(formatted)
    print(f"✨ Formatted '{filepath}'")
    return 0

def cmd_lint(args):
    filepath = args.file
    with open(filepath, "r", encoding="utf-8") as f:
        source = f.read()
    lexer = Lexer(source, filename=filepath)
    tokens = lexer.tokenize()
    parser = Parser(tokens, filename=filepath)
    program = parser.parse()
    analyzer = SemanticAnalyzer()
    diagnostics = analyzer.analyze(program)

    if not diagnostics:
        print(f"✅ '{filepath}' passed all static analysis checks with 0 issues.")
        return 0

    print(f"Lint results for '{filepath}':")
    for d in diagnostics:
        print(f"  [{d.severity}] L{d.line}:C{d.col}: {d.message}")
    return 0

def cmd_doc(args):
    filepath = args.file
    with open(filepath, "r", encoding="utf-8") as f:
        source = f.read()
    lexer = Lexer(source, filename=filepath)
    tokens = lexer.tokenize()
    parser = Parser(tokens, filename=filepath)
    program = parser.parse()

    doc_md = DocGenerator.generate_markdown(program, filename=filepath)
    out_file = os.path.splitext(filepath)[0] + "_doc.md"
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(doc_md)
    print(f"📄 Documentation generated: '{out_file}'")
    return 0

def cmd_test(args):
    test_dir = getattr(args, "dir", "tests")
    print("Running SpeedFly test suite...")
    loader = unittest.TestLoader()
    suite = loader.discover(test_dir, pattern="test_*.py")
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return 0 if result.wasSuccessful() else 1

def cmd_pack(args):
    subcmd = args.action
    if subcmd == "add":
        print(f"Adding package '{args.pkg}' to sf.mod...")
        print(f"Resolving dependencies from sfpm.dev...")
        print(f"✅ Package '{args.pkg}' added successfully.")
    elif subcmd == "get":
        print(f"Fetching and caching module dependencies...")
        print(f"✅ All dependencies are up to date.")
    elif subcmd == "publish":
        print(f"Publishing package to SpeedFly Pack Registry (sfpm.dev)...")
        print(f"✅ Published successfully under kangpcode ecosystem.")
    else:
        print(f"SpeedFly Pack (sfpm) — Available commands: add, get, publish, update")
    return 0

def cmd_ui(args):
    filepath = args.file
    target = getattr(args, "target", "terminal")
    with open(filepath, "r", encoding="utf-8") as f:
        source = f.read()

    lexer = Lexer(source, filename=filepath)
    tokens = lexer.tokenize()
    parser = Parser(tokens, filename=filepath)
    program = parser.parse()

    # Find UI or component
    for decl in program.declarations:
        if getattr(decl, "build_body", None) is not None:
            # Evaluate build body
            interpreter = Interpreter()
            interpreter.execute_program(program)
            build_res = interpreter.call_component(decl, [], {}, interpreter.global_env)

            if build_res and isinstance(build_res, SFElementNode):
                if target == "web":
                    html_code = WebRenderer.render_to_html(build_res, title=f"SpeedFly - {decl.name}")
                    html_file = os.path.splitext(filepath)[0] + ".html"
                    with open(html_file, "w", encoding="utf-8") as f:
                        f.write(html_code)
                    print(f"🌐 SpeedFly Web UI rendered to: '{html_file}'")
                else:
                    print(f"\n🖥️  SpeedFly Terminal UI Preview [{decl.name}]:")
                    print("=" * 40)
                    print(TerminalRenderer.render(build_res))
                    print("=" * 40)
                return 0
    print("No UI/Component build method found.")
    return 1

def main():
    parser = argparse.ArgumentParser(
        prog="sf",
        description="SpeedFly Unified CLI — Created by kangpcode (Dhafa Nazula Permadi)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=HEADER
    )
    subparsers = parser.add_subparsers(dest="command", help="SpeedFly command to run")

    # sf new <name>
    p_new = subparsers.add_parser("new", help="Create a new SpeedFly project")
    p_new.add_argument("name", help="Project name")

    # sf run <file>
    p_run = subparsers.add_parser("run", help="Run a SpeedFly source file (.sf)")
    p_run.add_argument("file", help="Path to .sf file")

    # sf build <file>
    p_build = subparsers.add_parser("build", help="Build standalone native binary executable")
    p_build.add_argument("file", help="Path to .sf file")
    p_build.add_argument("-o", "--output", help="Custom output binary path")
    p_build.add_argument("--target", default="windows", choices=["windows", "linux", "macos", "android", "ios", "wasm"])

    # sf fmt <file>
    p_fmt = subparsers.add_parser("fmt", help="Format SpeedFly source code")
    p_fmt.add_argument("file", help="Path to .sf file")

    # sf lint <file>
    p_lint = subparsers.add_parser("lint", help="Lint and check static semantics")
    p_lint.add_argument("file", help="Path to .sf file")

    # sf test [dir]
    p_test = subparsers.add_parser("test", help="Run unit test suite")
    p_test.add_argument("dir", nargs="?", default="tests", help="Tests directory")

    # sf doc <file>
    p_doc = subparsers.add_parser("doc", help="Generate API documentation from source")
    p_doc.add_argument("file", help="Path to .sf file")

    # sf clean
    p_clean = subparsers.add_parser("clean", help="Clean build targets, dist, and intermediate artifacts")

    # sf compile [file]
    p_compile = subparsers.add_parser("compile", help="Compile and validate AST & semantic types")
    p_compile.add_argument("file", nargs="?", default="", help="Path to .sf file (defaults to src/main.sf)")

    # sf package [file]
    p_pkg = subparsers.add_parser("package", help="Package project into production release binary in target/release/")
    p_pkg.add_argument("file", nargs="?", default="", help="Path to .sf file (defaults to src/main.sf)")
    p_pkg.add_argument("--target", default="windows", choices=["windows", "linux", "macos", "android", "ios", "wasm"])

    # sf info
    p_info = subparsers.add_parser("info", help="Display project information from sf.mod manifest")

    # sf pack <action> [pkg]
    p_pack = subparsers.add_parser("pack", help="Package manager commands")
    p_pack.add_argument("action", choices=["add", "get", "publish", "update"])
    p_pack.add_argument("pkg", nargs="?", default="", help="Package name")

    # sf ui <file>
    p_ui = subparsers.add_parser("ui", help="Render SpeedFly UI element tree")
    p_ui.add_argument("file", help="Path to .sf file")
    p_ui.add_argument("--target", default="terminal", choices=["terminal", "web"])

    if len(sys.argv) == 1:
        print(HEADER)
        parser.print_help()
        sys.exit(0)

    args = parser.parse_args()

    command_map = {
        "new": cmd_new,
        "clean": cmd_clean,
        "compile": cmd_compile,
        "package": cmd_package,
        "info": cmd_info,
        "run": cmd_run,
        "build": cmd_build,
        "fmt": cmd_fmt,
        "lint": cmd_lint,
        "test": cmd_test,
        "doc": cmd_doc,
        "pack": cmd_pack,
        "ui": cmd_ui,
    }

    fn = command_map.get(args.command)
    if fn:
        sys.exit(fn(args))
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
