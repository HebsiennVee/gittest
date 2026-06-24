# import yaml
# from pathlib import Path
# from typing import Dict

# from crewai import Agent, Task, Crew, Process
# from crewai.project import CrewBase, agent, task, tool

# # Tools
# from Agents.Recovery_Agent.tools.recovery_agent import Recover_JSON_Schema
# from Agents.Sql_Agent.tools.sql_agent import Generate_SQL_From_LLM
# from Agents.Execution_Agent.tools.execution_agent import Execute_MySQL_Query

# def load_config(agent_folder: str, file_name: str) -> Dict:
#     path = Path(__file__).parent / agent_folder / "config" / file_name
#     if not path.exists():
#         raise FileNotFoundError(f"Config file not found: {path}")
#     with open(path, "r", encoding="utf-8") as f:
#         return yaml.safe_load(f)

# @CrewBase
# class NL2SQLCrew:

#     @tool
#     def recover_schema_tool(self):
#         return Recover_JSON_Schema()

#     @tool
#     def generate_sql_tool(self):
#         return Generate_SQL_From_LLM()

#     @tool
#     def execute_sql_tool(self):
#         return Execute_MySQL_Query()

#     @agent
#     def schema_recovery_agent(self) -> Agent:
#         config = load_config("Recovery_Agent", "recovery_agent.yaml")["schema_recovery_agent"]
#         return Agent(config=config, verbose=True, tools=[self.recover_schema_tool()])

#     @agent
#     def sql_generation_agent(self) -> Agent:
#         config = load_config("Sql_Agent", "sql_agent.yaml")["sql_generation_agent"]
#         return Agent(config=config, verbose=True, tools=[self.generate_sql_tool()])

#     @agent
#     def sql_execution_agent(self) -> Agent:
#         config = load_config("Execution_Agent", "execution_agent.yaml")["sql_execution_agent"]
#         return Agent(config=config, verbose=True, tools=[self.execute_sql_tool()])

#     @task
#     def schema_recovery_task(self) -> Task:
#         config = load_config("Recovery_Agent", "recovery_agent.yaml")["tasks"]["run_schema_recovery_task"]
#         task_instance = Task(config=config, agent=self.schema_recovery_agent(), merge_inputs=True)

#         def run_task(inputs: dict):
#             schema_json = task_instance.agent.tools[0]._run(query=inputs.get("query"))
#             return {"query": inputs.get("query"), "schema_json": schema_json}

#         task_instance._run = run_task
#         return task_instance

#     @task
#     def sql_generation_task(self) -> Task:
#         config = load_config("Sql_Agent", "sql_agent.yaml")["tasks"]["run_sql_generation_task"]
#         task_instance = Task(config=config, agent=self.sql_generation_agent(), merge_inputs=True)

#         def run_task(inputs: dict):
#             schema_json = inputs.get("schema_json")
#             if not schema_json:
#                 raise ValueError("schema_json is required for SQL generation")

#             sql = task_instance.agent.tools[0]._run(
#                 query=inputs.get("query"),
#                 schema_json=schema_json
#             )
#             return {"query": inputs.get("query"), "schema_json": schema_json, "sql": sql}

#         task_instance._run = run_task
#         return task_instance

#     @task
#     def sql_execution_task(self) -> Task:
#         config = load_config("Execution_Agent", "execution_agent.yaml")["tasks"]["run_sql_execution_task"]
#         task_instance = Task(config=config, agent=self.sql_execution_agent(), merge_inputs=True)

#         def run_task(inputs: dict):
#             sql = inputs.get("sql")
#             if not sql:
#                 raise ValueError("sql is required for execution")
#             result = task_instance.agent.tools[0]._run(sql=sql)
#             return {"result": result}

#         task_instance._run = run_task
#         return task_instance

#     def run(self, question: str):
#         crew = Crew(
#             agents=[
#                 self.schema_recovery_agent(),
#                 self.sql_generation_agent(),
#                 self.sql_execution_agent()
#             ],
#             tasks=[
#                 self.schema_recovery_task(),
#                 self.sql_generation_task(),
#                 self.sql_execution_task()
#             ],
#             process=Process.sequential,
#             verbose=True
#         )

#         crew_output = crew.kickoff(inputs={"query": question})
#         # Access the output of the last task (SQL execution)
#         return crew_output.tasks[-1].output

# import yaml
# import json
# from pathlib import Path
# from typing import Dict, List, Any

# from crewai import Agent, Task, Crew
# from crewai.project import CrewBase, agent, task, tool

# # ---------------- TOOLS ----------------
# from Agents.Recovery_Agent.tools.recovery_agent import Recover_JSON_Schema
# from Agents.Sql_Agent.tools.sql_agent import Generate_SQL_From_LLM
# from Agents.Execution_Agent.tools.execution_agent import Execute_MySQL_Query
# from Agents.Interpretation_Agent.tools.interpretation_agent import InterpretationAgentTool  # new

# # ---------------- CONFIG LOADER ----------------
# def load_config(agent_folder: str, file_name: str) -> Dict:
#     path = Path(__file__).parent / agent_folder / "config" / file_name
#     if not path.exists():
#         raise FileNotFoundError(f"Config file not found: {path}")
#     with open(path, "r", encoding="utf-8") as f:
#         return yaml.safe_load(f)

# # ---------------- NL2SQL CREW ----------------
# @CrewBase
# class NL2SQLCrew:

#     # ---------------- TOOLS ----------------
#     @tool
#     def recover_schema_tool(self):
#         return Recover_JSON_Schema()

#     @tool
#     def generate_sql_tool(self):
#         return Generate_SQL_From_LLM()

#     @tool
#     def execute_sql_tool(self):
#         return Execute_MySQL_Query()
    
#     @tool
#     def interpretation_tool(self):
#         return InterpretationAgentTool()  # new

#     # ---------------- WORKER AGENTS ----------------
#     @agent
#     def schema_recovery_agent(self) -> Agent:
#         config = load_config("Recovery_Agent", "recovery_agent.yaml")["schema_recovery_agent"]
#         return Agent(config=config, tools=[self.recover_schema_tool()], verbose=True)

#     @agent
#     def sql_generation_agent(self) -> Agent:
#         config = load_config("Sql_Agent", "sql_agent.yaml")["sql_generation_agent"]
#         return Agent(config=config, tools=[self.generate_sql_tool()], verbose=True)

#     @agent
#     def sql_execution_agent(self) -> Agent:
#         config = load_config("Execution_Agent", "execution_agent.yaml")["sql_execution_agent"]
#         return Agent(config=config, tools=[self.execute_sql_tool()], verbose=True)

#     @agent
#     def interpretation_agent(self) -> Agent:
#         config = load_config("Interpretation_Agent", "interpretation_agent.yaml")["interpretation_agent"]
#         return Agent(config=config, tools=[self.interpretation_tool()], verbose=True)

#     # ---------------- SUPERVISOR AGENT ----------------
#     @agent
#     def supervisor_agent(self) -> Agent:
#         config = load_config("Supervisor_Agent", "supervisor_agent.yaml")["supervisor_agent"]
#         return Agent(config=config, verbose=True)

#     # ---------------- SUPERVISOR TASK ----------------
#     @task
#     def supervise_task(self) -> Task:
#         task_cfg = load_config(
#             "Supervisor_Agent",
#             "supervisor_agent.yaml"
#         )["supervisor_agent"]["tasks"]["supervise_task"]

#         return Task(
#             description=task_cfg["description"],
#             expected_output=task_cfg["expected_output"],
#             agent=self.supervisor_agent()
#         )

#     # ---------------- RUN ----------------
#     def run(self, question: str):
#         """
#         Main execution loop controlled by Supervisor Agent decisions
#         """

#         state = {
#             "schema": None,
#             "sql": None,
#             "result": None,
#             "interpretation": None  # new
#         }

#         max_iterations = 8

#         for _ in range(max_iterations):
#             print("*********************************************")
#             print("COunt",_)
#             print("*********************************************")
#             # 1️⃣ Ask supervisor what to do next
#             crew = Crew(
#                 agents=[self.supervisor_agent()],
#                 tasks=[self.supervise_task()],
#                 verbose=True
#             )

#             crew_result = crew.kickoff(inputs={
#                 "query": question,
#                 "schema_exists": state["schema"] is not None,
#                 "sql_exists": state["sql"] is not None,
#                 "execution_done": state["result"] is not None,
#                 "interpretation_done": state["interpretation"] is not None  # <- add this


#             })

#             # 2️⃣ Parse supervisor decision (JSON)
#             try:
#                 decision = json.loads(crew_result.raw)
#                 print("des,",decision)
#             except Exception:
#                 return {
#                     "error": "Supervisor did not return valid JSON",
#                     "raw_output": crew_result.raw
#                 }

#             next_step = decision.get("next_step")

#             # 3️⃣ Execute decided step
#             if next_step == "schema":
#                 state["schema"] = self.schema_recovery_agent().tools[0]._run(
#                     question
#                 )

#             elif next_step == "sql":
#                 state["sql"] = self.sql_generation_agent().tools[0]._run(
#                     question,
#                     state["schema"]
#                 )

#             elif next_step == "execution":
#                 state["result"] = self.sql_execution_agent().tools[0]._run(
#                     state["sql"]
#                 )

#             elif next_step == "interpret":
#                 # new step: pass question + SQL result to interpretation agent
#                 state["interpretation"] = self.interpretation_agent().tools[0]._run(
#                     question=question,
#                     data=state["result"]
#                 )

#             elif next_step == "done":
#                 return {
#                     "question": question,
#                     "schema": state["schema"],
#                     "sql": state["sql"],
#                     "result": state["result"],
#                     "interpretation": state["interpretation"]  # new
#                 }

#             else:
#                 return {
#                     "error": f"Unknown supervisor decision: {next_step}",
#                     "decision": decision
#                 }

#         return {"error": "Supervisor loop exceeded max iterations"}




# import os
# import yaml
# import json
# from pathlib import Path
# from typing import Dict, List, Any, Type

# from crewai import Agent, Task, Crew
# from crewai.project import CrewBase, agent, task, tool

# # ---------------- TOOLS ----------------
# # Comment out old recovery agent tool
# from Agents.Recovery_Agent.tools.recovery_agent import Recover_JSON_Schema
# from Agents.Rag_Agent.tools.rag_agent import PineconeSchemaRetriever  # new
# from Agents.Sql_Agent.tools.sql_agent import Generate_SQL_From_LLM
# from Agents.Execution_Agent.tools.execution_agent import Execute_MySQL_Query
# from Agents.Interpretation_Agent.tools.interpretation_agent import InterpretationAgentTool

# # ---------------- CONFIG LOADER ----------------
# def load_config(agent_folder: str, file_name: str) -> Dict:
#     path = Path(__file__).parent / agent_folder / "config" / file_name
#     if not path.exists():
#         raise FileNotFoundError(f"Config file not found: {path}")
#     with open(path, "r", encoding="utf-8") as f:
#         return yaml.safe_load(f)

# # ---------------- NL2SQL CREW ----------------
# @CrewBase
# class NL2SQLCrew:

#     # ---------------- TOOLS ----------------
#     @tool
#     def rag_schema_tool(self):
#         """RAG-based schema retrieval tool replacing recovery agent"""
#         return PineconeSchemaRetriever()

    # @tool
    # def recover_schema_tool(self):
    #     return Recover_JSON_Schema()

#     @tool
#     def generate_sql_tool(self):
#         return Generate_SQL_From_LLM()

#     @tool
#     def execute_sql_tool(self):
#         return Execute_MySQL_Query()

#     @tool
#     def interpretation_tool(self):
#         return InterpretationAgentTool()

