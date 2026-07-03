"""Symptom-based department suggestion (not a medical diagnosis)."""

from dataclasses import dataclass

from src.nlp_processor import NLPProcessor


@dataclass
class DepartmentSuggestion:
    department: str
    matched_symptoms: list[str]
    score: float
    floor: str
    phone: str
    description: str


DISCLAIMER = (
    "⚠️ **Medical Disclaimer:** This suggestion is based on keyword matching "
    "and is **NOT a medical diagnosis**. Please consult a qualified healthcare "
    "professional for proper evaluation. In case of emergency, call "
    "**+91-22-4567-9111** immediately."
)


class SymptomAdvisor:
    """Suggest hospital departments based on reported symptoms."""

    def __init__(self, symptom_map: list[dict], departments: list[dict]) -> None:
        self.symptom_map = symptom_map
        self.departments = {d["name"]: d for d in departments}
        self.nlp = NLPProcessor()

    def suggest(self, user_input: str, top_k: int = 3) -> list[DepartmentSuggestion]:
        """Return ranked department suggestions for the given symptoms."""
        processed = self.nlp.preprocess(user_input)
        query_tokens = set(processed.split())

        suggestions: list[DepartmentSuggestion] = []

        for entry in self.symptom_map:
            matched = []
            score = 0.0
            for symptom in entry["symptoms"]:
                symptom_processed = self.nlp.preprocess(symptom)
                symptom_tokens = set(symptom_processed.split())

                if symptom_processed in processed:
                    matched.append(symptom)
                    score += 2.0
                elif symptom_tokens & query_tokens:
                    matched.append(symptom)
                    score += len(symptom_tokens & query_tokens)

            if matched:
                dept_name = entry["department"]
                dept_info = self.departments.get(dept_name, {})
                suggestions.append(
                    DepartmentSuggestion(
                        department=dept_name,
                        matched_symptoms=matched,
                        score=score,
                        floor=dept_info.get("floor", "N/A"),
                        phone=dept_info.get("phone", "N/A"),
                        description=dept_info.get("description", ""),
                    )
                )

        suggestions.sort(key=lambda s: s.score, reverse=True)
        return suggestions[:top_k]

    def format_response(self, user_input: str) -> str:
        """Format a user-friendly response with department suggestions."""
        suggestions = self.suggest(user_input)

        if not suggestions:
            return (
                f"{DISCLAIMER}\n\n"
                "I couldn't match your symptoms to a specific department. "
                "Please visit **General Medicine** (1st Floor, Block B) for "
                "an initial evaluation, or call **+91-22-4567-8900** for guidance."
            )

        lines = [DISCLAIMER, "", "Based on your description, you may consider:"]

        for i, sug in enumerate(suggestions, 1):
            symptoms_str = ", ".join(sug.matched_symptoms[:3])
            lines.append(
                f"\n**{i}. {sug.department}**\n"
                f"   📍 {sug.floor} | 📞 {sug.phone}\n"
                f"   Matched: {symptoms_str}\n"
                f"   {sug.description}"
            )

        lines.append(
            "\nWould you like to **book an appointment** with one of these departments?"
        )
        return "\n".join(lines)
