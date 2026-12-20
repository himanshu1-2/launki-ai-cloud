# Agent Core

Python examples for building a FAQ agent with LangGraph and deploying it through Amazon Bedrock AgentCore.

The project includes:

- A local LangGraph FAQ agent
- An AgentCore runtime entrypoint
- A FastAPI backend that invokes an deployed AgentCore runtime
- Docker configuration for the backend
- The Lauki FAQ CSV used as the retrieval knowledge base

## Project Structure

```text
agent-core/
├── 00_langgraph_agent.py       # Local LangGraph FAQ agent
├── 01_agentcore_runtime.py     # AgentCore runtime entrypoint
├── agentic_ai_practice.py      # Interactive tool-calling practice agent
├── lau ki_qna.csv              # FAQ knowledge base
├── pyproject.toml              # Agent project dependencies
├── .bedrock_agentcore.yaml     # AgentCore deployment configuration
└── backend/
    ├── app/main.py             # FastAPI AgentCore proxy
    ├── requirements.txt
    ├── Dockerfile
    └── .env                    # Backend AWS configuration