#     # ---------------- WORKER AGENTS ----------------
#     @agent
#     def schema_recovery_agent(self) -> Agent:
#         """Now uses RAG instead of JSON recovery"""
#         config = load_config("RAG_Agent", "rag_agent.yaml")["schema_recovery_agent"]
#         return Agent(config=config, tools=[self.rag_schema_tool()], verbose=True)

#     @agent
#     def sql_generation_agent(self) -> Agent:
#         config = load_config("Sql_Agent", "sql_agent.yaml")["sql_generation_agent"]
#         return Agent(config=config, tools=[self.generate_sql_tool()], verbose=True)

#     @agent
#     def sql_execution_agent(self) -> Agent:
#         config = load_config("Execution_Agent", "execution_agent.yaml")["sql_execution_agent"]
#         return Agent(config=config, tools=[self.execute_sql_tool()], verbose=True)

#     @agent
#     def interpretation_agent(self) -> Agent:
#         config = load_config("Interpretation_Agent", "interpretation_agent.yaml")["interpretation_agent"]
#         return Agent(config=config, tools=[self.interpretation_tool()], verbose=True)

#     # ---------------- SUPERVISOR AGENT ----------------
#     @agent
#     def supervisor_agent(self) -> Agent:
#         config = load_config("Supervisor_Agent", "supervisor_agent.yaml")["supervisor_agent"]
#         return Agent(config=config, verbose=True)

#     # ---------------- SUPERVISOR TASK ----------------
#     @task
#     def supervise_task(self) -> Task:
#         task_cfg = load_config(
#             "Supervisor_Agent",
#             "supervisor_agent.yaml"
#         )["supervisor_agent"]["tasks"]["supervise_task"]

#         return Task(
#             description=task_cfg["description"],
#             expected_output=task_cfg["expected_output"],
#             agent=self.supervisor_agent()
#         )

#     # ---------------- RUN ----------------
#     def run(self, question: str):
#         """
#         Main execution loop controlled by Supervisor Agent decisions
#         """

#         state = {
#             "schema": None,
#             "sql": None,
#             "result": None,
#             "interpretation": None
#         }

#         max_iterations = 8

#         for _ in range(max_iterations):
#             print("*********************************************")
#             print("Iteration:", _)
#             print("*********************************************")

#             # 1️⃣ Ask supervisor what to do next
#             crew = Crew(
#                 agents=[self.supervisor_agent()],
#                 tasks=[self.supervise_task()],
#                 verbose=True
#             )

#             crew_result = crew.kickoff(inputs={
#                 "query": question,
#                 "schema_exists": state["schema"] is not None,
#                 "sql_exists": state["sql"] is not None,
#                 "execution_done": state["result"] is not None,
#                 "interpretation_done": state["interpretation"] is not None
#             })

#             # 2️⃣ Parse supervisor decision (JSON)
#             try:
#                 decision = json.loads(crew_result.raw)
#                 print("Supervisor decision:", decision)
#             except Exception:
#                 return {
#                     "error": "Supervisor did not return valid JSON",
#                     "raw_output": crew_result.raw
#                 }

#             next_step = decision.get("next_step")

#             # 3️⃣ Execute decided step
#             if next_step == "schema":
#                 # Use RAG schema retriever
#                 state["schema"] = self.schema_recovery_agent().tools[0]._run(
#                     question
#                 )

#             elif next_step == "sql":
#                 state["sql"] = self.sql_generation_agent().tools[0]._run(
#                     question,
#                     state["schema"]
#                 )

#             elif next_step == "execution":
#                 state["result"] = self.sql_execution_agent().tools[0]._run(
#                     state["sql"]
#                 )

#             elif next_step == "interpret":
#                 # new step: pass question + SQL result to interpretation agent
#                 state["interpretation"] = self.interpretation_agent().tools[0]._run(
#                     question=question,
#                     data=state["result"]
#                 )

#             elif next_step == "done":
#                 return {
#                     "question": question,
#                     "schema": state["schema"],
#                     "sql": state["sql"],
#                     "result": state["result"],
#                     "interpretation": state["interpretation"]
#                 }

#             else:
#                 return {
#                     "error": f"Unknown supervisor decision: {next_step}",
#                     "decision": decision
#                 }

#         return {"error": "Supervisor loop exceeded max iterations"}




# import json
# import yaml
# from pathlib import Path
# from typing import Dict

# from crewai import Agent, Task, Crew
# from crewai.project import CrewBase, agent, task, tool

# # ---------------- TOOLS ----------------
# from Agents.Recovery_Agent.tools.recovery_agent import Recover_JSON_Schema

# # from Agents.Rag_Agent.tools.rag_agent import PineconeSchemaRetriever
# from Agents.Sql_Agent.tools.sql_agent import Generate_SQL_From_LLM
# from Agents.Execution_Agent.tools.execution_agent import Execute_MySQL_Query
# from Agents.Interpretation_Agent.tools.interpretation_agent import InterpretationAgentTool


# # =====================================================
# # CONFIG LOADER
# # =====================================================
# def load_config(agent_folder: str, file_name: str) -> Dict:
#     path = Path(__file__).parent / agent_folder / "config" / file_name
#     with open(path, "r", encoding="utf-8") as f:
#         return yaml.safe_load(f)


# # =====================================================
# # NL2SQL CREW
# # =====================================================
# @CrewBase
# class NL2SQLCrew:

#     # =================================================
#     # TOOLS
#     # =================================================
#     # @tool
#     # def rag_schema_tool(self):
#     #     return PineconeSchemaRetriever()

#     @tool
#     def recover_schema_tool(self):
#         return Recover_JSON_Schema()
#     @tool
#     def generate_sql_tool(self):
#         return Generate_SQL_From_LLM()

#     @tool
#     def execute_sql_tool(self):
#         return Execute_MySQL_Query()

#     @tool
#     def interpretation_tool(self):
#         return InterpretationAgentTool()


#     # =================================================
#     # WORKER AGENTS (only used for tool wrapping)
#     # =================================================
    # @agent
    # def schema_recovery_agent(self) -> Agent:
    #     cfg = load_config("RAG_Agent", "rag_agent.yaml")["schema_recovery_agent"]
    #     return Agent(config=cfg, tools=[self.rag_schema_tool()], verbose=True)
#     @agent
#     def schema_recovery_agent(self) -> Agent:
#         config = load_config("Recovery_Agent", "recovery_agent.yaml")["schema_recovery_agent"]
#         return Agent(config=config, tools=[self.recover_schema_tool()], verbose=True)


#     @agent
#     def sql_generation_agent(self) -> Agent:
#         cfg = load_config("Sql_Agent", "sql_agent.yaml")["sql_generation_agent"]
#         return Agent(config=cfg, tools=[self.generate_sql_tool()], verbose=True)

#     @agent
#     def sql_execution_agent(self) -> Agent:
#         cfg = load_config("Execution_Agent", "execution_agent.yaml")["sql_execution_agent"]
#         return Agent(config=cfg, tools=[self.execute_sql_tool()], verbose=True)

#     @agent
#     def interpretation_agent(self) -> Agent:
#         cfg = load_config("Interpretation_Agent", "interpretation_agent.yaml")["interpretation_agent"]
#         return Agent(config=cfg, tools=[self.interpretation_tool()], verbose=True)


#     # =================================================
#     # SUPERVISOR AGENT
#     # =================================================
#     @agent
#     def supervisor_agent(self) -> Agent:
#         cfg = load_config("Supervisor_Agent", "supervisor_agent.yaml")["supervisor_agent"]
#         return Agent(config=cfg, verbose=True)


#     # =================================================
#     # SUPERVISOR TASK
#     # =================================================
#     @task
#     def supervise_task(self) -> Task:
#         task_cfg = load_config(
#             "Supervisor_Agent",
#             "supervisor_agent.yaml"
#         )["supervisor_agent"]["tasks"]["supervise_task"]

#         return Task(
#             description=task_cfg["description"],
#             expected_output=task_cfg["expected_output"],
#             agent=self.supervisor_agent()
#         )


#     # =================================================
#     # ASK SUPERVISOR (Crew ONLY HERE)
#     # =================================================
#     def ask_supervisor(self, state, question):

#         crew = Crew(
#             agents=[self.supervisor_agent()],
#             tasks=[self.supervise_task()],
#             verbose=True
#         )

#         result = crew.kickoff(inputs={
#             "query": question,
#             "schema_exists": state["schema"] is not None,
#             "sql_exists": state["sql"] is not None,
#             "execution_done": state["result"] is not None,
#             "interpretation_done": state["interpretation"] is not None,
#             "last_step": state["last_step"],
#             "last_error": state["last_error"]
#         })

#         return json.loads(result.raw)


#     # =================================================
#     # EXECUTE SINGLE STEP (NO retry logic here)
#     # =================================================
#     def execute_step(self, step, state, question):

#         if step == "schema":
#             state["last_step"] = "schema"
#             state["schema"] = self.schema_recovery_agent().tools[0]._run(question)

#         elif step == "sql":
#             state["last_step"] = "sql"
#             state["sql"] = self.sql_generation_agent().tools[0]._run(
#                 question,
#                 state["schema"]
#             )
#             print("sqlll",state["sql"])


#         elif step == "execution":
#             state["last_step"] = "execution"
#             result = self.sql_execution_agent().tools[0]._run(state["sql"])

#             if isinstance(result, dict) and "error" in result:
#                 raise Exception(result["error"])  #  This will trigger supervisor retry
#             else:
#                 state["result"] = result


#         elif step == "interpret":
#             state["last_step"] = "interpret"

#             #  guard empty results
#             if not state["result"]:
#                 state["interpretation"] = {
#                     "message": "No data found for this query.",
#                     "chart": None,
#                     "table": []
#                 }
#                 return

#             state["interpretation"] = self.interpretation_agent().tools[0]._run(
#                 question=question,
#                 data=state["result"]
#             )# =================================================
#     # MAIN RUN LOOP (Fully Agentic)
#     # =================================================

#     def run(self, question: str):

#         state = {
#             "schema": None,
#             "sql": None,
#             "result": None,
#             "interpretation": None,
#             "last_step": None,
#             "last_error": None
#         }

#         max_iterations = 10

#         for i in range(max_iterations):

#             # print("\n==============================")
#             # print("Iteration:", i)
#             # print("==============================")

#             decision = self.ask_supervisor(state, question)
#             next_step = decision["next_step"]

#             print("Supervisor decision:", decision)

#             # ✅ SUCCESS → immediately return
#             if next_step == "done":
#                 return {
#                     "status": "success",
#                     "question": question,
#                     "schema": state["schema"],
#                     "sql": state["sql"],
#                     "result": state["result"],
#                     "interpretation": state["interpretation"]
#                 }

#             try:
#                 self.execute_step(next_step, state, question)

#             except Exception as e:
#                 state["last_error"] = str(e)
#                 print("Error captured:", state["last_error"])
#                 continue

#             else:
#                 state["last_error"] = None

#         # ✅ MAX ITERATIONS FAILED
#         return {
#             "status": "failed",
#             "question": question,
#             "message": (
#                 "Agent failed to generate a valid answer after multiple attempts. "
#                 "Please retry with a clearer or more specific question."
#             ),
#             "last_error": state["last_error"],
#             "failed_step": state["last_step"]
#         
# Agents/crew.import json
 
# import json
# import yaml
# from pathlib import Path
# from typing import Dict
# from crewai import Agent, Task, Crew
# from crewai.project import CrewBase, agent, task, tool
 
