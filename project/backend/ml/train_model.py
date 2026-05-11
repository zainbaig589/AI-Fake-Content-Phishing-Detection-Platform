"""
train_model.py - Upgraded training with real ISOT dataset.
Compares multiple models and saves the best one.
"""

import os
import sys
import joblib
import numpy as np
import pandas as pd

from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

# Paths
BASE_DIR       = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_PATH      = os.path.join(BASE_DIR, "data", "fake_news.csv")
MODEL_DIR      = os.path.join(BASE_DIR, "backend", "model")

sys.path.insert(0, os.path.join(BASE_DIR, "backend"))
from ml.preprocess import clean_text


def load_dataset(path):
    print(f"Loading: {path}")
    df = pd.read_csv(path)
    df = df.dropna(subset=["text", "label"])
    df = df[df["text"].str.strip() != ""]
    texts  = df["text"].tolist()
    labels = [1 if l.upper() == "FAKE" else 0 for l in df["label"]]
    return texts, labels


def train():
    print("=" * 55)
    print("  Fake News Detection — Model Training")
    print("=" * 55)

    # 1. Load
    print("\n[1/5] Loading dataset...")
    texts, labels = load_dataset(DATA_PATH)
    labels = np.array(labels)
    print(f"      Total samples : {len(texts)}")
    print(f"      Fake articles : {labels.sum()}")
    print(f"      Real articles : {len(labels) - labels.sum()}")

    # 2. Clean
    print("\n[2/5] Cleaning text...")
    cleaned = [clean_text(t) for t in texts]
    print("      Done")

    # 3. Vectorize
    print("\n[3/5] TF-IDF Vectorization...")
    vectorizer = TfidfVectorizer(
        max_features=50000,     # more vocabulary
        ngram_range=(1, 3),     # unigrams, bigrams, trigrams
        min_df=2,
        max_df=0.95,
        sublinear_tf=True
    )
    X = vectorizer.fit_transform(cleaned)
    print(f"      Feature matrix: {X.shape}")

    # 4. Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, labels, test_size=0.2, random_state=42, stratify=labels
    )
    print(f"\n[4/5] Comparing models...")

    # 5. Compare models — pick best
    candidates = {
        "Logistic Regression": LogisticRegression(
            C=5.0, max_iter=2000, random_state=42
        ),
        "Naive Bayes": MultinomialNB(alpha=0.1),
        "Random Forest": RandomForestClassifier(
            n_estimators=100, random_state=42, n_jobs=-1
        ),
    }

    best_model = None
    best_score = 0
    best_name  = ""

    for name, m in candidates.items():
        print(f"\n      Training {name}...")
        m.fit(X_train, y_train)
        score = accuracy_score(y_test, m.predict(X_test))
        print(f"      Accuracy: {score * 100:.2f}%")
        if score > best_score:
            best_score = score
            best_model = m
            best_name  = name

    print(f"\n      ★ Best model: {best_name} ({best_score * 100:.2f}%)")

    # Full report on best model
    print("\n" + classification_report(
        y_test,
        best_model.predict(X_test),
        target_names=["Real", "Fake"]
    ))

    # 6. Save
    print(f"[5/5] Saving model to: {MODEL_DIR}")
    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(best_model, os.path.join(MODEL_DIR, "fake_news_model.pkl"))
    joblib.dump(vectorizer,  os.path.join(MODEL_DIR, "vectorizer.pkl"))
    print("      Saved: fake_news_model.pkl")
    print("      Saved: vectorizer.pkl")
    print("\n✓ Training complete!\n")


if __name__ == "__main__":
    train()