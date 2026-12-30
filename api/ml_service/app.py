"""The prediction API. Run it with: python app.py"""
import logging
from functools import lru_cache
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import config
from model import Detector

logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="Fake news style checker",
    description="Judges the writing style of a news text. It does not check facts.",
    version="2.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_origin_regex=config.LOCAL_PAGES,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@lru_cache(maxsize=1)
def get_detector() -> Detector:
    return Detector.load()


class PredictRequest(BaseModel):
    text: str


class BatchRequest(BaseModel):
    texts: List[str]


class Word(BaseModel):
    word: str
    weight: float


class PredictResponse(BaseModel):
    prediction: str
    confidence: float
    raw_score: float
    toward_fake: List[Word]
    toward_real: List[Word]
    known_words: int


def check(text: str) -> dict:
    size = len(text.strip())
    if size == 0:
        raise HTTPException(422, "Please enter some text.")
    if size < config.MIN_TEXT_LENGTH:
        raise HTTPException(422, f"Text is too short. The minimum is {config.MIN_TEXT_LENGTH} characters.")
    if len(text) > config.MAX_TEXT_LENGTH:
        raise HTTPException(422, f"Text is too long. The maximum is {config.MAX_TEXT_LENGTH:,} characters.")
    try:
        return get_detector().predict(text)
    except ValueError as error:
        raise HTTPException(422, str(error))


@app.get("/")
def root():
    return {"message": app.description, "docs": "/docs", "health": "/health", "model": "/model"}


@app.get("/health")
def health():
    get_detector()
    return {"status": "healthy", "model_loaded": True, "device": "cpu"}


@app.get("/model")
def model_info():
    """The measured results of the model that is answering, from models/metrics.json."""
    return get_detector().metrics


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    return check(request.text)


@app.post("/batch_predict")
def batch_predict(request: BatchRequest):
    if len(request.texts) > config.MAX_BATCH:
        raise HTTPException(422, f"The maximum is {config.MAX_BATCH} texts at once.")
    return {"results": [check(text) for text in request.texts]}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=config.API_HOST, port=config.API_PORT)
