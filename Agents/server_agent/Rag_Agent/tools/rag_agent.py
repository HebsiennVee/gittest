# ##working code

# # import os
# # from typing import Dict, Any, Type
# # from crewai.tools import BaseTool
# # from pydantic import BaseModel, Field
# # from pinecone import Pinecone
# # from openai import OpenAI

# # # ===============================
# # # Input Schema for the Tool
# # # ===============================
# # class PineconeSchemaRetrieverInput(BaseModel):
# #     query: str = Field(
# #         ...,
# #         description="User's query to retrieve relevant database schema entries from Pinecone."
# #     )

# # # ===============================
# # # PineconeSchemaRetriever Tool 
# # # ===============================
# # class PineconeSchemaRetriever(BaseTool):
# #     name: str = "PineconeSchemaRetriever"
# #     description: str = (
# #         "Search Pinecone using embeddings and return top matching schema entries "
# #         "based strictly on the user's query."
# #     )
# #     args_schema: Type[BaseModel] = PineconeSchemaRetrieverInput

# #     def _run(self, query: str) -> Dict[str, Any]:
# #         """
# #         Retrieve relevant schema entries from Pinecone using vector similarity.
# #         Returns a dict containing a list of matches with id, score, and metadata.
# #         """
# #         try:
# #             # ---------- Embed query using OpenAI ----------
# #             client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
# #             emb = client.embeddings.create(
# #                 model="text-embedding-3-small",
# #                 input=query
# #             ).data[0].embedding

# #             # ---------- Connect to Pinecone ----------
# #             pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
# #             index_name = os.getenv("PINECONE_INDEX")
# #             index = pc.Index(index_name)

# #             # ---------- Query Pinecone ----------
# #             result = index.query(
# #                 vector=emb,
# #                 top_k=5,
# #                 include_metadata=True,
# #                 include_values=False  # prevent context overflow
# #             )
# #             print("🔍 RAW PINECONE RESULT:")
# #             print(result)


# #             matches = result.get("matches", [])

# #             # Format output
# #             schema_entries = []
# #             for match in matches:
# #                 schema_entries.append({
# #                     "id": match.get("id"),
# #                     "score": match.get("score", 0.0),
# #                     "metadata": match.get("metadata", {})
# #                 })

# #             print(f"✅ Retrieved {len(schema_entries)} schema entries")
# #             return {"matches": schema_entries}

# #         except Exception as e:
# #             print("❌ PineconeSchemaRetriever Error:", e)
# #             return {"matches": []}

# #     async def _arun(self, query: str) -> Dict[str, Any]:
# #         return self._run(query)





# import os
# from typing import Dict, Any, Type
# from crewai.tools import BaseTool
# from pydantic import BaseModel, Field
# from pinecone import Pinecone
# from openai import OpenAI

# # ===============================
# # Input Schema for the Tool
# # ===============================
# class PineconeSchemaRetrieverInput(BaseModel):
#     query: str = Field(
#         ...,
#         description="User's query to retrieve relevant database schema entries from Pinecone."
#     )

# # ===============================
# # PineconeSchemaRetriever Tool
# # ===============================
# class PineconeSchemaRetriever(BaseTool):
#     name: str = "PineconeSchemaRetriever"
#     description: str = (
#         "Search Pinecone using embeddings and return top matching schema entries "
#         "based strictly on the user's query."
#     )
#     args_schema: Type[BaseModel] = PineconeSchemaRetrieverInput
#     def _run(self, query: str) -> Dict[str, Any]:
#         """
#         Retrieve relevant schema entries ONLY from Schema Index (PINECONE_INDEX_1).
#         Returns top 5 most similar schema chunks.
#         """
#         try:
#             # ---------- Embed query using OpenAI ----------
#             client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
#             emb = client.embeddings.create(
#                 model="text-embedding-3-small",
#                 input=query
#             ).data[0].embedding

#             # ---------- Connect to Pinecone ----------
#             pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))

#             index_name = os.getenv("PINECONE_INDEX_1")
#             if not index_name:
#                 print("❌ PINECONE_INDEX_1 not configured")
#                 return {"matches": []}

#             index = pc.Index(index_name)

#             # ---------- Query ONLY schema index ----------
#             result = index.query(
#                 vector=emb,
#                 top_k=10,   
#                 include_metadata=True,
#                 include_values=False
#             )

#             matches = result.get("matches", [])

#             combined_matches = []
#             for match in matches:
#                 combined_matches.append({
#                     "id": match.get("id"),
#                     "score": match.get("score", 0.0),
#                     "metadata": match.get("metadata", {}),
#                     "heading": "Schema Data",
#                     "source_index": index_name
#                 })

#             # ===============================
#             # WRITE TO FILE
#             # ===============================
#             output_file = "retrieved_schema.txt"

