# import json
# from pathlib import Path
# from typing import Dict, Any, Type
# from pydantic import BaseModel, Field
# from crewai.tools import BaseTool
# from openai import OpenAI
# from dotenv import load_dotenv
# import os

# # Load environment variables from .env
# load_dotenv()
# OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
# client = OpenAI(api_key=OPENAI_API_KEY)


# # ===============================
# # Input Schema for the Tool
# # ===============================
# class RecoverJSONSchemaInput(BaseModel):
#     question: str = Field(
#         ...,
#         description="User's SQL question or query to extract relevant schema elements."
#     )


# # ===============================
# # Recover_JSON_Schema Tool (LLM version)
# # ===============================
# class Recover_JSON_Schema(BaseTool):
#     name: str = "recover_json_schema"
#     description: str = (
#         "Extract relevant tables and columns from a local JSON schema file "
#         "based strictly on the user's question. Uses LLM to determine relevance."
#     )
#     args_schema: Type[BaseModel] = RecoverJSONSchemaInput

#     def _run(self, question: str) -> Dict[str, Any]:
#         try:
#             schema_path = Path.cwd() / "newSchemaTables_Output_copy.json"

#             # Load JSON schema
#             with open(schema_path, "r", encoding="utf-8") as f:
#                 schema_json = json.load(f)
#                 print("schema", schema_json)

#             # Prompt
#             prompt = f"""
#     You are a JSON schema assistant. 
#     The schema is provided below:

#     {json.dumps(schema_json, indent=2)}

#     User question: "{question}"

#     Return a JSON object containing all tables and their columns
#     that are relevant to answering the user's question.
#     Understand the user's intent carefully and only include relevant tables and columns.
#     Ensure your given data is relevant to user's question.

#     Format strictly:

#     {{
#     "tables": {{
#         "0": {{
#         "table_name": "example_table",
#         "columns_metadata": [ ... ]
#         }}
#     }}
#     }}

#     Do not include any other text.
#     """

#             response = client.chat.completions.create(
#                 model="gpt-4o",
#                 messages=[{"role": "user", "content": prompt}],
#                 temperature=0
#             )

#             # Parse LLM output
#             llm_output = response.choices[0].message.content
#             tables_json = json.loads(llm_output)

#             # ===============================
#             # SAVE TO TXT FILE
#             # ===============================
#             output_dir = Path.cwd() / "retrieved_schema_logs"
#             output_dir.mkdir(exist_ok=True)

#             file_path = output_dir / "llm_schema.txt"

#             with open(file_path, "w", encoding="utf-8") as txt_file:
#                 txt_file.write(json.dumps(tables_json, indent=2))

#             print(f"✅ Retrieved schema saved at: {file_path}")

#             return tables_json

#         except Exception as e:
#             print("❌ Recover_JSON_Schema Error:", e)
#             return {"tables": {}}
#     async def _arun(self, question: str) -> Dict[str, Any]:
#         return self._run(question)



import json
import re
from pathlib import Path
from typing import Dict, Any, Type
from datetime import datetime
from pydantic import BaseModel, Field
from crewai.tools import BaseTool
from openai import OpenAI
from dotenv import load_dotenv
import os

# ===============================
# Load environment variables
# ===============================
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=OPENAI_API_KEY)


# ===============================
# JSON extractor (VERY IMPORTANT)
# ===============================
def extract_json_from_llm(text: str) -> dict:
    """Extract clean JSON from LLM response even if wrapped in markdown"""
    # remove ```json ``` wrappers
    text = re.sub(r"```json|```", "", text).strip()

    start = text.find("{")
    end = text.rfind("}") + 1

    if start == -1 or end == -1:
        raise ValueError("No JSON object found in LLM output")

    json_str = text[start:end]
    return json.loads(json_str)


# ===============================
# Input Schema
# ===============================
class RecoverJSONSchemaInput(BaseModel):
    question: str = Field(
        ...,
        description="User SQL question to extract relevant schema elements."
    )


# ===============================
# Recover_JSON_Schema Tool
# ===============================
class Recover_JSON_Schema(BaseTool):
    name: str = "recover_json_schema"
    description: str = (
        "Extract relevant tables and columns from local JSON schema using LLM "
        "and store retrieved schema into a txt log file."
    )
    args_schema: Type[BaseModel] = RecoverJSONSchemaInput

    def _run(self, question: str) -> Dict[str, Any]:
        try:
            print("\n🔵 Recover_JSON_Schema STARTED")
            print("Question:", question)

            # -----------------------
            # Load local schema
            # -----------------------
            schema_path = Path.cwd() / "newSchemaTables_Output_copy.json"
            print("Reading schema from:", schema_path)

            with open(schema_path, "r", encoding="utf-8") as f:
                schema_json = json.load(f)

            # -----------------------
            # LLM Prompt
            # -----------------------
            prompt = f"""
You are a JSON schema assistant.

The database schema is below:

{json.dumps(schema_json, indent=2)}

User question: "{question}"

Return ONLY JSON with relevant tables and columns.

FORMAT STRICTLY:

{{
  "tables": {{
    "0": {{
      "table_name": "table",
      "columns_metadata": []
    }}
  }}
}}

No explanation. No markdown.
"""

            # -----------------------
            # Call LLM
            # -----------------------
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                temperature=0
            )

            llm_output = response.choices[0].message.content
            print("\n🟡 RAW LLM OUTPUT:\n", llm_output)

            # -----------------------
            # Parse JSON safely
            # -----------------------
            tables_json = extract_json_from_llm(llm_output)
            print("\n🟢 PARSED JSON:\n", tables_json)

            # -----------------------
            # Save to TXT log
            # -----------------------
            output_dir = Path.cwd() / "retrieved_schema_logs"
            output_dir.mkdir(exist_ok=True)

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_path = output_dir / f"llm_schema_{timestamp}.txt"

            with open(file_path, "w", encoding="utf-8") as txt_file:
                txt_file.write(json.dumps(tables_json, indent=2))

            print(f"\n✅ Schema successfully saved to: {file_path}\n")

            return tables_json

        except Exception as e:
            print("\n❌ Recover_JSON_Schema FAILED:", str(e))
            return {"tables": {}}

    async def _arun(self, question: str) -> Dict[str, Any]:
        return self._run(question)