# from Agents.Recovery_Agent.tools.recovery_agent import Recover_JSON_Schema
# from Agents.Sql_Agent.tools.sql_agent import Generate_SQL_From_LLM
# from Agents.Execution_Agent.tools.execution_agent import Execute_MySQL_Query
# from Agents.Interpretation_Agent.tools.interpretation_agent import InterpretationAgentTool
# from disk_storage.storage import DiskConversationMemory
 
# # =====================================================
# # CONFIG LOADER
# # =====================================================
# def load_config(agent_folder: str, file_name: str) -> Dict:
#     path = Path(__file__).parent / agent_folder / "config" / file_name
#     with open(path, "r", encoding="utf-8") as f:
#         return yaml.safe_load(f)
 
# # =====================================================
# # NL2SQL CREW
# # =====================================================
# @CrewBase
# class NL2SQLCrew:
 
#     # ================== TOOLS ==================
#     @tool
#     def recover_schema_tool(self):
#         return Recover_JSON_Schema()
 
#     @tool
#     def generate_sql_tool(self):
#         return Generate_SQL_From_LLM()
 
#     @tool
#     def execute_sql_tool(self):
#         return Execute_MySQL_Query()
 
#     @tool
#     def interpretation_tool(self):
#         return InterpretationAgentTool()
 
#     # ================== AGENTS ==================
#     @agent
#     def schema_recovery_agent(self) -> Agent:
#         cfg = load_config("Recovery_Agent", "recovery_agent.yaml")["schema_recovery_agent"]
#         return Agent(config=cfg, tools=[self.recover_schema_tool()], verbose=True)
 
#     @agent
#     def sql_generation_agent(self) -> Agent:
#         cfg = load_config("Sql_Agent", "sql_agent.yaml")["sql_generation_agent"]
#         return Agent(config=cfg, tools=[self.generate_sql_tool()], verbose=True)
 
#     @agent
#     def sql_execution_agent(self) -> Agent:
#         cfg = load_config("Execution_Agent", "execution_agent.yaml")["sql_execution_agent"]
#         return Agent(config=cfg, tools=[self.execute_sql_tool()], verbose=True)
 
#     @agent
#     def interpretation_agent(self) -> Agent:
#         cfg = load_config("Interpretation_Agent", "interpretation_agent.yaml")["interpretation_agent"]
#         return Agent(config=cfg, tools=[self.interpretation_tool()], verbose=True)
 
#     @agent
#     def supervisor_agent(self) -> Agent:
#         cfg = load_config("Supervisor_Agent", "supervisor_agent.yaml")["supervisor_agent"]
#         return Agent(config=cfg, verbose=True)
 
#     # ================== TASKS ==================
#     @task
#     def supervise_task(self) -> Task:
#         task_cfg = load_config("Supervisor_Agent", "supervisor_agent.yaml")["supervisor_agent"]["tasks"]["supervise_task"]
#         return Task(
#             description=task_cfg["description"],
#             expected_output=task_cfg["expected_output"],
#             agent=self.supervisor_agent()
#         )
 
#     # ================== MEMORY ==================
#     def init_memory(self, session_id: str):
#         self.memory = DiskConversationMemory(session_id=session_id, max_turns=3)
 
#     def safe_add_turn(self, question: str, state: Dict):
#         """Add a turn safely into memory without overwriting last turn."""
#         try:
#             self.memory.add_turn(
#                 question=question,
#                 sql=state.get("sql"),
#                 result=state.get("result") or [],
#                 interpretation=state.get("interpretation") or {}
#             )
#         except Exception:
#             pass
 
#     def update_latest_turn(self, state: Dict):
#         """Update the last turn in memory with latest state."""
#         last_turn = self.memory.latest_turn()
#         if last_turn:
#             last_turn.update({
#                 "sql": state.get("sql"),
#                 "result": state.get("result") or [],
#                 "interpretation": state.get("interpretation") or {}
#             })
#             data = self.memory.load()
#             data["turns"][-1] = last_turn
#             self.memory.save(data)
 
#     # ================== SUPERVISOR ==================
#     def ask_supervisor(self, state: Dict, question: str):
#         last_turn = self.memory.latest_turn()
#         last_turn_question = last_turn.get("question", "").strip().lower() if last_turn else ""
#         last_turn_sql = last_turn.get("sql", "") if last_turn else ""
#         last_turn_result = json.dumps(last_turn.get("result", []))[:3000] if last_turn else "[]"
#         last_turn_interpretation = json.dumps(last_turn.get("interpretation", {}))[:3000] if last_turn else "{}"
 
#         crew = Crew(
#             agents=[self.supervisor_agent()],
#             tasks=[self.supervise_task()],
#             verbose=True
#         )
 
#         result = crew.kickoff(inputs={
#             "query": question,
#             "schema_exists": state.get("schema") is not None,
#             "sql_exists": bool(last_turn_sql),
#             "execution_done": last_turn is not None and bool(last_turn.get("result")),
#             "interpretation_done": state.get("interpretation") is not None,
#             "last_step": state.get("last_step"),
#             "last_error": state.get("last_error"),
#             "last_turn_exists": last_turn is not None,
#             "last_turn_question": last_turn_question,
#             "last_turn_sql": last_turn_sql,
#             "last_turn_result": last_turn_result,
#             "last_turn_interpretation": last_turn_interpretation
#         })
 
#         return json.loads(result.raw)
    
 
#     # ================== STEP EXECUTION ==================
#     def execute_step(self, step: str, state: Dict, question: str):
#         """Dynamically execute the next step based on supervisor decision."""
 
#         if step == "schema":
#             state["last_step"] = "schema"
#             state["schema"] = self.schema_recovery_agent().tools[0]._run(question)
#             self.memory.set_schema(state["schema"])
 
#         elif step == "sql":
#             state["last_step"] = "sql"
#             state["sql"] = self.sql_generation_agent().tools[0]._run(question, state.get("schema"))
#             self.safe_add_turn(question, state)
 
#         elif step == "execution":
#             state["last_step"] = "execution"
#             sql_query = state.get("sql")
#             if not sql_query:
#                 raise Exception("SQL missing; cannot execute")
#             result = self.sql_execution_agent().tools[0]._run(sql_query)
#             if isinstance(result, dict) and "error" in result:
#                 raise Exception(result["error"])
#             state["result"] = result
#             state["interpretation"] = None
#             self.update_latest_turn(state)
            
#         elif step == "interpret":
#             state["last_step"] = "interpret"
#             data = state.get("result") or []
#             state["interpretation"] = self.interpretation_agent().tools[0]._run(
#                 question=question,
#                 data=data
#             )
#             self.update_latest_turn(state)
 
#     # ================== MAIN LOOP ==================
#     def run(self, question: str, session_id: str = "user_1"):
#         self.init_memory(session_id)
#         state = self.memory.load()
 
#         # Ensure all state keys exist
#         for key in ["schema", "sql", "result", "interpretation", "last_step", "last_error"]:
#             state.setdefault(key, [] if key == "result" else None)
 
#         max_iterations = 10
#         for _ in range(max_iterations):
#             decision = self.ask_supervisor(state, question)
#             next_step = decision.get("next_step")
 
#             print("Supervisor decision:", decision)
 
#             if next_step == "done":
#                 last_turn = self.memory.latest_turn()
#                 # return {
#                 #     "status": "success",
#                 #     "question": question,
#                 #     "schema": state.get("schema"),
#                 #     "sql": last_turn.get("sql") if last_turn else state.get("sql"),
#                 #     "result": last_turn.get("result") if last_turn else state.get("result"),
#                 #     "interpretation": last_turn.get("interpretation") if last_turn else state.get("interpretation")
#                 # }
#                 return {
#                     "interpretation": last_turn.get("interpretation"),
#                     "result": last_turn.get("result")
#                 }
 
#             try:
#                 self.execute_step(next_step, state, question)
#                 state["last_error"] = None
#             except Exception as e:
#                 state["last_error"] = str(e)
#                 print("Error captured:", state["last_error"])
 
#         return {
#             "status": "failed",
#             "question": question,
#             "message": "Agent failed after multiple attempts, Try with valid questiom",
#             "last_error": state.get("last_error"),
#             "failed_step": state.get("last_step")
#         }


# import json
# import yaml
# from pathlib import Path
# from typing import Dict
# from crewai import Agent, Task, Crew
# from crewai.project import CrewBase, agent, task, tool
# from decimal import Decimal
# from datetime import datetime, date

# from Agents.Recovery_Agent.tools.recovery_agent import Recover_JSON_Schema
# from Agents.Sql_Agent.tools.sql_agent import Generate_SQL_From_LLM
# from Agents.Execution_Agent.tools.execution_agent import Execute_MySQL_Query
# from Agents.Interpretation_Agent.tools.interpretation_agent import InterpretationAgentTool
# from disk_storage.storage import DiskConversationMemory


# # =====================================================
# # CONFIG LOADER
# # =====================================================
# def load_config(agent_folder: str, file_name: str) -> Dict:
#     path = Path(__file__).parent / agent_folder / "config" / file_name
#     with open(path, "r", encoding="utf-8") as f:
#         return yaml.safe_load(f)


# # =====================================================
# # NL2SQL CREW
# # =====================================================
# @CrewBase
# class NL2SQLCrew:

#     # =================================================
#     # CLEAN TYPES
#     # =================================================
#     def clean_types(self, obj):
#         if isinstance(obj, Decimal):
#             return float(obj)
#         if isinstance(obj, (datetime, date)):
#             return obj.isoformat()
#         if isinstance(obj, list):
#             return [self.clean_types(x) for x in obj]
#         if isinstance(obj, dict):
#             return {k: self.clean_types(v) for k, v in obj.items()}
#         return obj


#     # ================== TOOLS ==================
#     @tool
#     def recover_schema_tool(self):
#         return Recover_JSON_Schema()

#     @tool
#     def generate_sql_tool(self):
#         return Generate_SQL_From_LLM()

#     @tool
#     def execute_sql_tool(self):
#         return Execute_MySQL_Query()

#     @tool
#     def interpretation_tool(self):
#         return InterpretationAgentTool()


#     # ================== AGENTS ==================
#     @agent
#     def schema_recovery_agent(self):
#         cfg = load_config("Recovery_Agent", "recovery_agent.yaml")["schema_recovery_agent"]
#         return Agent(config=cfg, tools=[self.recover_schema_tool()], verbose=True)

#     @agent
#     def sql_generation_agent(self):
#         cfg = load_config("Sql_Agent", "sql_agent.yaml")["sql_generation_agent"]
#         return Agent(config=cfg, tools=[self.generate_sql_tool()], verbose=True)

#     @agent
#     def sql_execution_agent(self):
#         cfg = load_config("Execution_Agent", "execution_agent.yaml")["sql_execution_agent"]
#         return Agent(config=cfg, tools=[self.execute_sql_tool()], verbose=True)

#     @agent
#     def interpretation_agent(self):
#         cfg = load_config("Interpretation_Agent", "interpretation_agent.yaml")["interpretation_agent"]
#         return Agent(config=cfg, tools=[self.interpretation_tool()], verbose=True)

#     @agent
#     def supervisor_agent(self):
#         cfg = load_config("Supervisor_Agent", "supervisor_agent.yaml")["supervisor_agent"]
#         return Agent(config=cfg, verbose=True)


#     # ================== TASK ==================
#     @task
#     def supervise_task(self):
#         task_cfg = load_config(
#             "Supervisor_Agent", "supervisor_agent.yaml"
#         )["supervisor_agent"]["tasks"]["supervise_task"]

#         return Task(
#             description=task_cfg["description"],
#             expected_output=task_cfg["expected_output"],
#             agent=self.supervisor_agent()
#         )


