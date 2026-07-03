"""NLP text preprocessing using NLTK."""

import re
import string

import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize

_nltk_resources = [
    ("tokenizers/punkt", "punkt"),
    ("tokenizers/punkt_tab", "punkt_tab"),
    ("corpora/stopwords", "stopwords"),
    ("corpora/wordnet", "wordnet"),
    ("taggers/averaged_perceptron_tagger", "averaged_perceptron_tagger"),
    ("taggers/averaged_perceptron_tagger_eng", "averaged_perceptron_tagger_eng"),
]


def ensure_nltk_data() -> None:
    """Download required NLTK resources if missing."""
    for resource_path, resource_name in _nltk_resources:
        try:
            nltk.data.find(resource_path)
        except LookupError:
            nltk.download(resource_name, quiet=True)


class NLPProcessor:
    """Clean, tokenize, and normalize text for FAQ matching."""

    def __init__(self) -> None:
        ensure_nltk_data()
        self._stop_words = set(stopwords.words("english"))
        self._lemmatizer = WordNetLemmatizer()

        hospital_terms = {
            "opd",
            "icu",
            "ent",
            "md",
            "dm",
            "ms",
            "dr",
            "doc",
            "appointment",
            "hospital",
            "insurance",
            "emergency",
            "department",
            "cardiology",
            "neurology",
            "orthopedics",
            "pediatrics",
            "gynecology",
            "dermatology",
            "gastroenterology",
            "pulmonology",
            "ophthalmology",
            "psychiatry",
            "urology",
            "oncology",
        }
        self._stop_words -= hospital_terms

    def clean_text(self, text: str) -> str:
        """Lowercase, remove punctuation, and collapse whitespace."""
        text = text.lower().strip()
        text = re.sub(r"[^\w\s]", " ", text)
        text = re.sub(r"\s+", " ", text)
        return text

    def tokenize(self, text: str) -> list[str]:
        """Tokenize cleaned text."""
        cleaned = self.clean_text(text)
        return word_tokenize(cleaned)

    def lemmatize_tokens(self, tokens: list[str]) -> list[str]:
        """Lemmatize tokens while removing stopwords."""
        return [
            self._lemmatizer.lemmatize(token)
            for token in tokens
            if token not in self._stop_words and len(token) > 1
        ]

    def preprocess(self, text: str) -> str:
        """Full pipeline: clean → tokenize → lemmatize → join."""
        tokens = self.tokenize(text)
        lemmas = self.lemmatize_tokens(tokens)
        return " ".join(lemmas)
