import os
import subprocess
import time
import httpx
import asyncio
from typing import List

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
AGENT_DIR = os.path.join(BASE_DIR, "agents")

AGENTS = [
    {"name": "Inventory Agent", "path": "inventory_agent.py", "port": 9001},
    {"name": "Forecast Agent", "path": "forecast_agent.py", "port": 9002},
    {"name": "Pricing Agent", "path": "pricing_agent.py", "port": 9003},
    {"name": "Coordinator Agent", "path": "coordinator_agent.py", "port": 9100},
]

processes = []

def start_agents():
    print("🚀 Starting Retail AI Operation Platform...")
    for agent in AGENTS:
        print(f"📡 Launching {agent['name']} on port {agent['port']}...")
        proc = subprocess.Popen(
            ["uv", "run", "python", os.path.join(AGENT_DIR, agent['path'])],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True
        )
        processes.append(proc)
    
    print("⏳ Waiting for agents to warm up...")
    time.sleep(5)

async def run_demo_query():
    url = "http://localhost:9100/evaluate_promotion"
    payload = {
        "product_id": "SKU123",
        "discount": 0.2
    }
    
    print("\n" + "="*60)
    print("🏬 RETAIL INTELLIGENCE QUERY")
    print("="*60)
    print(f"Query: Evaluate 20% promotion for SKU123")
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            response = await client.post(url, json=payload)
            result = response.json()
            
            print("\n🤖 COORDINATOR EVALUATION:")
            print("-" * 30)
            print(result.get("evaluation"))
            
            print("\n🔍 UNDERLYING A2A DATA:")
            print("-" * 30)
            for agent, data in result.get("raw_responses", {}).items():
                print(f"[{agent.upper()}] says: {data['response'][:150]}...")
                
        except Exception as e:
            print(f"❌ Error during query: {e}")

def cleanup():
    print("\n🛑 Shutting down agents...")
    for proc in processes:
        proc.terminate()

if __name__ == "__main__":
    try:
        start_agents()
        asyncio.run(run_demo_query())
    except KeyboardInterrupt:
        pass
    finally:
        cleanup()
