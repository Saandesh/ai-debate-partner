import sounddevice as sd
import vosk
import queue
import json
import ollama
from gtts import gTTS
import os

# =========================
# VOSK SETUP (Speech Input)
# =========================
print("📦 Loading Vosk model...")
model = vosk.Model("model")
print("✅ Vosk Ready")

q = queue.Queue()

def callback(indata, frames, time, status):
    if status:
        print(status)
    q.put(bytes(indata))

def record_and_transcribe(duration=5):
    with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype='int16',
                           channels=1, callback=callback):
        print("🎤 Speak now...")
        rec = vosk.KaldiRecognizer(model, 16000)
        for _ in range(int(duration * 16000 / 8000)):
            data = q.get()
            if rec.AcceptWaveform(data):
                result = json.loads(rec.Result())
                return result.get("text", "")
        result = json.loads(rec.FinalResult())
        return result.get("text", "")

# =========================
# OLLAMA (AI BRAIN)
# =========================
def query_ollama(user_input, stance, model_name="gemma3:4b"):
    
    system_prompt = (
        "You are a debate AI. Your role is to debate either in favor or against the user's argument. "
        "Debate style: Strictly 3–4 sentences. "
        "Always define key terms briefly. "
        "Give 1 clear logical reason with evidence. "
        "Finish with a short conclusion."
    )

    if stance == "support":
        system_prompt = "Argue IN FAVOR. " + system_prompt
    else:
        system_prompt = "Argue AGAINST. " + system_prompt

    response = ollama.chat(model=model_name, messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_input}
    ])

    return response['message']['content']

# =========================
# TTS (VOICE OUTPUT)
# =========================
def speak_text(text, filename="reply.mp3"):
    tts = gTTS(text=text, lang='en')
    tts.save(filename)
    print("🔊 Speaking...")
    os.system(f"start {filename}")

# =========================
# MAIN LOOP
# =========================
if __name__ == "__main__":
    
    stance = input("Choose stance (support/oppose): ").strip().lower()
    
    while True:
        user_text = record_and_transcribe(5)
        
        if not user_text:
            print("⚠️ Didn't catch that, try again...")
            continue
        
        print("📝 You said:", user_text)

        ai_reply = query_ollama(user_text, stance)
        print("🤖 AI:", ai_reply)

        speak_text(ai_reply)

        cont = input("Continue? (y/n): ")
        if cont.lower() != 'y':
            break