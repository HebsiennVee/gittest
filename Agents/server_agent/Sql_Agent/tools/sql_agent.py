# import os
# import json
# from textwrap import dedent
# from typing import Dict, Any, Type

# from crewai.tools import BaseTool
# from pydantic import BaseModel, Field
# from dotenv import load_dotenv
# from openai import OpenAI

# load_dotenv()

# # ===============================
# # Input Schema for the Tool
# # ===============================
# class GenerateSQLInput(BaseModel):
#     query: str = Field(
#         ...,
#         description="User's natural language question to generate SQL."
#     )
#     schema_json: dict = Field(
#         ...,
#         description="Database schema in JSON format used to construct SQL."
#     )


# # ===============================
# # Generate_SQL_From_LLM Tool
# # ===============================
# class Generate_SQL_From_LLM(BaseTool):
#     name: str = "Generate_SQL_From_LLM"
#     description: str = (
#         "Generate SQL from a user's query using only the provided schema. "
#         "Output strictly SQL, no explanations or markdown."
#     )
#     args_schema: Type[BaseModel] = GenerateSQLInput

#     def _run(self, query: str, schema_json: dict) -> str:
#         """
#         Generate SQL using OpenAI LLM from the user question and provided schema.
#         """
#         try:
#             if not query or not schema_json:
#                 return "ERROR: Missing inputs"

#             client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
#             schema_text = json.dumps(schema_json, indent=2)

#             prompt = dedent(f"""
# You are an expert Oracle SQL generator. Follow these rules STRICTLY:

# CRITICAL:
# - Return ONLY valid Oracle SQL
# - NEVER end the SQL with a semicolon (;)

# - Single query only
# - No markdown
# - No explanations
# - No placeholders like SELECT 1

# SCHEMA RULES:
# - Use ONLY tables and columns from the provided schema
# - NEVER invent fields

# ORACLE SYNTAX RULES:
# - Always include the SCHEMA name prefix before each table in the SQL from the 
# DATABASE SCHEMA(e.g., SCHEMA_NAME.TABLE_NAME)
# -Use only the table and column name provided in that schema and just refer the meta data for understanding
                            
# - NEVER use backticks (`) or quotes for identifiers
# - NEVER use LIMIT
# - Use FETCH FIRST n ROWS ONLY for limiting rows
# - Use SYSDATE instead of NOW()
# - Use TO_DATE(column, format) for date parsing
# - Use || for string concatenation
# - Use CASE WHEN instead of IF()
# - Use MERGE for upsert logic
# - Use standard ANSI JOIN syntax
# STRICT COLUMN USAGE RULE:
# - You MUST use table and column names ONLY from the section titled "Schema Data"
# - The section titled "Meta Data Details" is ONLY for understanding column meaning
# - NEVER use column names from Meta Data Details unless they also exist in Schema Data
# - NEVER invent tables
# - NEVER invent columns
# - If a column is not present in Schema Data, DO NOT use it
# -Strictly do not use column that not mentioned in schema data section
# AGGREGATION RULES:
# - Aggregate numeric fields using SUM/COUNT/AVG
# - Alias using underscores (Project_Code)
# - Avoid reserved keywords

# DATE RULES (VERY IMPORTANT):
# - All date columns in the database are stored as JULIAN numbers
# - When converting a Julian column to DATE, use: TO_DATE(column_name, 'J')
# - When converting SYSDATE to Julian format, use: TO_CHAR(SYSDATE, 'J')
# - When comparing a Julian date column with a literal date, always convert:
#     Example:
#     TO_DATE(column_name, 'J') >= DATE '2024-01-01'
# - NEVER treat date columns as regular DATE types directly
# - NEVER compare Julian columns directly to DATE without conversion

# OUTPUT RULES:
# - Return ONLY executable Oracle SQL

# DATABASE SCHEMA:
# {schema_text}

# User Question:
# {query}
# """)


