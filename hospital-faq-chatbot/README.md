# Hospital FAQ Chatbot

An NLP-powered FAQ chatbot for **CityCare General Hospital**, built for **CodeAlpha AI Internship — Task 2**.

## Features

| Feature | Description |
|---------|-------------|
| **Doctor Availability** | View weekly schedules, today's available doctors, and consultation fees |
| **Appointment Booking** | Multi-step conversational booking with confirmation ID |
| **Emergency Contacts** | 24/7 ambulance, ER, poison control, and blood bank numbers |
| **Insurance Information** | Accepted providers, cashless support, required documents |
| **OPD Timings** | Weekday, Saturday, and Sunday OPD hours |
| **Department Information** | 15 departments with floor, phone, and description |
| **Symptom Advisor (AI Bonus)** | Suggests appropriate department based on symptoms *(with medical disclaimer)* |
| **Lab & Reports** | Diagnostic timings and online report access |
| **Billing & Admission** | Payment methods and admission process |

## Tech Stack

- **Python 3.10+**
- **NLTK** — Text preprocessing (tokenization, lemmatization, stopword removal)
- **scikit-learn** — TF-IDF vectorization + cosine similarity for FAQ matching
- **Streamlit** — Interactive chat UI

## How It Works

1. **FAQ Collection** — 30+ hospital-related Q&A pairs stored in `data/faqs.json`
2. **NLP Preprocessing** — User input is cleaned, tokenized, and lemmatized via NLTK
3. **Similarity Matching** — TF-IDF vectors compared using cosine similarity to find the best FAQ match
4. **Dynamic Responses** — Doctor schedules, department info, and appointments are generated from structured hospital data
5. **Symptom Advisor** — Keyword-based symptom-to-department mapping with a clear non-diagnosis disclaimer

## Project Structure

```
hospital-faq-chatbot/
├── app.py                  # Streamlit chat UI
├── requirements.txt
├── README.md
├── data/
│   ├── faqs.json           # FAQ question-answer pairs
│   └── hospital_data.json  # Doctors, departments, insurance, etc.
└── src/
    ├── nlp_processor.py    # NLTK text preprocessing
    ├── faq_matcher.py      # Cosine similarity FAQ matching
    ├── symptom_advisor.py  # Symptom → department suggestion
    └── chatbot.py          # Main conversation engine
```

## Setup & Run

```bash
# Clone / navigate to project
cd hospital-faq-chatbot

# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Launch the chatbot
streamlit run app.py
```

The app opens at **http://localhost:8501**

## Example Queries

- "What are the OPD timings?"
- "Which doctors are available today?"
- "Book an appointment"
- "Which insurance providers are accepted?"
- "Tell me about the cardiology department"
- "I have a severe headache and dizziness" *(symptom advisor)*
- "What is the emergency contact number?"

## GitHub Repository Name

Per CodeAlpha guidelines: `CodeAlpha_Hospital_FAQ_Chatbot`

## Author

CodeAlpha AI Internship — Task 2: Chatbot for FAQs

## License

MIT
