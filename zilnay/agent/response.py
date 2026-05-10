"""Response engine for generating agent replies using pattern matching."""

import random
from typing import List, Optional

from zilnay.agent.memory import Message


class ResponseEngine:
    """Generates responses using pattern matching and contextual templates.

    This engine uses rule-based pattern matching to generate responses.
    It is designed to be replaceable with an LLM-based engine in the future.
    """

    GREETING_PATTERNS = [
        "hello", "hi", "hey", "howdy", "greetings", "good morning",
        "good afternoon", "good evening", "what's up", "whats up", "sup",
    ]

    GREETING_RESPONSES = [
        "Hello! How can I help you today?",
        "Hi there! What can I do for you?",
        "Hey! I'm Zilnay, ready to assist you.",
        "Greetings! How may I help?",
    ]

    SELF_DESCRIPTION_PATTERNS = [
        "who are you", "what are you", "tell me about yourself",
        "what's your name", "whats your name", "your name",
    ]

    SELF_DESCRIPTION_RESPONSES = [
        "I'm Zilnay, an AI assistant. I can help you with conversations, calculations, notes, and more!",
        "My name is Zilnay. I'm a modular AI agent that can chat, use tools, and remember our conversation.",
        "I'm Zilnay - a helpful AI chat agent with built-in tools like a calculator, datetime info, and a notes system.",
    ]

    CAPABILITY_PATTERNS = [
        "what can you do", "help me", "what do you do",
        "capabilities", "features", "what are your abilities",
    ]

    CAPABILITY_RESPONSES = [
        "I can help with: chatting, basic math calculations, telling you the date/time, and saving notes. Try asking me to calculate something or save a note!",
        "Here's what I can do: have conversations, perform calculations, provide date/time info, and manage notes. Just ask!",
        "My capabilities include: general conversation, a calculator tool, datetime information, and a notes system. How can I help?",
    ]

    FAREWELL_PATTERNS = [
        "bye", "goodbye", "see you", "later", "quit", "exit",
    ]

    FAREWELL_RESPONSES = [
        "Goodbye! It was nice chatting with you.",
        "See you later! Feel free to come back anytime.",
        "Bye! Have a great day!",
    ]

    FALLBACK_RESPONSES = [
        "That's interesting! Tell me more.",
        "I see. Is there anything specific I can help you with?",
        "Hmm, I'm not sure about that. I can help with calculations, datetime info, or notes. What would you like?",
        "Interesting thought. Would you like me to help with something specific?",
        "I appreciate you sharing that. Can I assist you with anything else?",
    ]

    def __init__(self):
        self._current_topic: Optional[str] = None

    def generate(self, text: str, history: Optional[List[Message]] = None) -> str:
        """Generate a response for the given user input.

        Args:
            text: The user's message text.
            history: Optional conversation history for context.

        Returns:
            A response string.
        """
        lower = text.lower().strip()

        # Track topic
        self._update_topic(lower)

        # Check patterns in priority order
        if self._matches_any(lower, self.GREETING_PATTERNS):
            return random.choice(self.GREETING_RESPONSES)

        if self._matches_any(lower, self.SELF_DESCRIPTION_PATTERNS):
            return random.choice(self.SELF_DESCRIPTION_RESPONSES)

        if self._matches_any(lower, self.CAPABILITY_PATTERNS):
            return random.choice(self.CAPABILITY_RESPONSES)

        if self._matches_any(lower, self.FAREWELL_PATTERNS):
            return random.choice(self.FAREWELL_RESPONSES)

        # Question handling
        if lower.endswith("?") or lower.startswith(("what", "why", "how", "when", "where", "who", "can", "do", "is")):
            return self._handle_question(lower, history)

        # Fallback
        return random.choice(self.FALLBACK_RESPONSES)

    def _matches_any(self, text: str, patterns: List[str]) -> bool:
        """Check if text matches any of the given patterns."""
        for pattern in patterns:
            if pattern in text:
                return True
        return False

    def _update_topic(self, text: str) -> None:
        """Update the current topic based on user input."""
        topic_keywords = {
            "programming": ["code", "program", "python", "javascript", "developer"],
            "math": ["calculate", "math", "number", "equation"],
            "time": ["time", "date", "clock", "calendar"],
            "notes": ["note", "remember", "save", "write down"],
        }
        for topic, keywords in topic_keywords.items():
            if any(kw in text for kw in keywords):
                self._current_topic = topic
                break

    def _handle_question(self, text: str, history: Optional[List[Message]] = None) -> str:
        """Handle questions with contextual responses."""
        if "how are you" in text:
            return "I'm doing great, thank you for asking! How can I help you?"

        if "thank" in text:
            return "You're welcome! Let me know if there's anything else I can help with."

        if self._current_topic:
            topic_responses = {
                "programming": "I can discuss programming concepts with you. What would you like to know?",
                "math": "I have a calculator tool that can help with math. Try saying 'calculate 2 + 3'.",
                "time": "I can tell you the current time and date. Just ask 'what time is it?'",
                "notes": "I can save and retrieve notes for you. Try 'save a note titled hello with content world'.",
            }
            if self._current_topic in topic_responses:
                return topic_responses[self._current_topic]

        return random.choice(self.FALLBACK_RESPONSES)
