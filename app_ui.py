import streamlit as st
import ollama
import speech_recognition as sr
import pyttsx3
import threading

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(page_title="AI Debate Partner", layout="centered")

# -----------------------------
# CUSTOM CSS
# -----------------------------
st.markdown("""
<style>
body {
    background-color: #0e1117;
    color: white;
}
.stTextInput > div > div > input {
    border-radius: 10px;
    padding: 10px;
}
.stButton>button {
    border-radius: 10px;
    background-color: #4CAF50;
    color: white;
    font-weight: bold;
}
.chat-box {
    background-color: #1e1e1e;
    padding: 15px;
    border-radius: 12px;
    margin-top: 10px;
}
.user {
    color: #00c3ff;
    font-weight: bold;
}
.ai {
    color: #00ff9d;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------
# TITLE
# -----------------------------
st.title("🧠 AI Debate Partner")
st.caption("Voice + AI powered real-time debate system")

# -----------------------------
# SESSION STATE
# -----------------------------
if "chat" not in st.session_state:
    st.session_state.chat = []

# -----------------------------
# AI RESPONSE 
# -----------------------------
def get_ai_response():
    messages = []

    # STRICT PROMPT CONTROL
    messages.append({
        "role": "system",
        "content": """
You are a strict debate opponent.

Rules:
- Maximum 3 lines
- Give direct counter-argument
- No long explanations
- No examples or stories
- Stay on topic
- Be confident and slightly challenging
"""
    })

    for role, msg in st.session_state.chat:
        if role == "user":
            messages.append({"role": "user", "content": msg})
        else:
            messages.append({"role": "assistant", "content": msg})

    response = ollama.chat(
        model="phi",
        messages=messages
    )

    return response["message"]["content"]

# -----------------------------
# TTS
# -----------------------------
def speak(text):
    def run():
        engine = pyttsx3.init()
        engine.setProperty('rate', 180)
        engine.say(text)
        engine.runAndWait()
    threading.Thread(target=run).start()

# -----------------------------
# VOICE INPUT
# -----------------------------
def listen():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        st.info("🎤 Listening...")
        audio = r.listen(source)
    try:
        return r.recognize_google(audio)
    except:
        return "Sorry, could not understand"

# -----------------------------
# INPUT SECTION
# -----------------------------
col1, col2 = st.columns([4,1])

with col1:
    user_input = st.text_input("Enter your argument:", key="input_box")

with col2:
    speak_btn = st.button("🎤")

# -----------------------------
# TEXT DEBATE
# -----------------------------
if st.button("Debate"):
    if user_input:
        st.session_state.chat.append(("user", user_input))

        response = get_ai_response()

        st.session_state.chat.append(("ai", response))

        speak(response)

# -----------------------------
# VOICE DEBATE
# -----------------------------
if speak_btn:
    voice_text = listen()
    st.session_state.chat.append(("user", voice_text))

    response = get_ai_response()

    st.session_state.chat.append(("ai", response))

    speak(response)

# -----------------------------
# CHAT DISPLAY
# -----------------------------
for role, msg in st.session_state.chat:
    if role == "user":
        st.markdown(
            f"<div class='chat-box'><span class='user'>You:</span> {msg}</div>",
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            f"<div class='chat-box'><span class='ai'>AI:</span> {msg}</div>",
            unsafe_allow_html=True
        )

# -----------------------------
# CONTINUE LABEL
# -----------------------------
st.markdown("### Continue the debate 👇")

# -----------------------------
# RESET
# -----------------------------
if st.button("Reset Chat"):
    st.session_state.chat = []
    st.rerun()