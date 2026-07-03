"""FAQ matching using TF-IDF and cosine similarity."""

from dataclasses import dataclass

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.nlp_processor import NLPProcessor


@dataclass
class MatchResult:
    question: str
    answer: str
    category: str
    confidence: float


class FAQMatcher:
    """Match user queries to FAQs via cosine similarity on TF-IDF vectors."""

    SIMILARITY_THRESHOLD = 0.15

    def __init__(self, faqs: list[dict]) -> None:
        self.faqs = faqs
        self.nlp = NLPProcessor()
        self._questions = [faq["question"] for faq in faqs]
        self._preprocessed = [self.nlp.preprocess(q) for q in self._questions]

        self._vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            min_df=1,
            sublinear_tf=True,
        )
        self._faq_matrix = self._vectorizer.fit_transform(self._preprocessed)

    def match(self, user_query: str, top_k: int = 3) -> list[MatchResult]:
        """Return top-k FAQ matches ranked by cosine similarity."""
        processed_query = self.nlp.preprocess(user_query)
        if not processed_query.strip():
            return []

        query_vector = self._vectorizer.transform([processed_query])
        similarities = cosine_similarity(query_vector, self._faq_matrix).flatten()

        top_indices = np.argsort(similarities)[::-1][:top_k]

        results = []
        for idx in top_indices:
            score = float(similarities[idx])
            if score < self.SIMILARITY_THRESHOLD:
                continue
            faq = self.faqs[idx]
            results.append(
                MatchResult(
                    question=faq["question"],
                    answer=faq["answer"],
                    category=faq["category"],
                    confidence=round(score, 3),
                )
            )
        return results

    def best_match(self, user_query: str) -> MatchResult | None:
        """Return the single best FAQ match, or None."""
        matches = self.match(user_query, top_k=1)
        return matches[0] if matches else None