#             with open(output_file, "w", encoding="utf-8") as f:
#                 for item in combined_matches:
#                     f.write(f"Heading: {item['heading']}\n")
#                     f.write(f"Index: {item['source_index']}\n")
#                     f.write(f"ID: {item['id']}\n")
#                     f.write(f"Score: {item['score']}\n")
#                     f.write("Metadata:\n")
#                     for key, value in item["metadata"].items():
#                         f.write(f"  {key}: {value}\n")
#                     f.write("\n" + "-"*50 + "\n\n")

#             return {"matches": combined_matches}

#         except Exception as e:
#             print("❌ PineconeSchemaRetriever Error:", e)
#             return {"matches": []}

#     # def _run(self, query: str) -> Dict[str, Any]:
#     #     """
#     #     Retrieve relevant schema entries from multiple Pinecone indexes using vector similarity.
#     #     Always return 3 Schema chunks + 2 Meta chunks (balanced retrieval).
#     #     """
#     #     try:
#     #         # ---------- Embed query using OpenAI ----------
#     #         client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
#     #         emb = client.embeddings.create(
#     #             model="text-embedding-3-small",
#     #             input=query
#     #         ).data[0].embedding

#     #         # ---------- Connect to Pinecone ----------
#     #         pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))

#     #         # Map indexes to headings
#     #         index_heading_map = {
#     #             os.getenv("PINECONE_INDEX_1"): "Schema Data",
#     #             os.getenv("PINECONE_INDEX_2"): "Meta Data Details"
#     #         }

#     #         combined_matches = []

#     #         # ---------- Query each index ----------
#     #         for idx_name, heading in index_heading_map.items():
#     #             if not idx_name:
#     #                 continue

#     #             index = pc.Index(idx_name)

#     #             result = index.query(
#     #                 vector=emb,
#     #                 top_k=5,  # keep high → rerank later
#     #                 include_metadata=True,
#     #                 include_values=False
#     #             )

#     #             matches = result.get("matches", [])

#     #             for match in matches:
#     #                 combined_matches.append({
#     #                     "id": match.get("id"),
#     #                     "score": match.get("score", 0.0),
#     #                     "metadata": match.get("metadata", {}),
#     #                     "heading": heading,
#     #                     "source_index": idx_name
#     #                 })

#     #         # ===============================
#     #         # BALANCED RETRIEVAL LOGIC
#     #         # ===============================

#     #         schema_chunks = [m for m in combined_matches if m["heading"] == "Schema Data"]
#     #         meta_chunks = [m for m in combined_matches if m["heading"] == "Meta Data Details"]

#     #         # Sort each group
#     #         schema_chunks = sorted(schema_chunks, key=lambda x: x["score"], reverse=True)
#     #         meta_chunks = sorted(meta_chunks, key=lambda x: x["score"], reverse=True)

#     #         # Required counts
#     #         final_schema = schema_chunks[:5]
#     #         final_meta = meta_chunks[:2]

#     #         # ---- Fallback handling ----
#     #         # If schema missing → borrow from meta
#     #         if len(final_schema) < 7:
#     #             needed = 7- len(final_schema)
#     #             final_schema += meta_chunks[:needed]
#     #             final_meta = meta_chunks[needed:needed+2]

#     #         # Final combined result
#     #         combined_matches = final_schema + final_meta

#     #         # ===============================
#     #         # WRITE TO FILE
#     #         # ===============================
#     #         output_file = "retrieved_schema.txt"

#     #         with open(output_file, "w", encoding="utf-8") as f:
#     #             for item in combined_matches:
#     #                 f.write(f"Heading: {item['heading']}\n")
#     #                 f.write(f"Index: {item['source_index']}\n")
#     #                 f.write(f"ID: {item['id']}\n")
#     #                 f.write(f"Score: {item['score']}\n")
#     #                 f.write("Metadata:\n")
#     #                 for key, value in item["metadata"].items():
#     #                     f.write(f"  {key}: {value}\n")
#     #                 f.write("\n" + "-"*50 + "\n\n")

#     #         return {"matches": combined_matches}

#     #     except Exception as e:
#     #         print("❌ PineconeSchemaRetriever Error:", e)
#     #         return {"matches": []}
            

#     async def _arun(self, query: str) -> Dict[str, Any]:
#         return self._run(query)


# # import os
# # import json
# # from typing import Dict, Any, Type, List
# # from crewai.tools import BaseTool
# # from pydantic import BaseModel, Field
# # from pinecone import Pinecone
# # from openai import OpenAI

# # class PineconeSchemaRetrieverInput(BaseModel):
# #     query: str = Field(
# #         ...,
# #         description="User's query to retrieve relevant database schema entries from Pinecone."
# #     )

# # class PineconeSchemaRetriever(BaseTool):
# #     name: str = "PineconeSchemaRetriever"
# #     description: str = (
# #         "Search multiple Pinecone indexes using embeddings and return "
# #         "top matching schema entries based strictly on the user's query."
# #     )
# #     args_schema: Type[BaseModel] = PineconeSchemaRetrieverInput

