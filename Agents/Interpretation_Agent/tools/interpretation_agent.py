# import json
# from typing import Dict, Any, Type
# from pydantic import BaseModel, Field
# from crewai.tools import BaseTool
# from openai import OpenAI
# import os

# client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# class InterpretationInput(BaseModel):
#     result_data: list = Field(..., description="Executed SQL result")
#     question: str = Field(..., description="User's original question")
# class InterpretationAgentTool(BaseTool):
#     name: str = "interpretation_agent_tool"
#     description: str = "Generate insights and suggested chart from query result"

#     def _run(self, question: str, data: list) -> dict:
#         """
#         question: User question
#         data: SQL execution output as list of dicts
#         """
#         # Your LLM prompt here
#         prompt = f"""
#         You are an insight generator.
#         Question: {question}
#         Data: {json.dumps(data, indent=2)}

#         Generate insights, suggested chart type, and format data as a clean table.
#         Return JSON with keys: data, insights, suggested_chart
#         only return chart type not explanation needed
#         If the user's suggested chart is incompatible with the data, choose a more suitable chart type.
#         DO NOT suggest a irrelevant chart for the data given
#         """
#         # call LLM here and parse output
#         # For example:
#         result = client.chat.completions.create(
#             model="gpt-4",
#             messages=[{"role": "user", "content": prompt}],
#             temperature=0
#         )
#         return json.loads(result.choices[0].message.content)

#     async def _arun(self, question: str, data: list):
#         return self._run(question, data)





import json
from typing import List, Dict, Type
from pydantic import BaseModel, Field
from crewai.tools import BaseTool
from openai import OpenAI
import os
from decimal import Decimal
from datetime import date, datetime

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

class InterpretationInput(BaseModel):
    result_data: List[Dict] = Field(..., description="Executed SQL result")
    question: str = Field(..., description="User's original question")
    last_answer_available: bool = Field(False, description="Whether to reuse previous insights from memory")

class InterpretationAgentTool(BaseTool):
    name: str = "interpretation_agent_tool"
    description: str = "Generate insights and suggested chart from query result"
    args_schema: Type[BaseModel] = InterpretationInput

    def _clean_types(self, obj):
        """Ensure everything is JSON serializable. Handles Decimal + datetime safely."""
        if isinstance(obj, Decimal):
            return float(obj)
        if isinstance(obj, (datetime, date)):
            return obj.isoformat()
        if isinstance(obj, list):
            return [self._clean_types(x) for x in obj]
        if isinstance(obj, dict):
            return {k: self._clean_types(v) for k, v in obj.items()}
        return obj

    def _run(self, question: str, data: List[Dict], last_answer_available: bool = False) -> Dict:
        """
        question: User question
        data: SQL execution output as list of dicts
        last_answer_available: If True, may reuse previous insights from session memory
        """

        #  SAFETY CLEANING
        data = self._clean_types(data)

        # Build prompt dynamically, respecting previous answer if available
        reuse_note = ""
        if last_answer_available:
            reuse_note = "You may reuse insights from previous answers if relevant."

        prompt = f"""
        You are a data analyst assistant.
        Question: {question}
        Data: {json.dumps(data, default=str)}

        {reuse_note}

        Tasks:
        1. Analyze the data carefully.
        2. Generate a brief insight summary (1-2 sentences).
        3. Suggest the most suitable chart type based on data patterns:
            - Categorical vs numeric: bar chart
            - Time series: line chart
            - Distribution: histogram
            - Part-to-whole: pie chart
        4. Return ONLY JSON with keys: data, insights, suggested_chart
        5. If the provided data is empty or zero , null, or contains no meaningful rows:
        - You MUST return:
            - Data of what you got
            "suggested_chart": null
        - In "insights":
            • Clearly state that no relevant data was found.
            • You Should Add one additional sentence asking the user to rephrase or refine the question.
        - Do NOT suggest any chart.

        6. Do not include markdown or explanation outside JSON.
        7.- If the data contains one categorical (distinct/string) column and one numeric column:
        - ALWAYS return the categorical column FIRST
        - ALWAYS return the numeric column SECOND
        8.Check if your answer is suitable for the question asked 
        """

        # Call OpenAI API
        result = client.chat.completions.create(
            model="gpt-4.1",
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )

        try:
            return json.loads(result.choices[0].message.content)
        except Exception as e:
            print("❌ Interpretation parsing error:", e)
            return {
                "data": data,
                "insights": "Could not generate insights due to parsing error.",
                "suggested_chart": ""
            }

    async def _arun(self, question: str, data: List[Dict], last_answer_available: bool = False):
        return self._run(question, data, last_answer_available)
