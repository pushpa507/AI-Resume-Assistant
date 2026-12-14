import os
import streamlit as st
from groq import Groq
from pypdf import PdfReader

# ---------- Page config ----------
st.set_page_config(
    page_title="ResumeAI – Your AI Career Coach",
    page_icon="🚀",
    layout="wide",
)

MODEL = "llama-3.3-70b-versatile"

# ---------- Custom CSS ----------
st.markdown(
    """
    <style>
    .stApp {
        background: radial-gradient(circle at 20% 0%, #1e1b4b 0%, #0f172a 45%, #020617 100%);
        color: #e2e8f0;
    }
    .hero {
        text-align: center;
        padding: 2rem 1rem 1rem 1rem;
    }
    .hero h1 {
        font-size: 3.2rem;
        font-weight: 800;
        background: linear-gradient(90deg, #22d3ee, #a78bfa, #f472b6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    .hero p { color: #94a3b8; font-size: 1.15rem; }
    .card {
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.10);
        border-radius: 18px;
        padding: 1.4rem 1.6rem;
        backdrop-filter: blur(10px);
        margin-bottom: 1rem;
    }
    .badge {
        display:inline-block; padding: 4px 12px; border-radius: 999px;
        background: linear-gradient(90deg,#6366f1,#ec4899);
        color:white; font-size:0.75rem; font-weight:600; margin-right:6px;
    }
    div.stButton > button {
        background: linear-gradient(90deg, #6366f1, #ec4899);
        color: white; border: none; border-radius: 12px;
        padding: 0.7rem 1.4rem; font-weight: 700; width: 100%;
        transition: transform .15s ease, box-shadow .15s ease;
    }
    div.stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(236,72,153,.35);
        color: white;
    }
    section[data-testid="stSidebar"] {
        background: rgba(15,23,42,0.9);
        border-right: 1px solid rgba(255,255,255,0.08);
    }
    .stTabs [data-baseweb="tab"] { font-weight: 600; }
    #MainMenu, footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- Helpers ----------
def get_api_key(user_input: str) -> str:
    if user_input:
        return user_input
    try:
        return st.secrets["GROQ_API_KEY"]
    except Exception:
        return os.getenv("GROQ_API_KEY", "")


def read_pdf(file) -> str:
    reader = PdfReader(file)
    return "\n".join((page.extract_text() or "") for page in reader.pages).strip()


def ask_groq(client: Groq, system: str, user: str, temperature: float = 0.5) -> str:
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=temperature,
        max_tokens=2048,
    )
    return resp.choices[0].message.content


SYSTEM = (
    "You are an expert career coach, professional resume writer and ATS specialist "
    "with 15 years of recruiting experience. Be specific, honest, and actionable. "
    "Use clean markdown formatting. Never invent facts about the candidate."
)

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("## ⚙️ Settings")
    key_input = st.text_input("Groq API Key", type="password", placeholder="gsk_...")
    st.caption("Get a free key at console.groq.com")
    tone = st.selectbox("Tone", ["Professional", "Confident", "Friendly", "Creative"])
    st.markdown("---")
    st.markdown(
        '<span class="badge">Groq</span><span class="badge">Llama 3.3</span>',
        unsafe_allow_html=True,
    )
    st.caption("Your resume is sent only to Groq for processing and is not stored by this app.")

api_key = get_api_key(key_input)

# ---------- Hero ----------
st.markdown(
    """
    <div class="hero">
        <h1>🚀 ResumeAI</h1>
        <p>Analyze, optimize and tailor your resume in seconds — powered by Groq.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------- Input ----------
col1, col2 = st.columns(2, gap="large")

with col1:
    st.markdown("### 📄 Your Resume")
    uploaded = st.file_uploader("Upload PDF or TXT", type=["pdf", "txt"])
    resume_text = ""
    if uploaded:
        try:
            if uploaded.type == "application/pdf":
                resume_text = read_pdf(uploaded)
            else:
                resume_text = uploaded.read().decode("utf-8", errors="ignore")
        except Exception as e:
            st.error(f"Couldn't read file: {e}")
    resume_text = st.text_area(
        "…or paste it here", value=resume_text, height=260,
        placeholder="Paste your resume text...",
    )

with col2:
    st.markdown("### 🎯 Target Job")
    job_title = st.text_input("Job title", placeholder="e.g. Data Analyst")
    job_desc = st.text_area(
        "Job description (optional but recommended)", height=260,
        placeholder="Paste the job description here...",
    )

st.markdown("---")

# ---------- Actions ----------
tabs = st.tabs(["📊 Resume Review", "🎯 ATS Match", "✍️ Rewrite Bullets", "💌 Cover Letter", "🎤 Interview Prep"])

def run(tab, label, prompt_builder, temperature=0.5):
    with tab:
        if st.button(label, key=label):
            if not api_key:
                st.warning("Please add your Groq API key in the sidebar.")
                return
            if not resume_text.strip():
                st.warning("Please upload or paste your resume first.")
                return
            client = Groq(api_key=api_key)
            with st.spinner("Thinking..."):
                try:
                    out = ask_groq(client, SYSTEM, prompt_builder(), temperature)
                except Exception as e:
                    st.error(f"Groq API error: {e}")
                    return
            st.markdown(out)
            st.download_button("⬇️ Download result", out, file_name="resumeai_output.md")

run(
    tabs[0], "Analyze my resume",
    lambda: f"""Review this resume{f' for a {job_title} role' if job_title else ''}.
Give: 1) an overall score out of 100, 2) top strengths, 3) weaknesses, 4) formatting issues,
5) 5 prioritized improvements. Tone: {tone}.

RESUME:
{resume_text}""",
)

run(
    tabs[1], "Check ATS match",
    lambda: f"""Compare the resume with the job description.
Give: ATS match score /100, matched keywords, missing keywords, skills gaps,
and exactly what to add or change to improve the match.

JOB TITLE: {job_title}
JOB DESCRIPTION:
{job_desc or 'Not provided - infer typical requirements for the job title.'}

RESUME:
{resume_text}""",
)

run(
    tabs[2], "Rewrite my bullet points",
    lambda: f"""Rewrite the experience/project bullets of this resume to be impact-driven:
strong action verbs, quantified results (use placeholders like [X%] if numbers are missing,
do not invent facts), tailored to {job_title or 'the target role'}. Tone: {tone}.
Show 'Before' and 'After' for each.

JOB DESCRIPTION: {job_desc}

RESUME:
{resume_text}""",
    temperature=0.7,
)

run(
    tabs[3], "Write cover letter",
    lambda: f"""Write a tailored, concise cover letter (max 300 words) for the {job_title or 'target'} role.
Tone: {tone}. Use only facts from the resume.

JOB DESCRIPTION: {job_desc}

RESUME:
{resume_text}""",
    temperature=0.8,
)

run(
    tabs[4], "Generate interview questions",
    lambda: f"""Create interview prep for the {job_title or 'target'} role based on this resume and job description:
8 likely questions (mix of behavioral, technical, resume-specific), and for each a short
suggested answer outline using the candidate's real experience.

JOB DESCRIPTION: {job_desc}

RESUME:
{resume_text}""",
)

st.markdown(
    "<p style='text-align:center;color:#64748b;margin-top:3rem'>Built with ❤️ using Streamlit & Groq</p>",
    unsafe_allow_html=True,
)
