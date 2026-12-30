"""Text cleaning and the prediction function.

Training (train.py) and serving (app.py) both use clean_text and
Detector from this file, so the text is treated the same way in both.
"""
import json
import pickle
import re
from pathlib import Path

MODEL_DIR = Path(__file__).parent / "models"

# Names of outlets and pieces of web page left in the articles. They reveal where
# an article was copied from, not how it is written, so the model ignores them.
SOURCE_WORDS = frozenset(
    "reuters breitbart afp sputnik rt wfb nyp flickr getty image images featured via wire "
    "screenshot screengrab photo photos video youtube twitter facebook pic http https www com "
    "url nbsp loading navigation print share follow subscribe donate email snip advertisement "
    "comments edt est".split()
)

LINK_OR_HANDLE = re.compile(r"(?:https?://|www\.|pic\.twitter\.com/|@)\S+")
NOT_LETTERS = re.compile(r"[^a-z]+")


def clean_text(text) -> str:
    """Lowercase, drop web addresses and @names, keep only the letters a to z.

    Everything else becomes a space. The fake articles in the data had lost their
    apostrophes ("don t") and the real ones had not ("don't"). Removing the
    apostrophe without a space would let the model tell them apart by that alone.
    """
    if not isinstance(text, str):
        return ""
    return NOT_LETTERS.sub(" ", LINK_OR_HANDLE.sub(" ", text.lower())).strip()


class Detector:
    """TF-IDF features and logistic regression. Class 1 is real, class 0 is fake."""

    def __init__(self, vectorizer, classifier, metrics=None):
        self.vectorizer = vectorizer
        self.classifier = classifier
        self.metrics = metrics or {}
        self.words = vectorizer.get_feature_names_out()

    @classmethod
    def load(cls, model_dir=MODEL_DIR):
        # A pickle can run code when it is opened. Only load the file from this repo.
        with open(Path(model_dir) / "linear_model.pkl", "rb") as f:
            saved = pickle.load(f)
        metrics = json.loads((Path(model_dir) / "metrics.json").read_text())
        return cls(saved["vectorizer"], saved["classifier"], metrics)

    def predict(self, text, top=6) -> dict:
        """Return the label, its probability and the words that pushed it each way."""
        x = self.vectorizer.transform([clean_text(text)])
        if x.nnz == 0:
            raise ValueError(
                "None of these words are in the model's vocabulary. "
                "Please paste English news text."
            )
        prob_real = float(self.classifier.predict_proba(x)[0, 1])
        push = x.multiply(self.classifier.coef_[0]).tocoo()
        words = sorted(
            ((self.words[i], round(float(v), 4)) for i, v in zip(push.col, push.data)),
            key=lambda item: item[1],
        )
        is_real = prob_real >= 0.5
        return {
            "prediction": "real" if is_real else "fake",
            "confidence": prob_real if is_real else 1 - prob_real,
            "raw_score": prob_real,
            "toward_fake": [{"word": w, "weight": -v} for w, v in words[:top] if v < 0],
            "toward_real": [{"word": w, "weight": v} for w, v in words[::-1][:top] if v > 0],
            "known_words": int(x.nnz),
        }