#             response = client.chat.completions.create(
#                 model="gpt-4o",
#                 temperature=0,
#                 messages=[
#                     {"role": "system", "content": "Return SQL only."},
#                     {"role": "user", "content": prompt}
#                 ]
#             )
#             print("Raw LLM response:", response)
#             sql = response.choices[0].message.content.strip()
#             print("Extracted SQL:", sql)

#             sql = response.choices[0].message.content.strip()
#             print("sql",sql)
#             return sql.replace("```sql", "").replace("```", "").strip()
        

#         except Exception as e:
#             print("❌ SQL Generation Error:", e)
#             return "ERROR: SQL_GENERATION_FAILED"

#     async def _arun(self, query: str, schema_json: dict) -> str:
#         return self._run(query=query, schema_json=schema_json)



# import os
# import json
# from textwrap import dedent
# from typing import Dict, Any, Type

# from crewai.tools import BaseTool
# from pydantic import BaseModel, Field
# from dotenv import load_dotenv
# from openai import OpenAI

# load_dotenv()

# # ===============================
# # Input Schema for the Tool
# # ===============================
# class GenerateSQLInput(BaseModel):
#     query: str = Field(
#         ...,
#         description="User's natural language question to generate SQL."
#     )
#     schema_json: dict = Field(
#         ...,
#         description="Actual database schema (REAL table and column names)."
#     )
#     meta_json: dict = Field(
#         ...,
#         description="Business metadata, aliases, descriptions, role mappings. NOT actual table names."
#     )

# # ===============================
# # Generate_SQL_From_LLM Tool
# # ===============================
# class Generate_SQL_From_LLM(BaseTool):
#     name: str = "Generate_SQL_From_LLM"
#     description: str = (
#         "Generate SQL from a user's query using schema_json for actual tables/columns, "
#         "and meta_json for understanding business terms. Output strictly SQL only."
#     )
#     args_schema: Type[BaseModel] = GenerateSQLInput

#     def _run(self, query: str, schema_json: dict, meta_json: dict) -> str:
#         """
#         Generate SQL using OpenAI LLM from the user question,
#         using meta_json to understand business terms and schema_json for actual table/column names.
#         """
#         try:
#             if not query or not schema_json:
#                 return "ERROR: Missing inputs"

#             client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

#             schema_text = json.dumps(schema_json, indent=2)
#             meta_text = json.dumps(meta_json, indent=2)

#             prompt = dedent(f"""
#             You are an expert Oracle SQL generator.

#             VERY IMPORTANT:
#             - meta_json contains BUSINESS TERMS, ALIASES, LABELS for understanding user language.
#             - schema_json contains REAL DATABASE STRUCTURE (actual table and column names).

#             RULES:
#             1) Use meta_json ONLY to understand the user question.
#             2) Translate business terms into actual table/column names using schema_json.
#             3) Generate SQL STRICTLY using schema_json ONLY.
#             4) Use only the schema_json provided. If a business term is not found in schema_json.
#             5) NEVER use names from meta_json directly in SQL.
#             6) Return only valid Oracle SQL, no explanations, no markdown.
#             7) NEVER end SQL with a semicolon.
#             8) Always include SCHEMA_NAME.TABLE_NAME format.
#             9) Single query only.

#             ----------------------------------
#             META JSON (FOR UNDERSTANDING ONLY)
#             ----------------------------------
#             {meta_text}

#             ----------------------------------
#             REAL DATABASE SCHEMA (SQL SOURCE)
#             ----------------------------------
#             {schema_text}

#             ----------------------------------
#             USER QUESTION
#             ----------------------------------
#             {query}
#             """)

#             response = client.chat.completions.create(
#                 model="gpt-4o",
#                 temperature=0,
#                 messages=[
#                     {"role": "system", "content": "Return only executable SQL query."},
#                     {"role": "user", "content": prompt}
#                 ]
#             )

#             sql = response.choices[0].message.content.strip()
#             print("Generated SQL:", sql)

#             return sql.replace("```sql", "").replace("```", "").strip()

