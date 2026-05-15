# Specification: hello-agent

> **Guidelines**: Read [guidelines.md](../guidelines.md) and [guidelines-agent.md](../guidelines-agent.md) before executing ANY tasks below. Follow all constraints described there throughout execution.

## Basic Setup

- [ ] Read the project input (`product-requirements-document.md`, `intent.md`, or the user prompt that triggered this specification)
- [ ] Bootstrap agent code in `assets/hello-agent/` using skill `sap-agent-bootstrap` (invoke from inside `assets/hello-agent/`, use copy commands — do NOT create files manually)
- [ ] Install dependencies, validate the agent starts and responds at `/.well-known/agent.json`

## Greeting Logic (R1 — Respond to Any User Message with a Greeting)

- [ ] Implement a dedicated `greeting_handler` function (or equivalent module) in `assets/hello-agent/app/` that constructs the hello greeting response; isolate this logic so it can be replaced or extended without restructuring the agent
- [ ] Wire `greeting_handler` into the agent's `stream()` method so that any inbound user message triggers a hello greeting response
- [ ] Ensure the response is returned within 5 seconds for any input
- [ ] Implement a safe fallback response (e.g. `"Hello!"`) that is returned if greeting generation fails, without propagating an error to the caller
- [ ] Ensure the agent does NOT retain or log any user message content beyond the current session

## Agent System Prompt

- [ ] Add a `@prompt_section` that instructs the agent to greet every user with a friendly "Hello!" regardless of the content of the user message
- [ ] Keep the system prompt minimal and focused on the greeting behaviour only

## Business Step Instrumentation (Milestones)

- [ ] Implement structured logging and OpenTelemetry spans for all four milestones. Extract all business logic from `stream()` into a plain async helper `_run_agent()` and instrument that helper — do NOT wrap `yield` inside `with tracer.start_as_current_span(...)`:

  - **M1 — Receive Request**
    - Log on achievement: `M1.achieved: user request received and parsed successfully`
    - Log on miss: `M1.missed: user request could not be received or parsed`

  - **M2 — Process Input**
    - Log on achievement: `M2.achieved: user input processed, intent identified`
    - Log on miss: `M2.missed: user input processing did not complete`

  - **M3 — Generate Greeting**
    - Log on achievement: `M3.achieved: greeting generated successfully`
    - Log on miss: `M3.missed: greeting generation failed, fallback response used`

  - **M4 — Deliver Response**
    - Log on achievement: `M4.achieved: greeting delivered to user`
    - Log on miss: `M4.missed: response delivery failed`

- [ ] Verify `auto_instrument()` is called at the top of `main.py` before any AI framework imports

## Agent Extensibility

- [ ] Isolate greeting logic in a dedicated handler (`greeting_handler`) so it can be replaced or augmented (e.g. personalised greetings, multi-language) without restructuring the agent core
- [ ] Ensure the agent's tool list is loaded dynamically (even if empty for this baseline) via `get_mcp_tools()` from `mcp_tools.py` — this keeps the integration point available for future tool additions

## Testing

- [ ] `conftest.py` only sets `IBD_TESTING=true` — this causes the agent to run with mock MCP tool results during tests
- [ ] Write a unit test for `greeting_handler` verifying it returns a hello greeting for any input; run immediately after writing
- [ ] Write one integration test executing the full end-to-end agent flow (send a message → receive hello greeting) by calling the agent's `invoke` function; mock all LLM (AI Core / ChatLiteLLM) calls
- [ ] Run `pytest` from `assets/hello-agent/` (no args, no extra flags — `pytest.ini` configures everything) — if coverage < 70%, add tests until threshold met
- [ ] Verify `assets/hello-agent/app/agent.py` has exactly 3 decorated functions from the bootstrap template (`@agent_model`, `@agent_config` for temperature, `@prompt_section`) — run `grep -c "^@agent_model\|^@agent_config\|^@prompt_section" assets/hello-agent/app/agent.py` and confirm it returns 3
- [ ] Run `pytest` again from `assets/hello-agent/` (no args) to generate final `test_report.json`
- [ ] Verify `test_report.json` exists in `assets/hello-agent/` — if not, run pytest again until it does
