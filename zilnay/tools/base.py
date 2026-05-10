"""Abstract base class for tools and the tool registry."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class Tool(ABC):
    """Abstract base class for all agent tools."""

    @property
    @abstractmethod
    def name(self) -> str:
        """The unique name of the tool."""
        ...

    @property
    @abstractmethod
    def description(self) -> str:
        """A description of what the tool does."""
        ...

    @property
    @abstractmethod
    def parameters(self) -> Dict[str, Any]:
        """Schema describing the tool's parameters."""
        ...

    @abstractmethod
    def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the tool with the given parameters.

        Args:
            params: Dictionary of parameter values.

        Returns:
            Dictionary containing the tool's result.
        """
        ...


class ToolRegistry:
    """Manages available tools and dispatches calls."""

    def __init__(self):
        self._tools: Dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        """Register a tool in the registry."""
        self._tools[tool.name] = tool

    def get(self, name: str) -> Optional[Tool]:
        """Get a tool by name, or None if not found."""
        return self._tools.get(name)

    def list_tools(self) -> List[Dict[str, str]]:
        """List all registered tools with their names and descriptions."""
        return [
            {"name": tool.name, "description": tool.description}
            for tool in self._tools.values()
        ]

    def execute(self, name: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a tool by name with the given parameters.

        Args:
            name: The name of the tool to execute.
            params: Parameters to pass to the tool.

        Returns:
            The tool's result dictionary.

        Raises:
            KeyError: If the tool is not found.
        """
        tool = self._tools.get(name)
        if tool is None:
            raise KeyError(f"Tool '{name}' not found in registry.")
        return tool.execute(params)
