"""Tests for the ResponseEngine class."""

import unittest

from zilnay.agent.response import ResponseEngine


class TestGreetings(unittest.TestCase):
    """Test greeting detection and response."""

    def test_hello_greeting(self):
        engine = ResponseEngine()
        response = engine.generate("hello")
        lower = response.lower()
        self.assertTrue(any(word in lower for word in ["hello", "hi", "hey", "greetings"]))

    def test_hi_greeting(self):
        engine = ResponseEngine()
        response = engine.generate("hi there")
        lower = response.lower()
        self.assertTrue(any(word in lower for word in ["hello", "hi", "hey", "greetings"]))

    def test_hey_greeting(self):
        engine = ResponseEngine()
        response = engine.generate("hey")
        lower = response.lower()
        self.assertTrue(any(word in lower for word in ["hello", "hi", "hey", "greetings"]))


class TestSelfDescription(unittest.TestCase):
    """Test self-description responses."""

    def test_who_are_you(self):
        engine = ResponseEngine()
        response = engine.generate("who are you")
        self.assertIn("zilnay", response.lower())

    def test_what_are_you(self):
        engine = ResponseEngine()
        response = engine.generate("what are you")
        self.assertIn("zilnay", response.lower())

    def test_your_name(self):
        engine = ResponseEngine()
        response = engine.generate("what's your name")
        self.assertIn("zilnay", response.lower())


class TestCapabilities(unittest.TestCase):
    """Test capability description responses."""

    def test_what_can_you_do(self):
        engine = ResponseEngine()
        response = engine.generate("what can you do")
        lower = response.lower()
        self.assertTrue(any(word in lower for word in ["help", "chat", "calcul", "note", "time"]))

    def test_help_me(self):
        engine = ResponseEngine()
        response = engine.generate("help me")
        lower = response.lower()
        self.assertTrue(any(word in lower for word in ["help", "chat", "calcul", "note", "capabilities"]))


class TestFallback(unittest.TestCase):
    """Test fallback responses for unknown input."""

    def test_unknown_input_returns_response(self):
        engine = ResponseEngine()
        response = engine.generate("xyzzy foobar baz")
        self.assertIsInstance(response, str)
        self.assertGreater(len(response), 0)

    def test_fallback_is_not_empty(self):
        engine = ResponseEngine()
        response = engine.generate("random gibberish text here")
        self.assertGreater(len(response), 5)

    def test_multiple_unknowns_get_responses(self):
        engine = ResponseEngine()
        for text in ["aaa bbb", "ccc ddd", "eee fff"]:
            response = engine.generate(text)
            self.assertIsInstance(response, str)
            self.assertGreater(len(response), 0)


class TestFarewell(unittest.TestCase):
    """Test farewell responses."""

    def test_goodbye(self):
        engine = ResponseEngine()
        response = engine.generate("goodbye")
        lower = response.lower()
        self.assertTrue(any(word in lower for word in ["goodbye", "bye", "see you", "later"]))

    def test_bye(self):
        engine = ResponseEngine()
        response = engine.generate("bye")
        lower = response.lower()
        self.assertTrue(any(word in lower for word in ["goodbye", "bye", "see you", "later"]))


if __name__ == "__main__":
    unittest.main()
