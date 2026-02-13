import os
import json
import asyncio
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openai import OpenAI

SYSTEM_PROMPT = """You are the Demand Forecast Agent.
Your domain is predicting future sales trends and demand elasticity.
You have access to a Forecast MCP server that uses historical data and price models.

Provide clear forecasts and mention the confidence level."""

app = FastAPI(title="Forecast Agent Service")
openai_client = OpenAI()

server_params = StdioServerParameters(
    command="uv",
    args=["run", "python", "/Users/kevinsavsani/agentic/retail_ai/servers/forecast_server.py"]
)

class AgentRequest(BaseModel):
    message: str

@app.post("/chat")
async def chat(request: AgentRequest):
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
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
                    result = await session.call_tool(tool_call.function.name, json.loads(tool_call.function.arguments))
                    messages.append({"role": "tool", "tool_call_id": tool_call.id, "content": result.content[0].text})
                
                final = openai_client.chat.completions.create(model="gpt-4o-mini", messages=messages)
                return {"response": final.choices[0].message.content, "data": messages[-1]["content"]}

            return {"response": assistant_msg.content}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=9002)
