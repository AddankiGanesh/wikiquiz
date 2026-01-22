import uuid
from sqlalchemy import Column, String, Text, DateTime, func, JSON
from .db import Base

class Article(Base):
    __tablename__ = "articles"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    url = Column(String, unique=True, index=True, nullable=False)
    title = Column(String, nullable=False)
    summary = Column(Text, nullable=True)
    key_entities = Column(JSON, nullable=False, default=dict)
    sections = Column(JSON, nullable=False, default=list)
    quiz = Column(JSON, nullable=False, default=list)
    related_topics = Column(JSON, nullable=False, default=list)
    raw_html = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
