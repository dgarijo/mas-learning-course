# Multi-Agent Organization Lab

A small framework for teaching students different agent organizations, agent roles,
problem definitions, message intechange and agent execution modes.

The same problem and agent roles can be run with different organizations and with
either plain-text generation or tool calling.

## Structure

The framework separates four dimensions:

1. **Problem** — what needs to be solved (`problems/*.json`).
2. **Agent configuration** — which roles participate and their instructions.
3. **Organization** — how agents are coordinated (`single`, `sequential`,
   `hierarchical`, `peer`, or `blackboard`).
4. **Agent mode** — how an individual agent interacts with the model:
   - `text`: ordinary prompt/response; no agent tool calls.
   - `tool_calling`: `smolagents.ToolCallingAgent` with the shared domain tools.

Organizations do not know about conference planning, course design, or specific
agent roles. They receive agents through the configuration.

## Requirements

- Python 3.13+
- Ollama running locally
- [Recommended] Create a new environment with Conda: 

```bash
conda create -n sma python=3.13
conda activate sma
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

Pull a model, for example, we recommend qwen3.5:2b:

```bash
ollama pull qwen3.5:2b
ollama serve
```

Please note you need to choose a model capable of tool calling.

The text mode calls Ollama's `/api/chat` endpoint directly. The tool-calling
mode uses smolagents and LiteLLM's Ollama provider.

## Quick start

This project comes with three main problems. The first one `weather` is used to show the impact of tool calling for a single agent. The second one `conference` aims to plan a conference for a set of participants given a budget limit, room capacity and speaker availability. The third one `university_course` aims to plan the schedule of a university course throughout a year.

From the repository folder, try running a single text agent on planning a conference:

```bash
python -m src.run --problem conference --organization single --agent-mode text --model qwen3.5:2b --num-predict 10000
```

Try another problem:

```bash
python -m src.run --problem university_course --organization hierarchical \
  --agent-mode text --model qwen3.5:2b
```

You can also have agents invoke tools (a small catalog of checking tools is included, see `src/domain_tools.py`:

```bash

python -m src.run --problem conference --organization sequential \
  --agent-mode tool_calling --model qwen3.5:2b
```

## Command-line options

```text
--problem          Problem template filename without .json
--organization     single | sequential | hierarchical | peer | blackboard
--agent-mode       text | tool_calling
--model            Ollama model name (default: qwen3.5:2b)
--ollama-url       Ollama base URL (default: http://localhost:11434)
--num-predict      Maximum generated tokens in text mode
--max-steps        Maximum tool-agent steps
--output           Result JSON path
```

## Adding a problem

Create a JSON file in `problems/`. A problem contains:

- `id`, `title`, and `description`
- `context`: domain facts and input data
- `requirements`: desired outcomes
- `constraints`: conditions the solution should respect
- `expected_output`: sections expected in the answer
- `agents`: problem-specific roles and their instructions

The `agents` array is configuration, not organization logic. You can change the
roles without editing the organization implementations.

## Adding an organization

Implement the same small interface:

```python
class Organization:
    def run(self, task: str) -> str:
        ...
```

The organization receives already-constructed agents. It should not contain
problem-specific names or assumptions.

## Tools and text mode

`src/domain_tools.py` contains the shared deterministic domain operations and
their descriptions. In `tool_calling` mode, `src/tool_adapters.py` exposes these
operations as smolagents tools.

In `text` mode, agents do not invoke tools. They can still receive the task,
produce proposals, and be evaluated using the same domain rules. This distinction
is deliberate: it lets students compare ordinary LLM responses with tool-enabled
agents while keeping the underlying domain operations identical.

A possible extension exercise is to add a *text-mediated tool protocol*: the model
outputs a structured tool request in text/JSON, Python validates and executes it,
and the result is returned to the model. That is different from native model
tool calling and is intentionally left as an exercise.

## Evaluation

W include a very naive evaluation. It includes a
small generic evaluator that checks whether required output headings/terms are
present. It does not claim that a plan is correct merely because those terms
appear.

For serious comparison, you should implement problem-specific deterministic validators
(e.g. room capacity and budget for the conference; course duration and workload
for the course) and report those scores separately from LLM-based quality
judgements.

## Tests

```bash
python -m unittest discover -s tests -v
```

The tests cover problem loading and organization behavior using fake agents.
Tests do not require Ollama.

## MCP server

We also included a wrapper for exposing the tools as an MCP server. 
You can run it as follows:

```bash
python -m src.run_mcp_client
```

## Frequently Asked Questions

- Why do you set up `num_predict`? The `num-predict` parameter is used to make sure the agents create enough output tokens. It is recommended to keep it by default to 15000. Otherwise the output may be cut.
- I am getting an error stating that the context of the model is too high for its input. What is wrong? To address this issue you can improve `num_ctx` in `agents.py` or asking the agents to be more concise.
- Max steps is set to 8 by default. Why? This number has been tested to be sufficient for the provided problems. More steps do not guarantee a more successful performance.


## Limitations 
- The LLM output is not guaranteed to be valid. The evaluation just checks the requirements are mentioned. An exercise would be to create validators based on the output of an LLM.
- The hierarchical manager currently delegates a common task to all workers;
  selective delegation is a student extension.
- Peer-to-peer is a simple addressed-message exchange. FIPA protocol is not implemented.
- Blackboard uses an in-memory Python dictionary.
- Tool-calling mode requires a model that supports tool use through the selected
  Ollama/LiteLLM/smolagents versions. Small local models may not reliably call tools.
