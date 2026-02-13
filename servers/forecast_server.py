import asyncio
import json
from mcp.server import Server
from mcp.types import Tool, TextContent
from mcp.server.stdio import stdio_server

server = Server("demand-forecasting")

@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="predict_demand",
            description="Predict future demand based on product ID and planned discount",
            inputSchema={
                "type": "object",
                "properties": {
                    "product_id": {"type": "string"},
                    "promotion_discount": {"type": "float", "description": "Discount as a decimal (e.g. 0.2 for 20%)"}
                },
                "required": ["product_id", "promotion_discount"]
            }
        )
    ]

@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    if name == "predict_demand":
        product_id = arguments.get("product_id")
        discount = arguments.get("promotion_discount", 0.0)
        
        # simulated logic: base demand 200, increases by 50% for every 10% discount
        base_demand = 200
        forecasted_demand = base_demand * (1 + (discount * 5))
        
        # Add some randomness for "realism"
        import random
        forecasted_demand = int(forecasted_demand * random.uniform(0.9, 1.1))
        
        return [TextContent(type="text", text=json.dumps({
            "product_id": product_id,
            "promotion_discount": discount,
            "forecasted_demand": forecasted_demand,
            "confidence_score": 0.85
        }))]
    
    return [TextContent(type="text", text=f"Unknown tool: {name}")]

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())
