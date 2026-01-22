from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import List

from .config import ALLOW_ORIGINS
from .db import Base, engine, get_db
from .models import Article
from .schemas import ArticleCreateRequest, ArticleSummary, ArticleResponse
from .scraper import scrape_wikipedia, ScrapeError
from .llm import generate_quiz_llm

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Wiki Quiz Generator", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOW_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {
        "message": "Wiki Quiz Generator API",
        "version": "1.0.0",
        "endpoints": {
            "POST /api/generate": "Generate quiz from Wikipedia URL",
            "GET /api/history": "Get list of all processed articles",
            "GET /api/history/{article_id}": "Get full article details by ID",
            "GET /docs": "Interactive API documentation",
            "GET /redoc": "Alternative API documentation"
        }
    }

@app.post("/api/generate", response_model=ArticleResponse)
def generate_quiz(req: ArticleCreateRequest, db: Session = Depends(get_db)):
    """Validates URL, scrapes, calls LLM, and stores result (cached by URL)."""
    # 1. Check duplicate by URL (Caching)
    existing = db.query(Article).filter(Article.url == str(req.url)).first()
    if existing:
        return ArticleResponse(
            id=existing.id,
            url=existing.url,
            title=existing.title,
            summary=existing.summary,
            key_entities=existing.key_entities,
            sections=existing.sections,
            quiz=existing.quiz,
            related_topics=existing.related_topics,
            created_at=str(existing.created_at)
        )

    # 2. Scrape Wikipedia
    try:
        scraped = scrape_wikipedia(str(req.url))
    except ScrapeError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scraping failed: {str(e)}")

    # 3. Call LLM (LangChain)
    try:
        llm_out = generate_quiz_llm({
            "article_title": scraped["title"],
            "summary": scraped["summary"],
            "sections": scraped["sections"],
            "key_entities": scraped["key_entities"],
        })
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"LLM processing failed: {str(e)}")

    # 4. Persistence
    article = Article(
        url=str(req.url),
        title=scraped["title"],
        summary=scraped["summary"],
        key_entities=scraped["key_entities"],
        sections=scraped["sections"],
        quiz=llm_out.get("quiz", []),
        related_topics=llm_out.get("related_topics", []),
        raw_html=scraped.get("raw_html"),
    )
    
    try:
        db.add(article)
        db.commit()
        db.refresh(article)
    except IntegrityError:
        db.rollback()
        # Race condition check
        article = db.query(Article).filter(Article.url == str(req.url)).first()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

    return ArticleResponse(
        id=article.id,
        url=article.url,
        title=article.title,
        summary=article.summary,
        key_entities=article.key_entities,
        sections=article.sections,
        quiz=article.quiz,
        related_topics=article.related_topics,
        created_at=str(article.created_at)
    )

@app.get("/api/history", response_model=List[ArticleSummary])
def history(db: Session = Depends(get_db)):
    """Returns a list of all processed articles ordered by date."""
    rows = db.query(Article).order_by(Article.created_at.desc()).all()
    return [
        ArticleSummary(
            id=r.id,
            url=r.url,
            title=r.title,
            created_at=str(r.created_at)
        ) for r in rows
    ]

@app.get("/api/history/{article_id}", response_model=ArticleResponse)
def history_detail(article_id: str, db: Session = Depends(get_db)):
    """Returns full details for a specific stored quiz."""
    r = db.query(Article).filter(Article.id == article_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Quiz history not found")
    
    return ArticleResponse(
        id=r.id,
        url=r.url,
        title=r.title,
        summary=r.summary,
        key_entities=r.key_entities,
        sections=r.sections,
        quiz=r.quiz,
        related_topics=r.related_topics,
        created_at=str(r.created_at)
    )
