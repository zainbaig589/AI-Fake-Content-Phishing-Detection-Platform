# 🛡️ DetectAI — AI Fake Content & Phishing Detection Platform

A production-structured web application that detects **fake news** using NLP machine learning and **phishing URLs** using a hybrid rule-based engine.

---

## 📁 Project Structure

```
project/
│
├── backend/
│   ├── main.py                  ← FastAPI server (all endpoints)
│   ├── database.py              ← SQLite layer (history, stats)
│   ├── model/
│   │   ├── fake_news_model.pkl  ← Trained Logistic Regression model
│   │   └── vectorizer.pkl       ← TF-IDF vectorizer
│   ├── ml/
│   │   ├── train_model.py       ← Model training script
│   │   └── preprocess.py        ← Text cleaning pipeline
│   └── utils/
│       └── url_checker.py       ← Phishing URL analysis engine
│
├── frontend/
│   ├── index.html               ← Home / Dashboard
│   ├── news.html                ← Fake news detection UI
│   ├── url.html                 ← URL phishing scanner UI
│   ├── history.html             ← Scan history browser
│   ├── style.css                ← Full custom CSS (dark cyber theme)
│   └── script.js                ← Shared JS utilities
│
├── data/
│   ├── fake_news.csv            ← Training dataset
│   └── generate_data.py         ← Dataset generator script
│
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup & Run

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Generate Training Data (if needed)

```bash
python data/generate_data.py
```

### 3. Train the ML Model

```bash
python backend/ml/train_model.py
```

Expected output:
```
✓ Training complete!
Test Accuracy: ~100%
Saved: fake_news_model.pkl
Saved: vectorizer.pkl
```

### 4. Start the Backend API

```bash
cd backend
uvicorn main:app --reload --port 8000
```

API will be available at: `http://127.0.0.1:8000`

Interactive docs: `http://127.0.0.1:8000/docs`

### 5. Open the Frontend

Open `frontend/index.html` in your browser (double-click or use a local server).

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET  | `/health` | Health check + model status |
| POST | `/predict-news` | Fake news classification |
| POST | `/check-url` | Phishing URL analysis |
| GET  | `/history` | Scan history (optional `?type=news\|url`) |
| GET  | `/stats` | Dashboard statistics |

### POST /predict-news
```json
Input:  { "text": "news article text here..." }
Output: { "prediction": "Fake", "confidence": 91.2, "cleaned_length": 18 }
```

### POST /check-url
```json
Input:  { "url": "https://suspicious-login.xyz/verify" }
Output: {
  "result": "Phishing",
  "risk_score": 75,
  "flags": ["No HTTPS", "Phishing keywords: login, verify"],
  "domain": "suspicious-login.xyz"
}
```

---

## 🧠 ML Model Details

**Fake News Detection:**
- Algorithm: Logistic Regression
- Features: TF-IDF (10,000 features, unigrams + bigrams)
- Preprocessing: lowercase → URL removal → punctuation strip → stopword removal
- Persistence: `joblib` (.pkl files)

**Phishing URL Detection (12 signals):**
1. HTTPS check
2. URL total length
3. `@` symbol presence
4. IP address as domain
5. Excessive subdomains (dots)
6. Phishing keywords (login, verify, bank, free, etc.)
7. Suspicious TLD (.xyz, .top, .tk, etc.)
8. Hyphen abuse in domain
9. URL encoding / obfuscation
10. Double slashes in path
11. Non-standard port
12. Excessively long domain name

**Risk Thresholds:**
- 0–34: ✅ Safe
- 35–59: ⚠️ Suspicious
- 60–100: 🚨 Phishing

---

## 🗄️ Database

SQLite file created at `backend/scan_history.db`.

```sql
CREATE TABLE history (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    type       TEXT,       -- 'news' or 'url'
    input      TEXT,       -- article text or URL (capped at 500 chars)
    result     TEXT,       -- Fake/Real or Safe/Suspicious/Phishing
    confidence REAL,       -- confidence % or risk score
    timestamp  DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

---

## 🎨 Frontend Pages

| Page | File | Feature |
|------|------|---------|
| Home | `index.html` | Dashboard stats, feature cards, API status |
| News | `news.html` | Text input, confidence meter, sample loader |
| URL  | `url.html` | URL input, risk meter, signal flags |
| History | `history.html` | Filterable table, live stats |

---

## 🚀 Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.10+, FastAPI, Uvicorn |
| ML | Scikit-learn, TF-IDF, Logistic Regression |
| Database | SQLite (built-in, no setup) |
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Styling | Custom CSS (dark cyber theme, CSS variables) |
| Fonts | Rajdhani, JetBrains Mono, Lato |
