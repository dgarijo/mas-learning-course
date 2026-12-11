"""Shared deterministic domain operations.

These Python functions are the single source of truth for domain calculations.
Tool-calling agents can invoke them through src/tool_adapters.py. They can also
be called directly by validators, tests, or other application code.
"""
import json
import urllib.parse
import urllib.request


class DomainTools:
    @staticmethod
    def calculate_catering_cost(attendees: int, cost_per_person: float) -> float:
        """
        This function calculates the catering cost from attendee count and per-person price.
        Returns the total cost of having all attendees (float)
        Do not repeat the same check with identical arguments.
        """
        if attendees < 0 or cost_per_person < 0:
            raise ValueError("Attendees and cost per person must be non-negative.")
        return round(attendees * cost_per_person, 2)

    @staticmethod
    def check_room_capacity(attendees: int, capacity: int) -> bool:
        """
        Verify whether a room has sufficient capacity.
        Use this tool to check room suitability.
        A result of True means the room is suitable.
        A result of False means the room cannot accommodate all attendees.
        Do not repeat the same check with identical arguments.
        """
        if attendees < 0 or capacity < 0:
            raise ValueError("Attendees and capacity must be non-negative.")
        return capacity >= attendees

    @staticmethod
    def calculate_total_cost(*costs: float) -> float:
        """
        Calculate the sum of all non-negative costs.
        The result is the sum of all provided costs.
        Do not repeat the same check with identical arguments.
        """
        if any(cost < 0 for cost in costs):
            raise ValueError("Costs must be non-negative.")
        return round(sum(costs), 2)

    @staticmethod
    def check_budget(total_cost: float, budget_limit: float) -> bool:
        """
        Functions returns whether total cost is within the budget limit.
        Returns True if the budget is within the limit
        Returns False if the budget is NOT within the limit
        Do not repeat the same check with identical arguments.
        """
        if total_cost < 0 or budget_limit < 0:
            raise ValueError("Costs and budget must be non-negative.")
        return total_cost <= budget_limit

    @staticmethod
    def calculate_course_hours(weeks: int, hours_per_week: float) -> float:
        """Calculate total planned course hours."""
        if weeks < 0 or hours_per_week < 0:
            raise ValueError("Weeks and hours per week must be non-negative.")
        return round(weeks * hours_per_week, 2)
     
    def get_weather(city: str) -> dict:
        """
            Function that retrieves tomorrow's weather forecast for a given city.
            Returns a JSON file with the results.
            Results include weather forecast and temperature
            The city name is provided as an argument
        """
        query = urllib.parse.urlencode({
            "name": city,
            "count": 1,
            "language": "en",
            "format": "json"
        })

        url = f"https://geocoding-api.open-meteo.com/v1/search?{query}"

        with urllib.request.urlopen(url, timeout=15) as response:
            locations = json.loads(response.read().decode("utf-8"))

        if not locations.get("results"):
            return {"error": f"City not found: {city}"}

        location = locations["results"][0]

        forecast_query = urllib.parse.urlencode({
            "latitude": location["latitude"],
            "longitude": location["longitude"],
            "daily": (
                "temperature_2m_max,"
                "temperature_2m_min,"
                "precipitation_probability_max,"
                "wind_speed_10m_max"
            ),
            "timezone": "auto",
            "forecast_days": 2
        })

        forecast_url = (
            f"https://api.open-meteo.com/v1/forecast?{forecast_query}"
        )

        with urllib.request.urlopen(forecast_url, timeout=15) as response:
            forecast = json.loads(response.read().decode("utf-8"))

        daily = forecast["daily"]

        return {
            "city": location["name"],
            "country": location.get("country", ""),
            "date": daily["time"][1],
            "temperature_max_c": daily["temperature_2m_max"][1],
            "temperature_min_c": daily["temperature_2m_min"][1],
            "precipitation_probability_percent":
                daily["precipitation_probability_max"][1],
            "wind_speed_max_kmh": daily["wind_speed_10m_max"][1]
        }
