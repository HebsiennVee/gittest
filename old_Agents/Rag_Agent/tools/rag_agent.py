import os
from typing import Dict, Any, Type
from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from pinecone import Pinecone
from openai import OpenAI

# ===============================
# Input Schema for the Tool
# ===============================
class PineconeSchemaRetrieverInput(BaseModel):
    query: str = Field(
        ...,
        description="User's query to retrieve relevant database schema entries from Pinecone."
    )

# ===============================
# PineconeSchemaRetriever Tool
# ===============================
class PineconeSchemaRetriever(BaseTool):
    name: str = "PineconeSchemaRetriever"
    description: str = (
        "Search Pinecone using embeddings and return top matching schema entries "
        "based strictly on the user's query."
    )
    args_schema: Type[BaseModel] = PineconeSchemaRetrieverInput

    def _run(self, query: str) -> Dict[str, Any]:
        """
        Retrieve relevant schema entries from Pinecone using vector similarity.
        Returns a dict containing a list of matches with id, score, and metadata.
        """
        try:
            # ---------- Embed query using OpenAI ----------
            client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            emb = client.embeddings.create(
                model="text-embedding-3-small",
                input=query
            ).data[0].embedding

            # ---------- Connect to Pinecone ----------
            pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
            index_name = os.getenv("PINECONE_INDEX")
            index = pc.Index(index_name)

            # ---------- Query Pinecone ----------
            result = index.query(
                vector=emb,
                top_k=5,
                include_metadata=True,
                include_values=False  # prevent context overflow
            )
            print("🔍 RAW PINECONE RESULT:")
            print(result)


            matches = result.get("matches", [])

            # Format output
            schema_entries = []
            for match in matches:
                schema_entries.append({
                    "id": match.get("id"),
                    "score": match.get("score", 0.0),
                    "metadata": match.get("metadata", {})
                })

            print(f"✅ Retrieved {len(schema_entries)} schema entries")
            return {"matches": schema_entries}

        except Exception as e:
            print("❌ PineconeSchemaRetriever Error:", e)
            return {"matches": []}

    async def _arun(self, query: str) -> Dict[str, Any]:
        return self._run(query)
