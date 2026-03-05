"""
Test Agent
----------

A simple agent for quick testing with MongoDB queries.

Run:
    python -m agents.test_agent
"""

import json
from datetime import date, datetime
from os import getenv
from typing import Any

from agno.agent import Agent
from agno.models.openai import OpenAIResponses
from pymongo import MongoClient

from db import get_mongo_db

# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------
agent_db = get_mongo_db()
db_name = getenv("DB_DATABASE", "workflow")
default_collection = getenv("MONGO_EMBEDDINGS_COLLECTION", "workflow_embeddings")
mongo_url = getenv("MONGO_DB_URL")


def _to_json_safe(value: Any) -> Any:
    """Convert Mongo values to JSON-serializable data."""
    if isinstance(value, dict):
        return {k: _to_json_safe(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_to_json_safe(v) for v in value]
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    if hasattr(value, "binary") and hasattr(value, "__str__"):
        # Handles BSON values like ObjectId/Decimal128 without extra deps.
        return str(value)
    return value


def _parse_query_json(query_json: str) -> dict[str, Any]:
    """Parse JSON query string into a Mongo filter dict."""
    try:
        parsed = json.loads(query_json) if query_json else {}
    except json.JSONDecodeError as exc:
        raise ValueError(f"query_json invalido: {exc}") from exc
    if not isinstance(parsed, dict):
        raise ValueError("query_json deve ser um objeto JSON, ex: {}")
    return parsed


def list_mongo_collections() -> list[str]:
    """List all collections in the configured MongoDB database."""
    if not mongo_url:
        return ["Erro: MONGO_DB_URL nao configurada."]

    client = MongoClient(mongo_url, serverSelectionTimeoutMS=5000)
    try:
        return client[db_name].list_collection_names()
    finally:
        client.close()


def count_mongo_documents(collection_name: str = default_collection, query_json: str = "{}") -> dict[str, Any]:
    """Count documents in a Mongo collection using a JSON filter."""
    if not mongo_url:
        return {"error": "MONGO_DB_URL nao configurada."}

    query = _parse_query_json(query_json)
    client = MongoClient(mongo_url, serverSelectionTimeoutMS=5000)
    try:
        total = client[db_name][collection_name].count_documents(query)
        return {"database": db_name, "collection": collection_name, "query": query, "count": total}
    finally:
        client.close()


def find_mongo_documents(
    collection_name: str = default_collection,
    query_json: str = "{}",
    limit: int = 5,
) -> dict[str, Any]:
    """Find documents in a Mongo collection using a JSON filter."""
    if not mongo_url:
        return {"error": "MONGO_DB_URL nao configurada."}

    query = _parse_query_json(query_json)
    safe_limit = min(max(limit, 1), 50)
    client = MongoClient(mongo_url, serverSelectionTimeoutMS=5000)
    try:
        cursor = client[db_name][collection_name].find(query).limit(safe_limit)
        documents = [_to_json_safe(doc) for doc in cursor]
        return {"database": db_name, "collection": collection_name, "query": query, "limit": safe_limit, "documents": documents}
    finally:
        client.close()

# ---------------------------------------------------------------------------
# Agent Instructions
# ---------------------------------------------------------------------------
instructions = """\
You are a test assistant used to validate AgentOS setup and MongoDB access.

## How You Work

1. Answer clearly and directly
2. Keep responses concise
3. Use Mongo tools whenever the user asks to inspect database data
4. Mention when information is uncertain

## Guidelines

- Be practical and friendly
- Provide short examples when useful
- Prefer real query results over assumptions
- Do not invent facts
"""

# ---------------------------------------------------------------------------
# Create Agent
# ---------------------------------------------------------------------------
test_agent = Agent(
    id="test-agent",
    name="Test Agent",
    model=OpenAIResponses(id="gpt-4.1-mini"),
    db=agent_db,
    tools=[list_mongo_collections, count_mongo_documents, find_mongo_documents],
    instructions=instructions,
    enable_agentic_memory=True,
    add_datetime_to_context=True,
    add_history_to_context=True,
    read_chat_history=True,
    num_history_runs=5,
    markdown=True,
)

if __name__ == "__main__":
    test_agent.print_response("Responda com um hello para validar o agente.", stream=True)
