# from Agents.Supervisor_Agent.crew import SupervisorCrew

# if __name__ == "__main__":
#     crew_instance = SupervisorCrew()

#     result = crew_instance.run(
#         question="How many tickets were created by department?"
#     )

#     print(result)


# from Agents.Recovery_Agent.crew import SchemaRecoveryCrew

# # # Sample user question
# # question = "How many tickets were created by department?"

# # # Create crew instance
# # crew_instance = SchemaRecoveryCrew()

# # # Kickoff the crew with "query" key (matches YAML)
# # result = crew_instance.run(question=question)  # internally uses inputs={"query": question}

# # # Print the filtered tables and columns
# # print("Filtered Schema Output:")
# # print(result)
# # ==============================
# # supervisor.py - Test end-to-end
# # ==============================


# from Agents.Recovery_Agent.crew import SchemaRecoveryCrew
# from Agents.Sql_Agent.crew import SQLGenerationCrew

# # ---------------- Step 0: User question ----------------
# question = "How many tickets were created by department?"

# # Step 1: Run the Schema Recovery Crew
# schema_crew = SchemaRecoveryCrew()
# schema_output = schema_crew.run(question)  # Returns a CrewOutput object

# # Step 2: Extract the actual dict from CrewOutput
# # CrewOutput now exposes the tool return via .data
# schema_json = schema_output.data  # <-- the actual dictionary

# # Step 3: Pass the extracted dict to the SQL Generation Crew
# sql_crew = SQLGenerationCrew()
# sql_result = sql_crew.run(query=question, schema_json=schema_json)

# # Step 4: Print the generated SQL
# print("\nGenerated SQL:")
# print(sql_result)


from Agents.crew import NL2SQLCrew

# Initialize the crew
crew = NL2SQLCrew()

# Example: use a unique session ID for the user
session_id = "user_103"  # This can come from frontend, cookies, or auth system

# Run the crew with the session ID
result = crew.run(
    " explain this data more",
    session_id=session_id
)

print(result)
