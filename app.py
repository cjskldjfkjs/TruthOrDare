import streamlit as st
from google import genai

LEVELS = {1: "hot", 2: "crazy", 3: "18+"}
client = genai.Client()

st.title("Truth or Dare")

# 1. Initialize game memory
if "last_choice" not in st.session_state:
    st.session_state.last_choice = None
if "used_prompts" not in st.session_state:
    st.session_state.used_prompts = set()
if "current_prompt" not in st.session_state:
    st.session_state.current_prompt = None
if "current_level" not in st.session_state:
    st.session_state.current_level = 1

def generate_prompt(level, choice, used_prompts):
    level_name = LEVELS[level]
    avoid_text = f" Do not repeat any of these: {used_prompts}." if used_prompts else ""
    prompt = (
        f"Generate one {choice} for a game of Truth or Dare with {level_name} difficulty.{avoid_text} "
        f"Reply with ONLY the {choice} itself, no extra commentary."
    )
    while True:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )
        text = response.text.strip()
        if text not in used_prompts:
            used_prompts.add(text)
            return text

# 2. Level selector (always visible so you can change it anytime)
level = st.radio(
    "What level?",
    options=[1, 2, 3],
    format_func=lambda x: f"{x} - {LEVELS[x]}",
    horizontal=True
)

# 3. Truth or Dare buttons
col1, col2 = st.columns(2)
truth_disabled = st.session_state.last_choice == "truth"
if truth_disabled:
    st.caption("Last turn was Truth — this turn must be Dare!")

chosen = None
with col1:
    if st.button("Truth", use_container_width=True, disabled=truth_disabled):
        chosen = "truth"
with col2:
    if st.button("Dare", use_container_width=True):
        chosen = "dare"

if chosen:
    with st.spinner(f"Generating a {LEVELS[level]} {chosen}..."):
        result = generate_prompt(level, chosen, st.session_state.used_prompts)

    st.session_state.last_choice = chosen
    st.session_state.current_prompt = result
    st.session_state.current_level = level
    st.rerun()

# 4. Display the current Truth or Dare
if st.session_state.current_prompt:
    st.subheader(f"{st.session_state.last_choice.upper()} ({LEVELS[st.session_state.current_level]})")
    st.info(st.session_state.current_prompt)
    st.caption(f"Prompts used this session: {len(st.session_state.used_prompts)}")

# 5. Reset button
st.divider()
if st.button("Reset Game"):
    st.session_state.last_choice = None
    st.session_state.used_prompts = set()
    st.session_state.current_prompt = None
    st.rerun()