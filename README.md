# Fake News Classifier

Paste an English news text and a small model tells you whether it is written more like the real or the fake articles it was trained on. It shows the probability and the words that pushed the answer each way.

**It judges writing style, not truth.** It cannot tell you whether a story really happened.

![The result for a made-up text, as shown on a phone](docs/screenshot.png)

## Results

| | First model | Current model |
|---|---|---|
| Kind | PyTorch network, 1,000 words | TF-IDF and logistic regression, 20,000 words |
| **Right on its test set** | **69.5%** of 15,718 | **92.8%** of 13,569 |
| Right on articles that were not in training | 63.2% | 92.8% |
| Fake articles it found | 99.2% | 91.7% |
| Real articles it accepted | 32.7% | 93.8% |
| Right when shown only the first 25 words | not measured | 87.2% |
| Size | 258 KB and a 36 KB word list | 826 KB |

Always guessing the larger group would be right 55.4% of the time on the first test set and 50.2% on the second.

The two test sets differ, so the 69.5% and 92.8% are not a perfect like for like comparison. On the current test set the first model gets 66.3%, although it was trained on many of those articles.

Run `train.py` and `evaluate_original.py` to get these numbers again. They are saved in [`api/ml_service/models/`](api/ml_service/models).

### What was wrong with the first model

- **It was barely trained.** The network was updated ten times. Every answer it gave on the test set was between 0.43 and 0.53, so it called most texts fake.
- **The test set was not separate.** The data repeats about 10,000 articles. 3,039 of the 15,718 test articles (19%) were also in the training set.
- **The files give the answer away.** The fake articles had lost their apostrophes ("don t") and the real ones had not. A first try at the current model used this and reached 95.8%. Cleaning both the same way brought it down to 92.8%, which is the fairer number. Web addresses, @names, outlet names and page buttons such as "print" are now ignored too.

### Other models in the notebook

[`Misinformation for fake.ipynb`](Misinformation%20for%20fake.ipynb) turned each article into numbers with a ready-made sentence model (all-MiniLM-L6-v2) and compared five classifiers:

| Classifier | Recorded accuracy |
|---|---|
| Neural network (MLP) | 90.5% |
| Support vector machine | 85.5% |
| Logistic regression | 85.1% |
| Random forest | 84.7% |
| Naive Bayes | 75.8% |

These are the notebook's saved outputs and were not run again. Their test set also shares articles with the training set, so they are probably too high. The notebook's own run of the small network got 67.6%. The saved model from a later run got 69.5%.

An earlier README listed "Fine-Tuned BERT, 90%". **No BERT model was fine-tuned.** That table, and figures 4.1 to 4.6 in the notebook, use numbers typed in by hand.

## Run it

You need Python 3.12 and Node 20.

```bash
git clone https://github.com/Ndifreke000/fake-news-classifier.git
cd fake-news-classifier
./api/ml_service/start.sh      # the prediction service, on port 8000
```

In a second terminal, in the same folder:

```bash
npm ci
npm run dev                    # the page, usually on http://localhost:8080
```

No keys are needed. The optional second opinion from a language model, sign in and history need your own Supabase project. See `.env.example` and [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

Test the service:

```bash
cd api/ml_service
venv/bin/pip install -r requirements-dev.txt
venv/bin/python -m pytest
```

Train it again. This downloads the data, about 230 MB:

```bash
venv/bin/pip install -r requirements-train.txt
venv/bin/python train.py
venv/bin/python evaluate_original.py
venv/bin/python evaluate_other_source.py
```

## Data

[Misinformation & Fake News text dataset 79k](https://www.kaggle.com/datasets/stevenpeutz/misinformation-fake-news-text-dataset-79k) by Steven Peutz on Kaggle: 34,946 real and 43,642 fake articles with text. After removing repeats, 68,146 are left. The data is not copied into this repo.

## Limits

- **It does worse on sources it has not seen.** The dataset marks some of its fake articles as Russian propaganda. With that group in training, the model found 96.5% of 1,199 test articles from it. With the whole group left out of training, it found 70.2%. Expect something closer to the second number on a new website.
- The labels belong to the dataset. An article counts as real or fake because of where it came from, not because someone checked each claim.
- Some words are habits of an outlet or marks of a time and not signs of lying. "Tuesday" and "said" push toward real because news agencies write that way. "Obama" and "October" push toward fake.
- More than half of the articles mention United States politicians or parties, and the years they name most are 2014 to 2017. Expect worse results on other topics, places and years.
- Texts can be 10 to 50,000 characters, in English.

## More

[How it fits together](docs/ARCHITECTURE.md) · [Putting it online](docs/DEPLOYMENT.md) · [Final year project report](project.md) · [Older documents](docs/history/README.md)
