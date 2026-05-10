"""Tests for the Agent class."""

import unittest

from zilnay.agent.base import Agent
from zilnay.agent.memory import ConversationMemory
from zilnay.tools.calculator import CalculatorTool
from zilnay.tools.datetime_tool import DateTimeTool
from zilnay.tools.notes import NotesTool
from zilnay.tools.base import ToolRegistry


def _make_agent():
    """Create a pre-configured Agent with tools registered."""
    agent = Agent()
    agent.register_tool(CalculatorTool())
    agent.register_tool(DateTimeTool())
    agent.register_tool(NotesTool())
    return agent


class TestAgentInit(unittest.TestCase):
    """Test Agent initialization."""

    def test_default_init(self):
        agent = Agent()
        self.assertEqual(agent.system_prompt, "You are Zilnay, a helpful AI assistant.")
        self.assertEqual(agent.max_memory, 100)

    def test_custom_system_prompt(self):
        agent = Agent(system_prompt="Custom prompt")
        self.assertEqual(agent.system_prompt, "Custom prompt")

    def test_has_memory(self):
        agent = Agent()
        self.assertIsInstance(agent.memory, ConversationMemory)

    def test_has_tool_registry(self):
        agent = Agent()
        self.assertIsInstance(agent.tool_registry, ToolRegistry)


class TestAgentProcessMessage(unittest.TestCase):
    """Test message processing."""

    def setUp(self):
        self.agent = _make_agent()

    def test_greeting_response(self):
        response = self.agent.process_message("hello")
        self.assertIsNotNone(response)
        self.assertGreater(len(response), 0)
        lower_response = response.lower()
        self.assertTrue(
            any(word in lower_response for word in ["hello", "hi", "hey", "greetings"])
        )

    def test_response_is_string(self):
        response = self.agent.process_message("test message")
        self.assertIsInstance(response, str)

    def test_empty_message_returns_response(self):
        response = self.agent.process_message("")
        self.assertIsInstance(response, str)
        self.assertGreater(len(response), 0)


class TestAgentHistory(unittest.TestCase):
    """Test conversation history management."""

    def setUp(self):
        self.agent = _make_agent()

    def test_history_grows(self):
        self.assertEqual(len(self.agent.memory), 0)
        self.agent.process_message("hello")
        # Should have user message + assistant response
        self.assertEqual(len(self.agent.memory), 2)

    def test_multiple_messages(self):
        self.agent.process_message("hello")
        self.agent.process_message("how are you")
        self.assertEqual(len(self.agent.memory), 4)

    def test_history_contains_user_message(self):
        self.agent.process_message("specific test input")
        messages = self.agent.memory.get_messages()
        user_messages = [m for m in messages if m.role == "user"]
        self.assertTrue(any("specific test input" in m.content for m in user_messages))


class TestAgentToolRegistration(unittest.TestCase):
    """Test tool registration."""

    def test_register_tool(self):
        agent = Agent()
        tool = CalculatorTool()
        agent.register_tool(tool)
        self.assertIsNotNone(agent.tool_registry.get("calculator"))

    def test_tool_invocation_via_message(self):
        agent = _make_agent()
        response = agent.process_message("calculate 2 + 3")
        self.assertIn("5", response)

    def test_tool_not_found(self):
        agent = Agent()
        # No tools registered, should still respond gracefully
        response = agent.process_message("calculate 2 + 3")
        self.assertIsInstance(response, str)


class TestAgentCalculatorErrorHandling(unittest.TestCase):
    """Test that calculator errors are handled gracefully without crashing."""

    def setUp(self):
        self.agent = _make_agent()

    def test_calculate_division_by_zero(self):
        """Division by zero via 'calculate' keyword should return error string, not crash."""
        response = self.agent.process_message("calculate 5 / 0")
        self.assertIsInstance(response, str)
        self.assertGreater(len(response), 0)
        # Should not contain "The result is" since it's an error
        self.assertNotIn("The result is", response)

    def test_bare_expression_division_by_zero(self):
        """Division by zero via bare expression should return error string, not crash."""
        response = self.agent.process_message("5 / 0")
        self.assertIsInstance(response, str)
        self.assertGreater(len(response), 0)
        # Should not contain "The result is" since it's an error
        self.assertNotIn("The result is", response)


if __name__ == "__main__":
    unittest.main()
