import os
import json
import asyncio
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openai import OpenAI

SYSTEM_PROMPT = """You are the Inventory Agent for a retail company.
Your domain is stock levels, warehouse management, and product sourcing.
You have access to tools that check real-time inventory from the ERP system.

When asked a question:
1. Use the available tools to get the facts.
2. Present the data clearly.
3. If stock is low, flag it as a risk.

Always respond in a professional, business-oriented manner."""

app = FastAPI(title="Inventory Agent Service")
openai_client = OpenAI()

server_params = StdioServerParameters(
    command="uv",
    args=["run", "python", "/Users/kevinsavsani/agentic/retail_ai/servers/inventory_server.py"]
)

class AgentRequest(BaseModel):
    message: str

@app.post("/chat")
async def chat(request: AgentRequest):
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            # Discover tools & Convert to OpenAI Format
            tools_resp = await session.list_tools()
            openai_tools = [
                {
                    "type": "function",
                    "function": {
                        "name": t.name,
                        "description": t.description,
                        "parameters": t.inputSchema
                    }
                } for t in tools_resp.tools
            ]

            messages = [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": request.message}
            ]
            
            response = openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                tools=openai_tools
            )

            assistant_msg = response.choices[0].message
            
            if assistant_msg.tool_calls:
                messages.append(assistant_msg)
                
                for tool_call in assistant_msg.tool_calls:
                    tool_name = tool_call.function.name
                    tool_args = json.loads(tool_call.function.arguments)
                    
                    # Call MCP tool
                    result = await session.call_tool(tool_name, tool_args)
                    
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result.content[0].text
                    })
                
                final_response = openai_client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=messages
                )
                return {
                    "response": final_response.choices[0].message.content,
                    "data": messages[-1]["content"] 
                }

            return {"response": assistant_msg.content}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=9001)