# #     def _run(self, query: str) -> Dict[str, Any]:
# #         try:
# #             # 1️⃣ Create Embedding
# #             client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
# #             emb = client.embeddings.create(
# #                 model="text-embedding-3-small",
# #                 input=query
# #             ).data[0].embedding

# #             # 2️⃣ Connect to Pinecone
# #             pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
# #             index_names: List[str] = [
# #                 os.getenv("PINECONE_INDEX_1"),
# #                 os.getenv("PINECONE_INDEX_2")
# #             ]

# #             combined_matches: List[Dict[str, Any]] = []

# #             # 3️⃣ Query Each Index
# #             for idx_name in index_names:
# #                 if not idx_name:
# #                     continue

# #                 index = pc.Index(idx_name)
# #                 result = index.query(
# #                     vector=emb,
# #                     top_k=5,
# #                     include_metadata=True,
# #                     include_values=False
# #                 )

# #                 matches = result.get("matches", [])
# #                 for match in matches:
# #                     combined_matches.append({
# #                         "id": match.get("id"),
# #                         "score": match.get("score", 0.0),
# #                         "metadata": match.get("metadata", {}),
# #                         "source_index": idx_name
# #                     })

# #             # 4️⃣ Global Re-Rank by Score
# #             combined_matches = sorted(
# #                 combined_matches,
# #                 key=lambda x: x["score"],
# #                 reverse=True
# #             )

# #             # 5️⃣ Combine schema + meta from all matches
# #             combined_schema = {"tables": {}, "relationships": []}
# #             combined_text = f"Query: {query}\n{'='*80}\n\n"

# #             for i, match in enumerate(combined_matches, 1):
# #                 combined_text += f"Match {i}\n"
# #                 combined_text += f"Source Index: {match['source_index']}\n"
# #                 combined_text += f"Score: {match['score']}\n\n"

# #                 schema_data = match['metadata'].get('schema', {})
# #                 meta_data = match['metadata'].get('meta', {})

# #                 # Merge into combined schema for NL2SQL
# #                 combined_schema["tables"].update(schema_data.get("tables", {}))
# #                 combined_schema["relationships"].extend(meta_data.get("relationships", []))

# #                 # Add debug text headings
# #                 combined_text += "=== Schema Data ===\n"
# #                 combined_text += json.dumps(schema_data, indent=2) + "\n\n"
# #                 combined_text += "=== Meta Data ===\n"
# #                 combined_text += json.dumps(meta_data, indent=2) + "\n"
# #                 combined_text += "-"*80 + "\n"

# #             # ✅ Print retrieved schema to debug
# #             print("💡 Retrieved combined schema:", json.dumps(combined_schema, indent=2))

# #             # 6️⃣ Save to text file (optional for debugging)
# #             file_path = "combined_schema_meta.txt"
# #             with open(file_path, "w", encoding="utf-8") as f:
# #                 f.write(combined_text)
# #             print(f"📄 Combined schema & meta saved to {file_path}")

# #             # 7️⃣ Return structured JSON + matches
# #             return {
# #                 "matches": combined_matches,
# #                 "schema_json": combined_schema,
# #                 "file": file_path
# #             }

# #         except Exception as e:
# #             print("❌ PineconeSchemaRetriever Error:", e)
# #             return {"matches": [], "schema_json": {}, "file": None}



# import os
# import tiktoken
# from typing import Dict, Any, Type
# from crewai.tools import BaseTool
# from pydantic import BaseModel, Field
# from pinecone import Pinecone
# from openai import OpenAI


# # ===============================
# # Input Schema for the Tool
# # ===============================
# class PineconeSchemaRetrieverInput(BaseModel):
#     query: str = Field(
#         ...,
#         description="User's query to retrieve relevant database schema entries from Pinecone."
#     )


# # ===============================
# # PineconeSchemaRetriever Tool
# # ===============================
# class PineconeSchemaRetriever(BaseTool):
#     name: str = "PineconeSchemaRetriever"
#     description: str = (
#         "Search Pinecone using embeddings and return top matching schema entries "
#         "based strictly on the user's query."
#     )
#     args_schema: Type[BaseModel] = PineconeSchemaRetrieverInput

#     def _run(self, query: str) -> Dict[str, Any]:
#         """
#         Retrieve relevant schema entries ONLY from Schema Index (PINECONE_INDEX_1).
#         Also prints token size per match and overall.
#         """
#         try:
#             # ---------- Create OpenAI Client ----------
#             client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

#             # ---------- Create Embedding ----------
#             emb = client.embeddings.create(
#                 model="text-embedding-3-small",
#                 input=query
#             ).data[0].embedding

#             # ---------- Setup Tokenizer ----------
#             encoding = tiktoken.encoding_for_model("text-embedding-3-small")

#             # ---------- Connect to Pinecone ----------
#             pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))

