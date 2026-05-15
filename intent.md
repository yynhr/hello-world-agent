# Hello Agent

Simple Hello Agent

## Business challenge

Build a simple AI agent that responds to any user request with a hello greeting message.

## Key Milestones

1. **Receive Request** — Agent receives any inbound user message.
2. **Process Input** — Agent identifies the user's intent (any request type).
3. **Generate Greeting** — Agent formulates a hello greeting response.
4. **Deliver Response** — Agent returns the greeting to the user.

## Business Architecture (RBA)

### End-to-End Process

Lead to Cash (generic)

### Process Hierarchy

```
Lead to Cash (generic)
└── Manage Customers and Channels (generic)
    └── Manage customers (generic) [BPS-370]
        └── Manage customer experience
└── Plan to Optimize Marketing and Sales (generic)
    └── Develop customer service strategy and plans (generic) [BPS-367]
        └── Develop customer care and customer service strategy
```

### Summary

A simple greeting AI agent maps loosely to the Lead to Cash E2E, specifically automated customer interaction and self-service enablement sub-processes. No standard SAP product directly covers this pattern; custom development on SAP BTP is required.

## Fit Gap Analysis

| Requirement (business) | Standard asset(s) found | API ORD ID | MCP Server ORD ID | Gap? | Notes / assumptions |
| ---------------------- | ----------------------- | ---------- | ----------------- | ---- | ------------------- |
| Receive and respond to any user message with a greeting | SAP AI Core (runtime), Digital Service Agent | `sap.cxai:apiResource.StandaloneAgent:v1` | — | Yes | No standard SAP product provides a ready-made hello agent; custom pro-code agent needed |
| Conversational interface | Conversation Service | `sap.s4.util:apiResource:Conversation:v1` | — | Yes | No MCP server found; direct API integration or custom agent runtime required |

### Key findings

- No standard SAP product provides an out-of-the-box hello/greeting agent capability.
- SAP AI Core provides the LLM runtime needed to power the agent.
- Digital Service Agent and Conversation Service APIs are available but lack corresponding MCP servers in this landscape.
- The solution is intentionally minimal — a single-purpose agent with no external tool calls required.
- Pro-code Python A2A agent on SAP BTP is the most straightforward implementation path.

## Recommendations

### Hello Agent on SAP BTP

#### Executive Summary

Pro-code Python A2A greeting agent deployed on SAP BTP.

#### Recommended Solution

A lightweight pro-code Python agent implementing the A2A protocol, hosted on SAP BTP. The agent accepts any user message and responds with a hello greeting. No external API integrations or tool calls are required. The agent leverages SAP AI Core for LLM inference if needed, or can operate with a simple deterministic response.

#### Recommended solution category

AI Agent

#### Intent fit
85%
