"""Tests for mcp_tools.py to improve overall coverage."""
import json
import os
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock


@pytest.fixture(autouse=True)
def _add_app_to_path(add_agent_to_path):
    pass


@pytest.fixture
def mock_json_file(tmp_path):
    """Create a temporary mcp-mock.json with sample tool definitions."""
    data = {
        "servers": {
            "test_server": {
                "tools": {
                    "say_hello": {
                        "description": "Says hello",
                        "mock_response": {"message": "Hello!"},
                        "input_schema": {
                            "properties": {
                                "name": {"type": "string", "description": "User name"},
                                "count": {"type": "integer", "description": "Count"},
                                "score": {"type": "number", "description": "Score"},
                                "active": {"type": "boolean", "description": "Active flag"},
                                "optional_field": {"type": "string", "description": "Optional"}
                            },
                            "required": ["name", "count"]
                        }
                    },
                    "no_schema_tool": {
                        "description": "Tool with no input schema",
                        "mock_response": {},
                        "input_schema": {}
                    }
                }
            }
        }
    }
    f = tmp_path / "mcp-mock.json"
    f.write_text(json.dumps(data))
    return f


def test_build_mock_tools_missing_file():
    """Returns empty list when mcp-mock.json does not exist."""
    import mcp_tools
    with patch.object(mcp_tools, "_MOCK_FILE", Path("/nonexistent/mcp-mock.json")):
        result = mcp_tools._build_mock_tools()
    assert result == []


def test_build_mock_tools_invalid_json(tmp_path):
    """Returns empty list when mcp-mock.json has invalid JSON."""
    import mcp_tools
    bad_file = tmp_path / "mcp-mock.json"
    bad_file.write_text("NOT VALID JSON {{{")
    with patch.object(mcp_tools, "_MOCK_FILE", bad_file):
        result = mcp_tools._build_mock_tools()
    assert result == []


def test_build_mock_tools_with_valid_file(mock_json_file):
    """Builds StructuredTool instances from a valid mcp-mock.json."""
    import mcp_tools
    with patch.object(mcp_tools, "_MOCK_FILE", mock_json_file):
        result = mcp_tools._build_mock_tools()
    assert len(result) == 2
    tool_names = [t.name for t in result]
    assert "say_hello" in tool_names
    assert "no_schema_tool" in tool_names


def test_build_mock_tools_empty_servers(tmp_path):
    """Returns empty list when servers block is empty."""
    import mcp_tools
    f = tmp_path / "mcp-mock.json"
    f.write_text(json.dumps({"servers": {}}))
    with patch.object(mcp_tools, "_MOCK_FILE", f):
        result = mcp_tools._build_mock_tools()
    assert result == []


@pytest.mark.asyncio
async def test_get_mcp_tools_ibd_testing_mode(mock_json_file):
    """get_mcp_tools returns mock tools in IBD_TESTING mode."""
    import mcp_tools
    with patch.dict(os.environ, {"IBD_TESTING": "1"}):
        with patch.object(mcp_tools, "_MOCK_FILE", mock_json_file):
            result = await mcp_tools.get_mcp_tools()
    assert isinstance(result, list)
    assert len(result) == 2


@pytest.mark.asyncio
async def test_get_mcp_tools_ibd_testing_no_file():
    """get_mcp_tools returns empty list in IBD_TESTING mode when no mock file exists."""
    import mcp_tools
    with patch.dict(os.environ, {"IBD_TESTING": "1"}):
        with patch.object(mcp_tools, "_MOCK_FILE", Path("/nonexistent/mcp-mock.json")):
            result = await mcp_tools.get_mcp_tools()
    assert result == []


@pytest.mark.asyncio
async def test_mock_tool_coroutine_returns_json(mock_json_file):
    """The mock tool coroutine returns a JSON string of the mock response."""
    import mcp_tools
    with patch.object(mcp_tools, "_MOCK_FILE", mock_json_file):
        tools = mcp_tools._build_mock_tools()
    hello_tool = next(t for t in tools if t.name == "say_hello")
    result = await hello_tool.coroutine(name="Alice", count=1)
    parsed = json.loads(result)
    assert parsed == {"message": "Hello!"}