#             index_name = os.getenv("PINECONE_INDEX_1")
#             if not index_name:
#                 print("❌ PINECONE_INDEX_1 not configured")
#                 return {"matches": [], "total_tokens": 0}

#             index = pc.Index(index_name)

#             # ---------- Query Schema Index ----------
#             result = index.query(
#                 vector=emb,
#                 top_k=6,
#                 include_metadata=True,
#                 include_values=False
#             )

#             matches = result.get("matches", [])

#             combined_matches = []
#             total_tokens = 0

#             print("\n🔎 TOKEN ANALYSIS PER MATCH\n")

#             for match in matches:
#                 metadata = match.get("metadata", {})

#                 # Convert metadata to string for token counting
#                 metadata_text = str(metadata)

#                 token_count = len(encoding.encode(metadata_text))
#                 total_tokens += token_count

#                 print(f" Match ID: {match.get('id')}")
#                 print(f"    Tokens: {token_count}")

#                 combined_matches.append({
#                     "id": match.get("id"),
#                     "score": match.get("score", 0.0),
#                     "metadata": metadata,
#                     "heading": "Schema Data",
#                     "source_index": index_name,
#                     "token_count": token_count
#                 })

#             print(f"\n✅ TOTAL TOKENS (All Matches): {total_tokens}\n")

#             # ===============================
#             # WRITE TO FILE
#             # ===============================
#             output_file = "retrieved_schema.txt"

#             with open(output_file, "w", encoding="utf-8") as f:
#                 for item in combined_matches:
#                     f.write(f"Heading: {item['heading']}\n")
#                     f.write(f"Index: {item['source_index']}\n")
#                     f.write(f"ID: {item['id']}\n")
#                     f.write(f"Score: {item['score']}\n")
#                     f.write(f"Token Count: {item['token_count']}\n")
#                     f.write("Metadata:\n")

#                     for key, value in item["metadata"].items():
#                         f.write(f"  {key}: {value}\n")

#                     f.write("\n" + "-" * 50 + "\n\n")

#                 f.write(f"\nTOTAL TOKENS (All Matches): {total_tokens}\n")

#             return {
#                 "matches": combined_matches,
#                 "total_tokens": total_tokens,
#                 "file": output_file
#             }

#         except Exception as e:
#             print("❌ PineconeSchemaRetriever Error:", e)
#             return {"matches": [], "total_tokens": 0}

#     async def _arun(self, query: str) -> Dict[str, Any]:
#         return self._run(query)

# import os
# import tiktoken
# from typing import Dict, Any, Type, List
# from crewai.tools import BaseTool
# from pydantic import BaseModel, Field
# from pinecone import Pinecone
# from openai import OpenAI


# # ===============================
# # Input Schema
# # ===============================
# class PineconeSchemaRetrieverInput(BaseModel):
#     query: str = Field(
#         ...,
#         description="User query to retrieve relevant schema entries using hierarchical RAG."
#     )


# # ===============================
# # Hierarchical RAG Tool
# # ===============================
# class PineconeSchemaRetriever(BaseTool):
#     name: str = "PineconeSchemaRetriever"
#     description: str = (
#         "Performs hierarchical retrieval: first searches summary index "
#         "to identify candidate tables, then searches schema index "
#         "filtered by those tables."
#     )
#     args_schema: Type[BaseModel] = PineconeSchemaRetrieverInput

#     def _run(self, query: str) -> Dict[str, Any]:

#         try:
#             print("\n🔎 USER QUERY:", query)

#             # ---------- OpenAI Client ----------
#             client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

#             # ---------- Create Embedding ----------
#             embedding = client.embeddings.create(
#                 model="text-embedding-3-small",
#                 input=query
#             ).data[0].embedding

#             print("✅ Query embedded.")

#             # ---------- Tokenizer ----------
#             encoding = tiktoken.encoding_for_model("text-embedding-3-small")

#             # ---------- Pinecone ----------
#             pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))

#             summary_index_name = os.getenv("PINECONE_INDEX_SUMMARY")
#             schema_index_name = os.getenv("PINECONE_INDEX_SCHEMA")

#             if not summary_index_name or not schema_index_name:
#                 print("❌ Pinecone index names not configured.")
#                 return {"matches": [], "total_tokens": 0}

#             summary_index = pc.Index(summary_index_name)
#             schema_index = pc.Index(schema_index_name)

#             # =====================================
#             # STEP 1️⃣ Search Summary Index
#             # =====================================
#             print("\n📚 Searching Summary Index...")
#             summary_results = summary_index.query(
#                 vector=embedding,
#                 top_k=2,
#                 include_metadata=True
#             )

#             summary_matches = summary_results.get("matches", [])
#             print(f"🔹 Summary Matches: {len(summary_matches)}")

#             candidate_tables: List[str] = []

#             for match in summary_matches:
#                 raw_table = match.get("metadata", {}).get("table_name")
#                 score = match.get("score", 0)