#     # ================== MEMORY ==================
#     def init_memory(self, session_id: str):
#         self.memory = DiskConversationMemory(session_id=session_id, max_turns=3)


#     # =====================================================
#     # ✅ FIX 1 — DO NOT STORE EMPTY RESULT
#     # =====================================================
#     def safe_add_turn(self, question: str, state: Dict):
#         try:
#             self.memory.add_turn(
#                 question=question,
#                 sql=state.get("sql"),
#                 result=None,
#                 interpretation=None
#             )
#         except Exception:
#             pass


#     def update_latest_turn(self, state: Dict):
#         last_turn = self.memory.latest_turn()
#         if last_turn:
#             last_turn.update({
#                 "sql": state.get("sql"),
#                 "result": self.clean_types(state.get("result")),
#                 "interpretation": self.clean_types(state.get("interpretation"))
#             })
#             data = self.memory.load()
#             data["turns"][-1] = last_turn
#             self.memory.save(data)


#     # ================== SUPERVISOR ==================
#     def ask_supervisor(self, state: Dict, question: str):

#         last_turn = self.memory.latest_turn()

#         last_turn_sql = last_turn.get("sql", "") if last_turn else ""

#         last_turn_result = last_turn.get("result") if last_turn else None
#         last_turn_interpretation = last_turn.get("interpretation") if last_turn else None

#         crew = Crew(
#             agents=[self.supervisor_agent()],
#             tasks=[self.supervise_task()],
#             verbose=True
#         )

#         result = crew.kickoff(inputs={

#             "query": question,
#             "schema_exists": state.get("schema") is not None,
#             "sql_exists": bool(last_turn_sql),

#             # =====================================================
#             # ✅ FIX 2 — execution detection
#             # =====================================================
#             "execution_done": last_turn_result is not None,

#             # =====================================================
#             # ✅ FIX 3 — interpretation detection (FROM MEMORY)
#             # =====================================================
#             "interpretation_done": last_turn_interpretation is not None,

#             "last_step": state.get("last_step"),
#             "last_error": state.get("last_error"),
#             "last_turn_exists": last_turn is not None,
#             "last_turn_question": last_turn.get("question") if last_turn else "",
#             "last_turn_sql": last_turn_sql,
#             "last_turn_result": json.dumps(self.clean_types(last_turn_result)) if last_turn else "null",
#             "last_turn_interpretation": json.dumps(self.clean_types(last_turn_interpretation)) if last_turn else "null"
#         })

#         return json.loads(result.raw)


#     # ================== EXECUTION ==================
#     def execute_step(self, step: str, state: Dict, question: str):

#         if step == "schema":
#             state["last_step"] = "schema"
#             state["schema"] = self.schema_recovery_agent().tools[0]._run(question)
#             self.memory.set_schema(state["schema"])

#         elif step == "sql":
#             state["last_step"] = "sql"
#             state["sql"] = self.sql_generation_agent().tools[0]._run(
#                 question,
#                 state.get("schema")
#             )
#             self.safe_add_turn(question, state)

#         elif step == "execution":
#             state["last_step"] = "execution"

#             result = self.sql_execution_agent().tools[0]._run(state.get("sql"))

#             state["result"] = self.clean_types(result)
#             state["interpretation"] = None

#             self.update_latest_turn(state)

#         elif step == "interpret":
#             state["last_step"] = "interpret"

#             state["interpretation"] = self.interpretation_agent().tools[0]._run(
#                 question=question,
#                 data=state.get("result") or []
#             )

#             self.update_latest_turn(state)


#     # ================== MAIN ==================
#     def run(self, question: str, session_id: str = "user_1"):
#         self.init_memory(session_id)
#         state = self.memory.load()

#         state = self.memory.load()  # load schema + turns from memory

#         # Only initialize state keys that are not in memory
#         state.setdefault("last_step", None)
#         state.setdefault("last_error", None)

#         for _ in range(10):

#             decision = self.ask_supervisor(state, question)
#             next_step = decision.get("next_step")

#             print("Supervisor decision:", decision)

#             if next_step == "done":
#                 last_turn = self.memory.latest_turn()
#                 return {
#                     "interpretation": last_turn.get("interpretation"),
#                     "result": last_turn.get("result")
#                 }

#             self.execute_step(next_step, state, question)

#         return {"status": "failed"}


 
# import json
# import yaml
# from pathlib import Path
# from typing import Dict
# from crewai import Agent, Task, Crew
# from crewai.project import CrewBase, agent, task, tool
# from decimal import Decimal
# from datetime import datetime, date
# from Agents.Rag_Agent.tools.rag_agent import PineconeSchemaRetriever  # new
# # from Agents.Recovery_Agent.tools.recovery_agent import Recover_JSON_Schema
# from Agents.Sql_Agent.tools.sql_agent import Generate_SQL_From_LLM
# from Agents.Execution_Agent.tools.execution_agent import Execute_Oracle_Query
# from Agents.Interpretation_Agent.tools.interpretation_agent import InterpretationAgentTool
# from disk_storage.storage import DiskConversationMemory
 
 
# # =====================================================
# # CONFIG LOADER
# # =====================================================
# def load_config(agent_folder: str, file_name: str) -> Dict:
#     path = Path(__file__).parent / agent_folder / "config" / file_name
#     with open(path, "r", encoding="utf-8") as f:
#         return yaml.safe_load(f)
# import re

# def normalize(text):
#     """Normalize query for exact-match comparison."""
#     if not text:
#         return ""
#     text = text.strip().lower()
#     text = re.sub(r'[^a-z0-9 ]', '', text)  # remove special chars
#     return text

 
 
# # =====================================================
# # NL2SQL CREW
# # =====================================================
# @CrewBase
# class NL2SQLCrew:
 
#     # =================================================
#     # CLEAN TYPES
#     # =================================================
#     def clean_types(self, obj):
#         if isinstance(obj, Decimal):
#             return float(obj)
#         if isinstance(obj, (datetime, date)):
#             return obj.isoformat()
#         if isinstance(obj, list):
#             return [self.clean_types(x) for x in obj]
#         if isinstance(obj, dict):
#             return {k: self.clean_types(v) for k, v in obj.items()}
#         return obj
 
 
#     # ================== TOOLS ==================
#     # @tool
#     # def recover_schema_tool(self):
#     #     return Recover_JSON_Schema()
#     @tool
#     def rag_schema_tool(self):
#         """RAG-based schema retrieval tool replacing recovery agent"""
#         return PineconeSchemaRetriever()
 
 
 
#     @tool
#     def generate_sql_tool(self):
#         return Generate_SQL_From_LLM()
 
#     @tool
#     def execute_sql_tool(self):
#         return Execute_Oracle_Query()
 
#     @tool
#     def interpretation_tool(self):
#         return InterpretationAgentTool()
 
 
#     # ================== AGENTS ==================
#     # @agent
#     # def schema_recovery_agent(self):
#     #     cfg = load_config("Recovery_Agent", "recovery_agent.yaml")["schema_recovery_agent"]
#     #     return Agent(config=cfg, tools=[self.recover_schema_tool()], verbose=True)
#     @agent
#     def schema_recovery_agent(self) -> Agent:
#         cfg = load_config("Rag_Agent", "rag_agent.yaml")["schema_recovery_agent"]
#         return Agent(config=cfg, tools=[self.rag_schema_tool()], verbose=True)
 
#     @agent
#     def sql_generation_agent(self):
#         cfg = load_config("Sql_Agent", "sql_agent.yaml")["sql_generation_agent"]
#         return Agent(config=cfg, tools=[self.generate_sql_tool()], verbose=True)
 
#     @agent
#     def sql_execution_agent(self):
#         cfg = load_config("Execution_Agent", "execution_agent.yaml")["sql_execution_agent"]
#         return Agent(config=cfg, tools=[self.execute_sql_tool()], verbose=True)
 
#     @agent
#     def interpretation_agent(self):
#         cfg = load_config("Interpretation_Agent", "interpretation_agent.yaml")["interpretation_agent"]
#         return Agent(config=cfg, tools=[self.interpretation_tool()], verbose=True)
 
#     @agent
#     def supervisor_agent(self):
#         cfg = load_config("Supervisor_Agent", "supervisor_agent.yaml")["supervisor_agent"]
#         return Agent(config=cfg, verbose=True)
 
 
#     # ================== TASK ==================
#     @task
#     def supervise_task(self):
#         task_cfg = load_config(
#             "Supervisor_Agent", "supervisor_agent.yaml"
#         )["supervisor_agent"]["tasks"]["supervise_task"]
 
#         return Task(
#             description=task_cfg["description"],
#             expected_output=task_cfg["expected_output"],
#             agent=self.supervisor_agent()
#         )
 
 
#     # ================== MEMORY ==================
#     def init_memory(self, session_id: str):
#         self.memory = DiskConversationMemory(session_id=session_id, max_turns=3)
 
 
#     # =====================================================
#     # ✅ FIX 1 — DO NOT STORE EMPTY RESULT
#     # =====================================================
#     def safe_add_turn(self, question: str, state: Dict):
#         try:
#             self.memory.add_turn(
#                 question=question,
#                 sql=state.get("sql"),
#                 result=None,
#                 interpretation=None
#             )
#         except Exception:
#             pass
 
 
#     def update_latest_turn(self, state: Dict):
#         last_turn = self.memory.latest_turn()
#         if last_turn:
#             last_turn.update({
#                 "sql": state.get("sql"),
#                 "result": self.clean_types(state.get("result")),
#                 "interpretation": self.clean_types(state.get("interpretation"))
               
#             })
#             data = self.memory.load()
#             data["turns"][-1] = last_turn
#             self.memory.save(data)

    
 
 
#     # ================== SUPERVISOR ==================
#     def ask_supervisor(self, state: Dict, question: str):
 
#         last_turn = self.memory.latest_turn()
 
#         last_turn_sql = last_turn.get("sql", "") if last_turn else ""
 
#         last_turn_result = last_turn.get("result") if last_turn else None
#         last_turn_interpretation = last_turn.get("interpretation") if last_turn else None
#         last_turn_question = last_turn.get("question") if last_turn else ""
#         normalized_query = normalize(question)
#         normalized_last_question = normalize(last_turn_question)

#         print("===== Supervisor Debug =====")
#         print("Current question:", question)
#         print("Last turn question:", last_turn_question)
#         print("Normalized current question:", normalized_query)
#         print("Normalized last question:", normalized_last_question)
#         print("Exact match:", normalized_query == normalized_last_question)
#         print("last_turn_exists:", last_turn is not None)
#         print("last_turn_result exists:", last_turn_result is not None)
#         print("interpretation_done:", last_turn_interpretation is not None)

 
#         crew = Crew(
#             agents=[self.supervisor_agent()],
#             tasks=[self.supervise_task()],
#             verbose=True
#         )
 
#         result = crew.kickoff(inputs={
 
#         "query": question,
#         "schema_exists": state.get("schema") is not None,
#         "sql_exists": bool(last_turn_sql),
 
#         # ✅ FIX — treat empty result as not executed
#         "execution_done": state.get("execution_done", False),
 
#         "interpretation_done": last_turn_interpretation is not None,
 
#         "last_step": state.get("last_step"),
#         "last_error": state.get("last_error"),
#         "last_turn_exists": last_turn is not None,
#         "last_turn_question": last_turn.get("question") if last_turn else "",
#         "last_turn_sql": last_turn_sql,
#         "last_turn_result": json.dumps(self.clean_types(last_turn_result)) if last_turn else "null",
#         "last_turn_interpretation": json.dumps(self.clean_types(last_turn_interpretation)) if last_turn else "null"
# })
#         return json.loads(result.raw)
 
 
#     # ================== EXECUTION ==================
#     def execute_step(self, step: str, state: Dict, question: str,decision: Dict = None):
 
