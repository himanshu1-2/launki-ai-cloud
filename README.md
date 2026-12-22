# Agent Core

Python examples for building a FAQ agent with LangGraph and deploying it through Amazon Bedrock AgentCore.

The project includes:

- A local LangGraph FAQ agent
- An AgentCore runtime entrypoint
- A FastAPI backend that invokes a deployed AgentCore runtime
- Docker configuration for the backend
- Terraform configuration for AWS networking, IAM, an Application Load Balancer, and ECS
- GitHub Actions CI/CD for building and deploying the backend to Amazon ECS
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
├── .github/
│   └── workflows/
│       └── deploy.yml          # Build and deploy backend image to ECS
├── backend/
│   ├── app/main.py             # FastAPI AgentCore proxy
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env                    # Backend AWS configuration
└── terraform/
    ├── main.tf                 # Root module composition
    ├── provider.tf             # AWS provider configuration
    ├── variables.tf            # Input variables
    ├── versions.tf             # Terraform and provider requirements
    ├── terraform.tfvars        # Account/environment-specific values
    └── modules/
        ├── alb/                # Application Load Balancer resources
        ├── ecs/                # ECS cluster, service, and task resources
        ├── iam/                # ECS task and execution roles
        └── networking/         # Existing VPC/subnet lookups
```

## Prerequisites

- Python 3.13 or newer
- `uv`
- AWS CLI credentials and access to Amazon Bedrock AgentCore
- A Groq API key
- Docker (optional, for the backend container)
- Terraform 1.6 or newer (for AWS infrastructure deployment)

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

## Deploy the Backend on AWS with Terraform

The `terraform/` directory contains infrastructure for running the backend on ECS behind an Application Load Balancer. The root configuration composes modules for networking, the load balancer, IAM, and ECS and expects an existing VPC and public subnets.

Required input variables include:

- `aws_region`: AWS region (default: `ap-south-1`)
- `project_name`: resource name prefix (default: `lauki`)
- `environment`: environment name (default: `dev`)
- `image_url`: ECR backend image URI
- `vpc_id`: existing VPC ID
- `public_subnet_ids`: existing public subnet IDs
- `agent_runtime_arn`: deployed Bedrock AgentCore runtime ARN

Review `terraform/terraform.tfvars` and replace account-, region-, VPC-, subnet-, ECR-, and runtime-specific values with your own. Avoid committing real account identifiers, runtime ARNs, credentials, or private infrastructure values. The same values can instead be supplied through another `.tfvars` file or environment variables.

From `agent-core/terraform`, initialize and deploy:

```powershell
terraform init
terraform validate
terraform plan
terraform apply
```

When finished, remove the managed infrastructure:

```powershell
terraform destroy
```

Terraform state files may contain sensitive values and can contain the deployed resource inventory. Do not commit `terraform.tfstate`, `terraform.tfstate.backup`, or credentials to source control; use remote state with appropriate locking and access controls for shared deployments.

## CI/CD with GitHub Actions

The workflow in `.github/workflows/deploy.yml` builds and deploys the FastAPI backend to Amazon ECS. It runs automatically for pushes to `main` and can also be started manually from the Actions tab using **Run workflow**.

The deployment pipeline:

1. Checks out the repository.
2. Uses GitHub OIDC to assume an AWS IAM role.
3. Verifies AWS identity and access to the configured Amazon ECR repository.
4. Builds `backend/Dockerfile`, tags the image with the GitHub commit SHA, and pushes it to ECR.
5. Downloads the task definition currently used by the ECS service.
6. Updates the configured container with the new image.
7. Registers the updated task definition and deploys it to ECS, waiting for service stability.

### GitHub configuration

Create the following repository variables under **Settings > Secrets and variables > Actions > Variables**:

| Variable | Purpose |
| --- | --- |
| `AWS_REGION` | AWS region containing the ECS cluster and ECR repository |
| `ECR_REPOSITORY` | Amazon ECR repository name |
| `ECS_CLUSTER` | Amazon ECS cluster name |
| `ECS_SERVICE` | Amazon ECS service name |
| `CONTAINER_NAME` | Container name in the ECS task definition |

Create this repository secret under **Settings > Secrets and variables > Actions > Secrets**:

| Secret | Purpose |
| --- | --- |
| `AWS_ROLE_ARN` | ARN of the IAM role assumed by GitHub Actions through OIDC |

The AWS IAM role must trust the GitHub repository as an OIDC principal and grant the workflow permissions for:

- `sts:GetCallerIdentity`
- ECR authentication and image push operations
- ECS service and task-definition reads/updates and service deployment
- Any additional permissions required by the ECS deployment actions

The IAM role trust policy must be limited to the intended repository and appropriate GitHub OIDC subject, such as the `main` branch or an environment. `AWS_ROLE_ARN` should not be committed to the repository.

## AWS Configuration

Before deploying or invoking the runtime, ensure that:

- AWS credentials are configured
- The configured region supports Bedrock AgentCore
- The required Bedrock models are enabled in that region/account
- The runtime IAM role has its required permissions
- `AGENT_RUNTIME_ARN` points to the deployed runtime

## Security

If a real key was exposed in Git history or a remote push, revoke or rotate it immediately. Environment files and deployment configuration containing credentials or account-specific runtime identifiers should not be committed.
