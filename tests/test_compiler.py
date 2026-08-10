# SpeedFly Programming Language — Native AOT Compiler Unit Tests
# Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.

import unittest
import os
import subprocess
from src.compiler import SpeedFlyCompiler

class TestNativeCompiler(unittest.TestCase):
    """Test suite for the SpeedFly Native AOT Compiler (sfc)."""

    def setUp(self):
        self.compiler = SpeedFlyCompiler()
        self.temp_bin = os.path.join(os.path.dirname(__file__), "test_temp_native.exe")

    def tearDown(self):
        if os.path.exists(self.temp_bin):
            try:
                os.remove(self.temp_bin)
            except Exception:
                pass

    def test_native_compilation_hello(self):
        source_path = os.path.join(os.path.dirname(__file__), "..", "examples", "hello.sf")
        result = self.compiler.compile(source_path, output_path=self.temp_bin)
        self.assertTrue(result["success"])
        self.assertTrue(os.path.exists(self.temp_bin))
        self.assertGreater(result["binary_size"], 1000)

        # Execute native binary
        proc = subprocess.run([self.temp_bin], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0)
        self.assertIn("Welcome to SpeedFly Programming Language", proc.stdout)

    def test_native_compilation_fibonacci(self):
        source_path = os.path.join(os.path.dirname(__file__), "..", "examples", "fibonacci.sf")
        result = self.compiler.compile(source_path, output_path=self.temp_bin)
        self.assertTrue(result["success"])
        self.assertTrue(os.path.exists(self.temp_bin))

        proc = subprocess.run([self.temp_bin], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0)
        self.assertIn("fib(15) = 610", proc.stdout)

    def test_native_compilation_concurrency(self):
        source_path = os.path.join(os.path.dirname(__file__), "..", "examples", "concurrency.sf")
        result = self.compiler.compile(source_path, output_path=self.temp_bin)
        self.assertTrue(result["success"])
        self.assertTrue(os.path.exists(self.temp_bin))

        proc = subprocess.run([self.temp_bin], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0)
        self.assertIn("Semua Wing selesai dengan sukses!", proc.stdout)

    def test_native_compilation_oop(self):
        source_path = os.path.join(os.path.dirname(__file__), "..", "examples", "oop_robot.sf")
        result = self.compiler.compile(source_path, output_path=self.temp_bin)
        self.assertTrue(result["success"])
        self.assertTrue(os.path.exists(self.temp_bin))

        proc = subprocess.run([self.temp_bin], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0)
        self.assertIn("SpeedFly-1 is flying at 100 km/h", proc.stdout)

if __name__ == "__main__":
    unittest.main()
