
import streamlit as st
import pandas as pd
from dotenv import load_dotenv

from src.rag_pipeline import CynbitRAG
from src.ai_response import generate_answer
from src.lead_scoring import classify_lead

load_dotenv()

st.set_page_config(
    page_title="Cynbit AI Business Assistant",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Cynbit AI Business Assistant")
st.write("AI-powered customer support and lead qualification system.")

@st.cache_resource
def load_rag():
    return CynbitRAG("data/cynbit_knowledge.txt")

try:
    rag = load_rag()
except Exception as e:
    st.error(f"Knowledge base loading error: {e}")
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []

if "leads" not in st.session_state:
    st.session_state.leads = []

page = st.sidebar.radio(
    "Select a section",
    ["AI Business Assistant", "Lead Management Dashboard"]
)

# ---------------- CHAT ASSISTANT ----------------

if page == "AI Business Assistant":

    st.header("💬 Ask Cynbit AI Assistant")
    st.caption("Ask questions about Cynbit's services and solutions.")

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    question = st.chat_input("Ask your question here...")

    if question:
        st.session_state.messages.append(
            {"role": "user", "content": question}
        )

        with st.chat_message("user"):
            st.write(question)

        with st.chat_message("assistant"):
            with st.spinner("Searching the knowledge base..."):
                context = rag.get_context(question)
                answer = generate_answer(question, context)
                st.write(answer)

        st.session_state.messages.append(
            {"role": "assistant", "content": answer}
        )

    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()


# ---------------- LEAD MANAGEMENT ----------------

elif page == "Lead Management Dashboard":

    st.header("📊 Lead Qualification Dashboard")
    st.write("Enter customer details to identify potential business leads.")

    with st.form("lead_form"):

        name = st.text_input("Customer Name")
        email = st.text_input("Email Address")
        company = st.text_input("Company Name")

        service = st.selectbox(
            "Interested Service",
            [
                "AI Chatbot",
                "AI Automation",
                "Custom AI Solution",
                "Web Development",
                "Software Development",
                "Other"
            ]
        )

        budget = st.selectbox(
            "Estimated Budget",
            [
                "Below ₹10,000",
                "₹10,000 - ₹50,000",
                "₹50,000 - ₹1,00,000",
                "Above ₹1,00,000"
            ]
        )

        urgency = st.selectbox(
            "Project Timeline",
            [
                "Immediately",
                "Within 1 month",
                "Within 3 months",
                "Not decided"
            ]
        )

        submitted = st.form_submit_button("Qualify Lead")

        if submitted:

            if not name.strip() or not email.strip():
                st.warning("Please enter customer name and email.")

            else:
                score, category = classify_lead(
                    service, budget, urgency, company
                )

                lead = {
                    "Name": name,
                    "Email": email,
                    "Company": company,
                    "Service": service,
                    "Budget": budget,
                    "Urgency": urgency,
                    "Lead Score": score,
                    "Lead Category": category
                }

                st.session_state.leads.append(lead)

                st.success(
                    f"Lead qualified successfully! Category: {category}"
                )

                st.metric("Lead Score", f"{score}/100")
                st.write(f"**Lead Category:** {category}")

    st.divider()
    st.subheader("📋 Lead Records")

    if st.session_state.leads:

        df = pd.DataFrame(st.session_state.leads)

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Leads", len(df))
        col2.metric(
            "Hot Leads",
            int((df["Lead Category"] == "Hot").sum())
        )
        col3.metric(
            "Warm Leads",
            int((df["Lead Category"] == "Warm").sum())
        )

        st.dataframe(df, use_container_width=True)

        csv = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download Lead Report (CSV)",
            data=csv,
            file_name="cynbit_leads.csv",
            mime="text/csv"
        )

    else:
        st.info("No leads added yet. Submit the form to see lead records.")
