# ─────────────────────────────────────────────
# Chess Rules API — FastAPI + PostgreSQL
# Stack: FastAPI, SQLAlchemy, Pydantic, Uvicorn
# ─────────────────────────────────────────────

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import json

app = FastAPI(title="Chess Rules API")

# ── CORS: allow React frontend (localhost:5173) to talk to this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── In-memory DB (replace with PostgreSQL using SQLAlchemy in production)
# PostgreSQL setup example (commented):
# from sqlalchemy import create_engine, Column, Integer, String, Boolean
# from sqlalchemy.ext.declarative import declarative_base
# from sqlalchemy.orm import sessionmaker
# DATABASE_URL = "postgresql://user:password@localhost/chessrules"
# engine = create_engine(DATABASE_URL)
# Base = declarative_base()

# ── Static rules data (in production, store this in PostgreSQL)
RULES = [
    {
        "id": 1,
        "slug": "basics",
        "title": "The Basics",
        "icon": "📖",
        "category": "fundamentals",
        "difficulty": "beginner",
        "content": "Chess is played on an 8×8 board between two players. Each player starts with 16 pieces. White always moves first. The goal is to checkmate the opponent's King.",
        "key_points": [
            "8×8 board, 64 squares total",
            "White moves first",
            "Goal: Checkmate the opponent's King",
            "Each player has 16 pieces"
        ]
    },
    {
        "id": 2,
        "slug": "castling",
        "title": "Castling",
        "icon": "🏰",
        "category": "special-moves",
        "difficulty": "intermediate",
        "content": "Castling is the only move where two pieces move at once. The King moves 2 squares toward a Rook, and the Rook jumps to the other side of the King.",
        "key_points": [
            "King and Rook must not have moved",
            "No pieces between King and Rook",
            "King cannot castle while in check",
            "King cannot castle through check",
            "King cannot castle into check"
        ]
    },
    {
        "id": 3,
        "slug": "en-passant",
        "title": "En Passant",
        "icon": "💨",
        "category": "special-moves",
        "difficulty": "advanced",
        "content": "A special pawn capture. If an opponent's pawn advances 2 squares and lands beside your pawn, you can capture it as if it only moved 1 square.",
        "key_points": [
            "Must be done immediately after opponent's 2-square pawn advance",
            "Capturing pawn moves diagonally forward",
            "Captured pawn is removed from its square",
            "Opportunity expires after one move"
        ]
    },
    {
        "id": 4,
        "slug": "checkmate",
        "title": "Check & Checkmate",
        "icon": "⚠️",
        "category": "fundamentals",
        "difficulty": "beginner",
        "content": "Check means your King is under attack. Checkmate means the King is in check with no legal escape — the game ends.",
        "key_points": [
            "Must resolve check immediately",
            "Three ways to escape check: move King, block, or capture attacker",
            "Checkmate = game over",
            "Stalemate ≠ Checkmate (stalemate is a draw)"
        ]
    },
    {
        "id": 5,
        "slug": "promotion",
        "title": "Pawn Promotion",
        "icon": "👑",
        "category": "special-moves",
        "difficulty": "beginner",
        "content": "When a pawn reaches the opposite end of the board, it must be promoted to Queen, Rook, Bishop, or Knight.",
        "key_points": [
            "Pawn must reach rank 8 (White) or rank 1 (Black)",
            "Choose: Queen, Rook, Bishop, or Knight",
            "Almost always promote to Queen",
            "You can have multiple Queens"
        ]
    },
]

# ── Bookmarks store (in production: PostgreSQL table)
# Schema would be: id, rule_slug, user_id, created_at
bookmarks: set = set()  # stores rule slugs


# ── Pydantic Models (request/response validation)
class BookmarkRequest(BaseModel):
    slug: str  # which rule to bookmark


class SearchQuery(BaseModel):
    q: str  # search term


# ────────────────────────────────────────────
# ROUTES
# ────────────────────────────────────────────

@app.get("/")
def root():
    """Health check endpoint"""
    return {"status": "Chess Rules API is running 🎯"}


@app.get("/rules")
def get_all_rules(category: Optional[str] = None, difficulty: Optional[str] = None):
    """
    Get all chess rules.
    Optional filters: ?category=special-moves  ?difficulty=beginner
    """
    result = RULES

    # Filter by category if provided
    if category:
        result = [r for r in result if r["category"] == category]

    # Filter by difficulty if provided
    if difficulty:
        result = [r for r in result if r["difficulty"] == difficulty]

    return {"rules": result, "total": len(result)}


@app.get("/rules/{slug}")
def get_rule(slug: str):
    """Get a single rule by its slug (e.g. /rules/castling)"""
    rule = next((r for r in RULES if r["slug"] == slug), None)
    if not rule:
        raise HTTPException(status_code=404, detail=f"Rule '{slug}' not found")
    return rule


@app.post("/search")
def search_rules(query: SearchQuery):
    """
    Search rules by title or content.
    POST /search  body: { "q": "castling" }
    """
    q = query.q.lower().strip()
    if not q:
        return {"results": [], "total": 0}

    results = [
        r for r in RULES
        if q in r["title"].lower()
        or q in r["content"].lower()
        or any(q in point.lower() for point in r["key_points"])
    ]
    return {"results": results, "total": len(results)}


@app.get("/bookmarks")
def get_bookmarks():
    """Get all bookmarked rules"""
    bookmarked = [r for r in RULES if r["slug"] in bookmarks]
    return {"bookmarks": bookmarked, "total": len(bookmarked)}


@app.post("/bookmarks")
def toggle_bookmark(req: BookmarkRequest):
    """
    Toggle bookmark for a rule.
    POST /bookmarks  body: { "slug": "castling" }
    """
    # Validate rule exists
    rule = next((r for r in RULES if r["slug"] == req.slug), None)
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")

    # Toggle: if already bookmarked → remove, else → add
    if req.slug in bookmarks:
        bookmarks.remove(req.slug)
        return {"bookmarked": False, "message": f"Removed '{req.slug}' from bookmarks"}
    else:
        bookmarks.add(req.slug)
        return {"bookmarked": True, "message": f"Added '{req.slug}' to bookmarks"}


@app.get("/categories")
def get_categories():
    """Get all unique categories"""
    cats = list(set(r["category"] for r in RULES))
    return {"categories": cats}
