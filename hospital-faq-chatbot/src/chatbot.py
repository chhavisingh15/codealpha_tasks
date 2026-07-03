"""Hospital FAQ Chatbot — core conversation engine."""

import json
import random
import re
from datetime import datetime, timedelta
from pathlib import Path

from src.faq_matcher import FAQMatcher, MatchResult
from src.symptom_advisor import SymptomAdvisor

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

GREETINGS = {"hi", "hello", "hey", "good morning", "good afternoon", "good evening", "namaste"}
FAREWELLS = {"bye", "goodbye", "thank you", "thanks", "see you", "exit", "quit"}


class HospitalChatbot:
    """FAQ chatbot with hospital-specific dynamic responses."""

    def __init__(self) -> None:
        with open(DATA_DIR / "faqs.json", encoding="utf-8") as f:
            self.faqs = json.load(f)
        with open(DATA_DIR / "hospital_data.json", encoding="utf-8") as f:
            self.hospital = json.load(f)

        self.matcher = FAQMatcher(self.faqs)
        self.symptom_advisor = SymptomAdvisor(
            self.hospital["symptom_department_map"],
            self.hospital["departments"],
        )
        self.appointments: list[dict] = []
        self._booking_state: dict | None = None

    def respond(self, user_message: str) -> str:
        """Generate a chatbot response for the user message."""
        message = user_message.strip()
        if not message:
            return "Please type a question or choose a quick action from the sidebar."

        lower = message.lower()

        if self._booking_state:
            return self._handle_booking_flow(message)

        if lower in GREETINGS or any(lower.startswith(g) for g in GREETINGS):
            return self._greeting()

        if lower in FAREWELLS or any(lower.startswith(f) for f in FAREWELLS):
            return self._farewell()

        if self._is_symptom_query(lower):
            return self.symptom_advisor.format_response(message)

        if self._is_booking_intent(lower):
            self._booking_state = {"step": "name"}
            return (
                "📅 **Appointment Booking**\n\n"
                "I'll help you book an appointment. Let's start!\n\n"
                "**Step 1/5:** What is your full name?"
            )

        if self._is_doctor_query(lower):
            return self._handle_doctor_query(message)

        if self._is_department_query(lower):
            return self._handle_department_query(message)

        match = self.matcher.best_match(message)
        if match:
            return self._resolve_answer(match)

        return self._fallback(message)

    def _greeting(self) -> str:
        name = self.hospital["hospital_name"]
        return (
            f"👋 Welcome to **{name}**!\n\n"
            "I'm your virtual assistant. I can help with:\n"
            "• 🩺 Doctor availability & schedules\n"
            "• 📅 Appointment booking\n"
            "• 🚨 Emergency contacts\n"
            "• 🏥 Insurance & cashless info\n"
            "• 🕐 OPD timings\n"
            "• 🏢 Department information\n"
            "• 🤖 Symptom-based department suggestion\n\n"
            "How can I assist you today?"
        )

    def _farewell(self) -> str:
        return (
            "Thank you for contacting CityCare General Hospital. "
            "Take care and stay healthy! 🏥\n\n"
            "For emergencies, call **+91-22-4567-9111** anytime."
        )

    def _is_symptom_query(self, lower: str) -> bool:
        triggers = [
            "symptom",
            "i have",
            "i am having",
            "i feel",
            "feeling",
            "suffering",
            "pain in",
            "which department",
            "where should i go",
            "what department",
        ]
        return any(t in lower for t in triggers)

    def _is_booking_intent(self, lower: str) -> bool:
        triggers = ["book appointment", "schedule appointment", "make appointment", "book a visit"]
        return any(t in lower for t in triggers)

    def _is_doctor_query(self, lower: str) -> bool:
        triggers = ["doctor", "dr.", "dr ", "physician", "specialist", "available today"]
        return any(t in lower for t in triggers)

    def _is_department_query(self, lower: str) -> bool:
        if "department" in lower or "departments" in lower:
            return True
        for dept in self.hospital["departments"]:
            if dept["name"].lower() in lower:
                return True
        return False

    def _handle_doctor_query(self, message: str) -> str:
        lower = message.lower()

        for doctor in self.hospital["doctors"]:
            if doctor["name"].lower().replace("dr. ", "") in lower or doctor["name"].lower() in lower:
                return self._format_doctor_info(doctor)

        dept_match = None
        for dept in self.hospital["departments"]:
            if dept["name"].lower() in lower:
                dept_match = dept["name"]
                break

        if dept_match:
            return self._format_department_doctors(dept_match)

        if "today" in lower or "available" in lower:
            return self._format_today_availability()

        if "fee" in lower or "fees" in lower or "cost" in lower:
            return self._resolve_answer(
                MatchResult("", "Consultation fees vary by department...", "doctor_availability", 1.0)
            )

        doctors = self.hospital["doctors"]
        lines = ["**Our Specialists:**\n"]
        for doc in doctors:
            days = [d for d, t in doc["availability"].items() if t != "Off"]
            lines.append(
                f"• **{doc['name']}** ({doc['department']}) — {', '.join(d.title() for d in days[:3])}..."
            )
        lines.append("\nAsk about a specific doctor or department for detailed schedules.")
        return "\n".join(lines)

    def _handle_department_query(self, message: str) -> str:
        lower = message.lower()

        if "all" in lower or "list" in lower or "what departments" in lower or "which departments" in lower:
            return self._format_all_departments()

        for dept in self.hospital["departments"]:
            if dept["name"].lower() in lower:
                return self._format_department_info(dept["name"])

        return self._format_all_departments()

    def _resolve_answer(self, match: MatchResult) -> str:
        answer = match.answer

        if answer == "DOCTOR_AVAILABILITY_DYNAMIC":
            return self._format_today_availability()

        if answer == "DOCTOR_LOOKUP_DYNAMIC":
            return self._handle_doctor_query(match.question)

        if answer.startswith("DEPARTMENT_DOCTORS_DYNAMIC:"):
            dept = answer.split(":", 1)[1]
            return self._format_department_doctors(dept)

        if answer == "DEPARTMENTS_LIST_DYNAMIC":
            return self._format_all_departments()

        if answer.startswith("DEPARTMENT_INFO_DYNAMIC:"):
            dept = answer.split(":", 1)[1]
            return self._format_department_info(dept)

        if match.confidence < 0.25:
            return (
                f"{answer}\n\n"
                f"_Confidence: {match.confidence:.0%} — If this doesn't fully answer "
                f"your question, please rephrase or call +91-22-4567-8900._"
            )
        return answer

    def _format_today_availability(self) -> str:
        today = datetime.now().strftime("%A").lower()
        lines = [f"**Doctor Availability — {today.title()}**\n"]

        available = []
        for doc in self.hospital["doctors"]:
            slot = doc["availability"].get(today, "Off")
            if slot != "Off":
                available.append(doc)

        if not available:
            lines.append("No scheduled OPD today. Emergency services are available 24/7.")
            lines.append("Call **+91-22-4567-9111** for emergencies.")
            return "\n".join(lines)

        for doc in available:
            slot = doc["availability"][today]
            lines.append(
                f"✅ **{doc['name']}** ({doc['department']})\n"
                f"   🕐 {slot} | 💰 ₹{doc['consultation_fee']}"
            )

        lines.append("\nSay **'book appointment'** to schedule a visit.")
        return "\n".join(lines)

    def _format_doctor_info(self, doctor: dict) -> str:
        lines = [
            f"**{doctor['name']}**",
            f"Department: {doctor['department']}",
            f"Qualification: {doctor['qualification']}",
            f"Consultation Fee: ₹{doctor['consultation_fee']}\n",
            "**Weekly Schedule:**",
        ]
        for day, slot in doctor["availability"].items():
            emoji = "✅" if slot != "Off" else "❌"
            lines.append(f"{emoji} {day.title()}: {slot}")

        lines.append("\nSay **'book appointment'** to schedule with this doctor.")
        return "\n".join(lines)

    def _format_department_doctors(self, department: str) -> str:
        docs = [d for d in self.hospital["doctors"] if d["department"] == department]
        if not docs:
            return f"No doctors listed for {department}. Call +91-22-4567-8900 for info."

        lines = [f"**{department} — Doctors & Schedules**\n"]
        for doc in docs:
            days_available = sum(1 for s in doc["availability"].values() if s != "Off")
            lines.append(
                f"• **{doc['name']}** ({doc['qualification']})\n"
                f"  Fee: ₹{doc['consultation_fee']} | Available {days_available} days/week"
            )
        return "\n".join(lines)

    def _format_department_info(self, department: str) -> str:
        dept = next((d for d in self.hospital["departments"] if d["name"] == department), None)
        if not dept:
            return f"Department '{department}' not found."

        docs = [d["name"] for d in self.hospital["doctors"] if d["department"] == department]
        doc_str = ", ".join(docs) if docs else "Contact hospital for current roster"

        return (
            f"**{dept['name']}**\n"
            f"📍 {dept['floor']}\n"
            f"📞 {dept['phone']}\n\n"
            f"{dept['description']}\n\n"
            f"**Doctors:** {doc_str}"
        )

    def _format_all_departments(self) -> str:
        lines = ["**Departments at CityCare General Hospital:**\n"]
        for dept in self.hospital["departments"]:
            lines.append(f"• **{dept['name']}** — {dept['floor']} | {dept['phone']}")
        lines.append("\nAsk about any department for details (e.g., 'Tell me about Cardiology').")
        return "\n".join(lines)

    def _handle_booking_flow(self, message: str) -> str:
        state = self._booking_state
        step = state["step"]

        if step == "name":
            state["patient_name"] = message.strip()
            state["step"] = "phone"
            return "**Step 2/5:** Please enter your phone number."

        if step == "phone":
            phone = re.sub(r"\s+", "", message.strip())
            if not re.match(r"^\+?[\d\-]{10,15}$", phone):
                return "Please enter a valid phone number (10-15 digits)."
            state["phone"] = phone
            state["step"] = "department"
            dept_list = ", ".join(d["name"] for d in self.hospital["departments"][:8])
            return f"**Step 3/5:** Which department?\n\nExamples: {dept_list}, ..."

        if step == "department":
            dept_input = message.strip()
            matched_dept = None
            for dept in self.hospital["departments"]:
                if dept["name"].lower() in dept_input.lower():
                    matched_dept = dept["name"]
                    break
            if not matched_dept:
                matched_dept = dept_input
            state["department"] = matched_dept

            dept_doctors = [d for d in self.hospital["doctors"] if d["department"] == matched_dept]
            if dept_doctors:
                state["step"] = "doctor"
                doc_names = ", ".join(d["name"] for d in dept_doctors)
                return f"**Step 4/5:** Choose a doctor:\n{doc_names}\n\nOr type **'any'** for earliest available."
            state["step"] = "date"
            return "**Step 4/5:** Skipped (no listed doctor). **Step 4/5:** Preferred date? (e.g., tomorrow, 2026-07-05)"

        if step == "doctor":
            doc_input = message.strip()
            if doc_input.lower() == "any":
                state["doctor"] = "Any available doctor"
            else:
                matched_doc = None
                for doc in self.hospital["doctors"]:
                    if doc["name"].lower() in doc_input.lower():
                        matched_doc = doc["name"]
                        break
                state["doctor"] = matched_doc or doc_input
            state["step"] = "date"
            return "**Step 5/5:** Preferred date? (e.g., 'tomorrow', 'next monday', or '2026-07-05')"

        if step == "date":
            parsed_date = self._parse_date(message.strip())
            if not parsed_date:
                return "I couldn't understand that date. Try 'tomorrow', 'next monday', or 'YYYY-MM-DD'."

            appt_id = f"CCG-{random.randint(100000, 999999)}"
            appointment = {
                "id": appt_id,
                "patient_name": state["patient_name"],
                "phone": state["phone"],
                "department": state["department"],
                "doctor": state.get("doctor", "Any available doctor"),
                "date": parsed_date.strftime("%A, %d %B %Y"),
                "time": "10:00 AM (estimated — confirm by SMS)",
                "status": "Confirmed",
            }
            self.appointments.append(appointment)
            self._booking_state = None

            return (
                "✅ **Appointment Confirmed!**\n\n"
                f"📋 Booking ID: **{appt_id}**\n"
                f"👤 Patient: {appointment['patient_name']}\n"
                f"📞 Phone: {appointment['phone']}\n"
                f"🏥 Department: {appointment['department']}\n"
                f"👨‍⚕️ Doctor: {appointment['doctor']}\n"
                f"📅 Date: {appointment['date']}\n"
                f"🕐 Time: {appointment['time']}\n\n"
                "A confirmation SMS will be sent to your phone. "
                "Please arrive 15 minutes early with your ID and insurance card (if applicable)."
            )

        self._booking_state = None
        return "Something went wrong with booking. Please say 'book appointment' to try again."

    def _parse_date(self, text: str) -> datetime | None:
        lower = text.lower()
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

        if lower == "today":
            return today
        if lower == "tomorrow":
            return today + timedelta(days=1)

        weekdays = {
            "monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3,
            "friday": 4, "saturday": 5, "sunday": 6,
        }
        for day_name, day_num in weekdays.items():
            if day_name in lower:
                days_ahead = (day_num - today.weekday()) % 7
                if days_ahead == 0:
                    days_ahead = 7
                if "next" in lower:
                    days_ahead = days_ahead if days_ahead > 0 else 7
                return today + timedelta(days=days_ahead)

        for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"):
            try:
                return datetime.strptime(text, fmt)
            except ValueError:
                continue
        return None

    def _fallback(self, message: str) -> str:
        suggestions = self.matcher.match(message, top_k=3)
        if suggestions:
            alt = "\n".join(f"• {s.question}" for s in suggestions)
            return (
                "I'm not fully sure about that. Did you mean one of these?\n\n"
                f"{alt}\n\n"
                "Or call our helpline: **+91-22-4567-8900** (8 AM - 8 PM)."
            )
        return (
            "I'm sorry, I don't have information on that yet. "
            "Please contact our helpline at **+91-22-4567-8900** or visit the "
            "reception desk. For emergencies, call **+91-22-4567-9111**."
        )

    def get_emergency_info(self) -> str:
        e = self.hospital["emergency"]
        return (
            "**🚨 Emergency Contacts (24/7)**\n\n"
            f"🚑 Ambulance: {e['ambulance']}\n"
            f"🏥 Emergency Room: {e['emergency_room']}\n"
            f"☠️ Poison Control: {e['poison_control']}\n"
            f"🩸 Blood Bank: {e['blood_bank']}"
        )

    def get_opd_timings(self) -> str:
        t = self.hospital["opd_timings"]
        return (
            "**🕐 OPD Timings**\n\n"
            f"• Weekdays (Mon-Fri): {t['weekdays']}\n"
            f"• Saturday: {t['saturday']}\n"
            f"• Sunday: {t['sunday']}\n\n"
            f"Registration closes: {t['registration_cutoff']}"
        )

    def get_insurance_info(self) -> str:
        ins = self.hospital["insurance"]
        providers = "\n".join(f"• {p}" for p in ins["accepted_providers"])
        docs = "\n".join(f"{i+1}. {d}" for i, d in enumerate(ins["documents_required"]))
        return (
            "**🏥 Insurance Information**\n\n"
            f"Cashless treatment: {'Yes ✅' if ins['cashless_available'] else 'No'}\n\n"
            f"**Accepted Providers:**\n{providers}\n\n"
            f"**Documents Required:**\n{docs}\n\n"
            f"Claims Desk: {ins['claims_desk_hours']}\n"
            f"Phone: {ins['claims_desk_phone']}"
        )
