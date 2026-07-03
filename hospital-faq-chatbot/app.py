"""Hospital FAQ Chatbot — Streamlit web interface."""

import streamlit as st

from src.chatbot import HospitalChatbot

st.set_page_config(
    page_title="CityCare Hospital FAQ Chatbot",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    .main-header {
        background: linear-gradient(135deg, #0d47a1 0%, #1565c0 50%, #1976d2 100%);
        padding: 1.5rem 2rem;
        border-radius: 12px;
        color: white;
        margin-bottom: 1.5rem;
    }
    .main-header h1 { color: white !important; margin: 0; font-size: 1.8rem; }
    .main-header p { color: #e3f2fd; margin: 0.3rem 0 0 0; }
    .stChatMessage { border-radius: 12px; }
    div[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #e3f2fd 0%, #ffffff 100%);
    }
    .quick-btn { margin-bottom: 0.3rem; }
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


@st.cache_resource
def load_chatbot() -> HospitalChatbot:
    return HospitalChatbot()


bot = load_chatbot()

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": bot.respond("hello")}
    ]

# --- Sidebar ---
with st.sidebar:
    st.markdown("### 🏥 Quick Actions")
    st.markdown("Click a button or type your question below.")

    quick_actions = {
        "🩺 Doctor Availability": "Which doctors are available today?",
        "📅 Book Appointment": "book appointment",
        "🚨 Emergency Contacts": "What is the emergency contact number?",
        "🏥 Insurance Info": "Which insurance providers are accepted?",
        "🕐 OPD Timings": "What are the OPD timings?",
        "🏢 All Departments": "What departments are available in the hospital?",
        "🤒 Symptom Checker": "I have chest pain and shortness of breath",
    }

    for label, query in quick_actions.items():
        if st.button(label, use_container_width=True, key=f"btn_{label}"):
            st.session_state.messages.append({"role": "user", "content": query})
            response = bot.respond(query)
            st.session_state.messages.append({"role": "assistant", "content": response})
            st.rerun()

    st.divider()

    st.markdown("### 📊 Chat Info")
    st.caption(f"FAQs loaded: **{len(bot.faqs)}**")
    st.caption(f"Departments: **{len(bot.hospital['departments'])}**")
    st.caption(f"Doctors: **{len(bot.hospital['doctors'])}**")
    st.caption(f"Appointments booked: **{len(bot.appointments)}**")

    st.divider()

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = [
            {"role": "assistant", "content": bot.respond("hello")}
        ]
        bot._booking_state = None
        st.rerun()

    st.divider()
    st.markdown("### ℹ️ About")
    st.caption(
        "NLP-powered FAQ chatbot using **NLTK** preprocessing and "
        "**cosine similarity** matching. Built for CodeAlpha AI Internship Task 2."
    )

# --- Header ---
st.markdown(
    """
    <div class="main-header">
        <h1>🏥 CityCare General Hospital — FAQ Chatbot</h1>
        <p>Your 24/7 virtual assistant for appointments, doctors, departments & more</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- Info cards ---
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Emergency", "9111", help="Call +91-22-4567-9111")
with col2:
    st.metric("OPD Hours", "8AM-8PM", help="Mon-Fri OPD timings")
with col3:
    st.metric("Departments", len(bot.hospital["departments"]))
with col4:
    st.metric("Specialists", len(bot.hospital["doctors"]))

# --- Chat history ---
for msg in st.session_state.messages:
    avatar = "🏥" if msg["role"] == "assistant" else "👤"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

# --- Chat input ---
if prompt := st.chat_input("Ask about doctors, appointments, insurance, symptoms..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)

    response = bot.respond(prompt)
    st.session_state.messages.append({"role": "assistant", "content": response})
    with st.chat_message("assistant", avatar="🏥"):
        st.markdown(response)

# --- Footer tabs for reference info ---
st.divider()
tab1, tab2, tab3 = st.tabs(["🚨 Emergency", "🕐 OPD Timings", "🏥 Insurance"])

with tab1:
    st.markdown(bot.get_emergency_info())
with tab2:
    st.markdown(bot.get_opd_timings())
with tab3:
    st.markdown(bot.get_insurance_info())
