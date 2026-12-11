"""Adapter from shared Python domain functions to smolagents Tool objects."""


def build_smolagents_tools():
    try:
        from smolagents import tool
    except ImportError as exc:
        raise RuntimeError(
            "Install optional dependencies: pip install -r requirements-tool-calling.txt"
        ) from exc

    import json
    from src.domain_tools import DomainTools

    @tool
    def calculate_catering_cost(attendees: int, cost_per_person: float) -> float:
        """
        This function calculates the catering cost from attendee count and per-person price.
        Returns the total cost of having all attendees (float)
        Do not repeat the same check with identical arguments.

        Args:
            attendees: Number of attendees.
            cost_per_person: Catering price per attendee.
        """
        return DomainTools.calculate_catering_cost(attendees, cost_per_person)

    @tool
    def check_room_capacity(attendees: int, capacity: int) -> bool:
        """
        Verify whether a room has sufficient capacity.
        Use this tool to check room suitability.
        A result of True means the room is suitable.
        A result of False means the room cannot accommodate all attendees.
        Do not repeat the same check with identical arguments.

        Args:
            attendees: Number of attendees.
            capacity: Maximum room capacity.
        """
        return DomainTools.check_room_capacity(attendees, capacity)

    @tool
    def calculate_total_cost(room_cost: float, speaker_fees: float,
                             catering_cost: float, other_costs: float = 0) -> float:
        """
        Calculate the sum of all non-negative costs.
        The result is the sum of all provided costs.
        Do not repeat the same check with identical arguments.

        Args:
            room_cost: Room rental cost.
            speaker_fees: Sum of speaker fees.
            catering_cost: Total catering cost.
            other_costs: Other costs, if any.
        """
        return DomainTools.calculate_total_cost(
            room_cost, speaker_fees, catering_cost, other_costs
        )

    @tool
    def check_budget(total_cost: float, budget_limit: float) -> bool:
        """
        Functions returns whether total cost is within the budget limit.
        Returns True if the budget is within the limit
        Returns False if the budget is NOT within the limit
        Do not repeat the same check with identical arguments.

        Args:
            total_cost: Estimated total cost.
            budget_limit: Maximum allowed budget.
        """
        return DomainTools.check_budget(total_cost, budget_limit)

    @tool
    def calculate_course_hours(weeks: int, hours_per_week: float) -> float:
        """Calculate total planned course hours.

        Args:
            weeks: Number of teaching weeks.
            hours_per_week: Planned hours per week.
        """
        return DomainTools.calculate_course_hours(weeks, hours_per_week)
    
    @tool
    def get_weather(city: str) -> str:
        """
        Function that retrieves tomorrow's weather forecast for a given city.
        Returns a JSON file with the results.
        Results include weather forecast and temperature
        The city name is provided as an argument

        Args:
            city: Name of the city.

        Returns:
            Weather forecast as JSON.
        """
        return json.dumps(DomainTools.get_weather(city), indent=2)

    return [
        calculate_catering_cost,
        check_room_capacity,
        calculate_total_cost,
        check_budget,
        calculate_course_hours,
        get_weather
    ]
