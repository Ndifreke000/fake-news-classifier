"""Measure the first model of this project, the 258 KB PyTorch network.

It rebuilds the notebook's test split and prints the recorded 69.5%, then the
result on the test articles that were not also in the training set.
"""
import json
import pickle
import re
from pathlib import Path

import numpy as np
import torch
from sklearn.model_selection import train_test_split

from data import load_articles
from train import MODEL_DIR, deduplicate, score, split

ORIGINAL = Path(__file__).parents[2] / "models"


def original_clean(text: str) -> str:
    """The cleaning used in the notebook and in the first version of the API."""
    return re.sub(r"[^a-z\s]", "", text.lower())


def original_predict(texts) -> np.ndarray:
    with open(ORIGINAL / "tfidf_vectorizer.pkl", "rb") as f:
        x = pickle.load(f).transform(texts).astype("float32")
    w = {k: v.numpy() for k, v in torch.load(ORIGINAL / "fake_news_model.pth", weights_only=True).items()}
    hidden = np.maximum(x @ w["fc.0.weight"].T + w["fc.0.bias"], 0)
    # The sigmoid of this value is 0.5 or more exactly when the value is 0 or more.
    return ((hidden @ w["fc.2.weight"].T + w["fc.2.bias"])[:, 0] >= 0).astype(int)


def main():
    articles = load_articles()
    clean = articles["text"].map(original_clean)
    y = articles["label"].to_numpy()
    train, test = train_test_split(np.arange(len(articles)), test_size=0.2, random_state=42)
    predicted = original_predict(clean.iloc[test])

    key = clean.str.split().str.join(" ").to_numpy()
    seen = np.isin(key[test], np.unique(key[train]))
    new_test = split(deduplicate(articles))[1]
    metrics = {
        "name": "PyTorch network, 1000 words, 10 training steps",
        **score(y[test], predicted),
        "test_articles_also_in_training": int(seen.sum()),
        "accuracy_on_articles_not_in_training": round(float((predicted == y[test])[~seen].mean()), 4),
        "accuracy_on_the_new_test_set": score(
            new_test["label"], original_predict(new_test["text"].map(original_clean)))["accuracy"],
    }
    (MODEL_DIR / "original_metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
