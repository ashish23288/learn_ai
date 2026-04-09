# Client for handling Server-Sent Events (SSE) from the weather mcp server.
import asyncio
import os

from mcp_use import MCPClient, MCPAgent


class WeatherAgent(MCPAgent):
    """Agent to handle weather-related tasks."""

    async def on_message(self, message: str):
        """Handle incoming messages from the server."""
        print(f"Received message: {message}")
