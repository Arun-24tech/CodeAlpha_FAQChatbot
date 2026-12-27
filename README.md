# FAQ Chatbot (online shopping)

## Run
    pip install -r requirements.txt
    streamlit run app.py      # chat UI in the browser
    python chatbot.py         # or in the terminal

## How it works
1. **FAQs:** 10 sample questions and answers, with alternate wordings, in `faqs.json`.
2. **Preprocessing (NLTK):** lowercase, tokenize, remove punctuation and stopwords, stem.
3. **Vectorizing:** each question becomes a TF-IDF vector.
4. **Matching:** cosine similarity picks the closest question.
5. **Fallback:** below a 0.3 score the bot says it doesn't know.

## Limits
It matches words, not meaning, so synonyms missing from `faqs.json` can fail.
