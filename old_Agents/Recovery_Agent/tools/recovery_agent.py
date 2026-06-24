import json
from pathlib import Path
from typing import Dict, Any, Type
from pydantic import BaseModel, Field
from crewai.tools import BaseTool
from openai import OpenAI
from dotenv import load_dotenv
import os

# Load environment variables from .env
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=OPENAI_API_KEY)


# ===============================
# Input Schema for the Tool
# ===============================
class RecoverJSONSchemaInput(BaseModel):
    question: str = Field(
        ...,
        description="User's SQL question or query to extract relevant schema elements."
    )


# ===============================
# Recover_JSON_Schema Tool (LLM version)
# ===============================
class Recover_JSON_Schema(BaseTool):
    name: str = "recover_json_schema"
    description: str = (
        "Extract relevant tables and columns from a local JSON schema file "
        "based strictly on the user's question. Uses LLM to determine relevance."
    )
    args_schema: Type[BaseModel] = RecoverJSONSchemaInput

    def _run(self, question: str) -> Dict[str, Any]:
        try:
            schema_path = Path.cwd() / "warehousedb.json"

            # Load JSON schema
            with open(schema_path, "r", encoding="utf-8") as f:
                schema_json = json.load(f)
                print("schema",schema_json)

            # Prepare the prompt for the LLM
            prompt = f"""
        You are a JSON schema assistant. 
        The schema is provided below:

        {json.dumps(schema_json, indent=2)}

        User question: "{question}"

        Return a JSON object containing all tables and their columns
        that are relevant to answering the user's question. 
        Understand the user's intent carefully.and only include relevant tables and columns.
        Ensure your given data is relavant to user's question.
        Do not include tables or columns that are not relevant.
        Include the full column metadata. Format like this:

        {{
          "tables": {{
            "0": {{
              "table_name": "example_table",
              "columns_metadata": [ ... ]
            }},
            "1": {{
              "table_name": "another_table",
              "columns_metadata": [ ... ]
            }}
          }}
        }}
        Do not include any other text.
        """

            response = client.chat.completions.create(
                model="gpt-4o", 
                messages=[{"role": "user", "content": prompt}],
                temperature=0
            )

            # Parse LLM output
            llm_output = response.choices[0].message.content
            tables_json = json.loads(llm_output)  # convert string to dict

            return tables_json

        except Exception as e:
            print("❌ Recover_JSON_Schema Error:", e)
            return {"tables": {}}

    async def _arun(self, question: str) -> Dict[str, Any]:
        return self._run(question)
