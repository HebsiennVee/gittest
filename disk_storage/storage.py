import diskcache
import time
import json
from collections import deque

class DiskConversationMemory:
    """
    Persistent DiskCache memory for NL2SQLCrew.
    Replaces Redis without needing an .exe install.
    """
    def __init__(self, session_id: str, max_turns: int = 3, directory="agent_cache"):
        self.session_id = session_id
        self.cache = diskcache.Cache(directory)
        self.key = f"nl2sql:{session_id}"
        self.max_turns = max_turns
        self._init_storage()

    def _init_storage(self):
        if self.key not in self.cache:
            self.cache[self.key] = {"schema": None, "turns": []}

    def load(self):
        return self.cache.get(self.key, {"schema": None, "turns": []})

    def save(self, data: dict):
        self.cache[self.key] = data

    def latest_turn(self):
        turns = self.load()["turns"]
        return turns[-1] if turns else None

    def add_turn(self, question, sql, result, interpretation):
        data = self.load()
        turns = deque(data["turns"], maxlen=self.max_turns)
        # Ensure result is always a list (never None)
        if result is None:
            result = []
        turns.append({
            "question": question.strip().lower(),
            "sql": sql,
            "result": result,
            "interpretation": interpretation,
            "timestamp": int(time.time())
        })
        data["turns"] = list(turns)
        self.save(data)

    def set_schema(self, schema):
        data = self.load()
        data["schema"] = schema
        self.save(data)