#         if step == "schema":
#             state["last_step"] = "schema"
#             state["schema"] = self.schema_recovery_agent().tools[0]._run(question)
#             self.memory.set_schema(state["schema"])
 
#         elif step == "sql":
#             state["last_step"] = "sql"
#             state["sql"] = self.sql_generation_agent().tools[0]._run(
#                 question,
#                 state.get("schema")
#             )
#             self.safe_add_turn(question, state)
 
#         elif step == "execution":
#             state["last_step"] = "execution"

#             sql_query = state.get("sql")
#             if not sql_query:
#                 state["last_error"] = "SQL query missing"
#                 state["execution_done"] = False
#                 return

#             try:
#                 result = self.sql_execution_agent().tools[0]._run(sql_query)
#                 # Always mark execution done, even if result is empty
#                 state["result"] = self.clean_types(result)
#                 state["interpretation"] = None
#                 self.update_latest_turn(state)
#                 state["execution_done"] = True
#             except Exception as e:
#                 state["last_error"] = f"Execution failed: {e}"
#                 state["execution_done"] = False
 
#         elif step == "interpret":
#             state["last_step"] = "interpret"
 
#             last_turn = self.memory.latest_turn()
 
#             # Fetch previous result if supervisor flagged as follow-up
#             if last_turn and decision.get("is_follow_up") and not state.get("result"):
#                 result_data = last_turn.get("result", [])
#             else:
#                 result_data = state.get("result", [])
 
#             state["result"] = result_data
 
#             state["interpretation"] = self.interpretation_agent().tools[0]._run(
#                 question=question,
#                 data=result_data
#             )
 
#             self.update_latest_turn(state)
 
#             # ✅ Mark interpretation as done so supervisor stops looping
#             state["interpretation_done"] = True
        
 
#     # ================== MAIN ==================
#     def run(self, question: str, session_id: str = "user_1"):
#         self.init_memory(session_id)
#         state = self.memory.load()
 
#         # Initialize missing state keys
#         state.setdefault("last_step", None)
#         state.setdefault("last_error", None)
 
#         for _ in range(12):
#             decision = self.ask_supervisor(state, question)
#             next_step = decision.get("next_step")
 
#             print("Supervisor decision:", decision)
 
#             TERMINAL_STEPS = {"done", "greeting"}

#             if next_step in TERMINAL_STEPS:

#                 # Greeting → return immediately (NO state, NO memory, NO execute_step)
#                 if next_step == "greeting":
#                     return {
#                         "interpretation": {"message": decision.get("reason")},
#                         "result": None
#                     }

#                 # Normal done → fetch last turn
#                 last_turn = self.memory.latest_turn()
#                 return {
#                     "interpretation": last_turn.get("interpretation"),
#                     "result": last_turn.get("result")
#                 }
 
#             # ✅ FIX — Reset flags if a new SQL is being generated
#             if next_step == "sql":
#                 state["execution_done"] = False
#                 state["interpretation_done"] = False
 
#             # Always pass a safe decision dict
#             self.execute_step(next_step, state, question, decision=decision or {})
 
#         return {"status": "failed"}



 
# import json
# import yaml
# from pathlib import Path
# from typing import Dict
# from crewai import Agent, Task, Crew
# from crewai.project import CrewBase, agent, task, tool
# from decimal import Decimal
# from datetime import datetime, date
# from Agents.Rag_Agent.tools.rag_agent import PineconeSchemaRetriever
# from Agents.Sql_Agent.tools.sql_agent import Generate_SQL_From_LLM
# from Agents.Execution_Agent.tools.execution_agent import Execute_Oracle_Query
# from Agents.Interpretation_Agent.tools.interpretation_agent import InterpretationAgentTool
# from disk_storage.storage import DiskConversationMemory
# import re
 
# # =====================================================
# # CONFIG LOADER
# # =====================================================
# def load_config(agent_folder: str, file_name: str) -> Dict:
#     path = Path(__file__).parent / agent_folder / "config" / file_name
#     with open(path, "r", encoding="utf-8") as f:
#         return yaml.safe_load(f)
 
# def normalize(text):
#     """Normalize query for exact-match comparison."""
#     if not text:
#         return ""
#     text = text.strip().lower()
#     text = re.sub(r'[^a-z0-9 ]', '', text)  # remove special chars
#     return text
 
# # =====================================================
# # NL2SQL CREW
# # =====================================================
# @CrewBase
# class NL2SQLCrew:
 
#     # =================================================
#     # CLEAN TYPES
#     # =================================================
#     # ================== QUERY LOGGER ==================
#     def log_query(self, question: str, sql: str):
#         """Store question and SQL syntax into txt audit log"""
#         try:
#             log_file = "query_history.txt"

#             timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

#             with open(log_file, "a", encoding="utf-8") as f:
#                 f.write("====================================================\n")
#                 f.write(f"TIME : {timestamp}\n")
#                 f.write(f"QUESTION : {question}\n")
#                 f.write("SQL USED :\n")
#                 f.write(f"{sql}\n")
#                 f.write("====================================================\n\n")

#         except Exception as e:
#             print("Logging failed:", e)
#     def clean_types(self, obj):
#         if isinstance(obj, Decimal):
#             return float(obj)
#         if isinstance(obj, (datetime, date)):
#             return obj.isoformat()
#         if isinstance(obj, list):
#             return [self.clean_types(x) for x in obj]
#         if isinstance(obj, dict):
#             return {k: self.clean_types(v) for k, v in obj.items()}
#         return obj
 
#     # ================== TOOLS ==================
#     @tool
#     def rag_schema_tool(self):
#         """RAG-based schema retrieval tool replacing recovery agent"""
#         return PineconeSchemaRetriever()
 
#     @tool
#     def generate_sql_tool(self):
#         return Generate_SQL_From_LLM()
 
#     @tool
#     def execute_sql_tool(self):
#         return Execute_Oracle_Query()
 
#     @tool
#     def interpretation_tool(self):
#         return InterpretationAgentTool()
 
#     # ================== AGENTS ==================
#     @agent
#     def schema_recovery_agent(self) -> Agent:
#         cfg = load_config("Rag_Agent", "rag_agent.yaml")["schema_recovery_agent"]
#         return Agent(config=cfg, tools=[self.rag_schema_tool()], verbose=True)
 
#     @agent
#     def sql_generation_agent(self):
#         cfg = load_config("Sql_Agent", "sql_agent.yaml")["sql_generation_agent"]
#         return Agent(config=cfg, tools=[self.generate_sql_tool()], verbose=True)
 
#     @agent
#     def sql_execution_agent(self):
#         cfg = load_config("Execution_Agent", "execution_agent.yaml")["sql_execution_agent"]
#         return Agent(config=cfg, tools=[self.execute_sql_tool()], verbose=True)
 
#     @agent
#     def interpretation_agent(self):
#         cfg = load_config("Interpretation_Agent", "interpretation_agent.yaml")["interpretation_agent"]
#         return Agent(config=cfg, tools=[self.interpretation_tool()], verbose=True)
 
#     @agent
#     def supervisor_agent(self):
#         cfg = load_config("Supervisor_Agent", "supervisor_agent.yaml")["supervisor_agent"]
#         return Agent(config=cfg, verbose=True)
 
#     # ================== TASK ==================
#     @task
#     def supervise_task(self):
#         task_cfg = load_config(
#             "Supervisor_Agent", "supervisor_agent.yaml"
#         )["supervisor_agent"]["tasks"]["supervise_task"]
 
#         return Task(
#             description=task_cfg["description"],
#             expected_output=task_cfg["expected_output"],
#             agent=self.supervisor_agent()
#         )
 
#     # ================== MEMORY ==================
#     def init_memory(self, session_id: str):
#         self.memory = DiskConversationMemory(session_id=session_id, max_turns=3)
 
#     # ================== TURN MANAGEMENT ==================
#     def safe_add_turn(self, question: str, state: Dict):
#         """Add a turn only if SQL exists."""
#         sql_query = state.get("sql")
#         if sql_query:
#             try:
#                 self.memory.add_turn(
#                     question=question,
#                     sql=sql_query,
#                     result=None,
#                     interpretation=None
#                 )
#             except Exception:
#                 pass
 
#     def update_latest_turn(self, state: Dict):
#         last_turn = self.memory.latest_turn()
#         if last_turn:
#             last_turn.update({
#                 "sql": state.get("sql"),
#                 "result": self.clean_types(state.get("result")),
#                 "interpretation": self.clean_types(state.get("interpretation")),
#                 "execution_done": state.get("execution_done", False),
#             })
#             data = self.memory.load()
#             data["turns"][-1] = last_turn
#             self.memory.save(data)
 
#     # ================== SUPERVISOR ==================
#    # ================== SUPERVISOR ==================
#     def ask_supervisor(self, state: Dict, question: str):
#         last_turn = self.memory.latest_turn()
#         last_turn_sql = last_turn.get("sql", "") if last_turn else ""
#         last_turn_result = last_turn.get("result") if last_turn else None
#         last_turn_interpretation = last_turn.get("interpretation") if last_turn else None
#         last_turn_question = last_turn.get("question") if last_turn else ""

#         normalized_query = normalize(question)
#         normalized_last_question = normalize(last_turn_question)

#         print("===== Supervisor Debug =====")
#         print("Current question:", question)
#         print("Last turn question:", last_turn_question)
#         print("Normalized current question:", normalized_query)
#         print("Normalized last question:", normalized_last_question)
#         print("Exact match:", normalized_query == normalized_last_question)
#         print("execution_done:", state.get("execution_done"))
#         print("interpretation_done:", state.get("interpretation_done"))

#         crew = Crew(
#             agents=[self.supervisor_agent()],
#             tasks=[self.supervise_task()],
#             verbose=True
#         )

#         result = crew.kickoff(inputs={
#             "query": question,
#             "schema_exists": state.get("schema") is not None,
#             "sql_exists": bool(last_turn_sql),
#             "execution_done": state.get("execution_done", False),
#             "interpretation_done": state.get("interpretation_done", False),
#             "last_step": state.get("last_step"),
#             "last_error": state.get("last_error"),
#             "last_turn_exists": last_turn is not None,
#             "last_turn_question": last_turn_question,
#             "last_turn_sql": last_turn_sql,
#             "last_turn_result": json.dumps(self.clean_types(last_turn_result)) if last_turn else "null",
#             "last_turn_interpretation": json.dumps(self.clean_types(last_turn_interpretation)) if last_turn else "null"
#         })
#         return json.loads(result.raw)
 
#     # ================== EXECUTION ==================
#     def execute_step(self, step: str, state: Dict, question: str, decision: Dict = None):

#         if step == "schema":
#             state["last_step"] = "schema"
#             state["schema"] = self.schema_recovery_agent().tools[0]._run(question)
#             self.memory.set_schema(state["schema"])


#         elif step == "sql":
#             state["last_step"] = "sql"

#             generated_sql = self.sql_generation_agent().tools[0]._run(
#                 question,
#                 state.get("schema")
#             )

#             state["sql"] = generated_sql

#             if generated_sql and "ERROR" not in generated_sql:
#                 self.log_query(question, generated_sql)

#             self.safe_add_turn(question, state)

#             state["execution_done"] = False
#             state["interpretation_done"] = False
#             state["result"] = None


#         elif step == "execution":
#             state["last_step"] = "execution"

#             sql_query = state.get("sql")
#             if not sql_query:
#                 state["last_error"] = "SQL query missing"
#                 state["execution_done"] = False
#                 return

