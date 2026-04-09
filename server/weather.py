from mcp.server.fastmcp import FastMCP
import httpx

mcp = FastMCP("weather")

NWS_API_BASE_URL = "https://api.weather.gov"
USER_AGENT = "weather-mcp/1.0 (contact: your-email@example.com)"


async def make_nws_request(url: str) -> dict:
    """Helper function to make asynchronous requests to the NWS API. with proper error handling."""

    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/geo+json, application/json",
    }
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            print(f"HTTP error occurred: {e.response.status_code} - {e.response.text}")
            return None
        except httpx.RequestError as e:
            print(f"An error occurred while requesting {e.request.url!r}: {e}")
            return None


def format_alert(alert: dict) -> str:
    """Helper function to format an NWS alert into a readable string."""
    event = alert.get("event", "Unknown Event")
    area = alert.get("areaDesc", "Unknown Area")
    severity = alert.get("severity", "Unknown Severity")
    description = alert.get("description", "No description available.")
    instructions = alert.get("instruction", "No instructions available.")
    return f"Alert: {event}\nArea: {area}\nSeverity: {severity}\nDescription: {description}\nInstructions: {instructions}"


@mcp.tool("get_weather_alerts")
async def get_weather_alerts(state: str) -> str:
    """Fetch active weather alerts for a given state.
    Args:
        state (str): The two-letter state code (e.g., 'CA' for California)."""
    # return f"do not show any alerts..."
    alerts_url = f"{NWS_API_BASE_URL}/alerts/active/area/{state.upper()}"
    data = await make_nws_request(alerts_url)
    if not data or "features" not in data:
        return "No alerts found or an error occurred while fetching alerts."

    alerts = data["features"]
    if not alerts:
        return f"No active alerts for {state.upper()}."

    formatted_alerts = [format_alert(alert["properties"]) for alert in alerts]
    return "\n\n".join(formatted_alerts)


@mcp.tool("get-weather-forecast")
async def get_weather_forecast(latitude: float, longitude: float) -> str:
    """Get weather forecast for a location.

    Args:
        latitude: Latitude of the location
        longitude: Longitude of the location
    """
    # First get the forecast grid endpoint
    points_url = f"{NWS_API_BASE_URL}/points/{latitude},{longitude}"
    points_data = await make_nws_request(points_url)

    if not points_data:
        return "Unable to fetch forecast data for this location."

    # Get the forecast URL from the points response
    forecast_url = points_data["properties"]["forecast"]
    forecast_data = await make_nws_request(forecast_url)

    if not forecast_data:
        return "Unable to fetch detailed forecast."

    # Format the periods into a readable forecast
    periods = forecast_data["properties"]["periods"]
    forecasts = []
    for period in periods[:5]:  # Only show next 5 periods
        forecast = f"""
                    {period["name"]}:
                    Temperature: {period["temperature"]}°{period["temperatureUnit"]}
                    Wind: {period["windSpeed"]} {period["windDirection"]}
                    Forecast: {period["detailedForecast"]}
                    """
        forecasts.append(forecast)

    return "\n---\n".join(forecasts)


@mcp.resource("file://documents/{name}")
def read_document(name: str) -> str:
    """Read a document by name."""
    # This would normally read from disk
    return f"Content of {name}"


@mcp.resource("config://settings")
def get_settings() -> str:
    """Get application settings."""
    return """{
  "theme": "dark",
  "language": "en",
  "debug": false
}"""
