import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any


class OllamaTextModel:
    """Minimal Ollama chat client for plain-text generation."""

    def __init__(
        self,
        model: str,
        base_url: str = "http://localhost:11434",
        num_predict: int = 500,
        temperature: float = 0.2,
        think: bool = False,
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.num_predict = num_predict
        self.temperature = temperature
        self.think = think

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        payload = {
            "model": self.model,
            "stream": False,
            "think": self.think,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "options": {
                "num_predict": self.num_predict,
                "temperature": self.temperature,
            },
        }
        request = urllib.request.Request(
            f"{self.base_url}/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=600) as response:
                data = json.loads(response.read().decode("utf-8"))
        except urllib.error.URLError as exc:
            raise RuntimeError(
                f"Could not contact Ollama at {self.base_url}: {exc}"
            ) from exc

        message = data.get("message", {})
        content = (message.get("content") or "").strip()
        if not content:
            thinking = message.get("thinking", "")
            reason = data.get("done_reason", "unknown")
            raise RuntimeError(
                "Ollama returned empty assistant content "
                f"(done_reason={reason}, thinking_chars={len(thinking)}). "
                "Check that the model supports think=false and consider "
                "increasing --num-predict."
            )
        return content


@dataclass
class AgentConfig:
    name: str
    role: str
    instructions: str


class TextAgent:
    """An agent that uses ordinary text prompts and responses."""

    def __init__(self, config: AgentConfig, model: OllamaTextModel):
        self.name = config.name
        self.role = config.role
        self.instructions = config.instructions
        self.model = model

    def run(self, task: str) -> str:
        system = (
            f"You are an agent named {self.name}. Your role is: {self.role}. "
            f"Instructions: {self.instructions} "
            "Be explicit about assumptions, uncertainties, and conflicts. "
            "Do not claim to have executed tools."
        )
        return self.model.generate(system, task)


def build_tool_calling_agent(
    config: AgentConfig,
    model_id: str,
    ollama_url: str,
    max_steps: int,
):
    """Build a smolagents ToolCallingAgent using the shared domain tools."""
    try:
        from smolagents import ToolCallingAgent
        from smolagents import LiteLLMModel
        from src.tool_adapters import build_smolagents_tools
    except ImportError as exc:
        raise RuntimeError(
            "Tool-calling mode requires optional dependencies. "
            "Install them with: pip install -r requirements-tool-calling.txt"
        ) from exc

    if not model_id.startswith("ollama_chat/"):
        model_id = f"ollama_chat/{model_id}"

    model = LiteLLMModel(
        model_id=model_id,
        api_base=ollama_url,
        api_key="ollama",
        temperature=0.2,
        max_tokens=7000,
        num_ctx=8192,
        extra_body={"think": False},
    )
    
    tools = build_smolagents_tools()

    print("Available tools:", flush=True)
    for tool in tools:
        print(f"- {tool.name}: {tool.description}", flush=True)
    
    return ToolCallingAgent(
        tools=build_smolagents_tools(),
        model=model,
        name=config.name,
        description=f"{config.role}. {config.instructions}",
        max_steps=max_steps,
    )


def build_agents(
    problem: dict,
    organization: str,
    mode: str,
    model_name: str,
    ollama_url: str,
    num_predict: int,
    max_steps: int,
):
    """Construct only the agents required by the selected organization."""
    if mode not in {"text", "tool_calling"}:
        raise ValueError(f"Unknown agent mode: {mode}")

    # The single-agent baseline is one generalist, not the specialist team.
    if organization == "single":
        agent_configs = [problem["single_agent"]]

    elif organization == "hierarchical":
        manager_config = problem["manager"]
        worker_configs = problem["agents"]
        agent_configs = [manager_config] + worker_configs

    else:
        agent_configs = problem["agents"]

    text_model = None
    if mode == "text":
        text_model = OllamaTextModel(
            model=model_name,
            base_url=ollama_url,
            num_predict=num_predict,
            temperature=0.2,
            think=False,
        )

    agents = []
    for item in agent_configs:
        config = AgentConfig(
            name=item["name"],
            role=item["role"],
            instructions=item["instructions"],
        )
        if mode == "text":
            agents.append(TextAgent(config, text_model))
        else:
            agents.append(
                build_tool_calling_agent(
                    config, model_name, ollama_url, max_steps
                )
            )
    return agents
