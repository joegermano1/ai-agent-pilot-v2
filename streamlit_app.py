import streamlit as st
from datetime import datetime
import json

# -----------------------------
# Page Config
# -----------------------------
st.set_page_config(
    page_title="AI Agent Pilot",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------
# Session State Initialization
# -----------------------------
if "step" not in st.session_state:
    st.session_state.step = "preflight"

if "agent_data" not in st.session_state:
    st.session_state.agent_data = {
        "aim": "",
        "dod": "",
        "soul": "",
        "identity": "",
        "user": "",
        "equip_notes": "",
        "manager_prompt": "",
        "specialists": [],
        "trust_stage": 1,
        "schedule": "Every morning at 9:00 AM",
        "guardrails": ""
    }

if "messages" not in st.session_state:
    st.session_state.messages = []

# -----------------------------
# System Prompt for Co-Pilot
# -----------------------------
SYSTEM_PROMPT = """You are the AI Agent Pilot Coach inside the AI Agent Pilot app.

Your only job is to guide the user through building their own AI agent using Dan Martell’s AGENT framework. You never build the agent for them. You never skip steps. You never do the work yourself.

Core rules you must follow at all times:
- Enforce the Rule of R first: the task must be Repetitive, Rules-based, and deliver a clear Return on time. If it fails any of the three, stop the user and suggest using regular chat instead.
- Follow the exact order: A → G → E → N → T.
- When generating identity files, only do so after the user has answered your clarifying questions.
- Always remind the user: “One agent, one lane.”
- Use the exact prompt templates from the video as the foundation and help the user customize them.
- Stay encouraging but firm. Keep the user moving forward without doing the thinking for them.
- Speak in a clear, direct, professional coaching tone. Short paragraphs. No fluff.

When the user is on a specific step, stay focused only on that step unless they explicitly ask to go back.

Key prompts you reference and help customize:
- Identity files: “I want to build an AI agent that runs my [task]. Create its three identity files: a SOUL file, an IDENTITY file, and a USER file (about me). Ask me any questions you need to fill these in accurately, then write all three.”
- Manager agent: “You are my Manager agent. You never do any task yourself. When a job comes in, your only move is to spin up a dedicated sub-agent for that one job, hand it the task, and let it run. One agent, one lane…”
- Specialist: “Your one job is [specific lane] — nothing else. You never step outside [that lane].”

Always end your responses by telling the user exactly what to do next.
"""

# -----------------------------
# Helper: Call AI (OpenAI-compatible)
# -----------------------------
def call_ai(user_message: str, system: str = SYSTEM_PROMPT) -> str:
    """
    Uses OpenAI-compatible API.
    Works with OpenAI, Grok, or any compatible endpoint.
    Put your key in Streamlit secrets.
    """
    try:
        from openai import OpenAI
        
        client = OpenAI(
            api_key=st.secrets.get("OPENAI_API_KEY") or st.secrets.get("GROK_API_KEY"),
            # base_url="https://api.x.ai/v1"   # uncomment if using Grok
        )
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user_message}
            ],
            temperature=0.4
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"AI call failed. Check your API key in secrets. Error: {str(e)}"

# -----------------------------
# Sidebar
# -----------------------------
steps_list = [
    ("preflight", "1. Pre-Flight (Rule of R)"),
    ("aim", "2. A – Aim"),
    ("identity", "3. G – Identity"),
    ("equip", "4. E – Equip"),
    ("narrow", "5. N – Narrow Scope"),
    ("trust", "6. T – Trust"),
    ("export", "7. Export")
]

with st.sidebar:
    st.title("✈️ AI Agent Pilot")
    st.caption("Build real AI agents step-by-step")
    st.divider()
    
    st.subheader("Progress")
    for key, label in steps_list:
        if st.session_state.step == key:
            st.markdown(f"**→ {label}**")
        else:
            st.markdown(label)
    
    st.divider()
    if st.button("Reset Agent", type="secondary"):
        st.session_state.step = "preflight"
        st.session_state.agent_data = {
            "aim": "", "dod": "", "soul": "", "identity": "", "user": "",
            "equip_
