"""Unit tests for greeting_handler."""
import pytest


@pytest.fixture(autouse=True)
def _add_app_to_path(add_agent_to_path):
    """Ensure app/ is on sys.path for all tests in this module."""
    pass


def test_greeting_handler_returns_hello_for_any_input():
    """greeting_handler must return a hello greeting for any input."""
    from agent import greeting_handler
    result = greeting_handler("hello")
    assert "hello" in result.lower() or "hi" in result.lower()


def test_greeting_handler_with_empty_string():
    """greeting_handler should not raise for empty input."""
    from agent import greeting_handler
    result = greeting_handler("")
    assert isinstance(result, str)
    assert len(result) > 0


def test_greeting_handler_with_long_message():
    """greeting_handler should handle any length of input."""
    from agent import greeting_handler
    result = greeting_handler("a" * 1000)
    assert isinstance(result, str)
    assert len(result) > 0


def test_greeting_handler_with_special_chars():
    """greeting_handler should handle special characters."""
    from agent import greeting_handler
    result = greeting_handler("!@#$%^&*()")
    assert isinstance(result, str)
    assert len(result) > 0


def test_greeting_handler_returns_string():
    """greeting_handler always returns a string."""
    from agent import greeting_handler
    for msg in ["Hi", "What is SAP?", "12345", ""]:
        result = greeting_handler(msg)
        assert isinstance(result, str)
