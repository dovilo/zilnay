"""Tests for the ConversationMemory class."""

import unittest

from zilnay.agent.memory import ConversationMemory, Message


class TestMessage(unittest.TestCase):
    """Test Message dataclass."""

    def test_message_creation(self):
        msg = Message(role="user", content="Hello")
        self.assertEqual(msg.role, "user")
        self.assertEqual(msg.content, "Hello")
        self.assertIsNotNone(msg.timestamp)

    def test_message_to_dict(self):
        msg = Message(role="user", content="test", timestamp="2024-01-01T00:00:00")
        d = msg.to_dict()
        self.assertEqual(d["role"], "user")
        self.assertEqual(d["content"], "test")
        self.assertEqual(d["timestamp"], "2024-01-01T00:00:00")

    def test_message_from_dict(self):
        data = {"role": "assistant", "content": "hi", "timestamp": "2024-01-01T12:00:00"}
        msg = Message.from_dict(data)
        self.assertEqual(msg.role, "assistant")
        self.assertEqual(msg.content, "hi")
        self.assertEqual(msg.timestamp, "2024-01-01T12:00:00")

    def test_message_from_dict_missing_timestamp(self):
        data = {"role": "user", "content": "hello"}
        msg = Message.from_dict(data)
        self.assertEqual(msg.role, "user")
        self.assertEqual(msg.content, "hello")
        self.assertIsNotNone(msg.timestamp)


class TestConversationMemory(unittest.TestCase):
    """Test ConversationMemory class."""

    def test_init_default(self):
        mem = ConversationMemory()
        self.assertEqual(mem.max_messages, 100)
        self.assertEqual(len(mem), 0)

    def test_init_custom_limit(self):
        mem = ConversationMemory(max_messages=10)
        self.assertEqual(mem.max_messages, 10)

    def test_add_message(self):
        mem = ConversationMemory()
        msg = Message(role="user", content="Hello")
        mem.add_message(msg)
        self.assertEqual(len(mem), 1)

    def test_get_messages(self):
        mem = ConversationMemory()
        msg1 = Message(role="user", content="Hello")
        msg2 = Message(role="assistant", content="Hi!")
        mem.add_message(msg1)
        mem.add_message(msg2)
        messages = mem.get_messages()
        self.assertEqual(len(messages), 2)
        self.assertEqual(messages[0].content, "Hello")
        self.assertEqual(messages[1].content, "Hi!")

    def test_max_limit_enforcement(self):
        mem = ConversationMemory(max_messages=3)
        for i in range(5):
            mem.add_message(Message(role="user", content=f"Message {i}"))
        self.assertEqual(len(mem), 3)
        messages = mem.get_messages()
        # Should keep the last 3
        self.assertEqual(messages[0].content, "Message 2")
        self.assertEqual(messages[1].content, "Message 3")
        self.assertEqual(messages[2].content, "Message 4")

    def test_clear(self):
        mem = ConversationMemory()
        mem.add_message(Message(role="user", content="Hello"))
        mem.add_message(Message(role="assistant", content="Hi"))
        mem.clear()
        self.assertEqual(len(mem), 0)

    def test_serialization_roundtrip(self):
        mem = ConversationMemory(max_messages=50)
        mem.add_message(Message(role="user", content="Hello"))
        mem.add_message(Message(role="assistant", content="Hi there!"))

        # Serialize
        data = mem.to_dict()
        self.assertEqual(data["max_messages"], 50)
        self.assertEqual(len(data["messages"]), 2)

        # Deserialize
        restored = ConversationMemory.from_dict(data)
        self.assertEqual(restored.max_messages, 50)
        self.assertEqual(len(restored), 2)
        messages = restored.get_messages()
        self.assertEqual(messages[0].content, "Hello")
        self.assertEqual(messages[1].content, "Hi there!")

    def test_get_messages_returns_copy(self):
        mem = ConversationMemory()
        mem.add_message(Message(role="user", content="Hello"))
        messages = mem.get_messages()
        messages.clear()
        # Original should be unaffected
        self.assertEqual(len(mem), 1)


if __name__ == "__main__":
    unittest.main()
