# Older documents

These describe the first version of the project from November and December 2025. They are kept as a record and are out of date. The current documents are the main README, `docs/ARCHITECTURE.md` and `docs/DEPLOYMENT.md`.

Known mistakes in them:

- The "Fine-Tuned BERT 90%", "Random Forest 85%", "SVM 81%" and "Logistic Regression 79%" rows were typed in by hand. No BERT model was fine-tuned. The README lists what the notebook measured.
- "99.2% precision on real news" and "66.6% recall on fake news" are wrong. The saved confusion matrix gives 97.1% and 99.2%. The model was poor at accepting real articles: it accepted 32.7% of them.
- The confusion matrix printed in the first README does not match the saved picture in `models/confusion_matrix.png`.
- `[^a-z\\s]` in the first README is a typing mistake. The code used `[^a-z\s]`.
- Railway was planned and is not used.
