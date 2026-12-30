"""Run with: python -m pytest"""
import pytest
from fastapi.testclient import TestClient

import config
from app import app
from model import SOURCE_WORDS, Detector, clean_text

client = TestClient(app)
NEWS = (
    "The finance ministry said on Tuesday that the budget deficit narrowed in the "
    "third quarter, according to figures released by the statistics office."
)


@pytest.fixture(scope="module")
def detector():
    return Detector.load()


def test_clean_text():
    assert clean_text("Don't PANIC in 2024!\n\nOK") == "don t panic in ok"
    assert clean_text("see https://example.com/a?b=1 pic.twitter.com/xyz @someone now") == "see now"
    assert clean_text(None) == ""


def test_lost_apostrophes_make_no_difference(detector):
    texts = ["He didn't say it wasn't true.", "He didn’t say it wasn’t true.", "He didn t say it wasn t true."]
    assert len({detector.predict(t)["raw_score"] for t in texts}) == 1


def test_probability_and_label_agree(detector):
    result = detector.predict(NEWS)
    assert 0 <= result["raw_score"] <= 1
    assert result["prediction"] == ("real" if result["raw_score"] >= 0.5 else "fake")
    assert result["confidence"] == max(result["raw_score"], 1 - result["raw_score"])


def test_words_come_from_the_text_and_explain_the_score(detector):
    result = detector.predict(NEWS, top=1000)
    parts = result["toward_real"] + result["toward_fake"]
    assert {p["word"] for p in parts} <= set(clean_text(NEWS).split())
    total = (
        sum(p["weight"] for p in result["toward_real"])
        - sum(p["weight"] for p in result["toward_fake"])
        + float(detector.classifier.intercept_[0])
    )
    assert total == pytest.approx(
        float(detector.classifier.decision_function(
            detector.vectorizer.transform([clean_text(NEWS)]))[0]), abs=0.01)


def test_source_words_are_ignored(detector):
    assert not SOURCE_WORDS & set(detector.words)


def test_api_returns_words():
    body = client.post("/predict", json={"text": NEWS}).json()
    assert body["prediction"] in ("real", "fake")
    assert body["toward_fake"] and body["toward_real"]


@pytest.mark.parametrize("text, message", [
    ("", "enter some text"),
    ("   \n ", "enter some text"),
    ("short", "too short"),
    ("word " * config.MAX_TEXT_LENGTH, "too long"),
    ("1234567890 !!! 999", "vocabulary"),
    ("这是一条完全用中文写成的新闻文本", "vocabulary"),
])
def test_bad_text_gets_a_plain_message(text, message):
    response = client.post("/predict", json={"text": text})
    assert response.status_code == 422
    assert message in response.json()["detail"]


def test_longest_allowed_text_works():
    text = (NEWS + " ") * 1000
    assert client.post("/predict", json={"text": text[: config.MAX_TEXT_LENGTH]}).status_code == 200


def test_batch_matches_single():
    single = client.post("/predict", json={"text": NEWS}).json()
    batch = client.post("/batch_predict", json={"texts": [NEWS]}).json()
    assert batch["results"] == [single]
    assert client.post("/batch_predict", json={"texts": [NEWS] * 101}).status_code == 422


def test_model_reports_its_measured_accuracy():
    info = client.get("/model").json()
    counts = info["confusion"]
    right = counts["fake_called_fake"] + counts["real_called_real"]
    assert sum(counts.values()) == info["test_articles"]
    assert info["accuracy"] == pytest.approx(right / info["test_articles"], abs=1e-4)


@pytest.mark.parametrize("origin, allowed", [
    ("http://localhost:8081", True),
    ("https://example.com", False),
    ("http://localhost:80.example.com", False),
])
def test_only_local_pages_are_allowed_by_default(origin, allowed):
    headers = client.get("/model", headers={"Origin": origin}).headers
    assert ("access-control-allow-origin" in headers) == allowed
