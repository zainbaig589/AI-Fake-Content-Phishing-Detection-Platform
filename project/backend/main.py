"""
main.py - FastAPI backend for AI Fake Content & Phishing Detection Platform.

Endpoints:
  POST /predict-news  — Fake news detection
  POST /check-url     — Phishing URL detection
  GET  /history       — Scan history
  GET  /stats         — Dashboard statistics
  GET  /health        — Health check

Run: uvicorn main:app --reload --port 8000
"""

import os
import sys
import joblib
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Add backend directory to path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from ml.preprocess import clean_text
from utils.url_checker import analyze_url
from database import init_db, save_scan, get_history, get_stats

# ─── Model paths ──────────────────────────────────────────────────────────────
MODEL_DIR = os.path.join(BASE_DIR, "model")
MODEL_PATH = os.path.join(MODEL_DIR, "fake_news_model.pkl")
VECTORIZER_PATH = os.path.join(MODEL_DIR, "vectorizer.pkl")

# ─── Global model state ───────────────────────────────────────────────────────
model = None
vectorizer = None


def load_models():
    """Load ML model and vectorizer from disk."""
    global model, vectorizer
    if not os.path.exists(MODEL_PATH) or not os.path.exists(VECTORIZER_PATH):
        return False
    try:
        model = joblib.load(MODEL_PATH)
        vectorizer = joblib.load(VECTORIZER_PATH)
        print("[ML] Models loaded successfully")
        return True
    except Exception as e:
        print(f"[ML] Failed to load models: {e}")
        return False


# ─── Lifespan (startup / shutdown) ───────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_db()
    loaded = load_models()
    if not loaded:
        print("[WARN] ML models not found — run backend/ml/train_model.py first")
    yield
    # Shutdown (nothing needed)


# ─── FastAPI app ──────────────────────────────────────────────────────────────
app = FastAPI(
    title="AI Detection Platform",
    description="Fake News & Phishing URL Detection API",
    version="1.0.0",
    lifespan=lifespan
)

# Allow all origins for local dev (restrict in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Request / Response schemas ───────────────────────────────────────────────
class NewsRequest(BaseModel):
    text: str = Field(..., min_length=10, description="News article text to analyze")


class NewsResponse(BaseModel):
    prediction: str        # "Fake" or "Real"
    confidence: float      # 0.0 – 100.0
    cleaned_length: int    # tokens after preprocessing


class URLRequest(BaseModel):
    url: str = Field(..., min_length=3, description="URL to check for phishing")


class URLResponse(BaseModel):
    result: str            # "Safe", "Suspicious", "Phishing"
    risk_score: float      # 0 – 100
    flags: list[str]       # Reasons / signals
    domain: str


# ─── Endpoints ────────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    """Health check — also reports model readiness."""
    return {
        "status": "ok",
        "models_loaded": model is not None,
        "version": "1.0.0"
    }


@app.post("/predict-news", response_model=NewsResponse)
def predict_news(request: NewsRequest):
    """
    Analyze news text and classify as Fake or Real.
    Uses TF-IDF + Logistic Regression pipeline.
    """
    if model is None or vectorizer is None:
        raise HTTPException(
            status_code=503,
            detail="ML model not loaded. Run backend/ml/train_model.py first."
        )

    # Preprocess
    cleaned = clean_text(request.text)
    if not cleaned or len(cleaned.split()) < 3:
        raise HTTPException(
            status_code=422,
            detail="Text too short or contains no meaningful words after preprocessing."
        )

    # Vectorize and predict
    X = vectorizer.transform([cleaned])
    prediction_idx = model.predict(X)[0]
    probabilities = model.predict_proba(X)[0]

    label = "Fake" if prediction_idx == 1 else "Real"
    confidence = round(float(max(probabilities)) * 100, 2)

    # Persist to history
    save_scan(
        scan_type="news",
        input_text=request.text[:300],
        result=label,
        confidence=confidence
    )

    return NewsResponse(
        prediction=label,
        confidence=confidence,
        cleaned_length=len(cleaned.split())
    )


@app.post("/check-url", response_model=URLResponse)
def check_url(request: URLRequest):
    """
    Analyze a URL for phishing indicators.
    Uses hybrid rule-based heuristic scoring.
    """
    analysis = analyze_url(request.url)

    # Persist to history
    save_scan(
        scan_type="url",
        input_text=request.url,
        result=analysis["result"],
        confidence=analysis["risk_score"]
    )

    return URLResponse(
        result=analysis["result"],
        risk_score=analysis["risk_score"],
        flags=analysis["flags"],
        domain=analysis.get("domain", "")
    )


@app.get("/history")
def history(limit: int = 50, type: str = None):
    """
    Retrieve scan history.
    Optional query params:
      - limit: max records (default 50)
      - type:  filter by 'news' or 'url'
    """
    valid_types = {None, "news", "url"}
    if type not in valid_types:
        raise HTTPException(status_code=400, detail="type must be 'news' or 'url'")

    records = get_history(limit=min(limit, 200), scan_type=type)
    return {"records": records, "count": len(records)}


@app.get("/stats")
def stats():
    """Aggregate statistics for the dashboard."""
    return get_stats()