#             try:
#                 result = self.sql_execution_agent().tools[0]._run(sql_query)
#                 state["result"] = self.clean_types(result)
#                 state["execution_done"] = True
#                 state["interpretation_done"] = False
#                 self.update_latest_turn(state)

#             except Exception as e:
#                 state["last_error"] = f"Execution failed: {e}"
#                 state["execution_done"] = False


#         elif step == "interpret":
#             state["last_step"] = "interpret"

#             # prevent repeated interpretation
#             if state.get("interpretation_done"):
#                 return

#             last_turn = self.memory.latest_turn()

#             if last_turn and decision.get("is_follow_up") and not state.get("result"):
#                 result_data = last_turn.get("result", [])
#             else:
#                 result_data = state.get("result", [])

#             state["result"] = result_data

#             state["interpretation"] = self.interpretation_agent().tools[0]._run(
#                 question=question,
#                 data=result_data
#             )

#             state["interpretation_done"] = True
#             self.update_latest_turn(state)
    
#     # ================== MAIN ==================
#     def run(self, question: str, session_id: str = "user_1"):
#         self.init_memory(session_id)
#         state = self.memory.load()

#         state.setdefault("last_step", None)
#         state.setdefault("last_error", None)
#         state.setdefault("execution_done", False)
#         state.setdefault("interpretation_done", False)
#         state.setdefault("result", None)

#         last_turn = self.memory.latest_turn()
#         if last_turn:
#             state["sql"] = last_turn.get("sql")
#             state["result"] = last_turn.get("result")
#             state["interpretation"] = last_turn.get("interpretation")
#             state["execution_done"] = last_turn.get("execution_done", False)
#             state["interpretation_done"] = last_turn.get("interpretation") is not None

#         # 🔁 loop
#         for _ in range(8):

#             decision = self.ask_supervisor(state, question)
#             next_step = decision.get("next_step")
#             print("Supervisor decision:", decision)

#             # ===== TERMINAL STATES =====
#             if next_step in {"done", "greeting"}:
#                 last_turn = self.memory.latest_turn()
#                 return {
#                     "interpretation": last_turn.get("interpretation"),
#                     "result": last_turn.get("result")
#                 }

#             # execute step
#             self.execute_step(next_step, state, question, decision=decision or {})

#             # 🔥 AUTO SUCCESS EXIT (critical fix)
#             if state.get("interpretation_done") and state.get("result") is not None:
#                 last_turn = self.memory.latest_turn()
#                 return {
#                     "interpretation": last_turn.get("interpretation"),
#                     "result": last_turn.get("result")
#                 }

#         # if really failed
#         return {
#             "status": "failed",
#             "question": question,
#             "last_step": state.get("last_step"),
#             "last_error": state.get("last_error"),
#             # "schema": state.get("schema"),
#             "sql": state.get("sql"),
#             "result": state.get("result"),
#             "interpretation": state.get("interpretation"),
#             "execution_done": state.get("execution_done"),
#             "interpretation_done": state.get("interpretation_done"),
#         }





# # =====================================================
# # IMPORTS
# # =====================================================

# import json
# import yaml
# import re

# from pathlib import Path
# from typing import Dict
# from decimal import Decimal
# from datetime import datetime, date

# from crewai import Agent, Task, Crew
# from crewai.project import CrewBase, agent, task, tool

# from Agents.Rag_Agent.tools.rag_agent import PineconeSchemaRetriever
# from Agents.Sql_Agent.tools.sql_agent import Generate_SQL_From_LLM
# from Agents.Execution_Agent.tools.execution_agent import Execute_Oracle_Query
# from Agents.Interpretation_Agent.tools.interpretation_agent import InterpretationAgentTool

# from disk_storage.storage import DiskConversationMemory


# # =====================================================
# # CONFIG LOADER
# # =====================================================

# def load_config(agent_folder: str, file_name: str) -> Dict:
#     path = Path(__file__).parent / agent_folder / "config" / file_name
#     with open(path, "r", encoding="utf-8") as f:
#         return yaml.safe_load(f)


# def normalize(text: str) -> str:
#     """Normalize query for exact-match comparison."""
#     if not text:
#         return ""
#     text = text.strip().lower()
#     text = re.sub(r'[^a-z0-9 ]', '', text)
#     return text


# # =====================================================
# # NL2SQL CREW
# # =====================================================

# @CrewBase
# class NL2SQLCrew:

#     # =================================================
#     # LOGGING
#     # =================================================

#     def log_query(self, question: str, sql: str):
#         """Store question and SQL into audit log"""
#         try:
#             log_file = "query_history.txt"
#             timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

#             with open(log_file, "a", encoding="utf-8") as f:
#                 f.write("=" * 52 + "\n")
#                 f.write(f"TIME : {timestamp}\n")
#                 f.write(f"QUESTION : {question}\n")
#                 f.write("SQL USED :\n")
#                 f.write(f"{sql}\n")
#                 f.write("=" * 52 + "\n\n")

#         except Exception as e:
#             print("Logging failed:", e)

#     # =================================================
#     # TYPE CLEANER
#     # =================================================

#     def clean_types(self, obj):
#         if isinstance(obj, Decimal):
#             return float(obj)

#         if isinstance(obj, (datetime, date)):
#             return obj.isoformat()

#         if isinstance(obj, list):
#             return [self.clean_types(x) for x in obj]

#         if isinstance(obj, dict):
#             return {k: self.clean_types(v) for k, v in obj.items()}

#         return obj

#     # =================================================
#     # TOOLS
#     # =================================================

#     @tool
#     def rag_schema_tool(self):
#         """RAG-based schema retrieval"""
#         return PineconeSchemaRetriever()

#     @tool
#     def generate_sql_tool(self):
#         return Generate_SQL_From_LLM()

#     @tool
#     def execute_sql_tool(self):
#         return Execute_Oracle_Query()

#     @tool
#     def interpretation_tool(self):
#         return InterpretationAgentTool()

#     # =================================================
#     # AGENTS
#     # =================================================

#     @agent
#     def schema_recovery_agent(self) -> Agent:
#         cfg = load_config("Rag_Agent", "rag_agent.yaml")["schema_recovery_agent"]
#         return Agent(config=cfg, tools=[self.rag_schema_tool()], verbose=True)

#     @agent
#     def sql_generation_agent(self):
#         cfg = load_config("Sql_Agent", "sql_agent.yaml")["sql_generation_agent"]
#         return Agent(config=cfg, tools=[self.generate_sql_tool()], verbose=True)

#     @agent
#     def sql_execution_agent(self):
#         cfg = load_config("Execution_Agent", "execution_agent.yaml")["sql_execution_agent"]
#         return Agent(config=cfg, tools=[self.execute_sql_tool()], verbose=True)

#     @agent
#     def interpretation_agent(self):
#         cfg = load_config("Interpretation_Agent", "interpretation_agent.yaml")["interpretation_agent"]
#         return Agent(config=cfg, tools=[self.interpretation_tool()], verbose=True)

#     @agent
#     def supervisor_agent(self):
#         cfg = load_config("Supervisor_Agent", "supervisor_agent.yaml")["supervisor_agent"]
#         return Agent(config=cfg, verbose=True)

#     # =================================================
#     # TASKS
#     # =================================================

#     @task
#     def supervise_task(self):
#         task_cfg = load_config(
#             "Supervisor_Agent",
#             "supervisor_agent.yaml"
#         )["supervisor_agent"]["tasks"]["supervise_task"]

#         return Task(
#             description=task_cfg["description"],
#             expected_output=task_cfg["expected_output"],
#             agent=self.supervisor_agent()
#         )

#     # =================================================
#     # MEMORY MANAGEMENT
#     # =================================================

#     def init_memory(self, session_id: str):
#         self.memory = DiskConversationMemory(
#             session_id=session_id,
#             max_turns=3
#         )

#     def safe_add_turn(self, question: str, state: Dict):
#         """Add a turn only if SQL exists."""
#         sql_query = state.get("sql")
#         if sql_query:
#             try:
#                 self.memory.add_turn(
#                     question=question,
#                     sql=sql_query,
#                     result=None,
#                     interpretation=None
#                 )
#             except Exception:
#                 pass

#     def update_latest_turn(self, state: Dict):
#         last_turn = self.memory.latest_turn()
#         if not last_turn:
#             return

#         last_turn.update({
#             "sql": state.get("sql"),
#             "result": self.clean_types(state.get("result")),
#             "interpretation": self.clean_types(state.get("interpretation")),
#             "execution_done": state.get("execution_done", False),
#         })

#         data = self.memory.load()
#         data["turns"][-1] = last_turn
#         self.memory.save(data)

#     # =================================================
#     # SUPERVISOR
#     # =================================================

#     def ask_supervisor(self, state: Dict, question: str):

#         last_turn = self.memory.latest_turn()

#         last_turn_sql = last_turn.get("sql", "") if last_turn else ""
#         last_turn_result = last_turn.get("result") if last_turn else None
#         last_turn_interpretation = last_turn.get("interpretation") if last_turn else None
#         last_turn_question = last_turn.get("question") if last_turn else ""

#         print("===== Supervisor Debug =====")
#         print("Current question:", question)
#         print("Last turn question:", last_turn_question)
#         print("Exact match:", normalize(question) == normalize(last_turn_question))
#         print("execution_done:", state.get("execution_done"))
#         print("interpretation_done:", state.get("interpretation_done"))

#         crew = Crew(
#             agents=[self.supervisor_agent()],
#             tasks=[self.supervise_task()],
#             verbose=True
#         )

#         result = crew.kickoff(inputs={
#             "query": question,
#             "schema_exists": state.get("schema") is not None,
#             "sql_exists": bool(last_turn_sql),
#             "execution_done": state.get("execution_done", False),
#             "interpretation_done": state.get("interpretation_done", False),
#             "last_step": state.get("last_step"),
#             "last_error": state.get("last_error"),
#             "last_turn_exists": last_turn is not None,
#             "last_turn_question": last_turn_question,
#             "last_turn_sql": last_turn_sql,
#             "last_turn_result": json.dumps(self.clean_types(last_turn_result)) if last_turn else "null",
#             "last_turn_interpretation": json.dumps(self.clean_types(last_turn_interpretation)) if last_turn else "null"
#         })

#         return json.loads(result.raw)

#     # =================================================
#     # STEP EXECUTION
#     # =================================================

#     def execute_step(self, step: str, state: Dict, question: str, decision: Dict = None):

#         if step == "schema":
#             state["last_step"] = "schema"
#             state["schema"] = self.schema_recovery_agent().tools[0]._run(question)
#             self.memory.set_schema(state["schema"])

#         elif step == "sql":
#             state["last_step"] = "sql"
#             generated_sql = self.sql_generation_agent().tools[0]._run(
#                 question,
#                 state.get("schema")
#             )

#             state["sql"] = generated_sql

#             if generated_sql and "ERROR" not in generated_sql:
#                 self.log_query(question, generated_sql)
#                 self.safe_add_turn(question, state)

#             state.update({
#                 "execution_done": False,
#                 "interpretation_done": False,
#                 "result": None
#             })

#         elif step == "execution":
#             state["last_step"] = "execution"
#             sql_query = state.get("sql")

#             if not sql_query:
#                 state["last_error"] = "SQL query missing"
#                 state["execution_done"] = False
#                 return

#             try:
#                 result = self.sql_execution_agent().tools[0]._run(sql_query)
#                 state["result"] = self.clean_types(result)
#                 state["execution_done"] = True
#                 state["interpretation_done"] = False
#                 self.update_latest_turn(state)

