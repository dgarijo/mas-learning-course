import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from src.agents import build_agents
from src.evaluation import basic_evaluate
from src.organizations import build_organization
from src.problem_loader import load_problem


def parse_args():
    parser = argparse.ArgumentParser(
        description="Run a configurable multi-agent organization experiment."
    )
    parser.add_argument("--problem", default="conference")
    parser.add_argument(
        "--organization",
        choices=["single", "sequential", "hierarchical", "peer", "blackboard"],
        default="sequential",
    )
    parser.add_argument(
        "--agent-mode",
        choices=["text", "tool_calling"],
        default="text",
        help="Use ordinary text generation or smolagents tool calling.",
    )
    parser.add_argument("--model", default="qwen3.5:2b")
    parser.add_argument("--ollama-url", default="http://localhost:11434")
    parser.add_argument("--num-predict", type=int, default=500)
    parser.add_argument("--max-steps", type=int, default=8)
    parser.add_argument("--output", default="results/latest_run.json")
    return parser.parse_args()


def main():
    args = parse_args()
    problem = load_problem(args.problem)

    task = (
        f"Problem: {problem['title']}\n"
        f"Description: {problem['description']}\n\n"
        f"Context:\n{json.dumps(problem['context'], indent=2)}\n\n"
        f"Requirements:\n{json.dumps(problem['requirements'], indent=2)}\n\n"
        f"Constraints:\n{json.dumps(problem['constraints'], indent=2)}\n\n"
        f"Expected output:\n{json.dumps(problem['expected_output'], indent=2)}"
    )

    agents = build_agents(
        problem=problem,
        organization=args.organization,
        mode=args.agent_mode,
        model_name=args.model,
        ollama_url=args.ollama_url,
        num_predict=args.num_predict,
        max_steps=args.max_steps,
    )
    organization = build_organization(args.organization, agents)

    print(f"Problem: {problem['id']}")
    print(f"Organization: {args.organization}")
    print(f"Agent mode: {args.agent_mode}")
    print(f"Model: {args.model}")
    print("Running experiment...\n")

    answer = organization.run(task)
    evaluation = basic_evaluate(problem, answer)

    result = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "problem": problem["id"],
        "organization": args.organization,
        "agent_mode": args.agent_mode,
        "model": args.model,
        "agents": [getattr(agent, "name", type(agent).__name__) for agent in agents],
        "answer": answer,
        "basic_evaluation": evaluation,
    }

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2), encoding="utf-8")

    print(answer)
    print(f"\nBasic completeness: {evaluation['matched']}/{evaluation['total']}")
    print(f"Saved result to {output_path}")


if __name__ == "__main__":
    main()
