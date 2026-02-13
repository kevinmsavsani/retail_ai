# 🏬 Retail Company AI Operations Platform

A production-grade Agent-to-Agent (A2A) orchestration system using **Model Context Protocol (MCP)** and **OpenAI GPT-4o**.

## 🏗 Architecture Overview
This system evaluates retail promotions by coordinating four specialized AI agents, each backed by its own domain-specific MCP tool server.

- **Coordinator Agent**: The brain. Orchestrates sub-agents via natural language.
- **Inventory Agent**: Checks real-time stock and costs via the `Inventory Intelligence` MCP server.
- **Forecast Agent**: Predicts demand elasticity via the `Demand Forecasting` MCP server.
- **Pricing Agent**: Calculates optimal margins via the `Pricing Optimization` MCP server.

---

## 🛠 Prerequisites
- [uv](https://github.com/astral-sh/uv) (Extremely fast Python package & project manager)
- OpenAI API Key

---

## 🚀 Getting Started

### 1. Project Setup
Clone the repository and install dependencies using `uv`:

```bash
cd retail_ai
uv sync
```

### 2. Configure Environment
Create a `.env` file in the `retail_ai` directory:

```env
OPENAI_API_KEY=your_sk_key_here
```

### 3. Run the System
The platform consists of 7 interconnected services (4 Agents + 3 MCP Servers). We provide a single runner script to orchestrate everything:

```bash
uv run python main.py
```

---

## 🧪 Testing the A2A Flow
Once the platform is running, you can also trigger a manual evaluation via `curl`:

```bash
curl -X POST http://localhost:9100/evaluate_promotion \
     -H "Content-Type: application/json" \
     -d '{
       "product_id": "SKU123",
       "discount": 0.20
     }'
```

---

## 🧠 Production Patterns Demonstrated
1. **Agent-to-Agent Communication**: The Coordinator uses natural language to query sub-agents, allowing for flexible reasoning and cascading context.
2. **MCP Tool Abstraction**: Sub-agents discover and call tools dynamically using the Model Context Protocol, decoupling business logic from technical implementation.
3. **Optimized Model Routing**: 
   - `gpt-4o`: Used for high-level coordination and final synthesis.
   - `gpt-4o-mini`: Used for specialized domain agents to reduce latency and cost.
4. **Hermetic Dependency Management**: Every server is launched via `uv run`, ensuring a consistent and isolated environment for all 7 microservices.
