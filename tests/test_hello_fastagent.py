"""Tests for the hello_fastagent example."""

import io
import sys
import unittest
from contextlib import redirect_stdout

# Allow importing the example module from the examples directory
sys.path.insert(0, "")
from examples.hello_fastagent import greet, main  # noqa: E402


class GreetTests(unittest.TestCase):
    def test_greet_default_returns_hello_fastagent(self) -> None:
        result = greet()
        self.assertEqual(result, "Hello, FastAgent! Welcome to FastAgent.")

    def test_greet_custom_name(self) -> None:
        result = greet("World")
        self.assertEqual(result, "Hello, World! Welcome to FastAgent.")


class MainTests(unittest.TestCase):
    def test_main_default_output(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            exit_code = main(argv=[])
        self.assertIn("Hello, FastAgent!", buf.getvalue())
        self.assertEqual(exit_code, 0)

    def test_main_custom_name_output(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            exit_code = main(argv=["Alice"])
        self.assertIn("Hello, Alice!", buf.getvalue())
        self.assertEqual(exit_code, 0)


if __name__ == "__main__":
    unittest.main()