#             except Exception as e:
#                 state["last_error"] = f"Execution failed: {e}"
#                 state["execution_done"] = False

#         elif step == "interpret":

#             if state.get("interpretation_done"):
#                 return

#             state["last_step"] = "interpret"

#             last_turn = self.memory.latest_turn()

#             if last_turn and decision.get("is_follow_up") and not state.get("result"):
#                 result_data = last_turn.get("result", [])
#             else:
#                 result_data = state.get("result", [])

#             state["result"] = result_data

#             state["interpretation"] = self.interpretation_agent().tools[0]._run(
#                 question=question,
#                 data=result_data
#             )

#             state["interpretation_done"] = True
#             self.update_latest_turn(state)

#     # =================================================
#     # MAIN ENTRY
#     # =================================================

#     def run(self, question: str, session_id: str = "user_1"):

#         self.init_memory(session_id)
#         state = self.memory.load()

#         state.setdefault("last_step", None)
#         state.setdefault("last_error", None)
#         state.setdefault("execution_done", False)
#         state.setdefault("interpretation_done", False)
#         state.setdefault("result", None)

#         last_turn = self.memory.latest_turn()
#         if last_turn:
#             state.update({
#                 "sql": last_turn.get("sql"),
#                 "result": last_turn.get("result"),
#                 "interpretation": last_turn.get("interpretation"),
#                 "execution_done": last_turn.get("execution_done", False),
#                 "interpretation_done": last_turn.get("interpretation") is not None
#             })

#         # 🔁 Supervisor Loop
#         for _ in range(8):

#             decision = self.ask_supervisor(state, question)
#             next_step = decision.get("next_step")

#             print("Supervisor decision:", decision)

#             # Terminal states
#             if next_step in {"done", "greeting"}:
#                 last_turn = self.memory.latest_turn()
#                 return {
#                     "interpretation": last_turn.get("interpretation"),
#                     "result": last_turn.get("result")
#                 }

#             # Execute next step
#             self.execute_step(next_step, state, question, decision=decision or {})

#             # Auto success exit
#             if state.get("interpretation_done") and state.get("result") is not None:
#                 last_turn = self.memory.latest_turn()
#                 return {
#                     "interpretation": last_turn.get("interpretation"),
#                     "result": last_turn.get("result")
#                 }

#         # Failure fallback
#         return {
#             "status": "failed",
#             "question": question,
#             "last_step": state.get("last_step"),
#             "last_error": state.get("last_error"),
#             "sql": state.get("sql"),
#             "result": state.get("result"),
#             "interpretation": state.get("interpretation"),
#             "execution_done": state.get("execution_done"),
#             "interpretation_done": state.get("interpretation_done"),
#         }



# =====================================================
# IMPORTS
# =====================================================

# import json
# import yaml
# import re

# from pathlib import Path
# from typing import Dict
# from decimal import Decimal
# from datetime import datetime, date

# from crewai import Agent, Task, Crew
# from crewai.project import CrewBase, agent, task, tool

# from Agents.Rag_Agent.tools.rag_agent import PineconeSchemaRetriever
# from Agents.Sql_Agent.tools.sql_agent import Generate_SQL_From_LLM
# from Agents.Execution_Agent.tools.execution_agent import Execute_MySQL_Query
# from Agents.Interpretation_Agent.tools.interpretation_agent import InterpretationAgentTool

# from disk_storage.storage import DiskConversationMemory


# # =====================================================
# # CONFIG LOADER
# # =====================================================

# def load_config(agent_folder: str, file_name: str) -> Dict:
#     path = Path(__file__).parent / agent_folder / "config" / file_name
#     with open(path, "r", encoding="utf-8") as f:
#         return yaml.safe_load(f)


# def normalize(text: str) -> str:
#     if not text:
#         return ""
#     text = text.strip().lower()
#     text = re.sub(r'[^a-z0-9 ]', '', text)
#     return text


# # =====================================================
# # NL2SQL CREW
# # =====================================================

# @CrewBase
# class NL2SQLCrew:

#     # =================================================
#     # LOGGING
#     # =================================================

#     def log_query(self, question: str, sql: str):
#         try:
#             log_file = "query_history.txt"
#             timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

#             with open(log_file, "a", encoding="utf-8") as f:
#                 f.write("=" * 52 + "\n")
#                 f.write(f"TIME : {timestamp}\n")
#                 f.write(f"QUESTION : {question}\n")
#                 f.write("SQL USED :\n")
#                 f.write(f"{sql}\n")
#                 f.write("=" * 52 + "\n\n")

#         except Exception as e:
#             print("Logging failed:", e)

#     # =================================================
#     # TYPE CLEANER
#     # =================================================

#     def clean_types(self, obj):
#         if isinstance(obj, Decimal):
#             return float(obj)

#         if isinstance(obj, (datetime, date)):
#             return obj.isoformat()

#         if isinstance(obj, list):
#             return [self.clean_types(x) for x in obj]

#         if isinstance(obj, dict):
#             return {k: self.clean_types(v) for k, v in obj.items()}

#         return obj

#     # =================================================
#     # TOOLS
#     # =================================================

#     @tool
#     def rag_schema_tool(self):
#         return PineconeSchemaRetriever()

#     @tool
#     def generate_sql_tool(self):
#         return Generate_SQL_From_LLM()

#     @tool
#     def execute_sql_tool(self):
#         return Execute_MySQL_Query()

#     @tool
#     def interpretation_tool(self):
#         return InterpretationAgentTool()

#     # =================================================
#     # AGENTS
#     # =================================================

#     @agent
#     def schema_recovery_agent(self) -> Agent:
#         cfg = load_config("Rag_Agent", "rag_agent.yaml")["schema_recovery_agent"]
#         return Agent(config=cfg, tools=[self.rag_schema_tool()], verbose=True)

#     @agent
#     def sql_generation_agent(self):
#         cfg = load_config("Sql_Agent", "sql_agent.yaml")["sql_generation_agent"]
#         return Agent(config=cfg, tools=[self.generate_sql_tool()], verbose=True)

#     @agent
#     def sql_execution_agent(self):
#         cfg = load_config("Execution_Agent", "execution_agent.yaml")["sql_execution_agent"]
#         return Agent(config=cfg, tools=[self.execute_sql_tool()], verbose=True)

#     @agent
#     def interpretation_agent(self):
#         cfg = load_config("Interpretation_Agent", "interpretation_agent.yaml")["interpretation_agent"]
#         return Agent(config=cfg, tools=[self.interpretation_tool()], verbose=True)

#     @agent
#     def supervisor_agent(self):
#         cfg = load_config("Supervisor_Agent", "supervisor_agent.yaml")["supervisor_agent"]
#         return Agent(config=cfg, verbose=True)

#     # =================================================
#     # TASKS
#     # =================================================

#     @task
#     def supervise_task(self):
#         task_cfg = load_config(
#             "Supervisor_Agent",
#             "supervisor_agent.yaml"
#         )["supervisor_agent"]["tasks"]["supervise_task"]

#         return Task(
#             description=task_cfg["description"],
#             expected_output=task_cfg["expected_output"],
#             agent=self.supervisor_agent()
#         )

#     # =================================================
#     # MEMORY MANAGEMENT
#     # =================================================

#     def init_memory(self, session_id: str):
#         self.memory = DiskConversationMemory(
#             session_id=session_id,
#             max_turns=3
#         )

#     def safe_add_turn(self, question: str, state: Dict):
#         sql_query = state.get("sql")
#         if sql_query:
#             try:
#                 self.memory.add_turn(
#                     question=question,
#                     sql=sql_query,
#                     result=None,
#                     interpretation=None
#                 )
#             except Exception:
#                 pass

#     def update_latest_turn(self, state: Dict):
#         last_turn = self.memory.latest_turn()
#         if not last_turn:
#             return

#         last_turn.update({
#             "sql": state.get("sql"),
#             "result": self.clean_types(state.get("result")),
#             "interpretation": self.clean_types(state.get("interpretation")),
#             "execution_done": state.get("execution_done", False),
#         })

#         data = self.memory.load()
#         data["turns"][-1] = last_turn
#         self.memory.save(data)

#     # =================================================
#     # SUPERVISOR
#     # =================================================

#     def ask_supervisor(self, state: Dict, question: str):

#         last_turn = self.memory.latest_turn()

#         last_turn_sql = last_turn.get("sql", "") if last_turn else ""
#         last_turn_result = last_turn.get("result") if last_turn else None
#         last_turn_interpretation = last_turn.get("interpretation") if last_turn else None
#         last_turn_question = last_turn.get("question") if last_turn else ""

#         crew = Crew(
#             agents=[self.supervisor_agent()],
#             tasks=[self.supervise_task()],
#             verbose=True
#         )

#         result = crew.kickoff(inputs={
#             "query": question,
#             "schema_exists": state.get("schema") is not None,
#             "sql_exists": bool(last_turn_sql),
#            "execution_done": state.get("execution_done", False),
#             "interpretation_done": state.get("interpretation_done", False),
#             "last_step": state.get("last_step"),
#             "last_error": state.get("last_error"),
#             "last_turn_exists": last_turn is not None,
#             "last_turn_question": last_turn_question,
#             "last_turn_sql": last_turn_sql,
#             "last_turn_result": json.dumps(self.clean_types(last_turn_result)) if last_turn else "null",
#             "last_turn_interpretation": json.dumps(self.clean_types(last_turn_interpretation)) if last_turn else "null"
#         })

#         return json.loads(result.raw)

#     # =================================================
#     # STEP EXECUTION
#     # =================================================

#     def execute_step(self, step: str, state: Dict, question: str, decision: Dict = None):

#         if step == "schema":
#             state["last_step"] = "schema"
#             state["schema"] = self.schema_recovery_agent().tools[0]._run(question)
#             self.memory.set_schema(state["schema"])

#         elif step == "sql":
#             state["last_step"] = "sql"
#             generated_sql = self.sql_generation_agent().tools[0]._run(
#                 question,
#                 state.get("schema")
#             )

#             state["sql"] = generated_sql

#             if generated_sql and "ERROR" not in generated_sql:
#                 self.log_query(question, generated_sql)
#                 self.safe_add_turn(question, state)

#             state.update({
#                 "execution_done": False,
#                 "interpretation_done": False,
#                 "result": None
#             })

#         elif step == "execution":
#             state["last_step"] = "execution"
#             sql_query = state.get("sql")

#             if not sql_query:
#                 state["last_error"] = "SQL query missing"
#                 return

#             result = self.sql_execution_agent().tools[0]._run(sql_query)
#             state["result"] = self.clean_types(result)
#             state["execution_done"] = True
#             state["interpretation_done"] = False
#             self.update_latest_turn(state)

#         elif step == "interpret":

#             state["last_step"] = "interpret"

#             last_turn = self.memory.latest_turn()

#             if last_turn and decision.get("is_follow_up"):
#                 result_data = last_turn.get("result", [])
#             else:
#                 result_data = state.get("result", [])

#             state["result"] = result_data

#             state["interpretation"] = self.interpretation_agent().tools[0]._run(
#                 question=question,
#                 data=result_data
#             )

#             state["interpretation_done"] = True
#             self.update_latest_turn(state)

#     # =================================================
#     # MAIN ENTRY
#     # =================================================

#     def run(self, question: str, session_id: str = "user_1"):

#         self.init_memory(session_id)
#         state = self.memory.load()

#         # 🔥 CLEAN STATE — DO NOT RESTORE EXECUTION FLAGS
#         state["last_step"] = None
#         state["last_error"] = None
#         state["sql"] = None
#         state["result"] = None
#         state["interpretation"] = None
#         state["execution_done"] = False
#         state["interpretation_done"] = False

