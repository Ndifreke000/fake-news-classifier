"""Load the Kaggle articles. The data is not in this repo (about 230 MB)."""
import os
from pathlib import Path

import pandas as pd

DATASET = "stevenpeutz/misinformation-fake-news-text-dataset-79k"


def load_articles() -> pd.DataFrame:
    """Return every article with label 1 for real and 0 for fake.

    Set DATA_DIR to a folder holding the two CSV files, or leave it unset to
    download them with kagglehub.
    """
    folder = os.getenv("DATA_DIR")
    if not folder:
        import kagglehub

        folder = kagglehub.dataset_download(DATASET)
    real = pd.read_csv(Path(folder) / "DataSet_Misinfo_TRUE.csv")
    fake = pd.read_csv(Path(folder) / "DataSet_Misinfo_FAKE.csv")
    real["label"], fake["label"] = 1, 0
    return pd.concat([real, fake], ignore_index=True)[["text", "label"]].dropna()
