import os
import json
from textwrap import dedent
from typing import Type

from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


# ===============================
# Input Schema
# ===============================
class ColumnSummarizationInput(BaseModel):
    query: str = Field(
        ...,
        description="User's natural language question."
    )
    schema_json: dict = Field(
        ...,
        description="Retrieved database schema in JSON format."
    )


# ===============================
# Column_Summarization_Agent Tool
# ===============================
class Column_Summarization_Agent(BaseTool):
    name: str = "Column_Summarization_Agent"
    description: str = (
        "Compares the user query with retrieved schema and "
        "generates a natural language summary explaining alignment "
        "or missing columns."
    )
    args_schema: Type[BaseModel] = ColumnSummarizationInput

    def _run(self, query: str, schema_json: dict) -> str:
        try:
            if not query or not schema_json:
                return "Unable to summarize due to missing query or schema."

            client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

            schema_text = json.dumps(schema_json, indent=2)

            prompt = dedent(f"""
You are a database schema validation expert.

Your task:
1. Analyze the user question.
2. Compare it with the provided schema.
3. Identify whether required columns appear to exist.
4. Generate a clear, professional natural language summary.

Rules:
- Do NOT return JSON.
- Do NOT return SQL.
- Do NOT use markdown.
- Return only a clean natural language explanation.
- If columns seem missing, clearly explain what is missing.
- If schema seems sufficient, clearly confirm it.

DATABASE SCHEMA:
{schema_text}

USER QUESTION:
{query}
""")

            response = client.chat.completions.create(
                model="gpt-4.1",
                temperature=0,
                messages=[
                    {"role": "system", "content": "Return natural language summary only."},
                    {"role": "user", "content": prompt}
                ]
            )

            summary = response.choices[0].message.content.strip()

            print("Column Summary Output:", summary)

            return summary

        except Exception as e:
            print("❌ Column Summarization Error:", e)
            return "An error occurred while summarizing the schema."

    async def _arun(self, query: str, schema_json: dict) -> str:
        return self._run(query=query, schema_json=schema_json)