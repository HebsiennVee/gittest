from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from config.db_config import Base


class QueryHistory(Base):
    __tablename__ = "query_log"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100))
    session_id = Column(String(100))
    question = Column(Text)
    interpretation = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)


class Login(Base):
    __tablename__ = "login"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, nullable=False)

    def __repr__(self):
        return f"<User(username={self.username}, email={self.email}, role={self.role})>"