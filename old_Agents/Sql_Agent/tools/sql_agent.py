import os
import json
from textwrap import dedent
from typing import Dict, Any, Type

from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

# ===============================
# Input Schema for the Tool
# ===============================
class GenerateSQLInput(BaseModel):
    query: str = Field(
        ...,
        description="User's natural language question to generate SQL."
    )
    schema_json: dict = Field(
        ...,
        description="Database schema in JSON format used to construct SQL."
    )


# ===============================
# Generate_SQL_From_LLM Tool
# ===============================
class Generate_SQL_From_LLM(BaseTool):
    name: str = "Generate_SQL_From_LLM"
    description: str = (
        "Generate SQL from a user's query using only the provided schema. "
        "Output strictly SQL, no explanations or markdown."
    )
    args_schema: Type[BaseModel] = GenerateSQLInput

    def _run(self, query: str, schema_json: dict) -> str:
        """
        Generate SQL using OpenAI LLM from the user question and provided schema.
        """
        try:
            if not query or not schema_json:
                return "ERROR: Missing inputs"

            client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            schema_text = json.dumps(schema_json, indent=2)

            prompt = dedent(f"""
You are an expert Oracle SQL generator. Follow these rules STRICTLY:

CRITICAL:
- Return ONLY valid Oracle SQL
- NEVER end the SQL with a semicolon (;)

- Single query only
- No markdown
- No explanations
- No placeholders like SELECT 1

SCHEMA RULES:
- Use ONLY tables and columns from the provided schema
- NEVER invent fields

ORACLE SYNTAX RULES:
- Always include the SCHEMA name prefix before each table in the SQL from the 
DATABASE SCHEMA(e.g., SCHEMA_NAME.TABLE_NAME)

- NEVER use backticks (`) or quotes for identifiers
- NEVER use LIMIT
- Use FETCH FIRST n ROWS ONLY for limiting rows
- Use SYSDATE instead of NOW()
- Use TO_DATE(column, format) for date parsing
- Use || for string concatenation
- Use CASE WHEN instead of IF()
- Use MERGE for upsert logic
- Use standard ANSI JOIN syntax

AGGREGATION RULES:
- Aggregate numeric fields using SUM/COUNT/AVG
- Alias using underscores (Project_Code)
- Avoid reserved keywords

OUTPUT RULES:
- Return ONLY executable Oracle SQL

DATABASE SCHEMA:
{schema_text}

User Question:
{query}
""")


            response = client.chat.completions.create(
                model="gpt-4o",
                temperature=0,
                messages=[
                    {"role": "system", "content": "Return SQL only."},
                    {"role": "user", "content": prompt}
                ]
            )
            print("Raw LLM response:", response)
            sql = response.choices[0].message.content.strip()
            print("Extracted SQL:", sql)

            sql = response.choices[0].message.content.strip()
            print("sql",sql)
            return sql.replace("```sql", "").replace("```", "").strip()
        

        except Exception as e:
            print("❌ SQL Generation Error:", e)
            return "ERROR: SQL_GENERATION_FAILED"

    async def _arun(self, query: str, schema_json: dict) -> str:
        return self._run(query=query, schema_json=schema_json)
