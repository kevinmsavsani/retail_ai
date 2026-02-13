import asyncio
import json
from mcp.server import Server
from mcp.types import Tool, TextContent
from mcp.server.stdio import stdio_server

server = Server("pricing-optimization")

@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="calculate_optimal_price",
            description="Optimize selling price to maximize revenue given cost and forecasted demand",
            inputSchema={
                "type": "object",
                "properties": {
                    "product_id": {"type": "string"},
                    "cost_price": {"type": "number"},
                    "forecasted_demand": {"type": "integer"}
                },
                "required": ["product_id", "cost_price", "forecasted_demand"]
            }
        )
    ]

@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    if name == "calculate_optimal_price":
        product_id = arguments.get("product_id")
        cost = arguments.get("cost_price")
        demand = arguments.get("forecasted_demand")
        
        # Simple Pricing Strategy: 30% margin base
        # If demand is high (> 500), we can squeeze margin to 25% for volume or raise it
        margin = 0.30
        if demand > 500:
            margin = 0.35 # Higher demand, higher price strategy
            
        recommended_price = cost * (1 + margin)
        expected_revenue = recommended_price * demand
        
        return [TextContent(type="text", text=json.dumps({
            "product_id": product_id,
            "recommended_price": round(recommended_price, 2),
            "margin_applied": f"{margin*100}%",
            "expected_revenue": round(expected_revenue, 2)
        }))]
    
    return [TextContent(type="text", text=f"Unknown tool: {name}")]

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())
