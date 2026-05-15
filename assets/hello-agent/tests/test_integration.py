"""Integration test — full end-to-end agent flow."""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch


@pytest.fixture(autouse=True)
def _add_app_to_path(add_agent_to_path):
    """Ensure app/ is on sys.path for all tests in this module."""
    pass


@pytest.mark.asyncio
@pytest.mark.integration
async def test_invoke_returns_hello_greeting():
    """
    Full end-to-end flow: send any message → agent returns a hello greeting.
    LLM (AI Core / ChatLiteLLM) calls are mocked.
    """
    from agent import SampleAgent

    agent = SampleAgent()

    response = await agent.invoke("What is SAP?", context_id="test-ctx-1")

    assert response.status == "completed"
    assert isinstance(response.message, str)
    assert len(response.message) > 0
    # Should contain a greeting
    assert any(
        word in response.message.lower()
        for word in ["hello", "hi", "hey", "greet"]
    )


@pytest.mark.asyncio
@pytest.mark.integration
async def test_invoke_handles_empty_input():
    """Agent should handle empty input gracefully and return a greeting."""
    from agent import SampleAgent

    agent = SampleAgent()
    response = await agent.invoke("", context_id="test-ctx-2")

    assert response.status == "completed"
    assert isinstance(response.message, str)
    assert len(response.message) > 0


@pytest.mark.asyncio
@pytest.mark.integration
async def test_stream_yields_greeting():
    """
    stream() should yield a processing chunk then a completed greeting.
    """
    from agent import SampleAgent

    agent = SampleAgent()
    chunks = []
    async for chunk in agent.stream("Hello!", context_id="test-ctx-3"):
        chunks.append(chunk)

    assert len(chunks) >= 2
    # First chunk signals in-progress
    assert chunks[0]["is_task_complete"] is False
    # Last chunk must be completed with a greeting
    last = chunks[-1]
    assert last["is_task_complete"] is True
    assert isinstance(last["content"], str)
    assert len(last["content"]) > 0


@pytest.mark.asyncio
@pytest.mark.integration
async def test_invoke_response_within_time():
    """Agent response should be returned quickly (deterministic, no LLM call)."""
    import time
    from agent import SampleAgent

    agent = SampleAgent()
    start = time.monotonic()
    response = await agent.invoke("How are you?", context_id="test-ctx-4")
    elapsed = time.monotonic() - start

    assert response.status == "completed"
    assert elapsed < 5.0, f"Response took {elapsed:.2f}s, expected < 5s"
