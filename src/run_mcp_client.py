import sys

from mcp import StdioServerParameters
from smolagents import MCPClient, ToolCallingAgent, LiteLLMModel


def main():
    server_parameters = StdioServerParameters(
        command=sys.executable,
        args=["-m", "src.mcp_server"],
    )

    model = LiteLLMModel(
        model_id="ollama_chat/qwen3.5:2b",
        api_base="http://localhost:11434",
    )

    with MCPClient(server_parameters) as tools:

        print("Discovered MCP tools:")
        for tool in tools:
            print(f"- {tool.name}")

        agent = ToolCallingAgent(
            tools=tools,
            model=model,
            max_steps=5,
        )

        result = agent.run(
            "List the tools available in this server.  "
        )

        print("\nResult:")
        print(result)


if __name__ == "__main__":
    main()