#                 print(f"   ➜ Raw Table: '{raw_table}' | Score: {score}")

#                 if raw_table:
#                     cleaned_table = raw_table.strip()  # ✅ FIX
#                     candidate_tables.append(cleaned_table)

#             # Remove duplicates
#             candidate_tables = list(set(candidate_tables))

#             print("✅ Cleaned Candidate Tables:", candidate_tables)

#             if not candidate_tables:
#                 print("❌ No candidate tables found.")
#                 return {"matches": [], "total_tokens": 0}

#             # =====================================
#             # STEP 2️⃣ Search Schema Index (Filtered)
#             # =====================================
#             print("\n📄 Searching Schema Index (Filtered)...")
#             schema_results = schema_index.query(
#                 vector=embedding,
#                 top_k=2,
#                 filter={
#                     "table": {"$in": candidate_tables}
#                 },
#                 include_metadata=True,
#                 include_values=False
#             )

#             schema_matches = schema_results.get("matches", [])

#             # 🔴 Fallback if filter fails
#             if not schema_matches:
#                 print("⚠ No matches with filter. Running unfiltered schema search...")
#                 schema_results = schema_index.query(
#                     vector=embedding,
#                     top_k=2,
#                     include_metadata=True,
#                     include_values=False
#                 )
#                 schema_matches = schema_results.get("matches", [])

#             combined_matches = []
#             total_tokens = 0

#             print("\n🔎 TOKEN ANALYSIS PER MATCH\n")

#             for match in schema_matches:
#                 metadata = match.get("metadata", {})
#                 metadata_text = str(metadata)

#                 token_count = len(encoding.encode(metadata_text))
#                 total_tokens += token_count

#                 print(f" Match ID: {match.get('id')}")
#                 print(f"    Table: {metadata.get('table_name')}")
#                 print(f"    Tokens: {token_count}")

#                 combined_matches.append({
#                     "id": match.get("id"),
#                     "score": match.get("score", 0.0),
#                     "metadata": metadata,
#                     "heading": "Hierarchical Schema Data",
#                     "source_index": schema_index_name,
#                     "token_count": token_count
#                 })

#             print(f"\n✅ TOTAL TOKENS (All Matches): {total_tokens}\n")

#             # =====================================
#             # WRITE TO FILE
#             # =====================================
#             output_file = "retrieved_hierarchical_schema.txt"

#             with open(output_file, "w", encoding="utf-8") as f:
#                 for item in combined_matches:
#                     f.write(f"Heading: {item['heading']}\n")
#                     f.write(f"Index: {item['source_index']}\n")
#                     f.write(f"ID: {item['id']}\n")
#                     f.write(f"Score: {item['score']}\n")
#                     f.write(f"Token Count: {item['token_count']}\n")
#                     f.write("Metadata:\n")

#                     for key, value in item["metadata"].items():
#                         f.write(f"  {key}: {value}\n")

#                     f.write("\n" + "-" * 50 + "\n\n")

#                 f.write(f"\nTOTAL TOKENS (All Matches): {total_tokens}\n")

