"""Tests for the tool system."""

import unittest

from zilnay.tools.base import Tool, ToolRegistry
from zilnay.tools.calculator import CalculatorTool
from zilnay.tools.datetime_tool import DateTimeTool
from zilnay.tools.notes import NotesTool


class TestCalculatorTool(unittest.TestCase):
    """Test CalculatorTool."""

    def test_name(self):
        tool = CalculatorTool()
        self.assertEqual(tool.name, "calculator")

    def test_add(self):
        tool = CalculatorTool()
        result = tool.execute({"operation": "add", "a": 2, "b": 3})
        self.assertEqual(result, {"result": 5})

    def test_subtract(self):
        tool = CalculatorTool()
        result = tool.execute({"operation": "subtract", "a": 10, "b": 4})
        self.assertEqual(result, {"result": 6})

    def test_multiply(self):
        tool = CalculatorTool()
        result = tool.execute({"operation": "multiply", "a": 3, "b": 7})
        self.assertEqual(result, {"result": 21})

    def test_divide(self):
        tool = CalculatorTool()
        result = tool.execute({"operation": "divide", "a": 10, "b": 2})
        self.assertEqual(result, {"result": 5})

    def test_divide_by_zero(self):
        tool = CalculatorTool()
        result = tool.execute({"operation": "divide", "a": 5, "b": 0})
        self.assertIn("error", result)

    def test_unknown_operation(self):
        tool = CalculatorTool()
        result = tool.execute({"operation": "power", "a": 2, "b": 3})
        self.assertIn("error", result)

    def test_float_result(self):
        tool = CalculatorTool()
        result = tool.execute({"operation": "divide", "a": 7, "b": 2})
        self.assertEqual(result, {"result": 3.5})


class TestDateTimeTool(unittest.TestCase):
    """Test DateTimeTool."""

    def test_name(self):
        tool = DateTimeTool()
        self.assertEqual(tool.name, "datetime")

    def test_execute_returns_date(self):
        tool = DateTimeTool()
        result = tool.execute({})
        self.assertIn("date", result)
        # Date should be in YYYY-MM-DD format
        parts = result["date"].split("-")
        self.assertEqual(len(parts), 3)
        self.assertEqual(len(parts[0]), 4)

    def test_execute_returns_time(self):
        tool = DateTimeTool()
        result = tool.execute({})
        self.assertIn("time", result)
        # Time should be in HH:MM:SS format
        parts = result["time"].split(":")
        self.assertEqual(len(parts), 3)

    def test_execute_returns_day_of_week(self):
        tool = DateTimeTool()
        result = tool.execute({})
        self.assertIn("day_of_week", result)
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        self.assertIn(result["day_of_week"], days)


class TestNotesTool(unittest.TestCase):
    """Test NotesTool."""

    def test_name(self):
        tool = NotesTool()
        self.assertEqual(tool.name, "notes")

    def test_save_note(self):
        tool = NotesTool()
        result = tool.execute({"action": "save", "title": "test", "content": "hello world"})
        self.assertEqual(result["status"], "saved")
        self.assertEqual(result["title"], "test")

    def test_list_notes_empty(self):
        tool = NotesTool()
        result = tool.execute({"action": "list"})
        self.assertEqual(result["notes"], [])

    def test_list_notes_after_save(self):
        tool = NotesTool()
        tool.execute({"action": "save", "title": "note1", "content": "content1"})
        tool.execute({"action": "save", "title": "note2", "content": "content2"})
        result = tool.execute({"action": "list"})
        self.assertIn("note1", result["notes"])
        self.assertIn("note2", result["notes"])

    def test_get_note(self):
        tool = NotesTool()
        tool.execute({"action": "save", "title": "mytest", "content": "my content"})
        result = tool.execute({"action": "get", "title": "mytest"})
        self.assertEqual(result["title"], "mytest")
        self.assertEqual(result["content"], "my content")

    def test_get_note_not_found(self):
        tool = NotesTool()
        result = tool.execute({"action": "get", "title": "nonexistent"})
        self.assertIn("error", result)

    def test_unknown_action(self):
        tool = NotesTool()
        result = tool.execute({"action": "delete"})
        self.assertIn("error", result)


class TestToolRegistry(unittest.TestCase):
    """Test ToolRegistry."""

    def test_register_and_get(self):
        registry = ToolRegistry()
        tool = CalculatorTool()
        registry.register(tool)
        self.assertIs(registry.get("calculator"), tool)

    def test_get_nonexistent(self):
        registry = ToolRegistry()
        self.assertIsNone(registry.get("nonexistent"))

    def test_list_tools(self):
        registry = ToolRegistry()
        registry.register(CalculatorTool())
        registry.register(DateTimeTool())
        tools = registry.list_tools()
        self.assertEqual(len(tools), 2)
        names = [t["name"] for t in tools]
        self.assertIn("calculator", names)
        self.assertIn("datetime", names)

    def test_execute(self):
        registry = ToolRegistry()
        registry.register(CalculatorTool())
        result = registry.execute("calculator", {"operation": "add", "a": 1, "b": 2})
        self.assertEqual(result, {"result": 3})

    def test_execute_not_found(self):
        registry = ToolRegistry()
        with self.assertRaises(KeyError):
            registry.execute("unknown", {})


if __name__ == "__main__":
    unittest.main()
