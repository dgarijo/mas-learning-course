from abc import ABC, abstractmethod
import json


def agent_name(agent):
    return getattr(agent, "name", agent.__class__.__name__)


def run_agent(agent, task: str) -> str:
    """Normalize smolagents and text-agent results to strings."""
    result = agent.run(task)
    if isinstance(result, str):
        return result
    return str(result)


class Organization(ABC):
    def __init__(self, agents):
        if not agents:
            raise ValueError("An organization needs at least one agent.")
        self.agents = agents

    @abstractmethod
    def run(self, task: str) -> str:
        raise NotImplementedError


class SingleOrganization(Organization):
    def run(self, task: str) -> str:
        return run_agent(self.agents[0], task)


class SequentialOrganization(Organization):
    """Pass each agent's output to the next agent in configured order."""

    def run(self, task: str) -> str:
        current = task
        for index, agent in enumerate(self.agents, start=1):
            current = run_agent(
                agent,
                f"Original task:\n{task}\n\n"
                f"Previous stage output:\n{current}\n\n"
                f"You are stage {index} of {len(self.agents)}. "
                "Build on the previous output and return your contribution."
            )
        return current


class HierarchicalOrganization(Organization):
    """A manager delegates a common task to workers and integrates results."""

    def run(self, task: str) -> str:
        manager = self.agents[0]
        workers = self.agents[1:]
        if not workers:
            return run_agent(manager, task)

        worker_descriptions = "\n".join(
            f"- {agent_name(w)}" for w in workers
        )
        # Phase 1: Manager delegates.
        plan = run_agent(
            manager,
            f"Task:\n{task}\n\n"
            f"Available workers:\n{worker_descriptions}\n\n"
            "Delegate one concise task to each worker. "
            "Specify the information each must return. "
            "Keep your plan short."
        )

        results = []
        for worker in workers:
            result = run_agent(
                worker,
                f"Task:\n{task}\n\n"
                f"Delegation plan:\n{plan}\n\n"
                "Complete your specialist task. "
                "Return only decisions, relevant data, "
                "calculations and identified problems. "
                "Be concise."
            )
            results.append(f"{agent_name(worker)}:\n{result}")

        # Phase 3: Manager integrates.
        final_task = (
            f"Original task:\n{task}\n\n"
            f"Worker results:\n{chr(10).join(results)}\n\n"
            "Produce the complete final deliverable. "
            "Do not merely approve the workers' results. "
            "Include every required output and check all constraints."
        )

        return run_agent(manager, final_task)


class PeerOrganization(Organization):
    def run(self, task: str) -> str:
        # First agent creates the proposal
        proposal = run_agent(
            self.agents[0],
            f"Task:\n{task}\n\n"
            "Create an initial proposal. "
            "Return a concise JSON object."
        )

        reviews = []

        # Remaining agents review the proposal
        for agent in self.agents[1:]:
            context = {
                "proposal": proposal,
                "previous_reviews": reviews
            }

            review = run_agent(
                agent,
                f"Task:\n{task}\n\n"
                f"Shared information:\n{json.dumps(context)}\n\n"
                "Review the original proposal. Do not create "
                "a new proposal. Add agreements, disagreements, "
                "suggestions, and issues. Return JSON."
            )

            reviews.append({
                "agent": agent_name(agent),
                "review": review
            })

        # Final synthesis
        context = {
            "proposal": proposal,
            "reviews": reviews
        }

        return run_agent(
            self.agents[0],
            f"Task:\n{task}\n\n"
            f"Proposal and peer reviews:\n{json.dumps(context)}\n\n"
            "Produce the final solution. Address disagreements "
            "and incorporate useful suggestions."
        )


class BlackboardOrganization(Organization):
    def run(self, task: str) -> str:
        blackboard = {
            "contributions": []
        }

        # Each agent reads and updates the blackboard
        for agent in self.agents:
            context = json.dumps(blackboard, indent=2)

            contribution = run_agent(
                agent,
                f"Task:\n{task}\n\n"
                f"Current shared blackboard:\n{context}\n\n"
                "Analyse the task using your specialist role. "
                "Add your own contribution without repeating "
                "the existing contributions. Identify  "
                "disagreements, missing information and issues. "
                "Return a very CONCISE JSON object."
            )

            blackboard["contributions"].append({
                "agent": agent_name(agent),
                "contribution": contribution
            })

        # Final integration of the shared knowledge
        context = json.dumps(blackboard, indent=2)

        return run_agent(
            self.agents[-1],
            f"Final shared blackboard:\n{context}\n\n"
            "Use the accumulated knowledge to produce the final "
            "detailed solution. Resolve any issues"
        )


ORGANIZATIONS = {
    "single": SingleOrganization,
    "sequential": SequentialOrganization,
    "hierarchical": HierarchicalOrganization,
    "peer": PeerOrganization,
    "blackboard": BlackboardOrganization,
}


def build_organization(name: str, agents):
    try:
        organization_class = ORGANIZATIONS[name]
    except KeyError as exc:
        raise ValueError(
            f"Unknown organization '{name}'. Choose from {sorted(ORGANIZATIONS)}"
        ) from exc
    return organization_class(agents)
