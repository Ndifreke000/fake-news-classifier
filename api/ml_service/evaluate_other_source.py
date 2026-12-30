"""How well does the model do on a group of fake articles it was not trained on?

The dataset comes with a list of its articles that are Russian propaganda. This
leaves all of them out of training, trains with the same settings as the app's
model, and counts how many of them are still called fake.
"""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.base import clone

from data import DATASET, load_articles
from model import MODEL_DIR, Detector, clean_text
from train import deduplicate, first_words, split


def main():
    folder = os.getenv("DATA_DIR")
    if not folder:
        import kagglehub

        folder = kagglehub.dataset_download(DATASET)
    group = pd.read_csv(Path(folder) / "EXTRA_RussianPropagandaSubset.csv")["text"].map(clean_text)

    train, test = split(deduplicate(load_articles()))
    in_group = set(group)
    keep = ~train["clean"].isin(in_group)
    held_out = test[test["clean"].isin(in_group)]

    saved = Detector.load()
    vectorizer, classifier = clone(saved.vectorizer), clone(saved.classifier)
    clean, label = train.loc[keep, "clean"], train.loc[keep, "label"]
    x = vectorizer.fit_transform(pd.concat([clean, first_words(clean)]))
    classifier.fit(x, pd.concat([label, label]))

    def found(vec, clf):
        return round(float(np.mean(clf.predict(vec.transform(held_out["clean"])) == 0)), 4)

    result = {
        "held_out_articles": len(held_out),
        "found_when_the_group_was_in_training": found(saved.vectorizer, saved.classifier),
        "found_when_the_group_was_left_out": found(vectorizer, classifier),
    }
    (MODEL_DIR / "other_source_metrics.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
