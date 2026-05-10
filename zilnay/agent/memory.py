"""Conversation memory management for the Zilnay agent."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Any


@dataclass
class Message:
    """A single conversation message."""

    role: str
    content: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict[str, str]:
        """Convert message to dictionary."""
        return {
            "role": self.role,
            "content": self.content,
            "timestamp": self.timestamp,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, str]) -> "Message":
        """Create a Message from a dictionary."""
        return cls(
            role=data["role"],
            content=data["content"],
            timestamp=data.get("timestamp", datetime.now().isoformat()),
        )


class ConversationMemory:
    """Manages conversation history with configurable limits."""

    def __init__(self, max_messages: int = 100):
        self.max_messages = max_messages
        self._messages: List[Message] = []

    def add_message(self, message: Message) -> None:
        """Add a message to the conversation history."""
        self._messages.append(message)
        # Enforce limit
        if len(self._messages) > self.max_messages:
            self._messages = self._messages[-self.max_messages:]

    def get_messages(self) -> List[Message]:
        """Get all stored messages."""
        return list(self._messages)

    def clear(self) -> None:
        """Clear all messages."""
        self._messages = []

    def __len__(self) -> int:
        return len(self._messages)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize the memory to a dictionary."""
        return {
            "max_messages": self.max_messages,
            "messages": [msg.to_dict() for msg in self._messages],
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ConversationMemory":
        """Deserialize a ConversationMemory from a dictionary."""
        memory = cls(max_messages=data.get("max_messages", 100))
        for msg_data in data.get("messages", []):
            memory.add_message(Message.from_dict(msg_data))
        return memory