#         except Exception as e:
#             print("❌ SQL Generation Error:", e)
#             return "ERROR: SQL_GENERATION_FAILED"

#     async def _arun(self, query: str, schema_json: dict, meta_json: dict) -> str:
#         return self._run(query=query, schema_json=schema_json, meta_json=meta_json)



# import os
# import json
# from textwrap import dedent
# from typing import Dict, Any, Type

# from crewai.tools import BaseTool
# from pydantic import BaseModel, Field
# from dotenv import load_dotenv
# from openai import OpenAI

# load_dotenv()

# # ===============================
# # Input Schema for the Tool
# # ===============================
# class GenerateSQLInput(BaseModel):
#     query: str = Field(
#         ...,
#         description="User's natural language question to generate SQL."
#     )
#     schema_json: dict = Field(
#         ...,
#         description="Database schema in JSON format used to construct SQL."
#     )


# # ===============================
# # Generate_SQL_From_LLM Tool
# # ===============================
# class Generate_SQL_From_LLM(BaseTool):
#     name: str = "Generate_SQL_From_LLM"
#     description: str = (
#         "Generate SQL from a user's query using only the provided schema. "
#         "Output strictly SQL, no explanations or markdown."
#     )
#     args_schema: Type[BaseModel] = GenerateSQLInput

#     def _run(self, query: str, schema_json: dict) -> str:
#         """
#         Generate SQL using OpenAI LLM from the user question and provided schema.
#         """
#         try:
#             if not query or not schema_json:
#                 return "ERROR: Missing inputs"

#             client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
#             schema_text = json.dumps(schema_json, indent=2)

#             prompt = dedent(f"""
#             You are an expert Oracle SQL generator. Follow these rules STRICTLY:

#             CRITICAL:
#             - Return ONLY valid Oracle SQL
#             - NEVER end the SQL with a semicolon (;)
#             - Single query only
#             - No markdown
#             - No explanations
#             - No placeholders like SELECT 1

#             SCHEMA RULES:
#             - Use ONLY tables/columns from schema, NO assumptions
#             - Use ONLY tables and columns from the provided schema
#             - NEVER invent fields
#             - Do NOT assume any column that is not mentioned in the schema data section as a column name
#             - Only use the columns necessary to answer the question
#             - Refer only to the metadata for understanding, do not invent fields
#             - If the question involves status, use the status reference codes in the schema description thats not the actual table column but just for understanding the status meaning and then find the relevant column in the schema data section to use in SQL

#             ORACLE SYNTAX RULES:
#             - Always include the SCHEMA name prefix before each table (SCHEMA.TABLE_NAME)
#             - Only join tables if the columns exist in the provided schema JSON
#             - Do NOT invent table aliases
#             - Do NOT use table aliases. Refer to tables directly with SCHEMA.TABLE_NAME and column names only.
#             - NEVER use backticks (`) or quotes for identifiers
#             - NEVER use LIMIT
#             - Use FETCH FIRST n ROWS ONLY for limiting rows
#             - Use SYSDATE instead of NOW()
#             - Use TO_DATE(column, format) for date parsing
#             - Use || for string concatenation instead of CONCAT or +
#             - Use CASE WHEN instead of IF()
#             - Use MERGE for upsert logic
#             - Use standard ANSI JOIN syntax
#             USER-FRIENDLY ANSWERS RULE:
#             - Generate SQL that directly answers the user's question.
#             - Name output columns clearly, so the user can understand the meaning.
#             - For example: 'PO_STATUS', 'Total_Amount', 'Invoice_Date', etc.
#             - Only select the columns necessary to answer the question.
#             - Do not use cryptic column names; alias columns if needed to make them human-readable.
#             - Avoid COUNT(*) or SUM(*) without explaining what it represents in the alias.
#             - Only use tables and columns from the provided schema; never invent fields.
#             - Avoid unnecessary joins; include only tables required to answer the question.
#             JULIAN DATE RULES:
#             - All date columns in the schema are stored as JULIAN date format
#             - ALWAYS convert JULIAN date columns to normal date using:
#             TO_DATE(column_name, 'J')
#             - When filtering by date literals, convert literal to JULIAN format using:
#             TO_CHAR(TO_DATE('YYYY-MM-DD','YYYY-MM-DD'),'J')
#             - NEVER compare JULIAN columns directly with SYSDATE
#             - If comparing with current date, use:
#             TO_CHAR(SYSDATE, 'J')
#             - Apply conversion ONLY if the query involves date filtering, comparison, or selection

