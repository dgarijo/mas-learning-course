from mcp.server.fastmcp import FastMCP

from src.domain_tools import DomainTools

mcp = FastMCP("organization-lab-tools")


#@mcp.tool()
#def calculate_catering_cost(
#    attendees: int,
#    price_per_person: float
#) -> float:
#    """Calculate the total conference catering cost."""
#    return DomainTools.calculate_catering_cost(
#        attendees,
#        price_per_person
#    )

# Register existing functions as MCP tools. You can also define your own as above
mcp.tool()(DomainTools.calculate_catering_cost)
mcp.tool()(DomainTools.check_room_capacity)
mcp.tool()(DomainTools.calculate_total_cost)
mcp.tool()(DomainTools.check_budget)
mcp.tool()(DomainTools.calculate_course_hours)
mcp.tool()(DomainTools.get_weather)

if __name__ == "__main__":
    mcp.run(transport="stdio")