import os
import httpx
import json
import asyncio
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
from openai import OpenAI

SYSTEM_PROMPT = """You are the Promotion Coordinator Agent.
Your job is to evaluate if a retail promotion should be approved.

To make a decision, you MUST coordinate with:
1. Inventory Agent: To check if we have enough stock.
2. Forecast Agent: To predict demand with the discount.
3. Pricing Agent: To get the optimal price and revenue projection.

Workflow:
- Send natural language queries to the respective agents.
- Analyze their responses.
- Approve the promotion ONLY if stock >= forecasted demand.
- Provide a clear summary of the business case.

Endpoints for consultation:
- Inventory: http://localhost:9001/chat
- Forecast: http://localhost:9002/chat
- Pricing: http://localhost:9003/chat

Response format:
DECISION: [APPROVED/REJECTED]
REASONING: [detailed explanation]
METRICS: [Condensed data points]"""

app = FastAPI(title="Promotion Coordinator Service")
openai_client = OpenAI()

class PromotionRequest(BaseModel):
    product_id: str
    discount: float

async def ask_agent(url: str, message: str):
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(url, json={"message": message})
        resp.raise_for_status()
        return resp.json()

@app.post("/evaluate_promotion")
async def evaluate(request: PromotionRequest):
    # Step 1: Query Inventory
    inv_msg = f"What are the stock levels for {request.product_id} and what is the cost price?"
    inventory_consult = await ask_agent("http://localhost:9001/chat", inv_msg)
    
    # Step 2: Query Forecast
    forecast_msg = f"Forecast the demand for {request.product_id} with a {request.discount*100}% discount."
    forecast_consult = await ask_agent("http://localhost:9002/chat", forecast_msg)
    
    # Step 3: Query Pricing
    pricing_msg = f"Based on the inventory cost and the forecasted demand for {request.product_id}, what is the optimal price?"
    pricing_context = f"Internal Context: Inventory Response: {inventory_consult['response']} | Forecast Response: {forecast_consult['response']}"
    pricing_consult = await ask_agent("http://localhost:9003/chat", f"{pricing_msg}\n{pricing_context}")

    # Final Decision via OpenAI
    final_prompt = f"""User Request: Evaluate promotion for {request.product_id} at {request.discount} discount.
    
Consultation Results:
- Inventory Dept: {inventory_consult['response']}
- Forecasting Dept: {forecast_consult['response']}
- Pricing Dept: {pricing_consult['response']}

Analyze the data and make a final recommendation based on the workflow."""

    response = openai_client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": final_prompt}
        ],
        max_tokens=1024
    )

    return {
        "evaluation": response.choices[0].message.content,
        "raw_responses": {
            "inventory": inventory_consult,
            "forecast": forecast_consult,
            "pricing": pricing_consult
        }
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=9100)
