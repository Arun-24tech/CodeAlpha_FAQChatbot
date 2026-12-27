"""FAQ chatbot: NLTK preprocessing + TF-IDF + cosine similarity."""
import json
from difflib import get_close_matches
from pathlib import Path

from nltk.stem import PorterStemmer
from nltk.tokenize import wordpunct_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

STOPWORDS = set(
    "a an the is are am was be do does did i my me you your we our it its to of "
    "in on for at with and or can could will would how what when where there "
    "this that please want get have has s t".split()
)
FALLBACK = "Sorry, I don't have an answer for that. Try rephrasing, or email support@example.com."
GREETINGS = {"hi", "hello", "hey", "help", "i need help", "help me", "i need some help"}
stemmer = PorterStemmer()


def preprocess(text):
    """Lowercase, tokenize, drop punctuation and stopwords, then stem."""
    tokens = wordpunct_tokenize(text.lower())
    return [stemmer.stem(t) for t in tokens if t.isalnum() and t not in STOPWORDS]


class FAQBot:
    def __init__(self, path=Path(__file__).with_name("faqs.json"), threshold=0.3):
        faqs = json.loads(Path(path).read_text(encoding="utf-8"))
        self.threshold = threshold
        # Index every wording of a question, pointing back to its FAQ.
        self.entries = [(q, faq) for faq in faqs for q in [faq["question"], *faq.get("variants", [])]]
        self.vectorizer = TfidfVectorizer(analyzer=preprocess)
        self.matrix = self.vectorizer.fit_transform([q for q, _ in self.entries])
        self.words = sorted({w for q, _ in self.entries for w in wordpunct_tokenize(q.lower()) if w.isalnum()})

    def correct(self, text):
        """Fix small typos by swapping in the closest word from the FAQs."""
        fixed = []
        for word in wordpunct_tokenize(text.lower()):
            if len(word) > 3 and word not in self.words:
                word = (get_close_matches(word, self.words, n=1, cutoff=0.8) or [word])[0]
            fixed.append(word)
        return " ".join(fixed)

    def match(self, user_text):
        """Return (answer, matched_question, score)."""
        if user_text.lower().strip(" !.?") in GREETINGS:
            return "Happy to help. Is it about an order, delivery, a return, a payment or your account?", None, 1.0
        text = self.correct(user_text)
        scores = cosine_similarity(self.vectorizer.transform([text]), self.matrix)[0]
        # Lower the score when many of the user's words are unknown to the bot.
        terms = preprocess(text)
        known = sum(t in self.vectorizer.vocabulary_ for t in terms)
        scores = scores * (known / max(len(terms), 1)) ** 0.5
        best = scores.argmax()
        if scores[best] < self.threshold:
            return FALLBACK, None, float(scores[best])
        faq = self.entries[best][1]
        return faq["answer"], faq["question"], float(scores[best])


if __name__ == "__main__":
    bot = FAQBot()
    print("Ask a question (type 'quit' to exit).")
    while (text := input("You: ").strip()).lower() != "quit":
        print("Bot:", bot.match(text)[0])
