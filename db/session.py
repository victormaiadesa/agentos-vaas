"""
Database Session
----------------

MongoDB database connection for AgentOS.
"""

from os import getenv

from agno.db.mongo import MongoDb
from agno.knowledge import Knowledge
from agno.knowledge.embedder.openai import OpenAIEmbedder
from agno.vectordb.mongodb import MongoDb as MongoVectorDb
from agno.vectordb.search import SearchType

from db.url import db_url

DB_ID = "agentos-db"
DB_NAME = getenv("DB_DATABASE", "ai")


def get_mongo_db(contents_collection: str | None = None) -> MongoDb:
    """Create a MongoDb instance.

    Args:
        contents_collection: Optional collection name for storing knowledge contents.

    Returns:
        Configured MongoDb instance.
    """
    if contents_collection is not None:
        return MongoDb(id=DB_ID, db_url=db_url, db_name=DB_NAME, knowledge_collection=contents_collection)
    return MongoDb(id=DB_ID, db_url=db_url, db_name=DB_NAME)


def create_knowledge(name: str, collection_name: str) -> Knowledge:
    """Create a Knowledge instance with MongoDB hybrid search.

    Args:
        name: Display name for the knowledge base.
        collection_name: MongoDB collection name for vector storage.

    Returns:
        Configured Knowledge instance.
    """
    return Knowledge(
        name=name,
        vector_db=MongoVectorDb(
            db_url=db_url,
            database=DB_NAME,
            collection_name=collection_name,
            search_type=SearchType.hybrid,
            embedder=OpenAIEmbedder(id="text-embedding-3-small"),
        ),
        contents_db=get_mongo_db(contents_collection=f"{collection_name}_contents"),
    )
