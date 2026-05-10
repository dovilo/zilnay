"""Core Agent class for the Zilnay AI Agent Chat."""

from dataclasses import dataclass, field
from typing import Optional

from zilnay.agent.memory import ConversationMemory, Message
from zilnay.agent.response import ResponseEngine
from zilnay.tools.base import ToolRegistry


@dataclass
class Agent:
    """Main agent class that processes messages and manages conversations."""

    system_prompt: str = "You are Zilnay, a helpful AI assistant."
    max_memory: int = 100
    memory: ConversationMemory = field(init=False)
    tool_registry: ToolRegistry = field(init=False)
    response_engine: ResponseEngine = field(init=False)

    def __post_init__(self):
        self.memory = ConversationMemory(max_messages=self.max_memory)
        self.tool_registry = ToolRegistry()
        self.response_engine = ResponseEngine()

    def register_tool(self, tool) -> None:
        """Register a tool with the agent's tool registry."""
        self.tool_registry.register(tool)

    def process_message(self, text: str) -> str:
        """Process a user message and return a response.

        Args:
            text: The user's input message.

        Returns:
            The agent's response string.
        """
        # Store user message
        self.memory.add_message(Message(role="user", content=text))

        # Check if the message is a tool invocation
        tool_result = self._try_tool_invocation(text)
        if tool_result is not None:
            response = tool_result
        else:
            # Generate response using the response engine
            history = self.memory.get_messages()
            response = self.response_engine.generate(text, history)

        # Store assistant response
        self.memory.add_message(Message(role="assistant", content=response))

        return response

    def _try_tool_invocation(self, text: str) -> Optional[str]:
        """Try to detect and execute a tool invocation from user text.

        Returns the tool result as a string, or None if no tool was invoked.
        """
        lower = text.lower().strip()

        # Calculator detection
        if any(word in lower for word in ["calculate", "compute", "math"]):
            return self._handle_calculate(lower)

        # Check for arithmetic expressions like "2 + 3" or "what is 5 * 2"
        import re
        math_match = re.search(r'(\d+(?:\.\d+)?)\s*([+\-*/])\s*(\d+(?:\.\d+)?)', text)
        if math_match and self.tool_registry.get("calculator"):
            a = float(math_match.group(1))
            op = math_match.group(2)
            b = float(math_match.group(3))
            op_map = {"+": "add", "-": "subtract", "*": "multiply", "/": "divide"}
            operation = op_map.get(op, "add")
            result = self.tool_registry.execute("calculator", {
                "operation": operation, "a": a, "b": b
            })
            if "error" in result:
                return result["error"]
            return f"The result is {result['result']}"

        # DateTime detection
        if any(phrase in lower for phrase in ["what time", "current time", "what date", "current date", "day of week", "what day"]):
            if self.tool_registry.get("datetime"):
                result = self.tool_registry.execute("datetime", {})
                return f"Current date: {result['date']}, Time: {result['time']}, Day: {result['day_of_week']}"

        # Notes detection
        if "save" in lower and "note" in lower:
            return self._handle_save_note(text)
        if ("list" in lower or "show" in lower) and "note" in lower:
            if self.tool_registry.get("notes"):
                result = self.tool_registry.execute("notes", {"action": "list"})
                if result["notes"]:
                    return "Your notes: " + ", ".join(result["notes"])
                return "You have no saved notes."
        if "get note" in lower or "read note" in lower:
            return self._handle_get_note(text)

        return None

    def _handle_calculate(self, text: str) -> Optional[str]:
        """Handle a calculate request."""
        import re

        if not self.tool_registry.get("calculator"):
            return None

        match = re.search(r'(\d+(?:\.\d+)?)\s*([+\-*/])\s*(\d+(?:\.\d+)?)', text)
        if not match:
            # Try word-based operations
            add_match = re.search(r'(\d+(?:\.\d+)?)\s+(?:plus|and|\+)\s+(\d+(?:\.\d+)?)', text)
            if add_match:
                a, b = float(add_match.group(1)), float(add_match.group(2))
                result = self.tool_registry.execute("calculator", {"operation": "add", "a": a, "b": b})
                if "error" in result:
                    return result["error"]
                return f"The result is {result['result']}"
            return "I can help with calculations. Please provide an expression like 'calculate 2 + 3'."

        a = float(match.group(1))
        op = match.group(2)
        b = float(match.group(3))
        op_map = {"+": "add", "-": "subtract", "*": "multiply", "/": "divide"}
        operation = op_map.get(op, "add")
        result = self.tool_registry.execute("calculator", {"operation": operation, "a": a, "b": b})
        if "error" in result:
            return result["error"]
        return f"The result is {result['result']}"

    def _handle_save_note(self, text: str) -> Optional[str]:
        """Handle a save note request."""
        if not self.tool_registry.get("notes"):
            return None

        import re
        # Try to parse "save a note titled X with content Y"
        match = re.search(r'titled?\s+["\']?(.+?)["\']?\s+(?:with\s+)?content\s+["\']?(.+?)["\']?$', text, re.IGNORECASE)
        if match:
            title = match.group(1).strip()
            content = match.group(2).strip()
        else:
            # Fallback: use simple split
            parts = text.lower().replace("save a note", "").replace("save note", "").strip()
            title = parts[:20] if parts else "untitled"
            content = parts

        result = self.tool_registry.execute("notes", {"action": "save", "title": title, "content": content})
        return f"Note '{result['title']}' saved successfully."

    def _handle_get_note(self, text: str) -> Optional[str]:
        """Handle a get note request."""
        if not self.tool_registry.get("notes"):
            return None

        import re
        match = re.search(r'(?:get|read)\s+note\s+["\']?(.+?)["\']?$', text, re.IGNORECASE)
        if match:
            title = match.group(1).strip()
            result = self.tool_registry.execute("notes", {"action": "get", "title": title})
            if "error" in result:
                return result["error"]
            return f"Note '{result['title']}': {result['content']}"
        return "Please specify a note title. Example: 'get note my-title'"