#         for _ in range(4):

#             decision = self.ask_supervisor(state, question)
#             next_step = decision.get("next_step")

#             if next_step in {"done", "greeting"}:
#                 last_turn = self.memory.latest_turn()
#                 return {
#                     "interpretation": last_turn.get("interpretation"),
#                     "result": last_turn.get("result")
#                 }

#             self.execute_step(next_step, state, question, decision=decision or {})

#             if state.get("interpretation_done") and state.get("result") is not None:
#                 last_turn = self.memory.latest_turn()
#                 return {
#                     "interpretation": last_turn.get("interpretation"),
#                     "result": last_turn.get("result")
#                 }

#         return {
#             "status": "failed",
#             "question": question,
#             "last_step": state.get("last_step"),
#             "last_error": state.get("last_error"),
#         }

import json
import yaml
import re

from pathlib import Path
from typing import Dict
from decimal import Decimal
from datetime import datetime, date

from crewai import Agent, Task, Crew
from crewai.project import CrewBase, agent, task, tool

from Agents.Rag_Agent.tools.rag_agent import PineconeSchemaRetriever
from Agents.Sql_Agent.tools.sql_agent import Generate_SQL_From_LLM
from Agents.Execution_Agent.tools.execution_agent import Execute_MySQL_Query
from Agents.Interpretation_Agent.tools.interpretation_agent import InterpretationAgentTool
from Agents.Column_Summarization_Agent.tools.column_summarization_tool import Column_Summarization_Agent

from disk_storage.storage import DiskConversationMemory


# =====================================================
# CONFIG LOADER
# =====================================================

def load_config(agent_folder: str, file_name: str) -> Dict:
    path = Path(__file__).parent / agent_folder / "config" / file_name
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def normalize(text: str) -> str:
    if not text:
        return ""
    text = text.strip().lower()
    text = re.sub(r'[^a-z0-9 ]', '', text)
    return text


# =====================================================
# NL2SQL CREW
# =====================================================

@CrewBase
class NL2SQLCrew:

    # =================================================
    # LOGGING
    # =================================================

    def log_query(self, question: str, sql: str):
        try:
            log_file = "query_history.txt"
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            with open(log_file, "a", encoding="utf-8") as f:
                f.write("=" * 52 + "\n")
                f.write(f"TIME : {timestamp}\n")
                f.write(f"QUESTION : {question}\n")
                f.write("SQL USED :\n")
                f.write(f"{sql}\n")
                f.write("=" * 52 + "\n\n")

        except Exception as e:
            print("Logging failed:", e)

    # =================================================
    # TYPE CLEANER
    # =================================================

    def clean_types(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)

        if isinstance(obj, (datetime, date)):
            return obj.isoformat()

        if isinstance(obj, list):
            return [self.clean_types(x) for x in obj]

        if isinstance(obj, dict):
            return {k: self.clean_types(v) for k, v in obj.items()}

        return obj

    # =================================================
    # TOOLS
    # =================================================

    @tool
    def rag_schema_tool(self):
        return PineconeSchemaRetriever()

    @tool
    def generate_sql_tool(self):
        return Generate_SQL_From_LLM()

    @tool
    def execute_sql_tool(self):
        return Execute_MySQL_Query()

    @tool
    def interpretation_tool(self):
        return InterpretationAgentTool()

    @tool
    def column_summarization_tool(self):
        return Column_Summarization_Agent()

    # =================================================
    # AGENTS
    # =================================================

    @agent
    def schema_recovery_agent(self) -> Agent:
        cfg = load_config("Rag_Agent", "rag_agent.yaml")["schema_recovery_agent"]
        return Agent(config=cfg, tools=[self.rag_schema_tool()], verbose=True)

    @agent
    def column_summarization_agent(self):
        cfg = load_config(
            "Column_Summarization_Agent",
            "column_summarization_agent.yaml"
        )["column_summarization_agent"]

        return Agent(
            config=cfg,
            tools=[self.column_summarization_tool()],
            verbose=True
        )

    @agent
    def sql_generation_agent(self):
        cfg = load_config("Sql_Agent", "sql_agent.yaml")["sql_generation_agent"]
        return Agent(config=cfg, tools=[self.generate_sql_tool()], verbose=True)

    @agent
    def sql_execution_agent(self):
        cfg = load_config("Execution_Agent", "execution_agent.yaml")["sql_execution_agent"]
        return Agent(config=cfg, tools=[self.execute_sql_tool()], verbose=True)

    @agent
    def interpretation_agent(self):
        cfg = load_config("Interpretation_Agent", "interpretation_agent.yaml")["interpretation_agent"]
        return Agent(config=cfg, tools=[self.interpretation_tool()], verbose=True)

    @agent
    def supervisor_agent(self):
        cfg = load_config("Supervisor_Agent", "supervisor_agent.yaml")["supervisor_agent"]
        return Agent(config=cfg, verbose=True)

    # =================================================
    # TASKS
    # =================================================

    @task
    def supervise_task(self):
        task_cfg = load_config(
            "Supervisor_Agent",
            "supervisor_agent.yaml"
        )["supervisor_agent"]["tasks"]["supervise_task"]

        return Task(
            description=task_cfg["description"],
            expected_output=task_cfg["expected_output"],
            agent=self.supervisor_agent()
        )

    # =================================================
    # MEMORY MANAGEMENT
    # =================================================

    def init_memory(self, session_id: str):
        self.memory = DiskConversationMemory(
            session_id=session_id,
            max_turns=3
        )

    # =================================================
    # SUPERVISOR CALL
    # =================================================
    def ask_supervisor(self, state: Dict, question: str):
        last_turn = self.memory.latest_turn()

        crew = Crew(
            agents=[self.supervisor_agent()],
            tasks=[self.supervise_task()],
            verbose=True
        )

        result = crew.kickoff(inputs={
            "query": question,
            "schema_exists": state.get("schema") is not None,
            "schema_score": state.get("schema_score") or 0,
            "sql_exists": state.get("sql") is not None,
            "last_turn_result": last_turn.get("result") if last_turn else None,
            "last_turn_interpretation": last_turn.get("interpretation") if last_turn else None,
            "last_step": state.get("last_step"),
            "last_error": state.get("last_error"),
            "last_turn_exists": last_turn is not None,
            "last_turn_question": last_turn.get("question") if last_turn else "",
            "last_turn_sql": last_turn.get("sql") if last_turn else "",
            "execution_done": state.get("last_step") == "execution",
            "interpretation_done": state.get("last_step") == "interpret"
        })
        return json.loads(result.raw)

    # =================================================
    # STEP EXECUTION
    # =================================================

    def execute_step(self, step: str, state: Dict, question: str, decision: Dict = None):

        if step == "schema":
            state["last_step"] = "schema"
            state["schema"] = self.schema_recovery_agent().tools[0]._run(question)

            matches = state["schema"].get("matches", [])
            if matches:
                top_score = matches[0].get("score", 0.0)
                state["schema_score"] = top_score
            else:
                state["schema_score"] = 0.0

            # ✅ Persist schema to memory
            self.memory.set_schema(state["schema"])

        elif step == "column_summarization":
            state["last_step"] = "column_summarization"

            summary = self.column_summarization_agent().tools[0]._run(
                query=question,
                schema_json=state.get("schema")
            )

            state["clarification_message"] = summary
            state["waiting_for_clarification"] = True

        elif step == "sql":
            state["last_step"] = "sql"
            state["sql"] = self.sql_generation_agent().tools[0]._run(
                question,
                state.get("schema")
            )

        elif step == "execution":
            state["last_step"] = "execution"
            result = self.sql_execution_agent().tools[0]._run(state.get("sql"))
            state["result"] = self.clean_types(result)

           

        elif step == "interpret":
            state["last_step"] = "interpret"

            last_turn = self.memory.latest_turn()

            # Prefer current result; fallback to last turn result
            if state.get("result"):
                data_to_interpret = state["result"]
            elif last_turn:
                data_to_interpret = last_turn.get("result") or \
                                    last_turn.get("interpretation", {}).get("data", [])
            else:
                data_to_interpret = []

            state["interpretation"] = self.interpretation_agent().tools[0]._run(
                question=question,
                data=data_to_interpret
            )
    # =================================================
    # MAIN ENTRY
    # # =================================================
# MAIN ENTRY
# =================================================

    def run(self, question: str, session_id: str = "user_1"):
        self.init_memory(session_id)

        # ----------------------------------
        # Load persisted memory
        # ----------------------------------
        memory_data = self.memory.load()
        persisted_schema = memory_data.get("schema")

        state = {
            "schema": persisted_schema,
            "schema_score": 100 if persisted_schema else None,
            "sql": None,
            "result": None,
            "interpretation": None,
            "last_step": None,
            "last_error": None,
            "waiting_for_clarification": False,
            "clarification_message": None
        }

        # ----------------------------------
        # Main supervisor loop
        # ----------------------------------
        for _ in range(6):
            decision = self.ask_supervisor(state, question)
            next_step = decision.get("next_step")
            is_follow_up = decision.get("is_follow_up", False)

            # ----------------------------------
            # Greeting / Non-DB queries
            # ----------------------------------
            if next_step == "greeting":
                return {
                    "interpretation": decision.get("reason"),
                    "result": None
                }

            # ----------------------------------
            # Follow-up questions (use previous result)
            # ----------------------------------
            if is_follow_up and next_step == "interpret":
                self.execute_step("interpret", state, question, decision)
                
                # Populate result from interpretation if empty
                if not state.get("result"):
                    last_turn = self.memory.latest_turn()
                    if last_turn and last_turn.get("interpretation"):
                        state["result"] = last_turn["interpretation"].get("data", [])

                return {
                    "interpretation": state.get("interpretation"),
                    "result": state.get("result")
    }
            # ----------------------------------
            # Handle continuation after schema approval
            # ----------------------------------
            # ----------------------------------
# Handle follow-ups properly
# ----------------------------------

# 1️⃣ Continuation (schema approved → go to SQL)
            if is_follow_up and next_step == "sql":
                last_turn = self.memory.latest_turn()
                if last_turn and last_turn.get("question"):
                    question = last_turn.get("question")

            # 2️⃣ Rejection (restart from schema using previous valid question)
            if is_follow_up and next_step == "schema":
                last_turn = self.memory.latest_turn()
                if last_turn and last_turn.get("question"):
                    question = last_turn.get("question")
            # Pipeline completed
            # ----------------------------------
            if next_step == "done":
                return {
                    "interpretation": state.get("interpretation"),
                    "result": state.get("result")
                }

            # ----------------------------------
            # Execute next step (schema, SQL, execution, interpretation)
            # ----------------------------------
            self.execute_step(next_step, state, question, decision)

            # ----------------------------------
            # Stop if clarification is needed
            # ----------------------------------
            if state.get("waiting_for_clarification"):
                self.memory.add_turn(
                    question=question,
                    sql=None,
                    result=None,
                    interpretation=state.get("clarification_message")
                )
                return {
                    "summarization_result": state.get("clarification_message"),
                    "result": None
                }

            # ----------------------------------
            # Final interpretation
            # ----------------------------------
            if state.get("interpretation"):
                self.memory.add_turn(
                    question=question,
                    sql=state.get("sql"),
                    result=state.get("result"),
                    interpretation=state.get("interpretation")
                )
                return {
                    "interpretation": state.get("interpretation"),
                    "result": state.get("result")
                }

        # ----------------------------------
        # Fallback safety
        # ----------------------------------
        return {
            "status": "failed",
            "question": question,
            "last_step": state.get("last_step"),
            "last_error": state.get("last_error"),
        }