# How it fits together

```mermaid
graph LR
    Page[React page] -->|POST /predict| API[FastAPI service]
    API --> Clean[clean_text]
    Clean --> Model[TF-IDF and logistic regression]
    Model -->|label, probability, words| Page
    Page -.->|optional| LLM[Supabase function and Google Gemini]
```

| Part | Where | What it does |
|---|---|---|
| Page | `src/` | Takes the text, shows the result, the words and the measured accuracy |
| Service | `api/ml_service/app.py` | Checks the length of the text and answers `/predict`, `/batch_predict`, `/model` and `/health` |
| Prediction | `api/ml_service/model.py` | Cleans the text and scores it. Training uses the same cleaning function |
| Training | `api/ml_service/train.py` | Makes `models/linear_model.pkl` and `models/metrics.json` |
| First model | `models/` | The PyTorch network. `evaluate_original.py` measures it again |
| Language model | `supabase/functions/` | Optional. Asks Gemini five questions about the text. Hidden unless Supabase is set up |

## Where the words come from

The score is a sum. Each word adds its TF-IDF value times the weight the model learned for that word, and a fixed starting value is added. The page lists the largest pushes in each direction, so the explanation is the real calculation and not an estimate of it.

## Optional language model part

It needs a Supabase project with the migrations and functions in `supabase/`, and a `LOVABLE_API_KEY` secret for the functions. It was not tested in the December 2026 update.
