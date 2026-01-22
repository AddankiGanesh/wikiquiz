from typing import List, Dict, Optional
from pydantic import BaseModel, HttpUrl

class QuizOption(BaseModel):
    A: str
    B: str
    C: str
    D: str

class QuizItem(BaseModel):
    question: str
    options: QuizOption
    answer: str
    explanation: str
    difficulty: str

class Section(BaseModel):
    heading: str
    content: str

class KeyEntities(BaseModel):
    people: List[str] = []
    organizations: List[str] = []
    locations: List[str] = []

class ArticleCreateRequest(BaseModel):
    url: HttpUrl

class ArticleSummary(BaseModel):
    id: str
    url: HttpUrl
    title: str
    created_at: str

class ArticleResponse(BaseModel):
    id: str
    url: HttpUrl
    title: str
    summary: Optional[str]
    key_entities: KeyEntities
    sections: List[Section]
    quiz: List[QuizItem]
    related_topics: List[str]
    created_at: Optional[str] = None
