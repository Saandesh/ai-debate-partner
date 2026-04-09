import streamlit as st
import ollama
import os
import sounddevice as sd
import vosk
import sys
import queue
import json
import pyttsx3
import threading
import time

# ------------------------
# ✅ Background Voice Engine
# ------------------------
def speak_async(text):
    """Speak asynchronously once the full debate reply is ready"""
    def run():
        engine = pyttsx3.init()
        engine.setProperty("rate", 185)       # human-like speed
        engine.setProperty("volume", 1.0)
        voices = engine.getProperty("voices")
        engine.setProperty("voice", voices[1].id if len(voices) > 1 else voices[0].id)
        engine.say(text)
        engine.runAndWait()
    threading.Thread(target=run, daemon=True).start()


# ------------------------
# ✅ STT Setup (Vosk)
# ------------------------
model = vosk.Model("model")
q = queue.Queue()
DEVICE_INDEX = 1  # Change if mic uses another index

def callback(indata, frames, time, status):
    if status:
        print(status, file=sys.stderr)
    q.put(bytes(indata))

def record_and_transcribe(duration=5):
    """Record voice and transcribe using Vosk"""
    with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype='int16',
                           channels=1, callback=callback, device=DEVICE_INDEX):
        st.info("🎤 Speak now...")
        rec = vosk.KaldiRecognizer(model, 16000)
        for _ in range(int(duration * 16000 / 8000)):
            data = q.get()
            if rec.AcceptWaveform(data):
                result = json.loads(rec.Result())
                return result.get("text", "")
        result = json.loads(rec.FinalResult())
        return result.get("text", "")


# ------------------------
# 🧠 Debate AI (Gemma via Ollama)
# ------------------------
def query_ollama_stream(user_input, stance, model="gemma:2b"):
    system_prompt = (
        "You are a debate AI. Format your answer in 3 parts:\n"
        " Definition define key term briefly.\n"
        " Argument give one logical reason with a fact/example.\n"
        " Conclusion short closing line.\n"
        "Keep tone formal, concise, and debate-style."
    )

    if stance == "support":
        system_prompt = "Argue IN FAVOR of the user's argument. " + system_prompt
    else:
        system_prompt = "Argue AGAINST the user's argument. " + system_prompt

    if "context" not in st.session_state:
        st.session_state["context"] = []

    messages = [{"role": "system", "content": system_prompt}] + st.session_state["context"] + [
        {"role": "user", "content": user_input}
    ]

    placeholder = st.empty()
    full_reply = ""

    # Stream text live
    with st.spinner("🤖 AI is debating..."):
        for chunk in ollama.chat(model=model, messages=messages, stream=True):
            if "message" in chunk and "content" in chunk["message"]:
                word = chunk["message"]["content"]
                full_reply += word
                placeholder.text(f"🤖 AI: {full_reply}")

    # ✅ Show final response
    placeholder.text(f"🤖 AI: {full_reply}")

    # 🗣️ Speak and store the reply
    speak_async(full_reply)
    st.session_state["last_ai_reply"] = full_reply  # Save for replay

    # Save context
    st.session_state["context"].append({"role": "user", "content": user_input})
    st.session_state["context"].append({"role": "assistant", "content": full_reply})

    return full_reply


# ------------------------
# 💬 STREAMLIT UI
# ------------------------
# ------------------------
# 💬 STREAMLIT UI (Professional Layout)
# ------------------------
st.set_page_config(page_title="AI Debate Partner", page_icon="🎤", layout="wide")
st.markdown("<h1 style='text-align:center;'>🎤 AI Debate Partner</h1>", unsafe_allow_html=True)

# --- Sidebar for stance and controls ---
with st.sidebar:
    st.header("Debate Controls")
    stance_choice = st.radio("Choose your stance:", ["support", "oppose"])
    speak_clicked = st.button("🎙️ Speak (voice)")
    replay_clicked = st.button("🔊 Replay Voice")
    reset_clicked = st.button("🧹 Reset Debate")
    st.markdown("---")
    st.info("Type your argument below or use voice input.")

# --- Session State Initialization ---
if "messages" not in st.session_state:
    st.session_state["messages"] = []
if "last_ai_reply" not in st.session_state:
    st.session_state["last_ai_reply"] = ""
if "context" not in st.session_state:
    st.session_state["context"] = []

# --- Handle reset ---
if reset_clicked:
    st.session_state["context"] = []
    st.session_state["messages"] = []
    st.session_state["last_ai_reply"] = ""
    st.success("✅ Debate history cleared!")

# --- Main Input Area ---
st.markdown("### 💬 Enter your argument:")
typed_input = st.text_input("Type here:")

user_text = None
if speak_clicked:
    user_text = record_and_transcribe(5)
elif typed_input.strip():
    user_text = typed_input

# --- Replay Button ---
if replay_clicked:
    if st.session_state["last_ai_reply"]:
        speak_async(st.session_state["last_ai_reply"])
        st.info("🔊 Replaying the last AI response...")
    else:
        st.warning("No AI reply to replay yet!")

# --- Process new debate input ---
if user_text:
    st.session_state["messages"].append(("You", user_text))
    ai_reply = query_ollama_stream(user_text, stance_choice)
    st.session_state["messages"].append(("AI", ai_reply))
    st.session_state["typed_input"] = ""  # Clear input

# --- Chat display ---
st.markdown("<h2 style='text-align:center;'>🗨️ Debate Conversation</h2>", unsafe_allow_html=True)
for sender, msg in st.session_state["messages"]:
    if sender == "You":
        st.markdown(f"**🧑 You:** {msg}")
    else:
        st.markdown(f"**🤖 AI:** {msg}")