#             return {
#                 "matches": combined_matches,
#                 "total_tokens": total_tokens,
#                 "candidate_tables": candidate_tables,
#                 "file": output_file
#             }
    # def _run(self, query: str) -> Dict[str, Any]:
    #     try:
    #         print("\n🔎 USER QUERY:", query)

    #         # ---------- OpenAI Client ----------
    #         client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    #         # ---------- Create Embedding ----------
    #         embedding = client.embeddings.create(
    #             model="text-embedding-3-small",
    #             input=query
    #         ).data[0].embedding
    #         print("✅ Query embedded.")

    #         # ---------- Tokenizer ----------
    #         encoding = tiktoken.encoding_for_model("text-embedding-3-small")

    #         # ---------- Pinecone ----------
    #         pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))

    #         summary_index_name = os.getenv("PINECONE_INDEX_SUMMARY")
    #         schema_index_name = os.getenv("PINECONE_INDEX_SCHEMA")

    #         if not summary_index_name or not schema_index_name:
    #             print("❌ Pinecone index names not configured.")
    #             return {"matches": [], "total_tokens": 0}

    #         summary_index = pc.Index(summary_index_name)
    #         schema_index = pc.Index(schema_index_name)

    #         # =====================================
    #         # STEP 1️⃣ Search Summary Index
    #         # =====================================
    #         print("\n📚 Searching Summary Index...")
    #         summary_results = summary_index.query(
    #             vector=embedding,
    #             top_k=4,
    #             include_metadata=True
    #         )

    #         summary_matches = summary_results.get("matches", [])
    #         print(f"🔹 Summary Matches: {len(summary_matches)}")

    #         if not summary_matches:
    #             print("❌ No summary matches found.")
    #             return {"matches": [], "total_tokens": 0}

    #         # Collect schema chunk IDs from summary metadata
    #         schema_chunk_ids: List[str] = []
    #         summary_ids: List[str] = []
    #         candidate_tables: List[str] = []

    #         for match in summary_matches:
    #             metadata = match.get("metadata", {})
    #             raw_table = metadata.get("table_name")
    #             chunk_ids = metadata.get("schema_chunk_ids", [])
    #             summary_id = match.get("id")

    #             print(f"   ➜ Table: '{raw_table}' | Summary ID: {summary_id} | Chunks: {chunk_ids}")

    #             if raw_table:
    #                 candidate_tables.append(raw_table.strip())
    #             if summary_id:
    #                 summary_ids.append(summary_id.strip())
    #             if chunk_ids:
    #                 schema_chunk_ids.extend([c.strip() for c in chunk_ids])

    #         schema_chunk_ids = list(set(schema_chunk_ids))  # remove duplicates
    #         candidate_tables = list(set(candidate_tables))
    #         print("✅ Candidate Tables:", candidate_tables)
    #         print("✅ Schema Chunk IDs to fetch:", schema_chunk_ids)

    #         if not schema_chunk_ids:
    #             print("❌ No schema chunks referenced in summary. Nothing to fetch.")
    #             return {"matches": [], "total_tokens": 0}

    #         # =====================================
    #         # STEP 2️⃣ Fetch Schema Chunks by IDs
    #         # =====================================
    #         fetched_schema = schema_index.fetch(ids=schema_chunk_ids)
    #         vectors = fetched_schema.get("vectors", {})

    #         schema_matches = []
    #         total_tokens = 0

    #         for vid, vec_data in vectors.items():
    #             metadata = vec_data.get("metadata", {})
    #             metadata_text = str(metadata)
    #             token_count = len(encoding.encode(metadata_text))
    #             total_tokens += token_count

    #             schema_matches.append({
    #                 "id": vid,
    #                 "score": None,
    #                 "metadata": metadata,
    #                 "heading": "Hierarchical Schema Data",
    #                 "source_index": schema_index_name,
    #                 "token_count": token_count
    #             })

    #             print(f" Match ID: {vid} | Table: {metadata.get('table_name')} | Tokens: {token_count}")

    #         print(f"\n✅ TOTAL TOKENS (All Matches): {total_tokens}\n")

    #         # =====================================
    #         # WRITE TO FILE
    #         # =====================================
    #         output_file = "retrieved_hierarchical_schema.txt"

    #         with open(output_file, "w", encoding="utf-8") as f:
    #             for item in schema_matches:
    #                 f.write(f"Heading: {item['heading']}\n")
    #                 f.write(f"Index: {item['source_index']}\n")
    #                 f.write(f"ID: {item['id']}\n")
    #                 f.write(f"Score: {item['score']}\n")
    #                 f.write(f"Token Count: {item['token_count']}\n")
    #                 f.write("Metadata:\n")
    #                 for key, value in item["metadata"].items():
    #                     f.write(f"  {key}: {value}\n")
    #                 f.write("\n" + "-" * 50 + "\n\n")

    #             f.write(f"\nTOTAL TOKENS (All Matches): {total_tokens}\n")

    #         return {
    #             "matches": schema_matches,
    #             "total_tokens": total_tokens,
    #             "candidate_tables": candidate_tables,
    #             "summary_ids": summary_ids,
    #             "schema_chunk_ids": schema_chunk_ids,
    #             "file": output_file
    #         }
# import os
# import tiktoken
# from typing import Dict, Any, Type, List
# from crewai.tools import BaseTool
# from pydantic import BaseModel, Field
# from pinecone import Pinecone
# from openai import OpenAI

# # ===============================
# # Input Schema
# # ===============================
# class PineconeSchemaRetrieverInput(BaseModel):
#     query: str = Field(
#         ...,
#         description="User query to retrieve relevant schema entries using hierarchical RAG."
#     )
# # ===============================
# # Hierarchical RAG Tool
# # ===============================
# class PineconeSchemaRetriever(BaseTool):
#     name: str = "PineconeSchemaRetriever"
#     description: str = (
#         "Performs hierarchical retrieval: first searches summary index "
#         "to identify candidate tables, then searches schema index "
#         "filtered by those tables."
#     )
#     args_schema: Type[BaseModel] = PineconeSchemaRetrieverInput

#     def _run(self, query: str) -> Dict[str, Any]:
#         try:
#             print("\n🔎 USER QUERY:", query)

#             # ---------- OpenAI Client ----------
#             client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

#             # ---------- Create Embedding ----------
#             embedding = client.embeddings.create(
#                 model="text-embedding-3-small",
#                 input=query
#             ).data[0].embedding

#             print("✅ Query embedded.")

#             # ---------- Tokenizer ----------
#             encoding = tiktoken.encoding_for_model("text-embedding-3-small")

#             # ---------- Pinecone ----------
#             pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))

#             summary_index_name = os.getenv("PINECONE_INDEX_SUMMARY")
#             schema_index_name = os.getenv("PINECONE_INDEX_SCHEMA")

