"""Train the model the app uses and measure it on articles it has never seen.

1. Drop empty texts and repeated articles (the data has about 10,000 repeats).
2. Keep articles that open with the same 60 characters on the same side of the
   split, so a near copy of a test article is never in the training set.
3. Hold back 20%. Choose the settings by cross-validation on the other 80%.
4. Train on each article and also on its first 25 words, because people paste
   short texts.
5. Score the held back 20% once, then save the model and models/metrics.json.
"""
import json
import pickle

import numpy as np
import pandas as pd
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import GridSearchCV, GroupKFold, GroupShuffleSplit
from sklearn.pipeline import Pipeline

from data import DATASET, load_articles
from model import MODEL_DIR, SOURCE_WORDS, clean_text

SEED = 42


def deduplicate(articles):
    articles = articles.assign(clean=articles["text"].map(clean_text))
    articles = articles[articles["clean"] != ""]
    return articles.drop_duplicates("clean").reset_index(drop=True)


def split(articles):
    groups = articles["clean"].str[:60]
    splitter = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=SEED)
    train, test = next(splitter.split(articles, groups=groups))
    return articles.iloc[train], articles.iloc[test]


def first_words(clean, count=25):
    return clean.str.split().str[:count].str.join(" ")


def confidence(y_true, prob_real) -> dict:
    """How sure the model says it is, next to how often it is right."""
    sure = np.maximum(prob_real, 1 - prob_real)
    right = (prob_real >= 0.5) == y_true
    very_sure = sure >= 0.99
    return {
        "accuracy": round(float(right.mean()), 4),
        "average_probability": round(float(sure.mean()), 4),
        "share_given_99_percent_or_more": round(float(very_sure.mean()), 4),
        "accuracy_when_99_percent_or_more": round(float(right[very_sure].mean()), 4),
    }


def score(y_true, y_pred) -> dict:
    (fake_ok, fake_missed), (real_missed, real_ok) = confusion_matrix(y_true, y_pred).tolist()
    total = fake_ok + fake_missed + real_missed + real_ok
    return {
        "accuracy": round((fake_ok + real_ok) / total, 4),
        "test_articles": total,
        "confusion": {
            "fake_called_fake": fake_ok,
            "fake_called_real": fake_missed,
            "real_called_real": real_ok,
            "real_called_fake": real_missed,
        },
        "fake_found": round(fake_ok / (fake_ok + fake_missed), 4),
        "real_found": round(real_ok / (real_ok + real_missed), 4),
        "right_when_it_says_fake": round(fake_ok / (fake_ok + real_missed), 4),
        "right_when_it_says_real": round(real_ok / (real_ok + fake_missed), 4),
    }


def main():
    raw = load_articles()
    articles = deduplicate(raw)
    train, test = split(articles)
    print(f"{len(raw)} articles, {len(articles)} after removing repeats, "
          f"{len(train)} to train, {len(test)} to test")

    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(sublinear_tf=True, stop_words=list(SOURCE_WORDS), dtype=np.float32)),
        ("model", LogisticRegression(max_iter=1000)),
    ])
    search = GridSearchCV(
        pipeline,
        {"tfidf__max_features": [1000, 5000, 20000], "model__C": [1, 10]},
        cv=GroupKFold(3), scoring="accuracy", verbose=2,
    )
    groups = train["clean"].str[:60]
    search.fit(
        pd.concat([train["clean"], first_words(train["clean"])]),
        pd.concat([train["label"], train["label"]]),
        groups=pd.concat([groups, groups]),
    )
    best = search.best_estimator_
    print("chosen:", search.best_params_, "cross-validation:", round(search.best_score_, 4))

    y = test["label"].to_numpy()
    full = best.predict_proba(test["clean"])[:, 1]
    short = confidence(y, best.predict_proba(first_words(test["clean"]))[:, 1])
    metrics = {
        "name": "TF-IDF and logistic regression",
        **score(y, full >= 0.5),
        "accuracy_first_25_words": short["accuracy"],
        "probability_check": {"full_articles": confidence(y, full), "first_25_words": short},
        "always_guess_the_larger_class": round(float(max(y.mean(), 1 - y.mean())), 4),
        "train_articles": len(train),
        "settings": search.best_params_,
        "cross_validation_accuracy": round(float(search.best_score_), 4),
        "dataset": DATASET,
        "scikit_learn": sklearn.__version__,
    }
    (MODEL_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
    with open(MODEL_DIR / "linear_model.pkl", "wb") as f:
        pickle.dump({"vectorizer": best["tfidf"], "classifier": best["model"]}, f)
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
