"""Notes tool for saving and retrieving in-memory notes."""

from typing import Any, Dict, List

from zilnay.tools.base import Tool


class NotesTool(Tool):
    """Saves and retrieves notes in memory."""

    def __init__(self):
        self._notes: Dict[str, str] = {}

    @property
    def name(self) -> str:
        return "notes"

    @property
    def description(self) -> str:
        return "Save, list, and retrieve notes. Supports actions: save, list, get."

    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "action": {
                "type": "string",
                "enum": ["save", "list", "get"],
                "description": "The action to perform.",
            },
            "title": {
                "type": "string",
                "description": "Title of the note (required for save and get).",
            },
            "content": {
                "type": "string",
                "description": "Content of the note (required for save).",
            },
        }

    def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a notes action.

        Args:
            params: Must contain 'action'. For save: also 'title' and 'content'.
                   For get: also 'title'.

        Returns:
            Dictionary with the action result.
        """
        action = params.get("action", "list")

        if action == "save":
            title = params.get("title", "untitled")
            content = params.get("content", "")
            self._notes[title] = content
            return {"status": "saved", "title": title}

        elif action == "list":
            return {"notes": list(self._notes.keys())}

        elif action == "get":
            title = params.get("title", "")
            if title in self._notes:
                return {"title": title, "content": self._notes[title]}
            return {"error": f"Note '{title}' not found."}

        return {"error": f"Unknown action: {action}"}
