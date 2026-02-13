import asyncio
import json
from mcp.server import Server
from mcp.types import Tool, TextContent
from mcp.server.stdio import stdio_server

# Simulated Business Database
INVENTORY_DB = {
    "SKU123": {"name": "T-Shirt", "stock": 500, "warehouse": "WH-North", "cost": 15.0},
    "SKU456": {"name": "Jeans", "stock": 120, "warehouse": "WH-South", "cost": 35.0},
    "SKU789": {"name": "Hoodie", "stock": 850, "warehouse": "WH-East", "cost": 25.0},
}

server = Server("inventory-intelligence")

@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="get_stock_levels",
            description="Retrieve current stock levels and warehouse location for a product SKU",
            inputSchema={
                "type": "object",
                "properties": {
                    "product_id": {"type": "string", "description": "The SKU of the product (e.g., SKU123)"}
                },
                "required": ["product_id"]
            }
        ),
        Tool(
            name="get_product_cost",
            description="Get the cost price of a product for margin calculations",
            inputSchema={
                "type": "object",
                "properties": {
                    "product_id": {"type": "string", "description": "The SKU of the product"}
                },
                "required": ["product_id"]
            }
        )
    ]

@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    product_id = arguments.get("product_id")
    
    if product_id not in INVENTORY_DB:
        return [TextContent(type="text", text=f"Error: Product {product_id} not found.")]

    data = INVENTORY_DB[product_id]
    
    if name == "get_stock_levels":
        return [TextContent(type="text", text=json.dumps({
            "product_id": product_id,
            "name": data["name"],
            "stock_available": data["stock"],
            "warehouse": data["warehouse"]
        }))]
    
    elif name == "get_product_cost":
        return [TextContent(type="text", text=json.dumps({
            "product_id": product_id,
            "cost_price": data["cost"]
        }))]
    
    return [TextContent(type="text", text=f"Unknown tool: {name}")]

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())
