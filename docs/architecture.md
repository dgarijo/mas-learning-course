# Architecture

## Separation of concerns

```text
Problem JSON
    |
    v
Experiment runner
    |
    +---- Agent configurations (roles and instructions)
    |          |
    |          v
    |      Agent factory
    |          |
    |          +---- text mode: Ollama /api/chat
    |          |
    |          +---- tool_calling mode: smolagents ToolCallingAgent
    |
    v
Organization (single / sequential / hierarchical / peer / blackboard)
    |
    v
Answer + run metadata
    |
    v
Evaluation
```

## Rationle

- The problem template describes the task.
- Agent configuration describes responsibilities.
- Agent mode controls whether the LLM only returns text or can invoke tools.
- Organization controls how agent outputs are routed and combined.

## Tool definitions

`DomainTools` contains ordinary Python functions. `tool_adapters.py` wraps those
functions as smolagents tools. This avoids duplicating the underlying calculations.

In text mode, the agent does not invoke these functions. This is intentional for
the text-vs-tool-calling comparison. Domain functions remain available to Python
validators and tests.

## Organization semantics in this draft

- `single`: only the first configured agent is called.
- `sequential`: each agent receives the original task and previous stage output.
- `hierarchical`: first agent is manager; remaining agents are workers. Manager
  drafts a delegation plan, workers respond, manager integrates.
- `peer`: agents see earlier proposals; final configured agent synthesizes.
- `blackboard`: agents read prior contributions and add their own contribution
  to a shared in-memory structure; final configured agent synthesizes.
