import streamlit as st
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.groq import Groq
from pypdf import PdfReader
import json
from reportlab.pdfgen import canvas
import io
import os

load_dotenv()

agent = Agent(
    model=Groq(id="llama-3.1-8b-instant"),
    markdown=True
)

st.set_page_config(page_title="Agno Tutor", page_icon="🤖", layout="wide")

HISTORY_FILE = "chat_history.json"

# ---------- LOAD HISTORY ----------
if os.path.exists(HISTORY_FILE):
    with open(HISTORY_FILE, "r") as f:
        stored_history = json.load(f)
else:
    stored_history = []


# ---------- SIDEBAR ----------
with st.sidebar:

    st.title("🤖 Agno Tutor")

    st.write("Professional AI Tutor")

    st.markdown("---")

    st.write("Built using:")
    st.write("• Agno Framework")
    st.write("• Groq LLM")
    st.write("• Streamlit")

    st.markdown("---")

    uploaded_files = st.file_uploader(
        "Upload PDF Documents",
        type=["pdf"],
        accept_multiple_files=True
    )

    st.markdown("---")

    st.subheader("Chat History")

    for i, chat in enumerate(stored_history):

        if st.button(chat["question"], key=i):

            st.session_state.selected_answer = chat["answer"]

    st.markdown("---")

    st.write("Developer: Nikhitha")


# ---------- READ PDF (TOKEN SAFE VERSION) ----------
pdf_text = ""
MAX_CHARS = 1200   # keeps tokens small for Groq

if uploaded_files:

    for file in uploaded_files:

        reader = PdfReader(file)

        # read only first 2 pages
        for page in reader.pages[:2]:

            text = page.extract_text()

            if text:
                pdf_text += text

            # stop if too long
            if len(pdf_text) > MAX_CHARS:
                pdf_text = pdf_text[:MAX_CHARS]
                break


# ---------- MAIN UI ----------
st.title("🤖 Agno Tutor")

st.subheader("Your AI Learning Assistant")

# Show selected history answer
if "selected_answer" in st.session_state:

    st.info(st.session_state.selected_answer)


# ---------- CHAT ----------
prompt = st.chat_input("Ask something...")

if prompt:

    if pdf_text:

        full_prompt = f"""
        Use the following document summary to answer the question.

        Document summary:
        {pdf_text[:1000]}

        Question:
        {prompt}
        """

    else:

        full_prompt = prompt

    result = agent.run(full_prompt)

    answer = result.content

    st.chat_message("user").markdown(prompt)

    st.chat_message("assistant").markdown(answer)

    # ---------- SAVE HISTORY ----------
    stored_history.append({

        "question": prompt,
        "answer": answer
    })

    with open(HISTORY_FILE, "w") as f:

        json.dump(stored_history, f)


    # ---------- CREATE PDF ----------
    buffer = io.BytesIO()

    c = canvas.Canvas(buffer)

    text = c.beginText(40, 800)

    text.setFont("Helvetica", 12)

    for line in answer.split("\n"):
        text.textLine(line)

    c.drawText(text)

    c.save()

    buffer.seek(0)

    st.download_button(

        label="Download Answer as PDF",

        data=buffer,

        file_name="agno_answer.pdf",

        mime="application/pdf"
    )