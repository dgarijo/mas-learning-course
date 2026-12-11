def basic_evaluate(problem: dict, answer: str) -> dict:
    """A deliberately simple presence-based completeness check."""
    lowered = answer.lower()
    checks = {
        item: item.lower() in lowered
        for item in problem.get("expected_output", [])
    }
    return {
        "checks": checks,
        "matched": sum(checks.values()),
        "total": len(checks),
        "warning": (
            "Presence checks are not correctness checks. Add problem-specific "
            "validators before using scores for serious comparisons."
        ),
    }