#             JDE DATE VALIDATION RULES:
#             - In JD Edwards tables, a value of 0 means "no date" and must be ignored
#             - ALWAYS add: column_name > 0 before converting or filtering
#             - NEVER evaluate overdue/past/future logic when date = 0
#             - Overdue means: TO_DATE(column_name,'J') < TRUNC(SYSDATE)
#             - Due today is NOT overdue (must be strictly < today)

#             AGGREGATION RULES:
#             - Aggregate numeric fields using SUM/COUNT/AVG
#             - Alias using underscores (Project_Code)
#             - Avoid reserved keywords

#             IMPORTANT:
#             - Only use the table(s) necessary to answer the user's question.
#             - Do NOT join any other table unless absolutely required.
#             - Only select the columns necessary for the query.

#             OUTPUT RULES:
#             - Return ONLY executable Oracle SQL

#             DATABASE SCHEMA:
#             {schema_text}

#             User Question:
#             {query}
#             """)


#             response = client.chat.completions.create(
#                 model="gpt-4o",
#                 temperature=0,
#                 messages=[
#                     {"role": "system", "content": "Return SQL only."},
#                     {"role": "user", "content": prompt}
#                 ]
#             )
#             print("Raw LLM response:", response)
#             sql = response.choices[0].message.content.strip()
#             print("Extracted SQL:", sql)

#             sql = response.choices[0].message.content.strip()
#             print("sql",sql)
#             return sql.replace("```sql", "").replace("```", "").strip()
        

#         except Exception as e:
#             print("❌ SQL Generation Error:", e)
#             return "ERROR: SQL_GENERATION_FAILED"

#     async def _arun(self, query: str, schema_json: dict) -> str:
#         return self._run(query=query, schema_json=schema_json)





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
        - Do not assume any column that is not mentioned in the schema data section as a column name
        - Strictly follow the column names mentioned in the schema data section
        - Only use the columns required for the query
        - Use only the table and column names provided in that schema
        -if user asked question has any status related question then refer the status reference details in schema  and refer the description and use that code, thats not the physical table to query

        ORACLE SYNTAX RULES:
        - Always include the SCHEMA name prefix before each table
        - NEVER use backticks (`) or quotes for identifiers
        - NEVER use LIMIT
        - Use FETCH FIRST n ROWS ONLY for limiting rows
        - Use SYSDATE instead of NOW()
        - Use TO_DATE(column, format) for date parsing
        - Use || for string concatenation instead of CONCAT or +
        - Use CASE WHEN instead of IF()
        - Use MERGE for upsert logic
        - Use standard ANSI JOIN syntax

       JULIAN DATE RULES:
        - All date columns are stored as JD Edwards CYYDDD numeric format
        
        - CYYDDD structure:
        - C = century (0 = 1900–1999, 1 = 2000–2099)
        - YY = last two digits of year
        - DDD = day of year (001–366)
        - Example: 123001 = January 1, 2023
        - Example: 121001 = January 1, 2021
        
        - Leap years are valid (Feb 29 = day 060)
        
        - Values of 0 or invalid Julian numbers mean "no date" and must be ignored
        
        - NEVER compare Julian columns directly with SYSDATE
        
        - ALWAYS convert Julian date columns to Oracle DATE when:
        - Filtering by date
        - Comparing to SYSDATE
        - Performing date arithmetic
        
        - Convert CYYDDD to DATE using:
        TO_DATE(TO_CHAR(JulianColumn + 1900000), 'YYYYDDD')
        
        - Due today is NOT overdue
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