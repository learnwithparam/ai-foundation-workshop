"""A small MCP server with two weather tools. All the numbers are made-up sample data."""

from mcp.server.mcpserver import MCPServer

SAMPLES = {
    "berlin": {"temp_c": 9, "sky": "cloudy", "rain_chance_percent": 40},
    "london": {"temp_c": 12, "sky": "rainy", "rain_chance_percent": 80},
    "new york": {"temp_c": 22, "sky": "sunny", "rain_chance_percent": 5},
    "tokyo": {"temp_c": 18, "sky": "partly cloudy", "rain_chance_percent": 20},
}

server = MCPServer("weather", log_level="WARNING")


@server.tool()
def list_cities() -> list[str]:
    """List the cities that have weather data."""
    return sorted(SAMPLES)


@server.tool()
def get_weather(city: str) -> dict:
    """Get today's sample weather for one city."""
    data = SAMPLES.get(city.lower())
    if data is None:
        return {"error": f"No data for {city}"}
    return {"city": city, **data}


if __name__ == "__main__":
    server.run()
