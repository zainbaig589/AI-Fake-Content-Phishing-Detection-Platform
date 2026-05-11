"""
generate_data.py - Converts Kaggle ISOT dataset into fake_news.csv
Run this once before training.
"""

import pandas as pd
import os

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FAKE_PATH = os.path.join(BASE_DIR, "Fake.csv")
TRUE_PATH  = os.path.join(BASE_DIR, "True.csv")
OUT_PATH   = os.path.join(BASE_DIR, "fake_news.csv")

print("Loading datasets...")

# Load both files
fake = pd.read_csv(FAKE_PATH)
real = pd.read_csv(TRUE_PATH)

print(f"Fake articles: {len(fake)}")
print(f"Real articles: {len(real)}")

# Add labels
fake["label"] = "FAKE"
real["label"] = "REAL"

# Combine title + text for richer features
fake["text"] = fake["title"].fillna("") + " " + fake["text"].fillna("")
real["text"] = real["title"].fillna("") + " " + real["text"].fillna("")

# Keep only what we need
fake_clean = fake[["text", "label"]]
real_clean = real[["text", "label"]]

# Merge together
combined = pd.concat([fake_clean, real_clean], ignore_index=True)

# Remove empty rows
combined = combined.dropna(subset=["text"])
combined = combined[combined["text"].str.strip() != ""]

# Shuffle randomly
combined = combined.sample(frac=1, random_state=42).reset_index(drop=True)

# Save
combined.to_csv(OUT_PATH, index=False)

print(f"\n✓ Saved {len(combined)} rows to fake_news.csv")
print(f"  FAKE: {len(fake_clean)} articles")
print(f"  REAL: {len(real_clean)} articles")