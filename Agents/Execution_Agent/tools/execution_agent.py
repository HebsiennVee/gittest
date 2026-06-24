# import os
# import oracledb
# from dotenv import load_dotenv
# from crewai.tools import BaseTool
# from pydantic import BaseModel, Field
# from typing import Type, List, Dict, Any

# # ===============================
# # Load environment variables
# # ===============================
# load_dotenv()

# # Optional sanity check
# oracledb.init_oracle_client(
#     lib_dir=os.getenv("ORACLE_CLIENT_PATH")
# )
# # print("Oracle Thin mode:", oracledb.is_thin_mode())
# # ===============================
# # Input Schema
# # ===============================
# class ExecuteOracleQueryInput(BaseModel):
#     sql: str = Field(
#         ...,
#         description="SQL query string to execute on the Oracle database."
#     )

# # ===============================
# # Execute_Oracle_Query Tool
# # ===============================
# class Execute_Oracle_Query(BaseTool):
#     name: str = "Execute_Oracle_Query"
#     description: str = "Executes SQL queries on Oracle DB"

#     args_schema: Type[BaseModel] = ExecuteOracleQueryInput

#     # ---------------- Connection Helper ----------------
#     def _get_connection(self):
#         host = os.getenv("ORA_HOST")
#         port = os.getenv("ORA_PORT", "1521")
#         user = os.getenv("ORA_USER")
#         password = os.getenv("ORA_PASS")
#         service = os.getenv("ORA_SERVICE")

#         if not all([host, user, password, service]):
#             raise ValueError("Missing required Oracle environment variables")

#         print("\nOracle Connection Details")
#         print(f"HOST    : {host}")
#         print(f"PORT    : {port}")
#         print(f"SERVICE : {service}")
#         print(f"USER    : {user}")

#         dsn = oracledb.makedsn(
#             host=host,
#             port=port,
#             service_name=service
#         )

#         return oracledb.connect(
#             user=user,
#             password=password,
#             dsn=dsn
#         )

#     # ---------------- Run Query ----------------
#     def _run(self, sql: str):
#         try:
#             conn = self._get_connection()
#             cursor = conn.cursor()

#             cursor.execute(sql)

#             # SELECT queries
#             if cursor.description:
#                 columns = [col[0] for col in cursor.description]
#                 rows = cursor.fetchall()

#                 results: List[Dict[str, Any]] = [
#                     dict(zip(columns, row)) for row in rows
#                 ]

#             # INSERT / UPDATE / DELETE
#             else:
#                 conn.commit()
#                 results = {"rows_affected": cursor.rowcount}

#             cursor.close()
#             conn.close()

#             return results

#         except Exception as e:
#             return {"error": str(e)}

#     # ---------------- Async Support ----------------
#     async def _arun(self, sql: str):
#         return self._run(sql)


# import os
# import oracledb
# from dotenv import load_dotenv
# from crewai.tools import BaseTool
# from pydantic import BaseModel, Field
# from typing import Type, List, Dict, Any

# # ===============================
# # Load environment variables
# # ===============================
# load_dotenv()

# # Optional sanity check
# oracledb.init_oracle_client(
#     lib_dir=os.getenv("ORACLE_CLIENT_PATH")
# )

# # ===============================
# # Input Schema
# # ===============================
# class ExecuteOracleQueryInput(BaseModel):
#     sql: str = Field(
#         ...,
#         description="SQL query string to execute on the Oracle database."
#     )

# # ===============================
# # Execute_Oracle_Query Tool
# # ===============================
# class Execute_Oracle_Query(BaseTool):
#     name: str = "Execute_Oracle_Query"
#     description: str = "Executes SELECT queries on Oracle DB"

#     args_schema: Type[BaseModel] = ExecuteOracleQueryInput

#     # ---------------- Connection Helper ----------------
#     def _get_connection(self):
#         host = os.getenv("ORA_HOST")
#         port = os.getenv("ORA_PORT", "1521")
#         user = os.getenv("ORA_USER")
#         password = os.getenv("ORA_PASS")
#         service = os.getenv("ORA_SERVICE")

#         if not all([host, user, password, service]):
#             raise ValueError("Missing required Oracle environment variables")

#         dsn = oracledb.makedsn(
#             host=host,
#             port=port,
#             service_name=service
#         )

#         return oracledb.connect(
#             user=user,
#             password=password,
#             dsn=dsn
#         )

#     # ---------------- Run Query ----------------
#     def _run(self, sql: str):
#         try:
#             conn = self._get_connection()
#             cursor = conn.cursor()

#             cursor.execute(sql)

#             columns = [col[0] for col in cursor.description]
#             rows = cursor.fetchall()

#             results: List[Dict[str, Any]] = [
#                 dict(zip(columns, row)) for row in rows
#             ]

#             cursor.close()
#             conn.close()

#             return results

#         except Exception as e:
#             return {"error": str(e)}

#     # ---------------- Async Support ----------------
#     async def _arun(self, sql: str):
#         return self._run(sql)



import os
import pymysql
from dotenv import load_dotenv
from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from typing import Type
from pydantic import BaseModel

load_dotenv()


# ===============================
# Input Schema for the Tool
# ===============================
class ExecuteMySQLQueryInput(BaseModel):
    sql: str = Field(
        ...,
        description="SQL query string to execute on the MySQL database."
    )


# ===============================
# Execute_MySQL_Query Tool
# ===============================
class Execute_MySQL_Query(BaseTool):
    name: str = "Execute MySQL Query"
    description: str = "Executes SQL"

    args_schema: Type[BaseModel] = ExecuteMySQLQueryInput   # ✅ FIX

    # ---------------- Connection Helper ----------------
    def _get_connection(self):
        host = os.getenv("DB_HOST")
        user = os.getenv("DB_USER")
        password = os.getenv("DB_PASS")
        db = os.getenv("DB_NAME")
        port = int(os.getenv("DB_PORT", 3306))

        conn = pymysql.connect(
            host=host,
            user=user,
            password=password,
            database=db,
            port=port,
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=True
        )
        return conn

    # ---------------- Run Query ----------------
    def _run(self, sql: str):
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            cursor.execute(sql)
            results = cursor.fetchall()

            cursor.close()
            conn.close()

            return results

        except Exception as e:
            return {"error": str(e)}

    # ---------------- Async Support ----------------
    async def _arun(self, sql: str):
        return self._run(sql)