# Research: AI Agents Implementation

**Feature**: 003-openai-agents
**Date**: 2026-01-21
**Status**: Complete

## Research Tasks

### 1. OpenAI Agents SDK Architecture

**Question**: How to implement agents using the OpenAI Agents SDK for Python?

**Decision**: Use the `agents` package with `Agent` class for defining agents and `Runner` class for execution.

**Rationale**:
- Official SDK provides standardized patterns for agent creation
- Built-in support for MCP server integration via `MCPServerStreamableHttp`
- Supports handoffs between agents natively
- Automatic tool schema generation from Python functions

**Key Findings**:
- Agent creation: `Agent(name="...", instructions="...", tools=[...], handoffs=[...])`
- Running agents: `Runner.run_sync(agent, input)` or `await Runner.run(agent, input)`
- Handoffs: Pass `Agent` objects to `handoffs` parameter for delegation
- MCP Integration: Use `MCPServerStreamableHttp` for HTTP-based MCP servers

**Alternatives Considered**:
- Direct OpenAI API calls - Rejected (explicitly forbidden in spec)
- Custom agent framework - Rejected (explicitly forbidden in spec)
- LangChain agents - Rejected (not specified, adds complexity)

### 2. MCP Server Integration Pattern

**Question**: How to connect agents to the existing MCP server at `http://localhost:8001/mcp`?

**Decision**: Use `MCPServerStreamableHttp` transport for connecting to the HTTP-based MCP server.

**Rationale**:
- MCP server is already implemented using FastMCP with `stateless_http=True`
- The endpoint exposes streamable HTTP transport at `/mcp`
- SDK provides native `MCPServerStreamableHttp` class for this exact scenario

**Key Findings**:
```python
from agents.mcp import MCPServerStreamableHttp

async with MCPServerStreamableHttp(
    name="Task Tools",
    params={
        "url": "http://localhost:8001/mcp",
        "timeout": 30,
    },
    cache_tools_list=True,
) as mcp_server:
    agent = Agent(name="TaskAgent", mcp_servers=[mcp_server])
```

**Configuration Notes**:
- `cache_tools_list=True` reduces latency by caching available tools
- `timeout` should be reasonable for database operations (30s)
- MCP server security settings already allow localhost access

### 3. Handoff Architecture

**Question**: How to implement MainAgent -> TaskAgent routing?

**Decision**: Use SDK's native handoff mechanism with `handoffs` parameter.

**Rationale**:
- Handoffs are first-class citizens in the SDK
- MainAgent can reference TaskAgent in `handoffs` list
- SDK handles the delegation automatically as tool calls

**Key Findings**:
```python
task_agent = Agent(name="TaskAgent", instructions="...", mcp_servers=[...])

main_agent = Agent(
    name="MainAgent",
    instructions="Route all task requests to TaskAgent. Never respond directly.",
    handoffs=[task_agent],  # Becomes transfer_to_task_agent tool
)
```

**Behavior**:
- When MainAgent decides to delegate, it calls `transfer_to_task_agent`
- SDK automatically switches execution to TaskAgent
- TaskAgent's response becomes the final output

### 4. Language Detection Strategy

**Question**: How to implement English/Roman Urdu detection in agent instructions?

**Decision**: Embed language detection logic directly in agent instructions (prompt-based).

**Rationale**:
- LLMs naturally detect language patterns
- No external dependency needed
- Keeps agents stateless (no language state stored)

**Key Findings**:
- Include explicit instruction: "Detect the language of user input (English or Roman Urdu)"
- Instruction to respond in same language: "Always respond in the same language the user used"
- Roman Urdu examples in instructions help model recognition

**Example Instruction Snippet**:
```
Detect the user's language:
- If English: respond in English
- If Roman Urdu (Urdu written in Latin script): respond in Roman Urdu

Examples of Roman Urdu:
- "Mujhe task banana hai" (I want to create a task)
- "Meri tasks dikhao" (Show my tasks)
- "Task complete hogayi" (Task is completed)
```

### 5. Stateless Design Pattern

**Question**: How to ensure agents remain stateless?

**Decision**:
- No instance variables for conversation history
- User context (user_id) passed per-invocation
- No persistent agent objects across requests

**Rationale**:
- Spec requirement: FR-005 mandates stateless agents
- Simplifies deployment and scaling
- Matches constitution's RESTful principles

**Key Findings**:
- Create fresh agent instances or reuse stateless configurations
- Pass `user_id` through runner context or input message
- MCP tools already require `user_id` per-call

**Implementation Pattern**:
```python
async def run_agent(user_input: str, user_id: str) -> str:
    # Fresh context each call - no state carried over
    context = {"user_id": user_id}
    result = await Runner.run(main_agent, user_input, context=context)
    return result.final_output
```

### 6. Error Handling Strategy

**Question**: How to handle errors gracefully without crashing?

**Decision**:
- Wrap agent execution in try/except
- MCP tool errors return structured error responses
- Agent instructions include error response guidelines

**Rationale**:
- MCP tools already return `{"error": "...", "message": "..."}` format
- Agents can interpret and relay these messages naturally
- Prevents crashes by catching SDK exceptions

**Key Findings**:
- `MaxTurnsExceeded` - Agent loop limit reached
- `ModelBehaviorError` - LLM produced invalid output
- MCP errors - Returned as structured dict, not exceptions

**Implementation Pattern**:
```python
try:
    result = await Runner.run(agent, user_input)
    return result.final_output
except MaxTurnsExceeded:
    return "I'm having trouble processing your request. Please try again."
except Exception as e:
    return f"An error occurred. Please try again later."
```

### 7. Dependency Requirements

**Question**: What packages need to be added to support OpenAI Agents SDK?

**Decision**: Add `openai-agents` package to dependencies.

**Rationale**:
- Official SDK from OpenAI
- Includes MCP integration support
- Compatible with Python 3.11+

**Package to Add**:
```toml
dependencies = [
    ...
    "openai-agents>=0.1.0",  # OpenAI Agents SDK
]
```

**Note**: The exact version may need adjustment based on PyPI availability.

## Summary

All technical unknowns have been resolved:

| Area | Decision |
|------|----------|
| Agent Framework | OpenAI Agents SDK (`agents` package) |
| MCP Transport | `MCPServerStreamableHttp` for HTTP connection |
| Handoff Pattern | Native SDK handoffs via `handoffs` parameter |
| Language Detection | Prompt-based detection in instructions |
| Stateless Design | Fresh context per invocation, no instance state |
| Error Handling | Try/except wrapper + MCP error interpretation |
| Dependencies | Add `openai-agents` to pyproject.toml |

## References

- OpenAI Agents SDK Documentation: https://openai.github.io/openai-agents-python/
- MCP Integration Guide: https://openai.github.io/openai-agents-python/mcp/
- Handoffs Documentation: https://openai.github.io/openai-agents-python/handoffs/
