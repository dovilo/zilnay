"""Calculator tool for basic math operations."""

from typing import Any, Dict

from zilnay.tools.base import Tool


class CalculatorTool(Tool):
    """Performs basic arithmetic operations."""

    @property
    def name(self) -> str:
        return "calculator"

    @property
    def description(self) -> str:
        return "Performs basic math operations: add, subtract, multiply, divide."

    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "operation": {
                "type": "string",
                "enum": ["add", "subtract", "multiply", "divide"],
                "description": "The math operation to perform.",
            },
            "a": {
                "type": "number",
                "description": "First operand.",
            },
            "b": {
                "type": "number",
                "description": "Second operand.",
            },
        }

    def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a math operation.

        Args:
            params: Must contain 'operation', 'a', and 'b'.

        Returns:
            Dictionary with 'result' key containing the answer.
        """
        operation = params["operation"]
        a = float(params["a"])
        b = float(params["b"])

        if operation == "add":
            result = a + b
        elif operation == "subtract":
            result = a - b
        elif operation == "multiply":
            result = a * b
        elif operation == "divide":
            if b == 0:
                return {"error": "Division by zero is not allowed."}
            result = a / b
        else:
            return {"error": f"Unknown operation: {operation}"}

        # Return as int if it's a whole number
        if result == int(result):
            result = int(result)

        return {"result": result}
