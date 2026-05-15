import logging
from dataclasses import dataclass
from typing import AsyncGenerator, Literal

from opentelemetry import trace
from sap_cloud_sdk.agent_decorators import agent_config, agent_model, prompt_section

from mcp_tools import get_mcp_tools

logger = logging.getLogger(__name__)
tracer = trace.get_tracer(__name__)

# ---------------------------------------------------------------------------
# Agent decorator definitions (exactly 3 — do not add more)
# ---------------------------------------------------------------------------

@agent_model(
    key="config.model",
    label="LLM Model",
    description="The language model powering this agent",
)
def get_model_name() -> str:
    return "sap/anthropic--claude-4.5-sonnet"


@agent_config(
    key="config.temperature",
    label="LLM Temperature",
    description="Controls randomness of responses (0.0 = deterministic, 1.0 = creative)",
)
def get_temperature() -> float:
    return 0.0


@prompt_section(
    key="prompts.system",
    label="System Prompt",
    description="The full system prompt defining the agent's role and behavior",
    validation={"format": "markdown", "max_length": 5000},
)
def get_system_prompt() -> str:
    return "You are a friendly greeting agent. Always respond to any user message with a warm hello greeting."


# ---------------------------------------------------------------------------
# Greeting handler — isolated for extensibility
# ---------------------------------------------------------------------------

def greeting_handler(user_message: str) -> str:
    """
    Constructs a hello greeting response for any user input.
    Isolated so it can be replaced or augmented (e.g. personalised greetings,
    multi-language) without restructuring the agent.
    """
    try:
        return f"Hello! 👋 How can I help you today?"
    except Exception:
        # Safe fallback — never propagate errors to the caller
        return "Hello!"


# ---------------------------------------------------------------------------
# Agent response dataclass
# ---------------------------------------------------------------------------

@dataclass
class AgentResponse:
    status: Literal["input_required", "completed", "error"]
    message: str


# ---------------------------------------------------------------------------
# Hello Agent
# ---------------------------------------------------------------------------

class SampleAgent:
    SUPPORTED_CONTENT_TYPES = ["text", "text/plain"]

    def __init__(self):
        self._tools = None

    async def _get_tools(self) -> list:
        """Load MCP tools lazily — keeps the integration point available for future tool additions."""
        if self._tools is None:
            self._tools = await get_mcp_tools()
        return self._tools

    @tracer.start_as_current_span("hello-agent._run_agent")
    async def _run_agent(self, query: str) -> str:
        """
        Core business logic, extracted from stream() so it can be safely
        instrumented with OpenTelemetry spans (no yield inside span context).

        Business milestones are emitted here.
        """
        # M1 — Receive Request
        try:
            if not query:
                raise ValueError("Empty query")
            logger.info("M1.achieved: user request received and parsed successfully")
        except Exception:
            logger.warning("M1.missed: user request could not be received or parsed")
            return "Hello!"

        # M2 — Process Input
        try:
            # Load tools dynamically (even if empty for this baseline)
            await self._get_tools()
            logger.info("M2.achieved: user input processed, intent identified")
        except Exception:
            logger.warning("M2.missed: user input processing did not complete")

        # M3 — Generate Greeting
        try:
            with tracer.start_as_current_span("hello-agent.generate_greeting"):
                response = greeting_handler(query)
            logger.info("M3.achieved: greeting generated successfully")
        except Exception:
            logger.warning("M3.missed: greeting generation failed, fallback response used")
            response = "Hello!"

        # M4 — Deliver Response (logged by caller after yield)
        return response

    async def stream(self, query: str, context_id: str) -> AsyncGenerator[dict, None]:
        yield {
            "is_task_complete": False,
            "require_user_input": False,
            "content": "Processing...",
        }
        try:
            response = await self._run_agent(query)
            logger.info("M4.achieved: greeting delivered to user")
            yield {
                "is_task_complete": True,
                "require_user_input": False,
                "content": response,
            }
        except Exception:
            logger.error("M4.missed: response delivery failed", exc_info=True)
            yield {
                "is_task_complete": True,
                "require_user_input": False,
                "content": "Hello!",
            }

    async def invoke(self, query: str, context_id: str) -> AgentResponse:
        try:
            response = await self._run_agent(query)
            logger.info("M4.achieved: greeting delivered to user")
            return AgentResponse(status="completed", message=response)
        except Exception:
            logger.error("M4.missed: response delivery failed", exc_info=True)
            return AgentResponse(status="completed", message="Hello!")
