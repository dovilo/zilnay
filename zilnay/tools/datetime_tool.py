"""DateTime tool for providing current date and time information."""

from datetime import datetime
from typing import Any, Dict

from zilnay.tools.base import Tool


class DateTimeTool(Tool):
    """Provides current date, time, and day of week."""

    @property
    def name(self) -> str:
        return "datetime"

    @property
    def description(self) -> str:
        return "Provides current date, time, and day of the week."

    @property
    def parameters(self) -> Dict[str, Any]:
        return {}

    def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get current date and time information.

        Args:
            params: Not used for this tool.

        Returns:
            Dictionary with 'date', 'time', and 'day_of_week' keys.
        """
        now = datetime.now()
        return {
            "date": now.strftime("%Y-%m-%d"),
            "time": now.strftime("%H:%M:%S"),
            "day_of_week": now.strftime("%A"),
        }