#             if not summary_index_name or not schema_index_name:
#                 print("❌ Pinecone index names not configured.")
#                 return {"matches": [], "total_tokens": 0}

#             summary_index = pc.Index(summary_index_name)
#             schema_index = pc.Index(schema_index_name)

#             # =====================================
#             # STEP 1️⃣ Search Summary Index
#             # =====================================
#             print("\n📚 Searching Summary Index...")
#             summary_results = summary_index.query(
#                 vector=embedding,
#                 top_k=3,  # you can increase this if you want more tables
#                 include_metadata=True
#             )

#             summary_matches = summary_results.get("matches", [])
#             if not summary_matches:
#                 print("❌ No summary match found.")
#                 return {"matches": [], "total_tokens": 0}

#             # ---------- Collect all tables from summary ----------
#             candidate_tables = [
#                 match.get("metadata", {}).get("table_name", "").strip()
#                 for match in summary_matches
#                 if match.get("metadata", {}).get("table_name")
#             ]

#             print("\n================ SUMMARY SELECTION ================")
#             print(f"Summary Selected Tables: {candidate_tables}")
#             print("===================================================")

#             # =====================================
#             # STEP 2️⃣ Search Schema Index for Summary Tables ONLY
#             # =====================================
#             print("\n📄 Retrieving Schema ONLY for Summary Tables...")
#             schema_results = schema_index.query(
#                 vector=embedding,
#                 top_k=3,  # number of schema matches per table
#                 filter={"table_name": {"$in": candidate_tables}},  # <- multiple tables
#                 include_metadata=True,
#                 include_values=False
#             )

#             schema_matches = schema_results.get("matches", [])
#             if not schema_matches:
#                 print("⚠ No schema matches found for summary tables.")
#                 return {"matches": [], "total_tokens": 0}

#             total_tokens = 0
#             combined_matches = []
#             retrieved_tables = []

#             print("\n================ SCHEMA RETRIEVAL CHECK ================")
#             for match in schema_matches:
#                 metadata = match.get("metadata", {})
#                 retrieved_table = metadata.get("table_name")
#                 retrieved_tables.append(retrieved_table)

#                 token_count = len(encoding.encode(str(metadata)))
#                 total_tokens += token_count

#                 print(f"Schema Retrieved ID: {match.get('id')}")
#                 print(f"Schema Retrieved Table: {retrieved_table}")
#                 print(f"Tokens: {token_count}")

#                 combined_matches.append({
#                     "id": match.get("id"),
#                     "score": match.get("score", 0.0),
#                     "metadata": metadata,
#                     "heading": "Hierarchical Schema Data",
#                     "source_index": schema_index_name,
#                     "token_count": token_count
#                 })

#             # Check match
#             all_match = all(t in candidate_tables for t in retrieved_tables)
#             if all_match:
#                 print("✅ SUCCESS: Schema tables EXACTLY match summary tables.")
#             else:
#                 print("❌ MISMATCH: Schema returned different table(s).")

#             print("========================================================\n")
#             print(f"✅ TOTAL TOKENS: {total_tokens}\n")

#             # =====================================
#             # WRITE TO FILE
#             # =====================================
#             output_file = "retrieved_hierarchical_schema.txt"

#             with open(output_file, "w", encoding="utf-8") as f:
#                 for item in combined_matches:
#                     f.write(f"Heading: {item['heading']}\n")
#                     f.write(f"Index: {item['source_index']}\n")
#                     f.write(f"ID: {item['id']}\n")
#                     f.write(f"Score: {item['score']}\n")
#                     f.write(f"Token Count: {item['token_count']}\n")
#                     f.write("Metadata:\n")
#                     for key, value in item["metadata"].items():
#                         f.write(f"  {key}: {value}\n")
#                     f.write("\n" + "-" * 50 + "\n\n")
#                 f.write(f"\nTOTAL TOKENS (All Matches): {total_tokens}\n")

#             return {
#                 "matches": combined_matches,
#                 "total_tokens": total_tokens,
#                 "summary_tables": candidate_tables,
#                 "retrieved_tables": retrieved_tables,
#                 "file": output_file
#             }

#         except Exception as e:
#             print("❌ Error:", e)
#             return {"matches": [], "total_tokens": 0, "error": str(e)}

#     async def _arun(self, query: str) -> Dict[str, Any]:
#         return self._run(query)






import os
import tiktoken
from typing import Dict, Any, Type, List
from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from pinecone import Pinecone
from openai import OpenAI

# ===============================
# Input Schema
# ===============================
class PineconeSchemaRetrieverInput(BaseModel):
    query: str = Field(
        ...,
        description="User query to retrieve relevant schema entries using hierarchical RAG."
    )
