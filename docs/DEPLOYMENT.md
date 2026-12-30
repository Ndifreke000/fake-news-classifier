# Putting it online

## Prediction service on Hugging Face Spaces

`https://yosemite000-misinformation-detector.hf.space` ran the first model when this was written. To update it, copy the service folder into a clone of the Space, keep the Space's own `README.md`, and push:

```bash
git clone https://huggingface.co/spaces/yosemite000/misinformation-detector
cp -r model-playground/api/ml_service/. misinformation-detector/
```

Set `CORS_ORIGINS` in the Space to the address of the web page. Separate several addresses with commas.

Until the Space is updated, a page that uses it shows the first model's accuracy and no word list. The page notices this by itself.

## Service in Docker

```bash
cd api/ml_service
docker build -t news-style .
docker run -p 7860:7860 news-style
```

## Web page on Vercel

`vercel.json` holds the build settings. Set `VITE_ML_API_URL` to the address of the service. Without it, a production build uses the Space above. The two Supabase values in `.env.example` are optional.
