"""
main.py — FastAPI backend for the Meditation State Modeler.

Endpoints:
  POST /session       — analyze a new free-write and save it
  GET  /sessions      — list all past sessions
  GET  /session/{id}  — get a single session by ID
  GET  /trends        — get trend data for charts
  GET  /              — serve the frontend
"""

import os
from pathlib import Path

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

from analyzer import MeditationAnalyzer
from storage import load_all_sessions, load_session, load_trend_data, save_session, session_count

load_dotenv()

app = FastAPI(
    title="Meditation State Modeler",
    description="Scores post-meditation free-writes on neuroscience-backed cognitive metrics.",
    version="1.0.0",
)

analyzer = MeditationAnalyzer()


# ── Request / response models ────────────────────────────────────────────────

class SessionRequest(BaseModel):
    journal_text: str
    duration_minutes: int | None = None


class SessionResponse(BaseModel):
    session_id: str
    timestamp: str
    overall_summary: str
    average_score: float
    scores: dict
    duration_minutes: int | None


# ── Routes ───────────────────────────────────────────────────────────────────

@app.get("/")
def serve_frontend():
    """Serve the HTML frontend."""
    html_path = Path(__file__).parent / "index.html"
    if not html_path.exists():
        return JSONResponse({"message": "Frontend not found. Add index.html to the project root."})
    return FileResponse(html_path)


@app.post("/session", response_model=SessionResponse)
def create_session(request: SessionRequest):
    """
    Analyze a post-meditation free-write and save the result.

    Body:
        journal_text (str): The free-write text.
        duration_minutes (int, optional): Session length in minutes.
    """
    if not request.journal_text.strip():
        raise HTTPException(status_code=400, detail="journal_text cannot be empty.")

    try:
        result = analyzer.analyze(
            journal_text=request.journal_text,
            duration_minutes=request.duration_minutes,
        )
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

    session_id = save_session(result)
    result.session_id = str(session_id)

    return SessionResponse(
        session_id=str(session_id),
        timestamp=result.timestamp.isoformat(),
        overall_summary=result.overall_summary,
        average_score=round(result.average_score(), 2),
        scores={
            key: {
                "score": m.score,
                "rationale": m.rationale,
                "observation": m.observation,
            }
            for key, m in result.scores.items()
        },
        duration_minutes=result.duration_minutes,
    )


@app.get("/sessions")
def get_all_sessions():
    """Return all past sessions ordered by date."""
    sessions = load_all_sessions()
    return {
        "count": len(sessions),
        "sessions": [s.to_dict() for s in sessions],
    }


@app.get("/session/{session_id}")
def get_session(session_id: int):
    """Return a single session by ID."""
    result = load_session(session_id)
    if not result:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found.")
    return result.to_dict()


@app.get("/trends")
def get_trends():
    """
    Return per-metric score trends across all sessions.
    Used by the frontend to render trend charts.
    """
    if session_count() == 0:
        return {"message": "No sessions yet. Complete your first session to see trends."}
    return load_trend_data()


@app.get("/health")
def health():
    return {"status": "ok", "sessions_logged": session_count()}


# ── Entry point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)