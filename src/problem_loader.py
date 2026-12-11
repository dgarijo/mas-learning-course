import json
from pathlib import Path

PROBLEMS_DIR = Path(__file__).resolve().parent.parent / "problems"


def load_problem(problem_id: str) -> dict:
    """Load a problem JSON file by its ID."""
    if Path(problem_id).name != problem_id:
        raise ValueError("Problem ID must be a filename stem, not a path.")

    path = PROBLEMS_DIR / f"{problem_id}.json"
    if not path.is_file():
        available = sorted(p.stem for p in PROBLEMS_DIR.glob("*.json"))
        raise FileNotFoundError(
            f"Unknown problem '{problem_id}'. Available problems: {available}"
        )

    with path.open(encoding="utf-8") as handle:
        problem = json.load(handle)

    required = {"id", "title", "description", "context",
                "requirements", "constraints", "expected_output", "agents"}
    missing = required - problem.keys()
    if missing:
        raise ValueError(f"Problem template is missing fields: {sorted(missing)}")
    return problem