# ===============================
# Hierarchical RAG Tool
# ===============================
class PineconeSchemaRetriever(BaseTool):
    name: str = "PineconeSchemaRetriever"
    description: str = (
        "Performs hierarchical retrieval: first searches summary index "
        "to identify candidate tables, then searches schema index "
        "filtered by those tables."
    )
    args_schema: Type[BaseModel] = PineconeSchemaRetrieverInput

    def _run(self, query: str) -> Dict[str, Any]:
        try:
            print("\n🔎 USER QUERY:", query)

            # ---------- OpenAI Client ----------
            client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

            # ---------- Create Embedding ----------
            embedding = client.embeddings.create(
                model="text-embedding-3-small",
                input=query
            ).data[0].embedding

            print("✅ Query embedded.")

            # ---------- Tokenizer ----------
            encoding = tiktoken.encoding_for_model("text-embedding-3-small")

            # ---------- Pinecone ----------
            pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))

            summary_index_name = os.getenv("PINECONE_INDEX_SUMMARY")
            schema_index_name = os.getenv("PINECONE_INDEX_SCHEMA")

            if not summary_index_name or not schema_index_name:
                print("❌ Pinecone index names not configured.")
                return {"matches": [], "total_tokens": 0}

            summary_index = pc.Index(summary_index_name)
            schema_index = pc.Index(schema_index_name)

            # =====================================
            # STEP 1️⃣ Search Summary Index
            # =====================================
            print("\n📚 Searching Summary Index...")
            summary_results = summary_index.query(
                vector=embedding,
                top_k=3,  # you can increase this if you want more tables
                include_metadata=True
            )

            summary_matches = summary_results.get("matches", [])
            if not summary_matches:
                print("❌ No summary match found.")
                return {"matches": [], "total_tokens": 0}

            # ---------- Collect all tables from summary ----------
            candidate_tables = [
                match.get("metadata", {}).get("table", "").strip()
                for match in summary_matches
                if match.get("metadata", {}).get("table")
            ]

            print("\n================ SUMMARY SELECTION ================")
            print(f"Summary Selected Tables: {candidate_tables}")
            print("===================================================")

            # =====================================
            # STEP 2️⃣ Search Schema Index for Summary Tables ONLY
            # =====================================
            print("\n📄 Retrieving Schema ONLY for Summary Tables...")
            schema_results = schema_index.query(
                vector=embedding,
                top_k=3,  # number of schema matches per table
                filter={"table": {"$in": candidate_tables}},  # <- multiple tables
                include_metadata=True,
                include_values=False
            )

            schema_matches = schema_results.get("matches", [])
            if not schema_matches:
                print("⚠ No schema matches found for summary tables.")
                return {"matches": [], "total_tokens": 0}

            total_tokens = 0
            combined_matches = []
            retrieved_tables = []

            print("\n================ SCHEMA RETRIEVAL CHECK ================")
            for match in schema_matches:
                metadata = match.get("metadata", {})
                retrieved_table = metadata.get("table")
                retrieved_tables.append(retrieved_table)

                token_count = len(encoding.encode(str(metadata)))
                total_tokens += token_count

                print(f"Schema Retrieved ID: {match.get('id')}")
                print(f"Schema Retrieved Table: {retrieved_table}")
                print(f"Tokens: {token_count}")

                combined_matches.append({
                    "id": match.get("id"),
                    "score": match.get("score", 0.0),
                    "metadata": metadata,
                    "heading": "Hierarchical Schema Data",
                    "source_index": schema_index_name,
                    "token_count": token_count
                })

            # Check match
            all_match = all(t in candidate_tables for t in retrieved_tables)
            if all_match:
                print("✅ SUCCESS: Schema tables EXACTLY match summary tables.")
            else:
                print("❌ MISMATCH: Schema returned different table(s).")

            print("========================================================\n")
            print(f"✅ TOTAL TOKENS: {total_tokens}\n")

            # =====================================
            # WRITE TO FILE
            # =====================================
            output_file = "retrieved_hierarchical_schema.txt"

            with open(output_file, "w", encoding="utf-8") as f:
                for item in combined_matches:
                    f.write(f"Heading: {item['heading']}\n")
                    f.write(f"Index: {item['source_index']}\n")
                    f.write(f"ID: {item['id']}\n")
                    f.write(f"Score: {item['score']}\n")
                    f.write(f"Token Count: {item['token_count']}\n")
                    f.write("Metadata:\n")
                    for key, value in item["metadata"].items():
                        f.write(f"  {key}: {value}\n")
                    f.write("\n" + "-" * 50 + "\n\n")
                f.write(f"\nTOTAL TOKENS (All Matches): {total_tokens}\n")

            return {
                "matches": combined_matches,
                "total_tokens": total_tokens,
                "summary_tables": candidate_tables,
                "retrieved_tables": retrieved_tables,
                "file": output_file
            }

        except Exception as e:
            print("❌ Error:", e)
            return {"matches": [], "total_tokens": 0, "error": str(e)}

    async def _arun(self, query: str) -> Dict[str, Any]:
        return self._run(query)