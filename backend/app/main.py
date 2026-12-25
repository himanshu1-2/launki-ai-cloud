import os
import json
import uuid
import logging
from contextlib import asynccontextmanager
from pathlib import Path

import boto3
import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .routers.product import router as products_router

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.product_http_client = httpx.AsyncClient(
        timeout=httpx.Timeout(
            5.0,
            connect=2.0,
        ),
        limits=httpx.Limits(
            max_connections=50,
            max_keepalive_connections=20,
        ),
    )

    try:
        yield
    finally:
        await app.state.product_http_client.aclose()

#to do use env variables for the base url and other configurations
app = FastAPI(
    title="Lauki AI Backend",
    lifespan=lifespan,
    servers=[
        {
            "url": os.getenv("CLOUDFRONT_URL", "https://dvw5c2hf10gx0.cloudfront.net"),
            "description": "Lauki API via CloudFront",
        }
    ],
)

app.include_router(products_router)

client = boto3.client(
    "bedrock-agentcore",
    region_name=os.environ["AWS_REGION"],
)

_runtime_arn = os.environ["AGENT_RUNTIME_ARN"]
_endpoint_marker = "/runtime-endpoint/"

if _endpoint_marker in _runtime_arn:
    AGENT_ARN, endpoint_qualifier = _runtime_arn.split(_endpoint_marker, 1)
else:
    AGENT_ARN = _runtime_arn
    endpoint_qualifier = os.getenv(
        "AGENT_RUNTIME_ENDPOINT_QUALIFIER",
        "DEFAULT",
    )

AGENT_ENDPOINT_QUALIFIER = endpoint_qualifier


class ChatRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=5000)
    session_id: str | None = None


@app.get("/health")
def health():
    return {"status": "healthy v3"}


@app.post("/api/chat")
def chat(request: ChatRequest):

    session_id = request.session_id or str(uuid.uuid4())

    try:
        response = client.invoke_agent_runtime(
            agentRuntimeArn=AGENT_ARN,
            runtimeSessionId=session_id,
            qualifier=AGENT_ENDPOINT_QUALIFIER,
            contentType="application/json",
            accept="application/json",
            payload=json.dumps(
                {
                    "prompt": request.prompt,
                }
            ).encode("utf-8"),
        )

        try:
            result = response["response"].read()
            data = json.loads(result)
        finally:
            response["response"].close()

        # AgentCore entrypoints may return {"result": "..."} without a
        # success wrapper. Accept that contract and only reject explicit failures.
        if isinstance(data, str):
            try:
                data = json.loads(data)
            except json.JSONDecodeError:
                data = {"result": data}

        if not isinstance(data, dict):
            raise HTTPException(
                status_code=502,
                detail="Agent processing failed",
            )

        if data.get("success") is False:
            raise HTTPException(
                status_code=502,
                detail=data.get("error") or "Agent processing failed",
            )

        answer = data.get("result")
        if answer is None:
            answer = data.get("answer")

        if answer is None:
            raise HTTPException(
                status_code=502,
                detail="Agent processing failed",
            )

        return {
            "session_id": session_id,
            "answer": answer,
        }

    except HTTPException:
        raise

    except Exception:
        logger.exception("Agent invocation failed")

        raise HTTPException(
            status_code=502,
            detail="Unable to process request",
        )
