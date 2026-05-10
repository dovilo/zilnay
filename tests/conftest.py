"""Shared pytest fixtures for Zilnay tests.

These fixtures are used by pytest if available. Tests are also
compatible with unittest via the base test classes.
"""

try:
    import pytest

    @pytest.fixture
    def agent_instance():
        """Create a pre-configured Agent with tools registered."""
        from zilnay.agent.base import Agent
        from zilnay.tools.calculator import CalculatorTool
        from zilnay.tools.datetime_tool import DateTimeTool
        from zilnay.tools.notes import NotesTool

        agent = Agent()
        agent.register_tool(CalculatorTool())
        agent.register_tool(DateTimeTool())
        agent.register_tool(NotesTool())
        return agent

    @pytest.fixture
    def sample_messages():
        """Provide a list of sample Message objects."""
        from zilnay.agent.memory import Message

        return [
            Message(role="user", content="Hello!"),
            Message(role="assistant", content="Hi there! How can I help?"),
            Message(role="user", content="What can you do?"),
            Message(role="assistant", content="I can help with many things!"),
        ]

    @pytest.fixture
    def registered_tools():
        """Provide a dictionary of tool instances."""
        from zilnay.tools.calculator import CalculatorTool
        from zilnay.tools.datetime_tool import DateTimeTool
        from zilnay.tools.notes import NotesTool

        return {
            "calculator": CalculatorTool(),
            "datetime": DateTimeTool(),
            "notes": NotesTool(),
        }

except ImportError:
    # pytest not available, fixtures not needed for unittest
    pass
