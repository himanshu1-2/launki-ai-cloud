# Agent Core

Python examples for building a FAQ agent with LangGraph and deploying it through Amazon Bedrock AgentCore.

The project includes:

- A local LangGraph FAQ agent
- An AgentCore runtime entrypoint
- A FastAPI backend that invokes a deployed AgentCore runtime
- Docker configuration for the backend
- The Lauki FAQ CSV (`lauki_qna.csv`) used as the retrieval knowledge base

## Project Structure

```text
agent-core/
├── 00_langgraph_agent.py       # Local LangGraph FAQ agent
├── 01_agentcore_runtime.py     # AgentCore runtime entrypoint
├── agentic_ai_practice.py      # Interactive tool-calling practice agent
├── lauki_qna.csv               # FAQ knowledge base
├── pyproject.toml              # Agent project dependencies
├── .bedrock_agentcore.yaml     # AgentCore deployment configuration
└── backend/
    ├── app/main.py             # FastAPI AgentCore proxy
    ├── requirements.txt
    ├── Dockerfile
    └── .env                    # Backend AWS configuration
```

## Prerequisites

- Python 3.13 or newer
- `uv`
- AWS CLI credentials and access to Amazon Bedrock AgentCore
- A Groq API key
- Docker (optional, for the backend container)

Check the Python version:

```powershell
python --version
```

Install `uv`:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

## Install

From the repository root, enter the `agent-core` directory and install the Python dependencies:

```powershell
cd agentcore-crash-course-main\agent-core
uv sync
```

Create an `.env` file in `agent-core/` containing the required values:

```dotenv
GROQ_API_KEY=replace_with_your_groq_api_key
HF_TOKEN=replace_with_your_hugging_face_token
```

Do not commit real API keys or tokens. `.env` should be ignored by Git.

For AWS access, configure credentials using the AWS CLI or an IAM role:

```powershell
aws configure
```

## Run the Local FAQ Agent

Run the local LangGraph example:

```powershell
uv run python 00_langgraph_agent.py
```

This loads `lauki_qna.csv`, creates a FAISS FAQ index, and answers the example prompt with the configured FAQ tools.

## Run the Interactive Practice Agent

Run:

```powershell
uv run python agentic_ai_practice.py
```

Enter a question at the prompt. Type `exit` to stop.

The current practice script expects `OPENAI_API_KEY`; add it to `.env` if using that script:

```dotenv
OPENAI_API_KEY=replace_with_your_api_key
```

## Deploy and Run with Amazon Bedrock AgentCore

Configure the runtime using `01_agentcore_runtime.py`:

```powershell
uv run agentcore configure -e 01_agentcore_runtime.py
```

Launch the agent:

```powershell
uv run agentcore launch
```

Invoke it:

```powershell
uv run agentcore invoke '{\"prompt\":\"Explain roaming activation\"}'
```

The runtime entrypoint accepts a JSON payload with a `prompt` field and returns an object containing `result`.

## Run the FastAPI Backend

From `agent-core/backend`, create a virtual environment and install backend dependencies:

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Configure `backend/.env`:

```dotenv
AWS_REGION=ap-south-1
AGENT_RUNTIME_ARN=arn:aws:bedrock-agentcore:region:account:runtime/runtime-name
AGENT_RUNTIME_ENDPOINT_QUALIFIER=DEFAULT
```

Start the API:

```powershell
uvicorn app.main:app --reload --port 8000
```

Open the interactive API documentation at `http://localhost:8000/docs`.

Health check:

```text
GET http://localhost:8000/health
```

Chat request:

```text
POST http://localhost:8000/api/chat
Content-Type: application/json
```

Example body:

```json
{
  "prompt": "Explain roaming activation",
  "session_id": "optional-session-id"
}
```

## Run the Backend with Docker

From `agent-core/backend`:

```powershell
docker build -t agentcore-backend .
docker run --env-file .env -p 8000:8000 agentcore-backend
```

## AWS Configuration

Before deploying or invoking the runtime, ensure that:

- AWS credentials are configured
- The configured region supports Bedrock AgentCore
- The required Bedrock models are enabled in that region/account
- The runtime IAM role has its required permissions
- `AGENT_RUNTIME_ARN` points to the deployed runtime

## Security

If a real key was exposed in Git history or a remote push, revoke or rotate it immediately. Environment files and deployment configuration containing credentials or account-specific runtime identifiers should not be committed.
